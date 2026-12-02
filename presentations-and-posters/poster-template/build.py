#!/usr/bin/env python3
"""Build an HTML poster or slide deck: fill QR codes, check it against the principles, export PDF + PNG.

    python build.py poster.html                     # -> build/poster.pdf, build/poster.png, check report
    python build.py poster.html --png-width 3200
    python build.py ../slide-template/slides.html   # one PDF page and one PNG per <section class="slide">

Checks (the reasons are in ../principles.md):
  errors    any .region or .slide whose content overflows its box: cut, don't shrink
  warnings  sidebar text under 28pt, any text under 24pt (posters) / 18pt (slides), more than two
            font families, a main finding over ~25-30 words, centred past two lines or without
            emphasis, colour in the silent presenter, no QR code, slide titles that are topic labels
            rather than sentences, slides with lots of text outside the message
Exit status is 1 if there are errors (use --no-strict to export anyway).

Needs:  pip install playwright segno pillow   and a Chromium: `playwright install chromium`, or point
        CHROME at an installed Chrome/Chromium (on GitHub runners /usr/bin/google-chrome works).
"""
import argparse
import os
import pathlib
import re
import sys

import segno
from PIL import Image
from playwright.sync_api import sync_playwright

QR_RE = re.compile(r'(<div\b[^>]*\bdata-qr="([^"]+)"[^>]*>)(.*?)(</div>)', re.S)
CHROME_GUESSES = ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

CHECK_JS = r"""
(kind) => {
  const PT = 0.75, res = {errors: [], warnings: [], notes: []};
  const textOf = el => (el.innerText || '').replace(/\s+/g, ' ').trim();
  const words = s => s.split(' ').filter(Boolean).length;
  const label = el => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).join('.') : '');

  document.querySelectorAll('.region, .slide').forEach(el => {
    if (el.scrollHeight - el.clientHeight > 2 || el.scrollWidth - el.clientWidth > 2)
      res.errors.push(`OVERFLOW in ${label(el)}: content needs ${(el.scrollHeight / 96).toFixed(1)} in, box is ${(el.clientHeight / 96).toFixed(1)} in. ` +
                      'Cut text or move it to the ammo bar; do not shrink the type.');
  });

  const small = [], families = new Set(), seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    const t = n.textContent.trim(), el = n.parentElement;
    if (!t || !el || seen.has(el)) continue;
    seen.add(el);
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || el.closest('script, style, title')) continue;
    const pt = parseFloat(cs.fontSize) * PT, fine = el.closest('.fineprint');
    families.add(cs.fontFamily.split(',')[0].replace(/["']/g, '').trim());
    if (kind === 'poster') {
      if (fine) { if (pt < 16) small.push([pt, t, 'fine print under 16pt']); }
      else if (el.closest('.silent-presenter') && pt < 27.5) small.push([pt, t, 'silent-presenter text under 28pt (never below 28pt; enlarge to fill)']);
      else if (pt < 24) small.push([pt, t, 'under 24pt']);
    } else if (!fine && pt < 18) small.push([pt, t, 'under 18pt: unreadable from the back of the room']);
  }
  small.slice(0, 10).forEach(([pt, t, why]) => res.warnings.push(`SMALL TEXT ${pt.toFixed(0)}pt "${t.slice(0, 48)}": ${why}`));
  if (small.length > 10) res.warnings.push(`...and ${small.length - 10} more small-text runs`);
  const loaded = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, ''));
  if (!loaded.includes('PosterSans')) res.warnings.push('FONT: PosterSans did not load, so a fallback font was used (is fonts/ next to the CSS?).');
  if (families.size > 2) res.warnings.push(`FONTS: ${families.size} families in use (${[...families].join(', ')}); one family in several weights is enough.`);

  if (kind === 'poster') {
    const mf = document.querySelector('.main-finding');
    if (!mf) res.errors.push('NO MAIN FINDING: add a .main-finding, one plain-English sentence.');
    else {
      const cs = getComputedStyle(mf), n = words(textOf(mf));
      const lines = Math.round(mf.getBoundingClientRect().height / (parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.2));
      const em = words([...mf.querySelectorAll('strong, b')].map(textOf).join(' '));
      res.notes.push(`main finding: ${n} words on ${lines} lines, ${em} emphasised`);
      if (n > 30) res.warnings.push(`MAIN FINDING is ${n} words: aim for one sentence that reads in ~5 s (about 25 words or fewer).`);
      if (lines > 2 && cs.textAlign === 'center') res.warnings.push('MAIN FINDING runs past two lines and is centred: left-align it.');
      if (!em) res.warnings.push('MAIN FINDING has no emphasised words: bold the few words that carry it.');
      else if (em > 0.6 * n) res.warnings.push('MAIN FINDING is mostly bold, so nothing stands out.');
    }
    if (!document.querySelector('.qr svg, .qr img')) res.warnings.push('QR: none rendered (put data-qr="https://..." on the .qr box).');
    let coloured = 0;
    document.querySelectorAll('.silent-presenter *').forEach(el => {
      if (coloured > 2 || el.closest('figure, svg') || el.matches('img, .first') || !el.childNodes.length) return;
      const own = [...el.childNodes].some(c => c.nodeType === 3 && c.textContent.trim());
      const [r, g, b] = getComputedStyle(el).color.match(/[\d.]+/g).map(Number);
      if (own && Math.max(r, g, b) - Math.min(r, g, b) > 40) {
        coloured++;
        res.warnings.push(`COLOUR in the silent presenter ("${textOf(el).slice(0, 40)}"): keep sidebar text black or grey.`);
      }
    });
    const sp = document.querySelector('.silent-presenter');
    if (sp) {
      const n = words(textOf(sp)), kids = [...sp.children];
      const used = kids.length ? (kids[kids.length - 1].getBoundingClientRect().bottom - sp.getBoundingClientRect().top) / sp.clientHeight : 1;
      res.notes.push(`silent presenter: ${n} words, fills ${Math.round(100 * used)}% of its height`);
      if (used < 0.6) res.notes.push('silent presenter has room: enlarge its type (--fs-body) until the space is full rather than adding words');
      if (n > 230) res.warnings.push(`SILENT PRESENTER has ${n} words: it should read in under a minute. Cut, cut, cut.`);
    }
  }

  if (kind === 'slides') {
    document.querySelectorAll('.slide').forEach((s, i) => {
      if (s.matches('.title-slide, .wallpaper, .divider')) return;
      const h = s.querySelector('.message'), ht = h ? textOf(h) : '', n = words(ht);
      if (!h) res.warnings.push(`SLIDE ${i + 1}: no .message; state the slide's message as a sentence.`);
      else if (n < 5) res.warnings.push(`SLIDE ${i + 1}: "${ht}" reads like a topic label; make it a sentence that states the message.`);
      else if (n > 24) res.warnings.push(`SLIDE ${i + 1}: message is ${n} words; trim it to two lines.`);
      const notes = s.querySelector('.notes');
      const body = words(textOf(s)) - n - (notes ? words(textOf(notes)) : 0);
      if (body > 40) res.warnings.push(`SLIDE ${i + 1}: ${body} words besides the message; show it, say it, or move it to the handout.`);
    });
  }
  return res;
}
"""


