"""Write Vampiric Web's vector artwork. Install Dank Mono locally before rasterizing."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent.parent / 'brand'
night, panel, paper, violet, pink, blue, green, gold = (
    '#282A36', '#44475A', '#F8F8F2', '#BD93F9', '#FF79C6', '#8BE9FD', '#50FA7B', '#F1FA8C'
)

# Keep the folds open at small sizes. Each wing turns into one half of the V.
def symbol(wing=violet, drop=pink):
    return f"""<path fill="{wing}" d="M4 26Q27 7 48 23L64 52 80 23Q101 7 124 26L110 56Q105 40 90 42L81 77 74 65 64 84 54 65 47 77 38 42Q23 40 18 56Z"/>
<path fill="{drop}" d="M64 91C61 97 54 104 54 109a10 10 0 0 0 20 0C74 104 67 97 64 91Z"/>"""

def at(x,y,size,body):
    return f'<g transform="translate({x} {y}) scale({size/128})">{body}</g>'

def rect(x,y,w,h,c,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'

def text(x,y,msg,size,color=paper,weight=400,style='normal'):
    return f'<text x="{x}" y="{y}" font-family="Dank Mono,monospace" font-size="{size}" fill="{color}" font-weight="{weight}" font-style="{style}">{msg}</text>'

def write(name,w,h,title,body):
    out=root/(name+'.svg')
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n<title>{title}</title>\n{body}\n</svg>\n')

def png(name,width,target=None):
    dest=root/((target or name)+'.png')
    subprocess.run(['rsvg-convert','--width',str(width),'--output',str(dest),str(root/(name+'.svg'))],check=True)

def lockup(dark=True):
    fg,accent,signal=(paper,violet,pink) if dark else (night,'#6634A3','#A21A65')
    return at(4,0,128,symbol(accent,signal))+text(156,86,'Vampiric',68,fg,700)+text(496,86,'Web',68,accent,400,'italic')

for variant,wing,signal in [('mark',violet,pink),('ink',night,night),('paper',paper,paper)]:
    write('logo/'+variant,128,128,'Vampiric Web',symbol(wing,signal))
    png('logo/'+variant,1024)
for dark in (True,False):
    name='logo/wordmark-on-'+('dark' if dark else 'light')
    write(name,666,128,'Vampiric Web',lockup(dark))
    png(name,1332)
write('logo/avatar',160,160,'Vampiric Web',rect(0,0,160,160,night,32)+at(16,12,128,symbol()))
png('logo/avatar',1024)
# One colour per shape. A smaller cut dispenses with the inner teeth.
tiny='<path fill="#BD93F9" d="M1 3Q4 1 6 3L8 7 10 3Q12 1 15 3L14 7Q12 4 11 6L8 12 5 6Q4 4 2 7Z"/><circle cx="8" cy="14" r="1.5" fill="#FF79C6"/>'
write('logo/favicon',16,16,'Vampiric',rect(0,0,16,16,night,3)+tiny)
for size in (16,32,48,180,512):
    png('logo/favicon' if size<=32 else 'logo/avatar',size,'logo/icon-'+str(size))

icons={
    'route':'<circle cx="5" cy="18" r="2"/><circle cx="19" cy="6" r="2"/><circle cx="5" cy="6" r="2"/><path d="M5 16V8m0 8c0-6 14 0 14-8"/>',
    'scaffold':'<path d="M4 21V3m16 18V3M2 6h20M2 18h20M5 6l14 12M5 18 19 6"/>',
    'model':'<ellipse cx="12" cy="6" rx="8" ry="3.5"/><path d="M4 6v12c0 4.6 16 4.6 16 0V6M4 12c0 4.6 16 4.6 16 0"/>',
    'view':'<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M3 9h18M6 6.5h.1M7 13h9m-9 3h5"/>',
    'controller':'<path d="M3 6h4m5 0h9M3 12h10m5 0h3M3 18h4m5 0h9"/><circle cx="9.5" cy="6" r="2"/><circle cx="15.5" cy="12" r="2"/><circle cx="9.5" cy="18" r="2"/>',
    'migration':'<path d="M3 7h17l-4-4m4 4-4 4M21 17H4l4-4m-4 4 4 4"/>',
    'terminal':'<path d="m4 6 6 6-6 6m9 0h7"/>',
    'test':'<path d="M8 3h8m-6 0v6l-6 9a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-6-9V3M8 13h8m-6 3 1.5 1.5L14 15"/>',
}
def stroke(key,color='currentColor'):
    return f'<g fill="none" stroke="{color}" stroke-width="1.75" stroke-linejoin="round" stroke-linecap="round">{icons[key]}</g>'

for key in icons:
    write('icons/'+key,24,24,'Vampiric '+key,stroke(key))
    png('icons/'+key,192)
hero=rect(0,0,1280,420,night)
# Two orthogonal paths from the readers to the shared rule.
for sign,c in [(-1,blue),(1,pink)]:
    y=214+sign*87
    hero+=f'<path d="M905 {y}h66q26 0 26 {-26*sign}v{-35*sign}q0 {-26*sign} 26 {-26*sign}h66" stroke="{c}" fill="none" stroke-width="4"/>'
    hero+=rect(817,y-31,88,62,panel,12)+f'<g transform="translate(841 {y-20}) scale(1.66)">'+stroke('view',c)+'</g>'
    hero+=f'<circle cx="951" cy="{y}" r="6" fill="{c}"/>'
hero+=f'<circle cx="1115" cy="214" r="85" fill="{night}" stroke="{panel}" stroke-width="3"/>'
hero+=at(1053,147,124,symbol())
hero+='<g transform="translate(69 80)">'+lockup()+'</g>'
hero+=text(84,275,'The agentic-first web framework',36)+text(86,330,'An open-source experiment in Blood.',24,blue)
write('previews/project',1280,420,'Vampiric Web · The agentic-first web framework',hero)
png('previews/project',1920)
board=rect(0,0,1200,880,night)
board+='<g transform="translate(53 39)">'+lockup()+'</g>'
board+=text(889,112,'IDENTITY   /   01',23,blue)
board+=rect(60,194,1080,2,panel)
for i,(bg,fg,name) in enumerate([(panel,None,'Primary'),(paper,night,'Ink'),(night,paper,'Reverse')]):
    x=60+i*368
    board+=rect(x,231,344,216,panel,18)+rect(x+2,233,340,212,bg,17)
    board+=at(x+93,252,158,symbol(fg,fg) if fg else symbol())+text(x,482,name,22)
for i,(label,c) in enumerate([('Night',night),('Lilac',violet),('Pink',pink),('Cyan',blue),('Mint',green),('Paper',paper)]):
    x=60+i*184
    board+=rect(x,546,160,73,panel,10)+rect(x+2,548,156,69,c,9)
    board+=text(x,654,label,21)+text(x,684,c,19,blue)
for i,key in enumerate(icons):
    x=60+i*137
    board+=f'<g transform="translate({x} 746) scale(1.85)">'+stroke(key,violet)+'</g>'+text(x,825,key,18)
write('previews/identity',1200,880,'Vampiric Web identity and developer tools',board)
png('previews/identity',1800)
