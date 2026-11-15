#!/usr/bin/env python3
"""Render 1000x1500 pin images from out/pin-ideas/pins.json with headless Chrome."""
import json, os, re, sys, html
from playwright.sync_api import sync_playwright

W = os.path.dirname(os.path.abspath(__file__))
SITE = "/home/claude/honestlittleapps.github.io"
D = json.load(open(f"{W}/out/pin-ideas/pins.json", encoding="utf-8"))
APPS = D["apps"]
OUT = f"{W}/out/pin-ideas/img"
os.makedirs(OUT, exist_ok=True)
FS = f"file://{W}/node_modules/@fontsource"
h = lambda s: html.escape(str(s), quote=True)


def ff(fam, pkg, w, style="normal"):
    return (f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{style};"
            f"src:url('{FS}/{pkg}/files/{pkg}-latin-{w}-{style}.woff2') format('woff2')}}")


FONTS = "".join([ff("Fraunces", "fraunces", 400), ff("Fraunces", "fraunces", 600), ff("Fraunces", "fraunces", 600, "italic"), ff("Fraunces", "fraunces", 700),
                 ff("Space Grotesk", "space-grotesk", 500), ff("Space Grotesk", "space-grotesk", 700),
                 ff("Archivo Black", "archivo-black", 400),
                 ff("Jakarta", "plus-jakarta-sans", 500), ff("Jakarta", "plus-jakarta-sans", 700), ff("Jakarta", "plus-jakarta-sans", 800)])


def rgb(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b); return "#%02x%02x%02x" % tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def theme(app):
    a = APPS[str(app)]; c = a["color"]; t = a["theme"]
    if t == "sleep":
        return dict(bg="linear-gradient(172deg,#0e1130 0%,#1b1f55 58%,#2d327a 100%)", fg="#f6f1e7", mu="rgba(246,241,231,.72)", ac="#f3c77a", card="rgba(255,255,255,.07)",
                    ln="rgba(255,255,255,.17)", hf="'Fraunces',serif", hw=600, hs="normal", bf="'Jakarta',sans-serif", deco="moon", chip="#f3c77a", chipfg="#191c4a")
    if t == "letter":
        return dict(bg="#f4eadb", fg="#2b1b16", mu="#7a6257", ac="#8f2a1f", card="#fbf5ea", ln="#dccbb0", hf="'Fraunces',serif", hw=600, hs="italic",
                    bf="'Jakarta',sans-serif", deco="seal", chip="#8f2a1f", chipfg="#fbf3e6")
    if t == "ready":
        return dict(bg="#fff6ea", fg="#1f1911", mu="#75624c", ac="#c0620e", card="#ffffff", ln="#efdcc3", hf="'Jakarta',sans-serif", hw=800, hs="normal",
                    bf="'Jakarta',sans-serif", deco="band", chip="#c0620e", chipfg="#fff6ea")
    if t == "booking":
        return dict(bg="#eaf3ef", fg="#11221d", mu="#56706a", ac="#12806a", card="#ffffff", ln="#cfe2db", hf="'Jakarta',sans-serif", hw=800, hs="normal",
                    bf="'Jakarta',sans-serif", deco="dot", chip="#12806a", chipfg="#ffffff")
    if t == "focuspass":
        return dict(bg="#0A0E14", fg="#F2F5F7", mu="#8E97A6", ac="#3CE7B7", card="#12151C", ln="#232a36", hf="'Space Grotesk',sans-serif", hw=700, hs="normal",
                    bf="'Jakarta',sans-serif", deco="dot", chip="#3CE7B7", chipfg="#0A0E14")
    if t == "forged":
        return dict(bg="#101013", fg="#F5F1EA", mu="#9A9AA0", ac="#F2671B", card="#17181C", ln="#34373F", hf="'Archivo Black',sans-serif", hw=400, hs="normal",
                    bf="'Inter',sans-serif", deco="bar", chip="#F2671B", chipfg="#101013")
    if t == "dark":
        return dict(bg=f"linear-gradient(168deg,{mix(c, '#06070d', .80)} 0%,{mix(c, '#0b0c14', .52)} 100%)", fg="#f7f7fa", mu="rgba(247,247,250,.72)", ac=mix(c, "#ffffff", .58),
                    card="rgba(255,255,255,.07)", ln="rgba(255,255,255,.16)", hf="'Space Grotesk',sans-serif", hw=700, hs="normal", bf="'Jakarta',sans-serif",
                    deco="dot", chip=mix(c, "#ffffff", .58), chipfg=mix(c, "#06070d", .80))
    return dict(bg=mix(c, "#fffdf8", .92), fg="#1b1b1e", mu="#63636b", ac=c, card="#ffffff", ln=mix(c, "#ffffff", .80), hf="'Jakarta',sans-serif", hw=800, hs="normal",
                bf="'Jakarta',sans-serif", deco="dot", chip=c, chipfg="#ffffff")