def fill_qr(html):
    def sub(m):
        svg = segno.make(m.group(2), error="m").svg_inline(scale=10, border=0, omitsize=True,
                                                           dark="#000000", light="#ffffff")
        return m.group(1) + svg + m.group(4)
    return QR_RE.sub(sub, html)


def launch(p):
    try:
        return p.chromium.launch()
    except Exception:
        for path in [os.environ.get("CHROME")] + CHROME_GUESSES:
            if path and os.path.exists(path):
                return p.chromium.launch(executable_path=path)
        raise SystemExit("No Chromium found: run `playwright install chromium` or set CHROME=/path/to/chrome")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--out", help="output folder (default: build/ next to the HTML)")
    ap.add_argument("--png-width", type=int, default=2400, help="poster preview width in px (default 2400)")
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--no-png", action="store_true")
    ap.add_argument("--no-strict", action="store_true", help="export even if a region overflows")
    a = ap.parse_args()

    src = pathlib.Path(a.html).resolve()
    out = pathlib.Path(a.out).resolve() if a.out else src.parent / "build"
    out.mkdir(parents=True, exist_ok=True)
    tmp = src.with_name("." + src.stem + ".build.html")  # same folder, so relative paths still work
    tmp.write_text(fill_qr(src.read_text(encoding="utf-8")), encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = launch(p)
            page = browser.new_page()
            page.add_init_script("window.__POSTER_BUILD__ = true")
            page.emulate_media(media="print")
            page.goto(tmp.as_uri(), wait_until="load")
            page.evaluate("document.fonts.ready.then(() => true)")
            kind = "slides" if page.locator(".slide").count() else "poster"
            res = page.evaluate(CHECK_JS, kind)
            for n in res["notes"]:
                print("  note   ", n)
            for w in res["warnings"]:
                print("  WARN   ", w)
            for e in res["errors"]:
                print("  ERROR  ", e)
            if res["errors"] and not a.no_strict:
                print("Not exporting: fix the errors above (or pass --no-strict).")
                sys.exit(1)

            if kind == "poster":
                box = page.locator(".poster-page").bounding_box()
                w_in, h_in = box["width"] / 96, box["height"] / 96
                if not a.no_pdf:
                    page.pdf(path=str(out / (src.stem + ".pdf")), width=f"{w_in}in", height=f"{h_in}in",
                             print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
                if not a.no_png:
                    page.set_viewport_size({"width": int(box["width"]) + 1, "height": int(box["height"]) + 1})
                    full = out / (src.stem + ".full.png")
                    page.locator(".poster-page").screenshot(path=str(full))
                    im = Image.open(full)
                    im.resize((a.png_width, round(a.png_width * im.height / im.width)), Image.LANCZOS).save(out / (src.stem + ".png"))
                    full.unlink()
                print(f"poster {w_in:.1f} x {h_in:.1f} in -> {out}")
            else:
                slides = page.locator(".slide")
                if not a.no_pdf:
                    page.pdf(path=str(out / (src.stem + ".pdf")), prefer_css_page_size=True, print_background=True)
                if not a.no_png:
                    box = slides.first.bounding_box()
                    page.set_viewport_size({"width": int(box["width"]) + 1, "height": int(box["height"]) + 1})
                    for i in range(slides.count()):
                        slides.nth(i).screenshot(path=str(out / f"{src.stem}-{i + 1:02d}.png"))
                print(f"{slides.count()} slides -> {out}")
            browser.close()
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
