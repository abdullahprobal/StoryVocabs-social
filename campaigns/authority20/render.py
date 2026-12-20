import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).parent; R=H.parent.parent; sys.path.insert(0,str(H)); from posts import POSTS
A=R/"render/assets"; fonts="".join(f"@font-face{{font-family:'{f['family']}';font-weight:{f['weight']};font-style:{f['style']};src:url('{(A/'fonts'/f['file']).as_uri()}');unicode-range:{f['unicode_range']}}}" for f in json.loads((A/'fonts/fonts.json').read_text(encoding='utf-8')))
CSS=fonts+"""*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;font-family:'DM Sans','Hind Siliguri',sans-serif;background:#f8fafc;color:#0f172a;padding:76px 80px 64px;display:flex;flex-direction:column}
.k{font-size:36px;font-weight:700;color:#2563eb}h1{font-size:84px;line-height:1.22;font-weight:700;margin:20px 0 48px}h1.l{font-size:68px}main{flex:1;display:flex;flex-direction:column;justify-content:center;gap:28px}
.vs{border-radius:32px;padding:42px 48px;background:#fff;border:3px solid #dbe4f0}.vs:last-child{background:#1d4ed8;color:#fff;border:0}.vs h2{font-size:74px;line-height:1.15}.vs p{font-size:42px;margin-top:8px;font-weight:600}.vs q{display:block;quotes:none;font-size:42px;margin-top:22px;line-height:1.4}.vs q b{background:#FFE58A;color:#0f172a;padding:0 10px;border-radius:8px}
.o{display:flex;align-items:center;gap:34px;font-size:54px;font-weight:700;background:#fff;border:3px solid #dbe4f0;border-radius:28px;padding:30px 38px}.o i{font-style:normal;width:78px;height:78px;border-radius:50%;background:#2563eb;color:#fff;display:grid;place-items:center;font-size:42px;flex:none}
.r{display:flex;align-items:center;gap:36px;padding:34px 4px;border-bottom:3px solid #dbe4f0}.r:last-child{border:0}.r b{flex:0 0 44%;font-size:50px;line-height:1.25;color:#1d4ed8}.r span{flex:1;font-size:44px;line-height:1.4;font-weight:600}.num b{flex:0 0 90px}.r s{color:#64748b;font-weight:500;margin-right:16px}main{gap:24px}.rows{gap:0}
.s{font-size:50px;line-height:1.55;font-weight:500;background:#fff;border-radius:28px;padding:34px 42px;border:3px solid #dbe4f0}.s b{color:#1d4ed8}.s i{font-style:normal;color:#475569;font-size:.86em}
.f{background:#FFE58A;border-radius:22px;padding:24px 34px;font-size:38px;font-weight:600;line-height:1.4;margin-top:40px}.b{display:flex;align-items:center;gap:18px;margin-top:34px;font-size:36px;font-weight:700}.b img{width:60px;border-radius:14px}.b em{margin-left:auto;font-style:normal;color:#475569;font-weight:500;font-size:32px}
.dark .s{background:#1b2f69;border-color:#33457e}.dark .s b{color:#FFE58A}.dark{background:#0f1f4d;color:#fff}.dark .k{color:#FFE58A}.dark .r{border-color:#33457e}.dark .r b{color:#fff}.dark .r s,.dark .b em{color:#b6c2e2}.dark .f{color:#0f172a}"""
def body(x):
    t,r=x["type"],x["rows"]
    if t=="vs": m="".join(f"<div class=vs><h2>{a}</h2><p>{b}</p><q>{c}</q></div>" for a,b,c in r)
    elif t=="mcq": m="".join(f"<div class=o><i>{l}</i>{o}</div>" for l,o in zip("ABCD",r))
    elif t=="say": m="".join(f"<div class=s>{s}</div>" for s in r)
    else: m="".join(f"<div class=r><b>{a}</b><span>{b}</span></div>" for a,b in r)
    c="rows num" if x["id"]=="a18" else "rows" if t=="list" else ""
    return f"<div class=k>{x['kicker']}</div><h1 class={'l' if len(x['title'])>18 else ''}>{x['title']}</h1><main class='{c}'>{m}</main><div class=f>{x['foot']}</div><div class=b><img src='{(A/'logo-icon-512.png').as_uri()}'>StoryVocabs<em>storyvocabs.com</em></div>"
out=H/"img"; out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(); g=b.new_page(viewport=dict(width=1080,height=1350))
    for x in POSTS:
        f=out/"t.html"; f.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body class='{'dark' if x['id'] in ('a15','a19','a20','a01') else ''}'>{body(x)}",encoding="utf-8"); g.goto(f.as_uri()); g.evaluate("document.fonts.ready"); g.wait_for_timeout(150)
        o=g.evaluate("[document.documentElement.scrollHeight>1350||document.documentElement.scrollWidth>1080,[...document.querySelectorAll('.vs h2,.r b,.r span,.o,h1,.s')].some(e=>e.scrollWidth>e.clientWidth+1)]")
        if any(o): print("OVERFLOW",x["id"],o)
        g.screenshot(path=str(out/f"{x['id']}.jpg"),type="jpeg",quality=92)
    f.unlink(); 
    g.set_viewport_size(dict(width=1500,height=1500)); 
    for n,s in (("1",POSTS[:10]),("2",POSTS[10:])):
        h=out/"s.html"; h.write_text("<body style='margin:0;display:grid;grid-template-columns:repeat(5,300px)'>"+"".join(f"<img width=296 src='{x['id']}.jpg'>" for x in s),encoding="utf-8"); g.goto(h.as_uri()); g.screenshot(path=str(R.parent/f"sheet{n}.png"),clip=dict(x=0,y=0,width=1500,height=745)); h.unlink()
    b.close()
