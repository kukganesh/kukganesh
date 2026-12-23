"""Redraws assets/nights.svg and assets/nights-m.svg from my portfolio's data.json.

Each window is one night of the plan, brighter with more commits.
Text is drawn from the outlines in glyphs.json, so no fonts are needed.

    python3 scripts/nights.py data.json
"""
import datetime
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "assets"


class Font:
    def __init__(self, d):
        self.u, self.g, self.k = d["units"], d["glyphs"], d["kern"]

    def place(self, t):
        x, out = 0, []
        for i, c in enumerate(t):
            out.append((c, x))
            x += self.g[c][0] + self.k.get(t[i:i + 2], 0)
        return out, x

    def w(self, t, z):
        return self.place(t)[1] * z / self.u


F = {k: Font(v) for k, v in json.loads((HERE / "glyphs.json").read_text()).items()}


class Svg:
    def __init__(self, w, h, label, css):
        self.w, self.h, self.label, self.css, self.g, self.b = w, h, label, css, {}, []

    def add(self, *a):
        self.b.extend(a)

    def text(self, t, x, y, z, f="r", fill="#fff"):
        font, out = F[f], []
        for c, cx in font.place(t)[0]:
            d = font.g[c][1]
            if d:
                key = f"{f}{ord(c)}"
                self.g[key] = d
                out.append(f'<use href="#{key}" x="{cx}"/>')
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({z / font.u:.4f})" fill="{fill}">{"".join(out)}</g>'

    def para(self, t, x, y, z, width, f="r", fill="#fff", lh=1.3):
        lines, cur = [], ""
        for w in t.split():
            n = (cur + " " + w).strip()
            if F[f].w(n, z) > width and cur:
                lines.append(cur)
                cur = w
            else:
                cur = n
        lines.append(cur)
        return "".join(self.text(l, x, y + i * z * lh, z, f, fill) for i, l in enumerate(lines)), y + len(lines) * z * lh

    def save(self, name, r=20):
        g = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.g.items())
        css = self.css + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{self.label}"><style>{css}</style>'
            f'<defs>{g}<clipPath id="frame"><rect width="{self.w}" height="{self.h}" rx="{r}"/></clipPath></defs><g clip-path="url(#frame)">{"".join(self.b)}</g></svg>')


def rect(x, y, w, h, f, r=0, e=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" {e}/>'


def nights(d, mob):
    st=datetime.date.fromisoformat(d['plan']['start']); wk=d['plan']['weeks']; com=d['commits']; today=datetime.date.fromisoformat(d['today'])
    com={k:v for k,v in com.items() if v}; tot=sum(com.values()); nn=len(com); days=[datetime.date.fromisoformat(k) for k in com]; full=nn==(max(days)-st).days+1; tail=', none skipped' if full else ''; pr=len(d['problems']); rd=sum(bool(p['redos']) for p in d['problems'])
    W,H=(720,1000) if mob else (1280,640); sky,bld,dark,cr='#052a33','#0e545b','#083a43','#fff4e2'
    s=Svg(W,H,f'{nn} nights, {tot} commits. Each window is one night of a {wk}-week plan, brighter when I committed more.',
      '.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}.now{animation:nw 2.4s ease-in-out infinite}@keyframes nw{50%{opacity:.25}}')
    rnd=random.Random(5); m=44 if mob else 56; s.add(rect(0,0,W,H,sky))
    for _ in range(80): s.add(f'<circle cx="{rnd.uniform(0,W):.0f}" cy="{rnd.uniform(0,H*.55):.0f}" r="{rnd.choice([1.2,1.8,2.4])}" fill="#ffeccb" opacity="{rnd.uniform(.25,.8):.2f}" {"class=tw".replace("tw",chr(34)+"tw"+chr(34)) if rnd.random()<.25 else ""}/>')
    a,y=s.para(f'{nn} nights, {tot} commits{tail}',m,100 if mob else 104,58 if mob else 50,W-2*m if mob else 1100,'x',cr,1.05); s.add(a)
    a,y=s.para(f'Each window is one night of my {wk}-week plan. More commits, brighter light.',m,y+(8 if mob else 0),31 if mob else 28,W-2*m,'r','#b9dcd8'); s.add(a)
    gy=H-(150 if mob else 60); bx,bw=(m,W-2*m) if mob else (56,830); pad=18; cw=(bw-2*pad)/wk; rh=40 if not mob else 48; bh=7*rh+26; ty=gy-bh
    s.add(rect(0,gy,W,H-gy,'#041f26'))
    # roof
    s.add(rect(bx+bw*.72,ty-44,86,34,dark,4),rect(bx+bw*.72+10,ty-12,8,14,dark),rect(bx+bw*.72+68,ty-12,8,14,dark),rect(bx+bw*.14,ty-30,60,32,bld),rect(bx-10,ty-10,bw+20,12,dark))
    s.add(rect(bx,ty,bw,bh,bld))
    def lit(n): return '#8a6a4c' if n<=2 else '#cf9c5e' if n<=5 else '#ffc861' if n<=9 else '#fff0c4'
    for w in range(wk):
        for k in range(7):
            dt=st+datetime.timedelta(days=w*7+k); n=com.get(dt.isoformat(),0); x=bx+pad+w*cw+4; yy=ty+14+k*rh; ww=cw-8; hh=rh-12
            s.add(rect(x,yy,ww,hh,lit(n) if n else dark,2))
            if n: s.add(rect(x,yy+hh*.45,ww,2,bld),rect(x+ww/2-1,yy,2,hh,bld))
            if dt==today:
                s.add(rect(x,yy,ww,hh,'#7fe3ea',2,'class="now"'))
    for k in range(7): s.add(rect(bx,ty+14+k*rh+rh-7,bw,3,dark))
    # palms
    def palm(x,h):
        c='#041f26'; o=f'<path d="M{x} {gy}C{x+6} {gy-h*.5:.0f} {x-4} {gy-h*.8:.0f} {x+6} {gy-h}" stroke="{c}" stroke-width="9" fill="none"/>'
        for dx,dy in((-70,6),(-58,-28),(-20,-50),(28,-48),(62,-22),(74,14)): o+=f'<path d="M{x+6} {gy-h}Q{x+6+dx*.6:.0f} {gy-h+dy-26:.0f} {x+6+dx} {gy-h+dy+16:.0f}Q{x+6+dx*.5:.0f} {gy-h+dy*.6:.0f} {x+6} {gy-h}Z" fill="{c}"/>'
        return o
    st_=[(str(pr),'LeetCode problems solved'),(str(rd),'solved again from memory'),(f'{nn} of {wk*7}','nights done')]
    if mob:
        cwid=(W-2*m)/3
        for i,(a_,b_) in enumerate(st_):
            s.add(s.text(a_,m+i*cwid,gy+62,43,'x','#ffc861')); q,_=s.para(b_,m+i*cwid,gy+94,24,cwid-20,'r',cr,1.15); s.add(q)
    else:
        s.add(palm(908,190)); X=994
        for i,(a_,b_) in enumerate(st_): s.add(s.text(a_,X,ty+52+i*102,46,'x','#ffc861'),s.text(b_,X,ty+82+i*102,22,'r',cr))
    s.save(f'nights{"-m" if mob else ""}.svg')


if __name__ == "__main__":
    data = json.loads(pathlib.Path(sys.argv[1]).read_text())
    for mobile in (False, True):
        nights(data, mobile)
