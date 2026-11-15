#!/usr/bin/env python3
"""One 16:9 "app tour" slide deck (PDF) per app, built from the app's real App Store screenshots and its own
App Store description.  python3 make_decks.py [short ...]  ->  out/pin-ideas/decks/<slug>.pdf  (+ decks.json)"""
import json, os, re, sys, html, io, base64
import qrcode
from playwright.sync_api import sync_playwright

W = os.path.dirname(os.path.abspath(__file__))
SITE = "/home/claude/honestlittleapps.github.io"
D = json.load(open(f"{W}/out/pin-ideas/pins.json", encoding="utf-8"))
APPS, PT, CANON = D["apps"], D["pt"], D["canonical"]
LK = json.load(open(f"{W}/shots/lookup.json", encoding="utf-8"))
SHOW = {str(p["app"]): p for b in D["boards"] for p in b["pins"] if p.get("kind") == "app"}
OUT = f"{W}/out/pin-ideas/decks"
h = lambda s: html.escape(str(s), quote=True)
ns = {"__file__": f"{W}/render.py"}
exec(compile(open(f"{W}/render.py", encoding="utf-8").read().split("\nFIT = ")[0], "render.py", "exec"), ns)
theme, FONTS = ns["theme"], ns["FONTS"]


def slug(a):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", a["name"].lower().replace("&", "and"))).strip("-")


def cap(s):
    return s[0].upper() + s[1:]


def cut(s, n):
    """Trim to whole sentences within n characters."""
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= n:
        return s
    out = ""
    for part in re.split(r"(?<=[.!?])\s+", s):
        if len(out) + len(part) + 1 > n:
            break
        out = (out + " " + part).strip()
    return out or s[:n].rsplit(" ", 1)[0] + "…"


def sections(k):
    """(heading, text) pairs from the app's own App Store description."""
    paras = [x.strip() for x in LK[k].get("description", "").split("\n") if x.strip()]
    secs, cur = [], None
    for p in paras:
        is_head = len(p) < 44 and p.upper() == p and re.search(r"[A-Z]{3}", p) and not p.startswith("•")
        if is_head:
            cur = [p.rstrip(":"), []]; secs.append(cur)
        elif cur is not None:
            cur[1].append(re.sub(r"^[•\-–*·]\s*", "", p))
    skip = re.compile(r"NEW IN|WHAT'S NEW|PRIVACY|SUBSCRI|PRICING|TERMS|PLEASE NOTE|DISCLAIMER|IMPORTANT|PREMIUM|PRO$|UPGRADE|PURCHASE|FREE AND|WHAT.S FREE|LIFETIME", re.I)
    good = [(a.title() if len(a) > 3 else a, cut(" ".join(x if re.search(r"[.!?:;]$", x) else x + "." for x in b), 250)) for a, b in secs if b and not skip.search(a)]
    if len(good) < 2:   # no headed sections: use the opening paragraphs
        body = [p for p in paras if len(p) > 60 and not p.startswith("•")][1:5]
        good = [("", cut(p, 250)) for p in body]
    return good


