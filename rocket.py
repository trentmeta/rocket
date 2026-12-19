"""Generate an animated, self-contained SVG from the public contribution calendar."""
from datetime import date
from html.parser import HTMLParser
from math import hypot
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if tag == 'td' and 'data-date' in cell and 'data-level' in cell:
            day = date.fromisoformat(cell['data-date'])
            self.days[day] = int(cell['data-level'])

    def cells(self):
        if len(self.days) < 360:
            raise ValueError("Incomplete calendar")
        last = max(self.days)
        cells = {}
        for day, level in self.days.items():
            row = (day.weekday()+1) % 7
            column = 52 - ((last-day).days + row)//7
            if column >= 0:
                if level not in range(5):
                    raise ValueError("Unexpected contribution level")
                cells[column, row] = level
        return cells


# A closed, tangent-continuous route. The nose follows the tangent of the curve.
START = (36,135)
ARCS = [
    (36, 74, 82, 42, 145, 42),
    (247, 42, 273, 137, 364, 137),
    (422, 137, 452, 92, 502, 92),
    (556, 92, 563, 151, 630, 151),
    (713, 151, 718, 50, 810, 50),
    (865, 50, 891, 93, 947, 93),
    (999, 93, 1024, 40, 1073, 40),
    (1138, 40, 1164, 82, 1164, 135),
    (1164, 202, 1138, 233, 1066, 233),
    (993, 233, 939, 141, 846, 141),
    (778, 141, 758, 213, 660, 213),
    (585, 213, 548, 152, 488, 152),
    (404, 152, 365, 223, 288, 223),
    (238, 223, 204, 183, 169, 183),
    (135, 183, 130, 214, 98, 214),
    (62, 214, 36, 181, 36, 135),
]
PATH = 'M36 135C'+' '.join(str(n) for arc in ARCS for n in arc)+'Z'
LAP = 15.6

def sample():
    x0,y0 = START
    pts = [(x0,y0,0)]
    for x1,y1,x2,y2,x3,y3 in ARCS:
        for i in range(1,101):
            t = i/100
            u = 1-t
            x = u**3*x0 + 3*t*u*u*x1 + 3*t*t*u*x2 + t**3*x3
            y = u**3*y0 + 3*t*u*u*y1 + 3*t*t*u*y2 + t**3*y3
            ax,ay,d = pts[-1]
            pts.append((x,y,d+hypot(x-ax,y-ay)))
        x0,y0 = x3,y3
    return pts

# Hand drawn sprite points to the right. One unit is one pixel of the original tile.
SHIP = """
<g transform="scale(2.85)">
 <g id="jet">
  <path fill="#0d914b" d="M-10-3H-17V-2H-20V-1H-25V1H-21V2H-17V3H-10Z"/>
  <path fill="#45e975" d="M-10-3H-15V-2H-18V-1H-22V1H-18V2H-15V3H-10Z"/>
  <path fill="#dbffb4" d="M-11-2H-15V-1H-19V1H-15V2H-11Z"/>
  <path fill="#fff" d="M-11-1H-16V1H-11Z"/>
 </g>
 <path fill="#0b1424" d="M-14-10H-8V-9H-6V-8H-4V-7H-2V-6H5V-5H8V-4H10V-3H12V-2H14V-1H16V1H14V2H12V3H10V4H8V5H5V6H-2V7H-4V8H-6V9H-8V10H-14V7H-13V5H-12V4H-14V-4H-12V-5H-13V-7H-14Z"/>
 <path fill="#cf3447" d="M-13-9H-8V-8H-6V-7H-4V-6H-2V-3H-10V-5H-11V-7H-13ZM-13 9H-8V8H-6V7H-4V6H-2V3H-10V5H-11V7H-13Z"/>
 <path fill="#fc6049" d="M-13-9H-8V-8H-6V-7H-4V-6H-9V-7H-13ZM-13 9H-8V8H-6V7H-11V8H-13Z"/>
 <path fill="#ffb696" d="M-13-9H-9V-8H-13Z"/>
 <path fill="#92aaba" d="M-13-3H-9V3H-13Z"/>
 <path fill="#dfeafb" d="M-13-3H-9V-1H-13Z"/>
 <path fill="#40516c" d="M-13 1H-9V3H-13ZM-11-3H-10V3H-11Z"/>
 <path fill="#91a7bf" d="M-10-4H-8V-5H5V-4H8V4H5V5H-8V4H-10Z"/>
 <path fill="#e4ecf7" d="M-10-4H-8V-5H5V-4H8V2H6V3H-8V2H-10Z"/>
 <path fill="#fff" d="M-10-3H-8V-5H5V-4H8V-1H-10Z"/>
 <path fill="#e54242" d="M6-4H8V-3H10V-2H12V-1H14V1H12V2H10V3H8V4H6Z"/>
 <path fill="#ff7652" d="M6-4H8V-3H10V-2H12V-1H6Z"/>
 <path fill="#952436" d="M6 2H10V3H8V4H6Z"/>
 <path fill="#122035" d="M-1-4H3V-3H4V-2H5V2H4V3H3V4H-1V3H-2V2H-3V-2H-2V-3H-1Z"/>
 <path fill="#1583bc" d="M-1-3H3V-2H4V2H3V3H-1V2H-2V-2H-1Z"/>
 <path fill="#63ddfc" d="M-1-3H3V-2H4V-1H2V1H-2V-2H-1Z"/>
 <path fill="#fff" d="M-1-2H1V-1H0V0H-1Z"/>
 <path fill="#8a2336" d="M-12-1H-6V0H-4V1H-6V2H-12Z"/>
 <path fill="#ff553c" d="M-12-1H-6V0H-4V1H-12Z"/>
</g>"""

