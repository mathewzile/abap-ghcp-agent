#!/usr/bin/env python3
"""Inspect a rendered form PDF: text/geometry assertions and PNG pages.

Usage:
  inspect_pdf.py <file.pdf> [--assert <scenario>.assert.json] [--png-dir DIR]
                 [--margin-pt 14] [--dpi 110] [--dump]

Requires: pip install pymupdf

Assertion file (all keys optional):
{
  "pages":    {"eq": 2} | {"min": 1, "max": 3},
  "contains": ["Inspector", "Page 1"],             # text present anywhere
  "absent":   ["Approved by"],                     # text present nowhere
  "each_page": ["Checklist"],                      # text present on every page
  "order":    ["Section A", "Section B"],          # reading order top to bottom (page, then y)
  "same_page": [["Section 7", "first row text"]],   # each pair must start on the same page (orphan check)
  "shift":    {"anchor": "Signature", "other_pdf": "out/approved.pdf",
               "dy_pt": -20}                       # anchor sits at least 20pt higher than in other_pdf
}

Always reports: page count, fonts (embedded or not), words outside the margins,
overlapping words, and XFA placeholder pages. Exit 1 on any failed assertion or
XFA placeholder; margin/overlap findings are warnings unless --strict.
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import pymupdf as fitz  # PyMuPDF
except ImportError:
    sys.exit("pip install pymupdf")

XFA_PLACEHOLDER = ("Please wait", "To view the full contents of this document")


def load(path):
    doc = fitz.open(path)
    pages = []
    for i, page in enumerate(doc):
        words = [dict(x0=w[0], y0=w[1], x1=w[2], y1=w[3], text=w[4], block=w[5], line=w[6]) for w in page.get_text("words")]
        pages.append(dict(no=i + 1, rect=page.rect, words=words, text=page.get_text("text")))
    return doc, pages


def _norm(token):
    return re.sub(r"\W", "", token).casefold()


def find(pages, needle):
    """Return (page_no, y0, page_height) of the first occurrence of needle.

    Matches on word sequences, ignoring case and punctuation (so "organized," matches
    "organized"); tokens that are pure punctuation (such as "/") are skipped on both sides.
    """
    parts = [t for t in (_norm(x) for x in needle.split()) if t]
    if not parts:
        return None
    for p in pages:
        ws = [(w, _norm(w["text"])) for w in p["words"]]
        ws = [(w, n) for w, n in ws if n]
        for i in range(len(ws) - len(parts) + 1):
            if all(ws[i + j][1] == parts[j] for j in range(len(parts))):
                return p["no"], ws[i][0]["y0"], p["rect"].height
    return None


def flat(pages):
    return "\n".join(p["text"] for p in pages)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--assert", dest="assertions")
    ap.add_argument("--png-dir")
    ap.add_argument("--margin-pt", type=float, default=14)
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--dump", action="store_true", help="print extracted text per page")
    args = ap.parse_args()

    doc, pages = load(args.pdf)
    text = flat(pages)
    fails, warns = [], []
    print(f"pages: {len(pages)}; size: {pages[0]['rect'].width:.0f}x{pages[0]['rect'].height:.0f}pt" if pages else "pages: 0")

    if any(m in text for m in XFA_PLACEHOLDER):
        fails.append("PDF is an XFA placeholder, not static output. Render with formType=print and a static-capable "
                     "output; PyMuPDF cannot read dynamic XFA content.")

    fonts = {}
    for page in doc:
        for f in page.get_fonts(full=True):
            fonts[f[3]] = f[1] != "n/a"
    print("fonts: " + (", ".join(f"{k}{'' if v else ' (not embedded)'}" for k, v in sorted(fonts.items())) or "none"))

    for p in pages:
        r = p["rect"]
        m = args.margin_pt
        out = [w["text"] for w in p["words"] if w["x0"] < m / 2 or w["x1"] > r.width - m / 2 or w["y1"] > r.height - m / 4 or w["y0"] < m / 4]
        if out:
            warns.append(f"page {p['no']}: {len(out)} word(s) outside margins, e.g. {out[:3]}")
        ws = p["words"]
        overlaps = 0
        for i, a in enumerate(ws):
            for b in ws[i + 1:i + 40]:
                if (a["block"], a["line"]) == (b["block"], b["line"]):
                    continue
                ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
                oy = min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
                if ox > 1 and oy > 0.5 * min(a["y1"] - a["y0"], b["y1"] - b["y0"]):
                    overlaps += 1
        if overlaps:
            warns.append(f"page {p['no']}: {overlaps} overlapping word pair(s)")

    if args.assertions:
        spec = json.loads(Path(args.assertions).read_text(encoding="utf-8"))
        pg = spec.get("pages")
        if pg:
            n = len(pages)
            if "eq" in pg and n != pg["eq"]:
                fails.append(f"pages: expected {pg['eq']}, got {n}")
            if "min" in pg and n < pg["min"]:
                fails.append(f"pages: expected at least {pg['min']}, got {n}")
            if "max" in pg and n > pg["max"]:
                fails.append(f"pages: expected at most {pg['max']}, got {n}")
        for s in spec.get("contains", []):
            if find(pages, s) is None:
                fails.append(f"missing text: {s!r}")
        for s in spec.get("absent", []):
            if find(pages, s) is not None:
                fails.append(f"text should be absent: {s!r}")
        for s in spec.get("each_page", []):
            miss = [p["no"] for p in pages if find([p], s) is None]
            if miss:
                fails.append(f"{s!r} missing on page(s) {miss}")
        order = [(s, find(pages, s)) for s in spec.get("order", [])]
        for (sa, pa), (sb, pb) in zip(order, order[1:]):
            if pa is None or pb is None:
                fails.append(f"order: {sa if pa is None else sb!r} not found")
            elif (pa[0], pa[1]) >= (pb[0], pb[1]):
                fails.append(f"order: {sa!r} should come before {sb!r}")
        for a_txt, b_txt in spec.get("same_page", []):
            fa, fb = find(pages, a_txt), find(pages, b_txt)
            if fa is None or fb is None:
                fails.append(f"same_page: {(a_txt if fa is None else b_txt)!r} not found")
            elif fa[0] != fb[0]:
                fails.append(f"same_page: {a_txt!r} is on page {fa[0]} but {b_txt!r} is on page {fb[0]}")
        sh = spec.get("shift")
        if sh:
            _, other = load(sh["other_pdf"])
            a, b = find(pages, sh["anchor"]), find(other, sh["anchor"])
            if a is None or b is None:
                fails.append(f"shift: anchor {sh['anchor']!r} not found in both PDFs")
            else:
                ya = a[1] + (a[0] - 1) * a[2]
                yb = b[1] + (b[0] - 1) * b[2]
                dy = ya - yb
                want = sh["dy_pt"]
                if (want < 0 and dy > want) or (want > 0 and dy < want):
                    fails.append(f"shift: anchor moved {dy:.0f}pt, expected {want}pt or more")
                else:
                    print(f"shift: anchor moved {dy:.0f}pt")

    if args.png_dir:
        d = Path(args.png_dir)
        d.mkdir(parents=True, exist_ok=True)
        stem = Path(args.pdf).stem
        for page in doc:
            target = d / f"{stem}-p{page.number + 1}.png"
            page.get_pixmap(dpi=args.dpi).save(target)
            print(f"png: {target}")

    if args.dump:
        for p in pages:
            print(f"--- page {p['no']}\n{p['text']}")
    for w in warns:
        print("WARNING", w)
    for f in fails:
        print("FAIL   ", f)
    bad = bool(fails) or (args.strict and bool(warns))
    print(f"INSPECT RESULT: {'FAIL' if bad else 'PASS'} ({len(fails)} failed, {len(warns)} warnings)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
