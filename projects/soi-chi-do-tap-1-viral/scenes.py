import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import boy, girl, nest, INK, RED, PAPER

def bubble(x, y, w, text, cls, h=40):
    return (f'<g class="{cls}" style="transform-origin:{x + w/2}px {y + h}px">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#fff" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{x+22} {y+h-1} l-6 12 l16 -12" fill="#fff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
            f'<text x="{x + w/2}" y="{y + h/2 + 6}" text-anchor="middle" font-size="17" font-weight="600" fill="{INK}">{text}</text></g>')

def knot(x, y, r=4):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{RED}"/>'

TH = f'stroke="{RED}" stroke-width="3" fill="none" stroke-linecap="round"'

def hand(x, y, flip=False):
    s = -1 if flip else 1
    return (f'<g transform="translate({x} {y}) scale({s} 1)">'
            f'<path d="M-60 18 L-14 10" stroke="{INK}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
            f'<path d="M-60 -16 L-14 -10" stroke="{INK}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
            f'<path d="M-14 -10 Q4 -16 10 -6 Q14 4 6 10 L-14 10" fill="{PAPER}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M-4 -12 Q2 -4 -2 4 M2 -10 Q8 -2 4 8" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linecap="round"/></g>')

def L(x): return (x + 48, 385)   # character's left-hand knot (viewer left)
def R(x): return (x + 162, 385)  # right-hand knot