def qr(url):
    img = qrcode.make(url, box_size=8, border=1)
    b = io.BytesIO(); img.save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def deck(k, a):
    t = theme(int(k)); p = SHOW[k]; free = a.get("free", True)
    shots = [f"{W}/shots_sm/{k}-{i}.jpg" for i in range(1, 6) if os.path.exists(f"{W}/shots_sm/{k}-{i}.jpg")]
    secs = sections(k)
    n = min(4, len(shots) - 1 if len(shots) > 3 else len(shots), len(secs))
    L = len(p["h"]); hsz = 66 if L <= 24 else 58 if L <= 34 else 52 if L <= 46 else 46
    link = f"https://apps.apple.com/app/id{k}?pt={PT}&ct=deck&mt=8"
    css = f"""{FONTS}
@page{{size:1280px 720px;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1280px}}
.s{{position:relative;width:1280px;height:720px;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:{t['bf']};page-break-after:always;break-after:page}}
.kick{{display:inline-block;font-size:20px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:{t['chip']};color:{t['chipfg']};padding:10px 18px;border-radius:999px}}
h1,h2{{font-family:{t['hf']};font-weight:{t['hw']};font-style:{t['hs']};letter-spacing:-.022em;text-wrap:balance}}
h1{{font-size:{hsz}px;line-height:1.07;margin-top:26px}}h2{{font-size:50px;line-height:1.1;margin-top:22px}}
.txt{{position:absolute;left:70px;top:66px;bottom:60px;width:480px;display:flex;flex-direction:column;z-index:3}}
.foot{{margin-top:auto;display:flex;align-items:center;gap:18px}}.foot img{{width:84px;height:84px;border-radius:20px;box-shadow:0 8px 22px rgba(0,0,0,.28)}}
.foot b{{display:block;font-size:26px;font-weight:800;line-height:1.15}}.foot span{{display:block;font-size:20px;color:{t['mu']};margin-top:5px;font-weight:500}}
.shots{{position:absolute;left:596px;top:62px;display:flex;gap:24px;z-index:2}}
.shots img{{height:560px;width:259px;flex:none;object-fit:cover;border-radius:34px;box-shadow:0 22px 50px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.10)}}
.shots img:nth-child(2){{margin-top:40px}}.shots img:nth-child(3){{margin-top:80px}}
.one{{position:absolute;right:120px;top:40px;height:640px;width:296px;object-fit:cover;border-radius:36px;box-shadow:0 24px 56px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.10);z-index:2}}
.f{{position:absolute;left:80px;top:0;bottom:0;width:620px;display:flex;flex-direction:column;justify-content:center;z-index:3}}
.f p{{font-size:29px;line-height:1.42;color:{t['mu']};margin-top:22px;font-weight:500}}
.num{{position:absolute;left:80px;bottom:44px;font-size:18px;color:{t['mu']};font-weight:600;letter-spacing:.04em;z-index:3}}
.orb{{position:absolute;left:-200px;bottom:-250px;width:560px;height:560px;border-radius:50%;background:{t['ac']};opacity:.11}}
.orb2{{position:absolute;right:-180px;top:-200px;width:520px;height:520px;border-radius:50%;background:{t['ac']};opacity:.10}}
.cta{{position:absolute;inset:0;display:flex;align-items:center;gap:70px;padding:0 100px;z-index:3}}
.cta .ic{{width:190px;height:190px;border-radius:44px;box-shadow:0 14px 36px rgba(0,0,0,.3);flex:none}}
.cta h2{{margin-top:0;font-size:52px}}.cta p{{font-size:27px;line-height:1.4;color:{t['mu']};margin-top:16px;font-weight:500}}
.btn{{display:inline-block;margin-top:28px;background:{t['chip']};color:{t['chipfg']};font-weight:800;font-size:27px;padding:17px 28px;border-radius:16px;text-decoration:none}}
.url{{font-size:20px;color:{t['mu']};margin-top:16px;font-weight:600}}
.qr{{flex:none;background:#fff;padding:16px;border-radius:22px;text-align:center}}.qr img{{width:210px;height:210px;display:block}}.qr span{{display:block;font:700 17px/1.2 sans-serif;color:#222;margin-top:10px}}
"""
    last = "<div class='s' style='page-break-after:auto;break-after:auto'>"
    slides = [f"<div class='s'><div class='orb'></div><div class='txt'><div><span class='kick'>{h(p['k'])}</span></div><h1>{h(p['h'])}</h1>"
              f"<div class='foot'><img src='file://{SITE}/icons/{k}.jpg'><div><b>{h(a['name'])}</b><span>{'Free on' if free else 'On'} the App Store · iPhone</span></div></div></div>"
              f"<div class='shots'>{''.join(f'<img src=file://{s}>' for s in shots[:3])}</div></div>"]
    pick = shots[1:] if len(shots) > 3 else shots     # feature slides: screenshots after the first one when there are enough
    for i in range(n):
        hd, body = secs[i]
        slides.append(f"<div class='s'><div class='orb2'></div><div class='f'><div><span class='kick'>{h(a['short'])}</span></div>"
                      + (f"<h2>{h(hd)}</h2>" if hd else "") + f"<p>{h(body)}</p></div><img class='one' src='file://{pick[i % len(pick)]}'>"
                      f"<div class='num'>{i + 2} / {n + 2}</div></div>")
    slides.append(f"{last}<div class='orb'></div><div class='cta'><img class='ic' src='file://{SITE}/icons/{k}.jpg'><div style='flex:1'>"
                  f"<h2>{h(a['name'])}</h2><p>{h(cap(a['line']))}.</p><a class='btn' href='{h(link)}'>{'Get it free on the App Store' if free else 'Get it on the App Store'}</a>"
                  f"<div class='url'>apps.apple.com/app/id{k} · from Honest Little Apps</div></div>"
                  f"<div class='qr'><img src='{qr(link.replace('ct=deck', 'ct=deck-qr'))}'><span>Scan with your iPhone</span></div></div></div>")
    return f"<!doctype html><html><head><meta charset='utf-8'><title>{h(a['name'])}: {h(p['h'])}</title><style>{css}</style></head><body>{''.join(slides)}</body></html>", n + 2


def main(only):
    os.makedirs(OUT, exist_ok=True)
    meta = json.load(open(f"{OUT}/decks.json")) if os.path.exists(f"{OUT}/decks.json") else {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": 1280, "height": 720})
        for k, a in APPS.items():
            if only and a["short"] not in only:
                continue
            doc, n = deck(k, a)
            f = f"{W}/tmp_deck_{k}.html"
            open(f, "w", encoding="utf-8").write(doc)
            pg.goto("file://" + f); pg.evaluate("document.fonts.ready")
            pg.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
            over = pg.evaluate("[...document.querySelectorAll('.f')].some(e => [...e.children].reduce((a,c)=>a+c.getBoundingClientRect().height+parseFloat(getComputedStyle(c).marginTop),0) > 600) || [...document.querySelectorAll('.txt')].some(t => t.querySelector('h1').getBoundingClientRect().bottom > t.querySelector('.foot').getBoundingClientRect().top - 12)")
            out = f"{OUT}/{slug(a)}.pdf"
            pg.pdf(path=out, width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
            os.remove(f)
            meta[k] = {"slug": slug(a), "slides": n, "kb": os.path.getsize(out) // 1024}
            print(f"{a['short']:18s} slides={n} {os.path.getsize(out) // 1024}KB {'OVERFLOW' if over else ''}")
        br.close()
    json.dump(meta, open(f"{OUT}/decks.json", "w"))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
