from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from pathlib import Path
R=Path(__file__).parent/'fonts'
F={'d':TTFont(R/'archivo-black.woff2'),'b':TTFont(R/'space-grotesk-bold.woff2')}
RED,DEEP,YEL,INK,WH,PUR,BLU,GRN,CRM='#F4352A','#C42A21','#FFD60A','#141210','#FFFFFF','#5D3FD3','#2D6BFF','#2FBF71','#FFF3C4'
def width(s,size,f='d',ls=0):
    t=F[f];c=t.getBestCmap();s=''.join(x if ord(x) in c else '?' for x in s);k=size/t['head'].unitsPerEm
    return sum(t['hmtx'][c[ord(x)]][0]*k+ls for x in s)-ls
def text(s,x,y,size,fill=INK,f='d',ls=0,anchor='start'):
    """text as outlines: identical on every machine"""
    t=F[f];c=t.getBestCmap();s=''.join(x if ord(x) in c else '?' for x in s);gs=t.getGlyphSet();k=size/t['head'].unitsPerEm
    w=width(s,size,f,ls); x-= w/2 if anchor=='middle' else w if anchor=='end' else 0
    p=SVGPathPen(gs,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'))
    for ch in s:
        g=c[ord(ch)];gs[g].draw(TransformPen(p,(k,0,0,-k,x,y)));x+=t['hmtx'][g][0]*k+ls
    return f'<path fill="{fill}" d="{p.getCommands()}"/>'
def box(x,y,w,h,r,fill,bw=4,sh=7,extra=''):
    return f'<rect x="{x+sh}" y="{y+sh}" width="{w}" height="{h}" rx="{r}" fill="{INK}" stroke="{INK}" stroke-width="{bw}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{INK}" stroke-width="{bw}" {extra}/>'
def pill(s,x,y,fill,col=INK,size=15,dot=False,h=38):
    w=width(s,size,'b',1)+36+(20 if dot else 0)
    o=box(x,y,w,h,h/2,fill,3.5,4)
    if dot:o+=f'<circle class="blink" cx="{x+23}" cy="{y+h/2}" r="5.5" fill="{RED}" stroke="{INK}" stroke-width="2"/>'
    return o+text(s,x+18+(20 if dot else 0),y+h/2+size*.35,size,col,'b',1),w
def star(x,y,r,fill=INK,cls='tw',d=0):
    q=r*.22
    return f'<g transform="translate({x} {y})"><path class="{cls}" style="animation-delay:{d}s" fill="{fill}" d="M0 {-r}L{q} {-q}L{r} 0L{q} {q}L0 {r}L{-q} {q}L{-r} 0L{-q} {-q}Z"/></g>'
CSS='''.fl{animation:fl 6s ease-in-out infinite}.tw{animation:tw 3.6s ease-in-out infinite}.blink{animation:bk 1.6s steps(2,jump-none) infinite}.eye{animation:eye 5s infinite;transform-box:fill-box;transform-origin:center}
@keyframes fl{50%{transform:translateY(-10px)}}@keyframes tw{50%{transform:scale(.55) rotate(45deg)}}@keyframes bk{to{opacity:.15}}@keyframes eye{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}'''
def svg(w,h,body,label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><title>{label}</title><style>{CSS}</style>{body}</svg>'
def page(h,b,circ):
    return f'<defs><clipPath id="c"><rect width="1200" height="{h}" rx="28"/></clipPath></defs><g clip-path="url(#c)"><rect width="1200" height="{h}" fill="{RED}"/><g fill="{DEEP}">{circ}</g>{b}</g>'
def titlebar(x,y,w,s,r=24):
    o=f'<path d="M{x} {y+58}V{y+r}a{r} {r} 0 0 1 {r} {-r}H{x+w-r}a{r} {r} 0 0 1 {r} {r}v{58-r}z" fill="{INK}"/>'
    o+=''.join(f'<circle cx="{x+32+i*25}" cy="{y+29}" r="8" fill="{c}"/>' for i,c in enumerate((RED,YEL,GRN)))
    return o+text(s,x+116,y+36,19,WH,ls=1)