def scene(i):
    if i == 0:
        g, bx = -14, 204
        p, q = R(g), L(bx)
        return (f'<g class="drift-l">{nest(girl("back"), g)}</g>'
                f'<g class="shake">{nest(boy("shock"), bx)}</g>'
                f'<path class="sway" d="M{p[0]} {p[1]} Q{(p[0]+q[0])/2} {p[1]-10} {q[0]} {q[1]}" {TH}/>{knot(*p)}{knot(*q)}')
    if i == 1:
        g, bx = -80, 196
        p, q = R(g), L(bx)
        return (f'{nest(girl("back"), g)}{nest(boy("plead"), bx)}'
                f'<path class="sway" d="M{p[0]} {p[1]} Q{(p[0]+q[0])/2} {p[1]-16} {q[0]} {q[1]}" {TH}/>'
                + knot(*p) + knot(*q) + knot(130, 379, 5) + knot(165, 377, 5) + knot(200, 379, 5)
                + bubble(150, 22, 150, "Anh xin lỗi…", "pop1") + bubble(200, 76, 160, "Là lỗi của anh", "pop2")
                + bubble(120, 130, 170, "Em đừng đi mà", "pop3"))
    if i == 2:
        g = 40
        p = R(g)
        return (f'{nest(girl("hope"), g)}'
                f'<path class="sway" d="M{p[0]} {p[1]} C 250 370 330 400 410 372" {TH}/>{knot(*p)}'
                f'<g class="pop1" style="transform-origin:250px 150px">'
                f'<circle cx="222" cy="170" r="5" fill="#fff" stroke="{INK}" stroke-width="2"/>'
                f'<circle cx="238" cy="150" r="8" fill="#fff" stroke="{INK}" stroke-width="2"/>'
                f'<path d="M226 126 Q204 96 236 80 Q248 44 296 52 Q336 36 364 66 Q398 80 384 112 Q392 142 352 142 L262 142 Q222 144 226 126 Z" fill="#fff" stroke="{INK}" stroke-width="2"/>'
                f'<text x="304" y="92" text-anchor="middle" font-size="16" font-weight="600" fill="{INK}">Anh còn thương</text>'
                f'<text x="304" y="114" text-anchor="middle" font-size="16" font-weight="600" fill="{INK}">em không?</text></g>'
                f'<g class="beat" style="transform-origin:350px 30px"><path d="M350 42 C 332 26 338 12 350 22 C 362 12 368 26 350 42 Z" fill="{RED}"/></g>')
    if i == 3:
        TT = f'stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"'
        strands = "".join(f'<path class="fray{k}" d="M165 210 Q200 {210+o} 235 210" stroke="{RED}" stroke-width="1.6" fill="none"/>' for k, o in enumerate([-16, -6, 6, 16]))
        return (f'<g opacity=".18">{nest(boy("calm"), 95)}</g>'
                f'<g class="pull-l"><g transform="translate(70 210) scale(1.4) translate(-70 -210)">{hand(70, 210)}</g><path d="M70 210 L165 210" {TT}/>{knot(100,210,6)}{knot(135,210,6)}</g>'
                f'<g class="pull-r"><g transform="translate(330 210) scale(1.4) translate(-330 -210)">{hand(330, 210, True)}</g><path d="M235 210 L330 210" {TT}/>{knot(265,210,6)}{knot(300,210,6)}</g>'
                f'{strands}')
    if i == 4:
        g, bx = -14, 204
        p, q = R(g), L(bx)
        return (f'{nest(girl("back"), g)}{nest(boy("calm"), bx)}'
                f'<g class="drop-l" style="transform-origin:{p[0]}px {p[1]}px"><path d="M{p[0]} {p[1]} Q{p[0]+30} {p[1]-8} {p[0]+50} {p[1]-4}" {TH}/></g>'
                f'<g class="drop-r" style="transform-origin:{q[0]}px {q[1]}px"><path d="M{q[0]} {q[1]} Q{q[0]-30} {q[1]-8} {q[0]-50} {q[1]-4}" {TH}/></g>'
                f'{knot(*p)}{knot(*q)}')
    if i == 5:
        g = -4
        p = R(g)
        return (f'<g class="walk">{nest(boy("back"), 230)}</g>'
                f'{nest(girl("cry"), g)}'
                f'<path class="sway" d="M{p[0]} {p[1]} Q{p[0]+22} {p[1]-8} {p[0]+28} {p[1]+14}" {TH}/>{knot(*p)}')
    if i == 6:
        g, bx = -10, 200
        p, q = R(g), L(bx)
        m = ((p[0]+q[0])/2, p[1]-4)
        return (f'<circle class="glow" cx="200" cy="230" r="170" fill="url(#warm)"/>'
                f'{nest(girl("smile"), g)}{nest(boy("smile"), bx)}'
                f'<path d="M{p[0]} {p[1]} Q{m[0]-14} {m[1]-6} {m[0]} {m[1]} Q{m[0]+14} {m[1]-6} {q[0]} {q[1]}" {TH}/>'
                f'<path d="M{m[0]} {m[1]} Q{m[0]-14} {m[1]-18} {m[0]-18} {m[1]-4} Q{m[0]-14} {m[1]+8} {m[0]} {m[1]} Q{m[0]+14} {m[1]-18} {m[0]+18} {m[1]-4} Q{m[0]+14} {m[1]+8} {m[0]} {m[1]}" stroke="{RED}" stroke-width="2.6" fill="none"/>'
                f'{knot(*p)}{knot(*q)}')
    if i == 7:
        return (f'<text x="200" y="88" text-anchor="middle" font-size="21" font-weight="700" fill="{INK}">Có những lời chia tay</text>'
                f'<text x="200" y="118" text-anchor="middle" font-size="21" font-weight="700" fill="{INK}">nói ra chỉ để thử,</text>'
                f'<text x="200" y="148" text-anchor="middle" font-size="21" font-weight="700" fill="{RED}">nhưng người nghe lại tin là thật.</text>'
                f'<path class="draw" pathLength="1" d="M20 350 Q120 352 200 330 C 140 290 118 232 165 225 C 186 222 200 240 200 252 C 200 240 214 222 235 225 C 282 232 260 290 200 330 Q280 352 380 350" {TH}/>'
                f'<text x="200" y="384" text-anchor="middle" font-size="14" fill="#6b625a">Sợi chỉ đỏ · tập 1</text>')

