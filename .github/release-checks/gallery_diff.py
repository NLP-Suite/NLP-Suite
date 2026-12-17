"""Compare two gui_gallery.py screenshot folders (the baseline's and the candidate's) and list the GUIs that differ.

    python .github/release-checks/gallery_diff.py results/gallery-base/gui_screenshots results/gallery-cand/gui_screenshots

Prints one line per GUI that is missing on one side, changed size, or has different pixels, then a count line.
A picture only the candidate has (a GUI or popup new in it, such as the gallery's Popups of 1.6.62 against an older
baseline) is "new": listed after the changes and counted apart, since there is nothing to compare it with.
With GITHUB_STEP_SUMMARY set, the same list goes to the job summary as a table. Always exits 0: the gallery is
for a person to look at (PLAN: "look at the Mac gallery, not only the job colours"), and this list only says
where to look. On 30 Nov the first 1.6.49 candidate drew every Mac GUI's text a third larger (#1819): every
screenshot would have shown up here as a size change.
"""

from array import array
import os
import sys


def load_png(path):
    """(width, height), raw RGBA bytes of a PNG. Imported here so the comparison below needs no Pillow."""
    from PIL import Image

    with Image.open(path) as im:
        im = im.convert("RGBA")
        return im.size, im.tobytes()


# A pixel counts as changed when one of its channels moves by more than this (of 255). The 1.6.49 checks
# (Tk 8.6 -> 9 on the Mac) changed 58% of every window's pixels, all by 32 or less and nearly all by 8 or
# less: the same layout, shaded a little differently. A moved or resized widget changes pixels by far more.
TOLERANCE = 16


def changed_fraction(a, b, tolerance=TOLERANCE):
    """Share of pixels whose largest channel difference exceeds tolerance, for two equal-length RGBA byte strings."""
    pa, pb = array("I", a), array("I", b)  # one 32-bit item per pixel, to skip the identical ones fast
    if not pa:
        return 0.0
    changed = 0
    for i, (x, y) in enumerate(zip(pa, pb, strict=True)):
        if x != y and max(abs(a[j] - b[j]) for j in range(4 * i, 4 * i + 4)) > tolerance:
            changed += 1
    return changed / len(pa)


def compare_dirs(base_dir, cand_dir, load=load_png):
    """One row per GUI: (name, status, detail). status is one of
    same, pixels, size, only-base, new, unreadable. Byte-identical files are 'same' without decoding; 'new' is a
    picture the baseline does not have.

    Rows are ordered so the likeliest accidents come first: unreadable and missing screenshots, then pixel
    changes from smallest to largest, then size changes. On a release that redesigns GUIs on purpose nearly
    every GUI differs; a GUI that changed a little is then more likely the one nobody meant to touch."""

    def pngs(d):
        return {f for f in os.listdir(d) if f.lower().endswith(".png")} if os.path.isdir(d) else set()

    base, cand = pngs(base_dir), pngs(cand_dir)
    rows = []
    amount = {}  # name -> share of pixels changed, for the order
    for f in sorted(base | cand, key=str.lower):
        name = f[:-4]
        if f not in cand:
            rows.append((name, "only-base", "no candidate screenshot"))
            continue
        if f not in base:
            rows.append((name, "new", "no baseline screenshot"))
            continue
        pb, pc = os.path.join(base_dir, f), os.path.join(cand_dir, f)
        with open(pb, "rb") as fb, open(pc, "rb") as fc:
            if fb.read() == fc.read():
                rows.append((name, "same", ""))
                continue
        try:
            (sb, db), (sc, dc) = load(pb), load(pc)
        except Exception as e:  # a truncated PNG is worth a line, not a crash of the summary
            rows.append((name, "unreadable", f"{type(e).__name__}: {e}"))
            continue
        if sb != sc:
            rows.append((name, "size", f"{sb[0]}x{sb[1]} -> {sc[0]}x{sc[1]}"))
        else:
            amount[name] = changed_fraction(db, dc)
            if amount[name] == 0:
                rows.append((name, "same", "within tolerance" if db != dc else ""))
            else:
                n = round(amount[name] * sb[0] * sb[1])
                rows.append((name, "pixels", f"{n} px changed ({amount[name]:.1%})"))
    rank = {"unreadable": 0, "only-base": 1, "pixels": 2, "size": 3, "new": 4, "same": 5}
    return sorted(rows, key=lambda r: (rank[r[1]], amount.get(r[0], 0.0)))


def report(rows):
    """The text the job log shows, and the Markdown for the job summary."""
    new = [r for r in rows if r[1] == "new"]
    differ = [r for r in rows if r[1] not in ("same", "new")]
    shaded = sum(1 for r in rows if r[2] == "within tolerance")
    compared = len(rows) - len(new)
    same = compared - len(differ)
    text = [f"{name}: {status} {detail}".rstrip() for name, status, detail in differ + new]
    text.append(
        f"gallery: {compared} GUIs, {same} identical ({shaded} only within the colour tolerance of"
        f" {TOLERANCE}), {len(differ)} differ" + (f"; {len(new)} new, not in the baseline" if new else "")
    )
    md = [f"### Gallery, candidate against baseline: {len(differ)} of {compared} GUIs differ", ""]
    if new:
        md += [f"{len(new)} new, not in the baseline: " + ", ".join(name for name, _s, _d in new), ""]
    if differ:
        md += ["| GUI | change | detail |", "|---|---|---|"]
        md += [f"| {name} | {status} | {detail} |" for name, status, detail in differ]
    if differ or new:
        md += ["", "Open `gallery-base` and `gallery-cand` in this job's artifact and look at these before the tag."]
    return "\n".join(text), "\n".join(md) + "\n"


def main(argv):
    if len(argv) != 3:
        sys.stdout.write(__doc__)
        return 2
    rows = compare_dirs(argv[1], argv[2])
    text, md = report(rows)
    sys.stdout.write(text + "\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