def render(cells, light=False):
    pts=sample()
    length=pts[-1][2]
    begin=min(pts,key=lambda p:hypot(p[0]-701,p[1]-105))[2]
    speed=length/LAP
    def delay(distance):
        return ((distance-begin)%length-length)/speed
    levels=(['#ebedf0','#9be9a8','#40c463','#30a14e','#216e39'] if light else
            ['#181f28','#0e4429','#006d32','#26a641','#39d353'])
    wake=['#217944','#6cce87','#9be9a8'] if light else ['#83ffa4','#24c362','#0b7739']
    out=[f"""<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="286" viewBox="-10 -8 1220 286" role="img" aria-labelledby="title desc">
<title id="title">Contribution flight</title>
<desc id="desc">A pixel rocket loops around the contribution calendar. The brief trail fades, leaving the real active days in green.</desc>
<defs>
<pattern id="tiles" patternUnits="userSpaceOnUse" x="70" y="65" width="20" height="20">
<rect x="2" y="2" width="16" height="16" rx="3" fill="{levels[0]}"/>
</pattern>
<style>
.fly{{offset-path:path("{PATH}");offset-anchor:0 0;animation:orbit {LAP}s linear infinite}}
@keyframes orbit{{to{{offset-distance:100%}}}}
@keyframes wake{{0%,99.8%,100%{{opacity:0}}.75%{{opacity:1}}3.5%{{opacity:.8}}9%{{opacity:.36}}15%{{opacity:0}}}}
@keyframes ping{{0%,7%,100%{{transform:scale(1);opacity:0}}1.5%{{transform:scale(1.18);opacity:1}}}}
@keyframes flick{{from{{transform:scaleX(.78)}}to{{transform:scaleX(1.08)}}}}
#jet{{transform-origin:-11px 0;animation:flick .13s steps(3) infinite alternate}}
@keyframes spark{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}}}
</style></defs>
<rect x="70" y="65" width="1060" height="140" fill="url(#tiles)"/>"""]
    add=out.append
    for col in range(53):
        for row in range(7):
            x,y = 80+20*col,75+20*row
            level=cells.get((col,row),0)
            px,py,d=min(pts,key=lambda q:(x-q[0])**2+(y-q[1])**2)
            gap=hypot(x-px,y-py)
            if level:
                add(f'<g transform="translate({x} {y})"><rect x="-8" y="-8" width="16" height="16" rx="3" fill="{levels[level]}"/><rect x="-8" y="-8" width="16" height="16" rx="3" fill="{wake[0]}" style="animation:ping {LAP}s {delay(d-27):.5f}s linear infinite"/></g>')
            elif gap<28:
                tone=0 if gap<8 else 1 if gap<17 else 2
                add(f'<rect x="{x-8}" y="{y-8}" width="16" height="16" rx="3" fill="{wake[tone]}" style="animation:wake {LAP}s {delay(d+12):.5f}s linear infinite"/>')
    for i,(lag,dy,size) in enumerate([(181,4,3),(164,-13,4),(151,13,3),(140,-3,6),(125,5,4),(111,-9,4),(105,2,6),(95,11,3),(86,-2,5),(78,6,3)]):
        add(f'<g class="fly" style="animation-delay:{delay(lag):.5f}s"><rect x="{-size/2}" y="{dy-size/2}" width="{size}" height="{size}" fill="{wake[i%2]}" style="animation:spark .68s -{i*.17:.2f}s infinite"/></g>')
    add(f'<g class="fly" style="animation-delay:{delay(0):.5f}s">{SHIP}</g></svg>')
    return '\n'.join(out)

def build(markup):
    cal=Calendar()
    cal.feed(markup)
    cells=cal.cells()
    for theme in ['dark','light']:
        svg=render(cells,light=theme=='light')
        ElementTree.fromstring(svg)
        Path(f'flight-{theme}.svg').write_text(svg,encoding='utf-8')

if __name__=='__main__':
    url='https://github.com/users/trentmeta/contributions'
    with urlopen(Request(url,headers={'User-Agent':'profile-calendar'}),timeout=25) as r:
        build(r.read().decode())