CSS = """
*{box-sizing:border-box}html,body{margin:0;width:540px;height:960px;overflow:hidden;background:#15131A;font-family:'Be Vietnam Pro',sans-serif}
.bg{position:absolute;inset:0;background:radial-gradient(120% 60% at 50% 46%,#2B2522 0%,#1A171C 55%,#121016 100%)}
.title{position:absolute;left:30px;right:30px;top:150px;height:80px;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:12px;animation:rise .7s ease-out both}
.title h1{margin:0;color:#F6EFE3;font-size:25px;font-weight:800;text-align:center;line-height:1.3;letter-spacing:.3px}
.title i{display:block;width:44px;height:3px;border-radius:2px;background:#C8402F}
.frame{position:absolute;left:40px;top:262px;width:460px;height:460px;border-radius:22px;overflow:hidden;background:#F4EFE6;box-shadow:0 18px 50px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.06);animation:fin .45s ease-out both}
.frame svg.sc{width:100%;height:100%;display:block;animation:kb var(--d) linear both;transform-origin:50% 60%}
.tag{position:absolute;left:44px;top:740px;color:#8E867B;font-size:13px;letter-spacing:.4px}
.wm{position:absolute;right:40px;top:740px;color:#B9B1A4;font-size:13px;font-weight:600}
.dust{position:absolute;border-radius:50%;background:#F3D9A4;animation:float linear infinite}
.out{position:absolute;inset:0;background:#121016;opacity:0;animation:fout .3s ease-in both;animation-delay:calc(var(--d) - .3s)}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes fin{from{opacity:0;transform:scale(.97)}to{opacity:1;transform:none}}
@keyframes fout{from{opacity:0}to{opacity:.85}}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.06)}}
@keyframes float{0%{transform:translate(0,0);opacity:0}15%{opacity:var(--o)}85%{opacity:var(--o)}100%{transform:translate(var(--dx),-140px);opacity:0}}
.blink{transform-box:fill-box;transform-origin:center;animation:blink 3.6s infinite}
@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
.sway{animation:sway 2.8s ease-in-out infinite}
@keyframes sway{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.drift-l{animation:dl 7s ease-in-out both}@keyframes dl{to{transform:translateX(-14px)}}
.shake{animation:shk .5s ease-in-out .3s 2}@keyframes shk{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}
.pop1,.pop2,.pop3{animation:pop .45s cubic-bezier(.3,1.6,.5,1) both}
.pop1{animation-delay:.8s}.pop2{animation-delay:3.2s}.pop3{animation-delay:5.6s}
@keyframes pop{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:scale(1)}}
.beat{animation:beat 1.2s ease-in-out 2s infinite}@keyframes beat{0%,100%{transform:scale(1)}30%{transform:scale(1.2)}}
.pull-l{animation:pl 8s ease-in-out both}@keyframes pl{to{transform:translateX(-10px)}}
.pull-r{animation:pr 8s ease-in-out both}@keyframes pr{to{transform:translateX(10px)}}
.fray0,.fray1,.fray2,.fray3{transform-origin:200px 200px;animation:fr 8s ease-in-out both}
@keyframes fr{from{transform:scaleY(.25)}to{transform:scaleY(1.15)}}
.drop-l{animation:dropl 2.5s ease-in 2.2s both}@keyframes dropl{to{transform:rotate(28deg)}}
.drop-r{animation:dropr 2.5s ease-in 2.2s both}@keyframes dropr{to{transform:rotate(-28deg)}}
.walk{animation:walk 9s ease-in both}@keyframes walk{to{transform:translate(70px,14px) scale(.92);opacity:.55}}
.tear{animation:tear 1.6s ease-in infinite}.tear2{animation:tear 1.6s ease-in .8s infinite}
@keyframes tear{0%{transform:translateY(0);opacity:1}100%{transform:translateY(40px);opacity:0}}
.glow{animation:glow 3s ease-in-out infinite}@keyframes glow{50%{opacity:.6}}
.draw{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 4s ease-in-out .6s both}@keyframes draw{to{stroke-dashoffset:0}}
"""

def page(i, title, dur):
    rnd = random.Random(i * 7 + 3)
    dust = "".join(
        f'<div class="dust" style="left:{rnd.uniform(0,540):.0f}px;top:{rnd.uniform(120,960):.0f}px;width:{(s:=rnd.uniform(1.5,3.5)):.1f}px;height:{s:.1f}px;'
        f'--o:{rnd.uniform(.25,.7):.2f};--dx:{rnd.uniform(-30,30):.0f}px;animation-duration:{rnd.uniform(6,12):.1f}s;animation-delay:-{rnd.uniform(0,12):.1f}s"></div>'
        for _ in range(38))
    defs = ('<defs><radialGradient id="warm"><stop offset="0" stop-color="#F6C98A" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#F6C98A" stop-opacity="0"/></radialGradient></defs>')
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body style="--d:{dur}s">
<div class="bg"></div>{dust}
<div class="title"><h1>{title}</h1><i></i></div>
<div class="frame"><svg class="sc" viewBox="0 0 400 400" font-family="Be Vietnam Pro">{defs}{scene(i)}</svg></div>
<div class="tag">#SợiChỉĐỏ</div><div class="wm">@kenhcuaban</div>
<div class="out"></div>
</body></html>'''

if __name__ == "__main__":
    S = json.load(open(sys.argv[1])); durs = json.load(open(sys.argv[2]))
    for i, (t, v) in enumerate(S):
        open(f"{sys.argv[3]}/s{i}.html", "w").write(page(i, t, durs[i]))
