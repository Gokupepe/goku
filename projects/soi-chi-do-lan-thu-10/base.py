"""Phần dùng chung: bong bóng thoại, bàn tay, nút chỉ, CSS nền (lấy từ bản viral tập 1)."""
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

