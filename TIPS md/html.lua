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

-- Table columns without an alignment in the .md file are left-aligned (pandoc centres them in Typst)
function Table(tbl)
  for i, spec in ipairs(tbl.colspecs) do
    if spec[1] == pandoc.AlignDefault then
      tbl.colspecs[i] = {pandoc.AlignLeft, spec[2]}
    end
  end
  return tbl
end
