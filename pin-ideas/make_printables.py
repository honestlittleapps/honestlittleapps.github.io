#!/usr/bin/env python3
"""Letter-size printable PDF for every idea in pins.json, with a QR code to the app's App Store page."""
import json, os, re, html, io, sys
import qrcode, qrcode.image.svg
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f"{W}/out/pin-ideas/pins.json", encoding="utf-8")); APPS = D["apps"]
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{W}/out/pin-ideas/printables"; os.makedirs(OUT, exist_ok=True)
SITE = D["canonical"]; FS = f"file://{W}/node_modules/@fontsource"
h = lambda s: html.escape(str(s), quote=True)
ff = lambda fam, pkg, w, st="normal": f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};src:url('{FS}/{pkg}/files/{pkg}-latin-{w}-{st}.woff2') format('woff2')}}"
FONTS = ff("Jakarta", "plus-jakarta-sans", 500) + ff("Jakarta", "plus-jakarta-sans", 800)

def qr(url):
    q = qrcode.QRCode(border=0, box_size=10, error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(url); q.make(fit=True)
    buf = io.BytesIO(); q.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(buf)
    return re.sub(r"<\?xml[^>]*\?>", "", buf.getvalue().decode())

def body(p):
    li = p["li"]
    if p["lay"] == "script":
        return (f"<div class='lab'>Template</div><div class='tpl'>{h(li[0])}</div><div class='lab'>Your version</div>" + "<div class='rule'></div>" * 6)
    timed = all(re.match(r"^\d{1,2}:\d{2}\s", x) for x in li)
    rows = []
    for i, x in enumerate(li):
        write = x.rstrip().endswith(("…", "?"))
        if timed:
            tm, rest = x.split(None, 1)
            rows.append(f"<li class='t'><b>{h(tm)}</b><span>{h(rest)}</span><i>My time: ________</i></li>")
        elif p["lay"] == "check":
            rows.append(f"<li><em class='box'></em><span>{h(x)}</span></li>")
        else:
            rows.append(f"<li><em class='num'>{i + 1}</em><span>{h(x)}{'<u></u>' if write and len(li) <= 8 else ''}</span></li>")
    return f"<ul class='{'two' if len(li) >= 10 else ''}'>{''.join(rows)}</ul>" + ("<div class='lab'>Notes</div>" + "<div class='rule'></div>" * 3 if len(li) <= 6 else "")

def page(b, p):
    a = APPS[str(p["app"])]; c = a["color"]
    store = f"https://apps.apple.com/app/id{p['app']}?pt={D['pt']}&ct=printable-{b['ct'][4:]}"[:200] + "&mt=8"
    guide = f"{SITE}/{b['slug']}/"
    css = f"""{FONTS}@page{{size:Letter;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Jakarta',sans-serif;color:#151517;width:8.5in;height:11in;padding:.7in .8in .6in;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;font-size:10pt;color:#6b6b72;border-bottom:2.5pt solid {c};padding-bottom:8pt;font-weight:800;letter-spacing:.06em;text-transform:uppercase}}
h1{{font-size:27pt;line-height:1.12;font-weight:800;letter-spacing:-.015em;margin:22pt 0 8pt}}.sub{{font-size:12pt;color:#4a4a50;line-height:1.45;margin-bottom:18pt;max-width:6in}}
ul{{list-style:none}}li{{display:flex;gap:12pt;align-items:flex-start;font-size:13.5pt;line-height:1.35;padding:9pt 0;border-bottom:.6pt solid #dcdce0}}li span{{flex:1}}
ul.two{{display:grid;grid-template-columns:1fr 1fr;column-gap:26pt}}ul.two li{{font-size:11.5pt;padding:7pt 0}}
.num{{flex:none;width:18pt;height:18pt;border-radius:50%;background:{c};color:#fff;font-style:normal;font-weight:800;font-size:9.5pt;display:flex;align-items:center;justify-content:center;margin-top:1pt}}
.box{{flex:none;width:14pt;height:14pt;border:1.6pt solid {c};border-radius:3pt;margin-top:2pt}}u{{display:block;border-bottom:.8pt solid #9a9aa2;height:20pt;text-decoration:none}}
li.t b{{min-width:44pt;color:{c}}}li.t i{{font-style:normal;color:#8a8a92;font-size:11pt}}
.lab{{font-size:9.5pt;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{c};margin:16pt 0 6pt}}.tpl{{border:1.4pt solid {c};border-radius:10pt;padding:14pt 16pt;font-size:13.5pt;line-height:1.5}}
.rule{{border-bottom:.8pt solid #9a9aa2;height:24pt}}.mid{{flex:1}}
.foot{{display:flex;gap:14pt;align-items:center;border-top:.6pt solid #dcdce0;padding-top:12pt}}.foot svg{{width:.95in;height:.95in;flex:none}}.foot img{{width:.5in;height:.5in;border-radius:9pt;flex:none}}
.foot p{{font-size:9.5pt;line-height:1.4;color:#4a4a50}}.foot b{{color:#151517;font-size:11pt}}.foot a{{color:{c};text-decoration:none;font-weight:800}}"""
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{h(p['t'])} (Free Printable)</title><style>{css}</style></head><body>"
            f"<div class='top'><span>{h(p['k'] or b['board'])}</span><span>Free printable</span></div><h1>{h(p['h'])}</h1><p class='sub'>{h(p['d'])}</p>"
            f"<div class='mid'>{body(p)}</div>"
            f"<div class='foot'><a href='{h(store)}'>{qr(store)}</a><img src='file:///home/claude/pinwork/icons_small/{p['app']}.jpg'>"
            f"<p><b>{h(a['name'])}</b><br>{h(a['line'][0].upper() + a['line'][1:])}. {'Free on' if a.get('free', True) else 'On'} the App Store for iPhone: scan the code or <a href='{h(store)}'>tap here</a>.<br>"
            f"More free printables from Honest Little Apps: <a href='{guide}'>{guide.replace('https://', '')}</a></p></div></body></html>")

only = set(sys.argv[2:])
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"]); pg = br.new_page()
    n = 0; over = []
    for b in D["boards"]:
        for p in b["pins"]:
            if only and p["id"] not in only: continue
            if p.get("kind") == "app": continue
            f = f"{W}/tmp_{p['id']}.html"; open(f, "w", encoding="utf-8").write(page(b, p))
            pg.goto("file://" + f); pg.evaluate("document.fonts.ready")
            if pg.evaluate("document.body.scrollHeight > document.body.clientHeight + 2"): over.append(p["id"])
            pg.pdf(path=f"{OUT}/{p['id']}.pdf", format="Letter", print_background=True); os.remove(f); n += 1
    br.close()
print(n, "pdfs; overflow:", over)