def deco(t):
    k = t["deco"]
    if k == "moon":
        stars = "".join(f"<i style='left:{x}px;top:{y}px;width:{s}px;height:{s}px;opacity:{o}'></i>" for x, y, s, o in
                        [(110, 250, 5, .5), (300, 120, 4, .6), (520, 210, 6, .35), (700, 90, 4, .55), (880, 330, 5, .4), (60, 520, 4, .3), (940, 620, 4, .3), (420, 60, 3, .5)])
        return f"<div class='stars'>{stars}</div><div class='moon'></div>"
    if k == "seal":
        return "<div class='frame'></div><div class='seal'></div>"
    if k == "band":
        return "<div class='band'></div>"
    if k == "bar":
        return "<div class='bar'></div>"
    return "<div class='orb'></div>"


def body(p):
    li = p["li"]
    if p["lay"] == "script":
        return (f"<div class='lab'>Message template</div><div class='bubble'>{h(li[0])}</div><div class='hint'>Swap in your own details</div>")
    timed = all(re.match(r"^\d{1,2}:\d{2}\s", x) for x in li)
    rows = []
    for i, x in enumerate(li):
        if timed:
            tm, rest = x.split(None, 1); mark = f"<span class='tm'>{h(tm)}</span>"; txt = rest
        elif p["lay"] == "check":
            mark = "<span class='box'></span>"; txt = x
        else:
            mark = f"<span class='num'>{i + 1}</span>"; txt = x
        rows.append(f"<li>{mark}<span class='tx'>{h(txt)}</span></li>")
    n = len(li)
    cls = "two" if n >= 9 and max(len(x) for x in li) <= 34 else ""
    return f"<ul class='rows {cls} n{n}'>{''.join(rows)}</ul>"


