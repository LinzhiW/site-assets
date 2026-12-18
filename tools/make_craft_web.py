"""Build the /craft-fabrication page for Squarespace from loomia-web-preview.html.

Writes two files:
  craft-web.html          one code block to paste into the Squarespace page /craft-fabrication
  craft-web-preview.html  the same block inside a mock site header, for checking locally

Usage:
  python tools/make_craft_web.py            # images load from ./loomia/ (local check)
  python tools/make_craft_web.py <commit>   # images load from jsDelivr, pinned to that commit

Every CSS rule is scoped under .lzm so it cannot touch the rest of the site.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "loomia-web-preview.html"
CDN = "https://cdn.jsdelivr.net/gh/LinzhiW/site-assets@{sha}/loomia/"


def scope_selector(sel: str) -> str:
    sel = sel.strip()
    if sel in (":root", "html", "body", "*"):
        return ".lzm" if sel != "*" else ".lzm *"
    if sel.startswith("html") or sel.startswith("body"):
        sel = sel.split(None, 1)[1] if " " in sel else ""
        return ".lzm " + sel if sel else ".lzm"
    return ".lzm " + sel


def scope_css(css: str) -> str:
    out, i = [], 0
    while i < len(css):
        if css[i].isspace():
            out.append(css[i]); i += 1; continue
        if css.startswith("/*", i):
            j = css.index("*/", i) + 2; out.append(css[i:j]); i = j; continue
        brace = css.index("{", i)
        head = css[i:brace].strip()
        if head.startswith("@media"):
            depth, j = 1, brace + 1
            while depth:
                depth += {"{": 1, "}": -1}.get(css[j], 0); j += 1
            out.append(head + "{" + scope_css(css[brace + 1:j - 1]) + "}"); i = j; continue
        end = css.index("}", brace)
        body = css[brace + 1:end]
        if head == "html" and "scroll-behavior" in body:
            i = end + 1; continue
        sels = ",".join(scope_selector(s) for s in head.split(","))
        out.append(sels + "{" + body + "}"); i = end + 1
    return "".join(out)


def build(sha: str | None) -> tuple[str, str]:
    src = SRC.read_text(encoding="utf-8")
    font = re.search(r'<link href="https://fonts.googleapis.com/css2[^>]+>', src).group(0)
    css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    body = re.search(r"<body>(.*?)</body>", src, re.S).group(1).strip()

    # The site header already shows the name.
    body = body.replace('<p class="name">Linzhi Wang</p>\n', "")
    body = re.sub(r"\s*<script>.*?</script>", "", body, flags=re.S)

    css = scope_css(css)
    head = (
        "/* Squarespace layout grid: let this block's height follow its content */\n"
        ".fluid-engine:has(.lzm){display:block!important;height:auto!important;min-height:0!important}\n"
        ".fe-block:has(.lzm),.fe-block:has(.lzm) .sqs-block{height:auto!important;min-height:0!important}\n"
        ".page-section:has(.lzm) .content-wrapper{padding-top:0!important;padding-bottom:0!important}\n"
        "/* This page only: grey behind the site header instead of the site's yellow */\n"
        "body:has(.lzm),body:has(.lzm) .header-menu-bg,.page-section:has(.lzm) .section-border,"
        ".page-section:has(.lzm) .section-background{background:#EDEFEC!important}\n"
        "body:has(.lzm) .header-background-gradient{display:none!important}\n"
        "/* Full width on any screen; sections inside centre their own content. */\n"
        ".lzm{width:100%;max-width:none!important;margin:0;box-sizing:border-box;font-family:'Archivo',system-ui,sans-serif;"
        "color:var(--ink);line-height:1.5;font-size:1.0625rem}\n"
        ".lzm h1,.lzm h2,.lzm h3,.lzm p,.lzm figure,.lzm ul{letter-spacing:normal;text-transform:none}\n"
        ".lzm section{scroll-margin-top:90px}\n"
        "/* The site theme styles h1-h3 with its own font and colour; keep this page's. */\n"
        ".lzm h1,.lzm h2,.lzm h3{font-family:'Archivo',system-ui,sans-serif!important;color:inherit!important;font-style:normal!important}\n"
    )

    if sha:
        body = body.replace('src="loomia/', f'src="{CDN.format(sha=sha)}').replace(
            'poster="loomia/', f'poster="{CDN.format(sha=sha)}')
    block = (
        "<!-- /craft-fabrication page: linked from the category bar on /projects, not in the nav (Squarespace page, one code block).\n"
        "     Built by tools/make_craft_web.py from loomia-web-preview.html. Edit the source, then rebuild. -->\n"
        f"{font}\n<style>\n{head}{css}\n</style>\n<div class=\"lzm\">\n{body}\n</div>\n"
    )
    local = block if not sha else block.replace(CDN.format(sha=sha), "loomia/")
    preview = (
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>/craft-fabrication preview</title><style>body{margin:0;background:#f3f2ee}header.site{text-align:center;padding:40px 0 20px;"
        "font:italic 800 30px Georgia}header.site nav{font:700 17px sans-serif;margin-top:28px;display:flex;gap:80px;"
        "justify-content:center;font-style:normal}header.site a{color:#111;text-decoration:none}.wrap{padding:24px clamp(16px,3vw,40px)}"
        '</style></head><body><header class="site">Linzhi Wang<nav><a href="/">Home</a><a href="/projects">Projects</a>'
        '<a href="/about">About</a></nav></header><div class="wrap">\n'
        f"{local}</div></body></html>\n"
    )
    return block, preview


if __name__ == "__main__":
    sha = sys.argv[1] if len(sys.argv) > 1 else None
    block, preview = build(sha)
    (ROOT / "craft-web.html").write_text(block, encoding="utf-8")
    (ROOT / "craft-web-preview.html").write_text(preview, encoding="utf-8")
    print("craft-web.html", len(block), "bytes;", "pinned to " + sha if sha else "local image paths")
