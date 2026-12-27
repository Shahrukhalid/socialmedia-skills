#!/usr/bin/env python3
"""Turn a slide text into finished slides, on this computer and without a service.

    python3 make_slides.py slides.md -o slides.html
    python3 make_slides.py slides.md -o slides.html --png slides/
    python3 make_slides.py slides.md -o slides.html --pdf slides.pdf

slides.md: slides are separated by a line with three dashes. The first line of a
slide that starts with # is the headline. Lines with "- " become a list, a line
with "> " is a small note such as a source, and ![alt text](photo.jpg) is a picture.

The HTML page opens in any browser. --png and --pdf use a Chrome, Edge, Brave or
Chromium that is already installed. Without one, open the page and print to PDF.
"""
import argparse
import base64
import html
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SIZES = {"portrait": (1080, 1350), "square": (1080, 1080), "tall": (1080, 1920)}
RTL = re.compile(r"[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufefc]")
LTR = re.compile(r"[A-Za-z\u00c0-\u024f\u0370-\u052f]")

CSS = """*{box-sizing:border-box;margin:0}
@page{size:%(w)dpx %(h)dpx;margin:0}
body{background:#8a8a8a;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:%(w)dpx;height:%(h)dpx;background:%(bg)s;color:%(ink)s;padding:%(pad)dpx 96px 88px;display:flex;flex-direction:column;
 font-family:"Segoe UI","Helvetica Neue",Arial,"Noto Sans","Noto Naskh Arabic","Geeza Pro",sans-serif;position:relative;overflow:hidden;
 page-break-after:always;break-after:page;margin:0 auto 24px}
.s:last-child{page-break-after:auto;break-after:auto}
.m{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:40px}
h1,h2{font-weight:750;line-height:1.08;letter-spacing:-.015em;text-wrap:balance;overflow-wrap:break-word}
[dir=rtl] h1,[dir=rtl] h2{letter-spacing:0;line-height:1.35}
h1{font-size:112px}h2{font-size:76px}
.f{background:%(accent)s;color:%(on)s}
p,li{font-size:46px;line-height:1.42;text-wrap:pretty;overflow-wrap:break-word}
[dir=rtl] p,[dir=rtl] li{line-height:1.7}
ul{padding-inline-start:1.1em;display:grid;gap:22px}li::marker{color:%(accent)s}
.f li::marker{color:inherit}
img{max-width:100%%;min-height:0;flex:0 1 auto;object-fit:contain;border-radius:20px;align-self:flex-start}
.n{font-size:28px;line-height:1.4;opacity:.8}
footer{display:flex;justify-content:space-between;font-size:30px;padding-top:36px}
@media print{body{background:none}.s{margin:0}}
"""


def light(hex_colour):
    parts = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in parts]
    return .2126 * parts[0] + .7152 * parts[1] + .0722 * parts[2]


def contrast(a, b):
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + .05) / (y + .05)


def picture(path, alt, base):
    file = (base / path).resolve()
    if base.resolve() not in file.parents:
        raise ValueError("picture must be in the folder of the slide text: " + path)
    kind = mimetypes.guess_type(file.name)[0] or ""
    if kind not in ("image/png", "image/jpeg", "image/webp", "image/gif"):
        raise ValueError("picture type not supported: " + path)
    data = base64.b64encode(file.read_bytes()).decode("ascii")
    return '<img alt="{}" src="data:{};base64,{}">'.format(html.escape(alt), kind, data)


def slide(text, i, total, brand, base):
    head, body, notes, items = "", [], [], []

    def close():
        if items:
            body.append("<ul>" + "".join("<li>{}</li>".format(x) for x in items) + "</ul>")
            items.clear()

    for line in (x.strip() for x in text.strip().splitlines()):
        pic = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(line, quote=False))
        if line.startswith("- "):
            items.append(safe[2:].strip())
            continue
        close()
        if not line:
            continue
        if re.match(r"#+ ", line) and not head:
            head = "<{0}>{1}</{0}>".format("h1" if i == 1 else "h2", re.sub(r"^#+ ", "", safe))
        elif pic:
            body.append(picture(pic.group(2), pic.group(1), base))
        elif line.startswith("> "):
            notes.append('<p class="n">{}</p>'.format(safe[len("&gt; "):]))
        elif re.match(r"#+ ", line):
            body.append("<p><b>{}</b></p>".format(re.sub(r"^#+ ", "", safe)))
        else:
            body.append("<p>{}</p>".format(safe))
    close()
    way = "rtl" if len(RTL.findall(text)) > len(LTR.findall(text)) else "ltr"
    return '<section class="s{}" dir="{}"><div class="m">{}{}</div>{}<footer><span>{}</span><span dir="ltr">{} / {}</span></footer></section>'.format(
        " f" if i == 1 else "", way, head, "".join(body), "".join(notes), html.escape(brand), i, total)