def page(p):
    a = APPS[str(p["app"])]; t = theme(p["app"])
    n = len(p["li"]); longest = max(len(x) for x in p["li"]); L = len(p["h"])
    hsz = 108 if L <= 22 else 94 if L <= 32 else 82 if L <= 44 else 72 if L <= 58 else 64
    if p["lay"] == "script":
        isz = 50 if longest < 150 else 45 if longest < 200 else 41
    else:
        isz = 50 if n <= 3 else 46 if n <= 4 else 41 if n <= 5 else 37 if n <= 6 else 34 if n <= 8 else 31
        if longest > 60: isz -= 4
    css = f"""{FONTS}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1000px;height:1500px}}
.pin{{position:relative;width:1000px;height:1500px;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:{t['bf']};display:flex;flex-direction:column;padding:84px 78px 70px}}
.kick{{align-self:flex-start;font-size:26px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:{t['chip']};color:{t['chipfg']};padding:13px 22px;border-radius:999px;position:relative;z-index:2}}
h1{{font-family:{t['hf']};font-weight:{t['hw']};font-style:{t['hs']};font-size:calc({hsz}px*min(var(--s),1));line-height:1.06;letter-spacing:-.022em;margin:44px 0 0;position:relative;z-index:2;max-width:var(--hw);text-wrap:balance}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center;padding:36px 0 30px;position:relative;z-index:2}}
ul.rows{{list-style:none;background:{t['card']};border:2px solid {t['ln']};border-radius:40px;padding:calc(18px*var(--s)) 44px}}
ul.rows li{{display:flex;gap:28px;align-items:flex-start;padding:calc(25px*var(--s)) 0;border-bottom:2px solid {t['ln']};font-size:calc({isz}px*var(--s));line-height:1.26;font-weight:500}}
ul.rows li:last-child{{border-bottom:0}}
.num{{flex:none;width:1.5em;height:1.5em;border-radius:50%;background:{t['ac']};color:{t['chipfg']};font-weight:800;font-size:.74em;display:flex;align-items:center;justify-content:center;margin-top:.1em}}
.box{{flex:none;width:1.02em;height:1.02em;border:5px solid {t['ac']};border-radius:.24em;margin-top:.12em}}
.tm{{flex:none;min-width:3.2em;font-weight:800;color:{t['ac']};font-variant-numeric:tabular-nums}}
ul.rows.two{{display:grid;grid-template-columns:1fr 1fr;column-gap:40px}}ul.rows.two li{{gap:18px}}ul.rows.two li:nth-last-child(2){{border-bottom:0}}
.lab{{font-size:27px;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:{t['ac']};margin:0 0 22px 12px}}
.bubble{{position:relative;background:{t['card']};border-radius:46px 46px 46px 12px;padding:52px 54px;font-size:calc({isz}px*var(--s));line-height:1.36;font-weight:500;box-shadow:0 26px 60px rgba(17,60,50,.16);border:2px solid {t['ln']}}}
.hint{{font-size:30px;color:{t['mu']};margin:26px 0 0 14px;font-weight:500}}
.foot{{display:flex;align-items:center;gap:26px;position:relative;z-index:2}}
.foot img{{width:112px;height:112px;border-radius:26px;box-shadow:0 10px 26px rgba(0,0,0,.28)}}
.foot b{{display:block;font-size:37px;font-weight:800;letter-spacing:-.01em;line-height:1.15}}.foot span{{display:block;font-size:28px;color:{t['mu']};margin-top:6px;font-weight:500}}
.orb{{position:absolute;right:-170px;top:-170px;width:520px;height:520px;border-radius:50%;background:{t['ac']};opacity:.13}}
.moon{{position:absolute;right:86px;top:92px;width:150px;height:150px;border-radius:50%;box-shadow:-34px 22px 0 0 #f3c77a;transform:rotate(-18deg);opacity:.95}}
.stars i{{position:absolute;border-radius:50%;background:#fff}}
.frame{{position:absolute;inset:30px;border:3px solid #d9c6a8;border-radius:26px}}
.seal{{position:absolute;right:92px;top:88px;width:118px;height:118px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#b8483a,#8f2a1f 62%,#6d1d15);box-shadow:0 8px 18px rgba(80,20,10,.35),inset 0 0 0 9px rgba(255,255,255,.10)}}
.band{{position:absolute;left:0;right:0;top:0;height:26px;background:repeating-linear-gradient(-45deg,#c0620e 0 34px,#1f1911 34px 68px)}}
.bar{{position:absolute;left:78px;top:0;width:150px;height:22px;background:#F2671B}}
"""
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div class='pin' style='--s:1;--hw:{720 if t['deco'] in ('moon','seal') else 850}px'>{deco(t)}"
            f"<div class='kick'>{h(p['k'])}</div><h1>{re.sub(r'(?<=\d)-(?=\w)', chr(8209), h(p['h']))}</h1><div class='mid'>{body(p)}</div>"
            f"<div class='foot'><img src='file://{SITE}/icons/{p['app']}.jpg'><div><b>{h(a['name'])}</b><span>{'Free on' if a.get('free', True) else 'On'} the App Store · iPhone</span></div></div></div></body></html>")


