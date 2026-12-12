-- pandoc drops raw HTML when it writes Typst. This filter keeps the HTML a TIPS .md file uses:
-- <br>, a line break (the only way to write one inside a Markdown table cell), and <sup>/<sub>. It also left-aligns tables.
function RawInline(el)
  if el.format == "html" and el.text:match("^<br%s*/?>$") then
    return pandoc.LineBreak()
  end
end

-- <sup>x</sup> and <sub>x</sub> (superscripts and subscripts, as the pdf conversion wrote them) become real ones
local function wrap(inlines)
  local out, i = pandoc.List(), 1
  while i <= #inlines do
    local el = inlines[i]
    local tag = el.t == "RawInline" and el.format == "html" and el.text:match("^<(su[bp])>$")
    local close
    if tag then
      for j = i + 1, #inlines do
        local e = inlines[j]
        if e.t == "RawInline" and e.format == "html" and e.text == "</" .. tag .. ">" then close = j break end
      end
    end
    if close then
      local inner = pandoc.List({table.unpack(inlines, i + 1, close - 1)})
      out:insert(tag == "sup" and pandoc.Superscript(inner) or pandoc.Subscript(inner))
      i = close + 1
    else
      out:insert(el)
      i = i + 1
    end
  end
  return out
end

function Inlines(inlines)
  return wrap(inlines)
end

-- pandoc writes a curly apostrophe/closing quote (’) to Typst as a straight ', which Typst's smart quotes then
-- turn the wrong way after a space, ) _ % or . ("the genitive ‘s"). Pass it through as the literal character.
function Str(el)
  if not el.text:find("’", 1, true) then return nil end
  local out, rest = pandoc.List(), el.text
  while true do
    local s, e = rest:find("’", 1, true)
    if not s then break end
    if s > 1 then out:insert(pandoc.Str(rest:sub(1, s - 1))) end
    out:insert(pandoc.RawInline("typst", "’"))
    rest = rest:sub(e + 1)
  end
  if #rest > 0 then out:insert(pandoc.Str(rest)) end
  return out
end

-- Table columns without an alignment in the .md file are left-aligned (pandoc centres them in Typst), and sized by Typst
function Table(tbl)
  for i, spec in ipairs(tbl.colspecs) do
    -- widths from the Markdown dashes squeeze short columns; Typst sizes columns to their contents instead
    local align = spec[1] == pandoc.AlignDefault and pandoc.AlignLeft or spec[1]
    tbl.colspecs[i] = {align, pandoc.ColWidthDefault}
  end
  -- Typst's own sizing squeezes the long columns of a table that does not fit on one line. Instead, estimate in
  -- points (Libertinus at 9.5pt: about 4.1pt a character, 4.7pt in the bold header row, 10% less in the 8.5pt of a wide table, 12pt of padding): a
  -- short column (its cells up to 16 characters) gets what its longest cell needs, a long column at least its
  -- longest word, and the long columns share the rest of the 468pt line by their length (at most 45 characters).
  local WIDTH, short_need, long_len, min_need = 468, {}, {}, {}
  local function measure(row, header)
    for i, cell in ipairs(row.cells) do
      local text = pandoc.utils.stringify(cell.contents)
      local per = (header and 4.7 or 4.1) * (#tbl.colspecs >= 7 and 0.9 or 1)
      local n = utf8.len(text) or 0
      local word = 0
      for w in text:gmatch("%S+") do word = math.max(word, utf8.len(w) or 0) end
      min_need[i] = math.max(min_need[i] or 0, word * per + 12)
      if not header then
        short_need[i] = math.max(short_need[i] or 0, n * per + 12)
        long_len[i] = math.max(long_len[i] or 0, math.min(n, 45))
      end
    end
  end
  for _, row in ipairs(tbl.head.rows) do measure(row, true) end
  for _, body in ipairs(tbl.bodies) do for _, row in ipairs(body.body) do measure(row, false) end end
  local ncol, fixed, longsum, natural = #tbl.colspecs, 0, 0, 0
  local widths = {}
  for i = 1, ncol do
    natural = natural + math.max(short_need[i] or 0, min_need[i] or 0)
    if (long_len[i] or 0) <= 16 then
      widths[i] = math.max(short_need[i] or 0, min_need[i] or 0)
      fixed = fixed + widths[i]
    else
      longsum = longsum + long_len[i]
    end
  end
  -- the long columns get at least a quarter of the line between them; if the short ones then do not fit, all
  -- columns are scaled down together
  if natural > WIDTH and longsum > 0 then
    local room, total = math.max(WIDTH - fixed, WIDTH / 4), fixed
    for i = 1, ncol do
      if not widths[i] then
        widths[i] = math.max(min_need[i] or 0, room * long_len[i] / longsum)
        total = total + widths[i]
      end
    end
    for i, spec in ipairs(tbl.colspecs) do tbl.colspecs[i] = {spec[1], widths[i] / total} end
  end
  local rows = 0
  for _, body in ipairs(tbl.bodies) do rows = rows + #body.body end
  -- a short table is kept on one page (it moves to the next if it does not fit); a long one may break. Short is in
  -- rows and in text: 20 rows of a sentence each fill most of a page, and kept together left a page nearly empty
  local open, close = "#[", "]"
  if rows <= 20 and #pandoc.utils.stringify(tbl) <= 1500 then open, close = "#block(breakable: false)[", "]" end
  -- a table with many columns is set smaller, so its first column is not squeezed to a word a line
  if #tbl.colspecs >= 7 then open = open .. "#set text(size: 8.5pt)" end
  return {pandoc.RawBlock("typst", open), tbl, pandoc.RawBlock("typst", close)}
end

-- Pictures are shown at their size on screen (160 pixels an inch), never wider than the text: without a width
-- Typst stretches every large screenshot to the full text width, so a strip of buttons came out bigger than the text
local function png_width(path)
  local f = io.open(path, "rb")
  if not f then return nil end
  local head = f:read(24)
  f:close()
  if not head or #head < 24 or head:sub(2, 4) ~= "PNG" then return nil end
  local b1, b2, b3, b4 = head:byte(17, 20)
  return ((b1 * 256 + b2) * 256 + b3) * 256 + b4
end

-- an svg (the Universal dependencies diagrams) is drawn at 0.72pt a pixel: its 16px text then reads at about 11pt
local function svg_width(path)
  if not path:match("%.svg$") then return nil end
  local f = io.open(path, "r")
  if not f then return nil end
  local head = f:read(2000) or ""
  f:close()
  local w = head:match('<svg[^>]-width="([%d%.]+)')
  return w and tonumber(w)
end

function Image(img)
  if img.attributes.width then return nil end
  local svg = svg_width(img.src)
  if svg then
    img.attributes.width = string.format("%.2fin", math.min(svg * 0.72 / 72, 6.5))
    return img
  end
  local px = png_width(img.src)
  if px then
    img.attributes.width = string.format("%.2fin", math.min(px / 160, 6.5))
    return img
  end
end