def page(text, brand, size, bg, ink, accent, base):
    slides = [p for p in re.split(r"(?m)^\s*---+\s*$", text) if p.strip()]
    if not slides:
        raise ValueError("there is no slide text")
    w, h = SIZES[size]
    on = max(("#ffffff", "#111111"), key=lambda c: contrast(c, accent))
    css = CSS % {"w": w, "h": h, "bg": bg, "ink": ink, "accent": accent, "on": on, "pad": 250 if size == "tall" else 96}
    body = "\n".join(slide(s, i, len(slides), brand, base) for i, s in enumerate(slides, 1))
    return ("<!doctype html><html><head><meta charset=\"utf-8\"><title>Slides</title><style>{}</style></head><body>{}</body></html>"
            .format(css, body), len(slides))


def browser():
    found = os.environ.get("SOCIAL_BROWSER")
    if found:
        return found
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    places = ["/Applications/{0}.app/Contents/MacOS/{0}".format(n) for n in ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium")]
    for root in filter(None, (os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
        places += [os.path.join(root, *p) for p in (("Google", "Chrome", "Application", "chrome.exe"),
                                                   ("Microsoft", "Edge", "Application", "msedge.exe"),
                                                   ("BraveSoftware", "Brave-Browser", "Application", "brave.exe"))]
    return next((p for p in places if os.path.exists(p)), None)


def shoot(program, args, made):
    # A profile of its own: the person's open browser is left alone.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as profile:
        cmd = [program, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
               # The page holds everything it needs, so this browser gets no network at all.
               "--host-resolver-rules=MAP * ~NOTFOUND", "--disable-background-networking", "--disable-component-update", "--user-data-dir=" + profile]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.append("--no-sandbox")
        subprocess.run(cmd + args, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not Path(made).exists():
        raise RuntimeError("the browser did not make " + str(made))


def main(argv=None):
    colour = re.compile(r"#[0-9a-fA-F]{6}")
    ap = argparse.ArgumentParser(description="Turn slide text into finished slides.")
    ap.add_argument("file")
    ap.add_argument("-o", "--out", required=True, help="HTML file to write")
    ap.add_argument("--brand", default="", help="name at the bottom of each slide")
    ap.add_argument("--size", choices=SIZES, default="portrait")
    ap.add_argument("--background", default="#ffffff")
    ap.add_argument("--ink", default="#16181d")
    ap.add_argument("--accent", default="#0b5d4e")
    ap.add_argument("--png", metavar="FOLDER", help="also save one picture per slide")
    ap.add_argument("--pdf", metavar="FILE", help="also save a PDF")
    a = ap.parse_args(argv)
    if not all(colour.fullmatch(c) for c in (a.background, a.ink, a.accent)):
        print("Colours look like #1a2b3c.", file=sys.stderr)
        return 2
    if contrast(a.background, a.ink) < 4.5:
        print("The text colour is too close to the background to read. Contrast is {:.1f}, 4.5 is needed.".format(contrast(a.background, a.ink)), file=sys.stderr)
        return 2
    src = Path(a.file)
    if Path(a.out).resolve() == src.resolve():
        print("Choose another name for the result: this would replace your slide text.", file=sys.stderr)
        return 2
    try:
        raw = src.read_bytes()
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
        base = src.resolve().parent
        whole, n = page(text, a.brand, a.size, a.background, a.ink, a.accent, base)
        out = Path(a.out).resolve()
        out.write_text(whole, encoding="utf-8")
        print("Saved {} with {} slides".format(a.out, n))
        for i, part in enumerate((p for p in re.split(r"(?m)^\s*---+\s*$", text) if p.strip()), 1):
            if len(part.split()) > 45:
                print("Slide {} has {} words. Look at it: text that does not fit is cut off.".format(i, len(part.split())))
        if a.png or a.pdf:
            program = browser()
            if not program:
                print("No Chrome, Edge, Brave or Chromium found. Open the page in your browser and print it to PDF.", file=sys.stderr)
                return 1
            if a.pdf:
                pdf = Path(a.pdf).resolve()
                if pdf.exists():
                    pdf.unlink()
                shoot(program, ["--no-pdf-header-footer", "--print-to-pdf=" + str(pdf), out.as_uri()], pdf)
                print("Saved " + a.pdf)
            if a.png:
                folder = Path(a.png).resolve()
                folder.mkdir(parents=True, exist_ok=True)
                w, h = SIZES[a.size]
                head, rest = whole.split("<body>")
                sections = re.findall(r"<section.*?</section>", rest, re.S)
                with tempfile.TemporaryDirectory() as tmp:
                    for i, one in enumerate(sections, 1):
                        single = Path(tmp) / "one.html"
                        single.write_text(head + "<body>" + one + "</body></html>", encoding="utf-8")
                        png = folder / "slide-{:02d}.png".format(i)
                        if png.exists():
                            png.unlink()
                        shoot(program, ["--window-size={},{}".format(w, h), "--force-device-scale-factor=1", "--screenshot=" + str(png), single.as_uri()], png)
                print("Saved {} pictures in {}".format(len(sections), a.png))
                old = [p.name for p in sorted(folder.glob("slide-*.png")) if (re.findall(r"^slide-(\d+)\.png$", p.name) or ["0"])[0] > "{:02d}".format(len(sections))]
                if old:
                    print("Left from an earlier version, do not post: " + ", ".join(old))
    except (OSError, UnicodeDecodeError, ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
        print("Not made: {}".format(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