def show_page(p):
    a = APPS[str(p["app"])]; t = theme(p["app"]); L = len(p["h"])
    hsz = 88 if L <= 26 else 76 if L <= 38 else 66 if L <= 50 else 58
    css = f"""{FONTS}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1000px;height:1500px}}
.pin{{position:relative;width:1000px;height:1500px;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:{t['bf']};display:flex;flex-direction:column;padding:72px 70px 58px}}
.kick{{align-self:flex-start;font-size:25px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:{t['chip']};color:{t['chipfg']};padding:12px 21px;border-radius:999px;position:relative;z-index:2}}
h1{{font-family:{t['hf']};font-weight:{t['hw']};font-style:{t['hs']};font-size:{hsz}px;line-height:1.07;letter-spacing:-.022em;margin:30px 0 0;position:relative;z-index:2;max-width:{720 if t['deco'] in ('moon', 'seal') else 860}px;text-wrap:balance}}
.shots{{flex:1;min-height:0;display:flex;justify-content:center;gap:30px;margin:34px 0 30px;position:relative;z-index:2}}
.shots img{{height:calc(100% - 44px);aspect-ratio:600/1298;object-fit:cover;border-radius:38px;box-shadow:0 26px 60px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.10)}}
.shots img:nth-child(2){{margin-top:44px}}
.foot{{display:flex;align-items:center;gap:24px;position:relative;z-index:2}}
.foot img{{width:108px;height:108px;border-radius:25px;box-shadow:0 10px 26px rgba(0,0,0,.28)}}
.foot b{{display:block;font-size:36px;font-weight:800;letter-spacing:-.01em;line-height:1.15}}.foot span{{display:block;font-size:27px;color:{t['mu']};margin-top:6px;font-weight:500}}
.orb{{position:absolute;right:-170px;top:-170px;width:520px;height:520px;border-radius:50%;background:{t['ac']};opacity:.13}}
.moon{{position:absolute;right:86px;top:92px;width:130px;height:130px;border-radius:50%;box-shadow:-30px 20px 0 0 #f3c77a;transform:rotate(-18deg);opacity:.95}}
.stars i{{position:absolute;border-radius:50%;background:#fff}}
.frame{{position:absolute;inset:30px;border:3px solid #d9c6a8;border-radius:26px}}
.seal{{position:absolute;right:92px;top:88px;width:110px;height:110px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#b8483a,#8f2a1f 62%,#6d1d15);box-shadow:0 8px 18px rgba(80,20,10,.35)}}
.band{{position:absolute;left:0;right:0;top:0;height:26px;background:repeating-linear-gradient(-45deg,#c0620e 0 34px,#1f1911 34px 68px)}}
.bar{{position:absolute;left:70px;top:0;width:150px;height:22px;background:#F2671B}}
"""
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div class='pin'>{deco(t)}"
            f"<div class='kick'>{h(p['k'])}</div><h1>{h(p['h'])}</h1>"
            f"<div class='shots'><img src='file://{W}/shots/{p['app']}-1.jpg'><img src='file://{W}/shots/{p['app']}-2.jpg'></div>"
            f"<div class='foot'><img src='file://{SITE}/icons/{p['app']}.jpg'><div><b>{h(a['name'])}</b><span>{'Free on' if a.get('free', True) else 'On'} the App Store · iPhone</span></div></div></div></body></html>")


FIT = """() => { const pin=document.querySelector('.pin'); const mid=document.querySelector('.mid'); let s=1;
 const set=v=>pin.style.setProperty('--s', v.toFixed(2));
 const cs=getComputedStyle(mid); const pad=parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom);
 const need=()=>[...mid.children].reduce((a,c)=>{const m=getComputedStyle(c);return a+c.getBoundingClientRect().height+parseFloat(m.marginTop)+parseFloat(m.marginBottom)},0);
 const room=()=>mid.clientHeight-pad;
 const over=()=> pin.scrollHeight>1500 || need()>room()+1;
 if(!over()){ while(s<1.36){ s+=0.02; set(s); if(need()>room()-36){ s-=0.02; set(s); break; } } }
 while(over() && s>0.56){ s-=0.02; set(s); }
 return [s, over()]; }"""

only = set(sys.argv[1:])
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
    pg = br.new_page(viewport={"width": 1000, "height": 1500}, device_scale_factor=1)
    for b in D["boards"]:
        for p in b["pins"]:
            if only and p["id"] not in only: continue
            f = f"{W}/tmp_{p['id']}.html"
            app = p.get("kind") == "app"
            open(f, "w", encoding="utf-8").write(show_page(p) if app else page(p))
            pg.goto("file://" + f); pg.evaluate("document.fonts.ready")
            if app:
                pg.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)"); s, over = 1.0, False
            else:
                s, over = pg.evaluate(FIT)
            pg.screenshot(path=f"{OUT}/{p['id']}.jpg", type="jpeg", quality=76 if app else 86)
            os.remove(f)
            print(f"{p['id']:44s} s={s:.2f} {'OVERFLOW' if over else ''} {os.path.getsize(f'{OUT}/{p[chr(105)+chr(100)]}.jpg')//1024}KB")
    br.close()
