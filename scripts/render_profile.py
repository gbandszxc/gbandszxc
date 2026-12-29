"""Build the GitHub-safe artwork from the standalone page using only the standard library."""
import ast
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
site = (ROOT/'docs/index.html').read_text(encoding='utf8')
shelf = ast.literal_eval(site.split(',data=',1)[1].split('\nconst icon=',1)[0])
groups = ast.literal_eval(site.split('const groups=',1)[1].split('\n',1)[0])
works = re.findall(r'<a href="(https://github.com/gbandszxc/[^"]+)"><em>(.*?)</em><b>(.*?)</b><span>(.*?)</span>',site)
assert len(shelf)==6 and len(works)==4
dest=ROOT/'assets/rooftop'
dest.mkdir(parents=True,exist_ok=True)

def svg(name,w,h,body):
    (dest/(name+'.svg')).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, Noto Sans CJK SC, sans-serif">
<style>.ink{{fill:#122b51}}.hint{{fill:#426183}}.accent{{fill:#175986}}@media(prefers-color-scheme:dark){{.ink{{fill:#f0f6ff}}.hint{{fill:#adc0dd}}.accent{{fill:#99d9ff}}}}</style>
{body}
</svg>
''',encoding='utf8')

def picture(name,alt,width='100%'):
    prefix='./assets/rooftop/'+name
    return (f'<picture><source media="(max-width: 760px)" srcset="{prefix}-small.svg">'
            f'<img width="{width}" src="{prefix}.svg" alt="{alt}"></picture>')

for small in (False,True):
    suffix='-small' if small else ''
    per=2 if small else 3
    pages=len(shelf)//per
    end=100/pages
    duration=6.5*pages
    art=f'''<style>
@keyframes swap{{0%,{end-3}%{{opacity:1}}{end}%,97%{{opacity:0}}100%{{opacity:1}}}}
.slide{{opacity:0;animation:swap {duration}s infinite}}
.start{{opacity:1}}
@media(prefers-reduced-motion:reduce){{.slide{{animation:none}}}}
</style>'''
    step=188 if small else 283
    width=step*per-12
    for i,(_,title,sub,bg,accent,paths) in enumerate(shelf):
        page=i//per
        x=step*(i%per)
        art+=f'''<g class="slide {'start' if not page else ''}" style="animation-delay:{6.5*page-duration}s" transform="translate({x} 0)">
<rect width="{step-12}" height="172" rx="14" fill="{bg}"/>
<g fill="{accent}">
<circle cx="34" cy="35" r="1.4"/><circle cx="64" cy="72" r="1.3"/>
<text x="15" y="126" font-weight="bold" fill="white" font-size="21">{title}</text>
<text x="15" y="151" font-size="14">{html.escape(sub)}</text></g>
<g transform="translate({step-78} 55) scale(.91)" color="{accent}" stroke="{accent}" stroke-width="2.8" fill="none" stroke-linejoin="round" stroke-linecap="round">{paths}</g></g>'''
    svg('shelf'+suffix,width,172,art)
    n=sum(len(items) for _,_,items in groups)
    x=0
    art=''
    for i,(label,color,items) in enumerate(groups):
        w=width*len(items)/n
        col=i%3 if small else i
        y=44+(i//3*30 if small else 0)
        left=col*(width//(3 if small else 5))
        art+=f'<rect x="{x:.2f}" y="4" height="12" width="{w-3:.2f}" fill="{color}" rx="3"/><circle cx="{left+6}" cy="{y-5}" r="5" fill="{color}"/><text x="{left+18}" y="{y}" font-size="{15 if small else 17}" class="ink">{label} {len(items)}</text>'
        x+=w
    svg('map'+suffix,width,85 if small else 57,art)

links=[]
for url,tag,title,sub in works:
    svg(tag.lower(),704,56,f'''<text x="5" y="34" font-size="14" class="accent">{tag if tag in ("TV","DEX") else tag.title()}</text>
<text x="90" y="34" font-weight="bold" font-size="17" class="ink">{title}</text>
<text x="340" y="34" font-size="16" class="hint">{sub}</text>
<path d="M674 32l12 -12m-12 0h12v12" stroke="#71b6e5" stroke-width="2" fill="none"/>
<path d="M5 55H698" stroke="#7492bb" opacity=".35"/>''')
    svg(tag.lower()+'-small',300,72,f'''<text class="ink" font-size="17" font-weight="bold" x="1" y="25">{title}</text>
<text class="hint" font-size="14" x="1" y="51">{sub}</text>
<path d="M276 29l12 -12m-12 0h12v12" stroke="#71b6e5" stroke-width="2" fill="none"/>
<path d="M1 70H297" stroke="#7492bb" opacity=".35"/>''')
    links.append(f'<a href="{url}">'+picture(tag.lower(),title+' · '+sub,'82%')+'</a><br>')

readme=ROOT/'README.md'
old=readme.read_text(encoding='utf8')
before=old.split('<!-- portal:end -->')[0]
stats=old.split('<!-- totals:start -->')[1].split('<!-- totals:end -->')[0].replace('　　 ·　　 ',' · ').replace('</b>　','</b> ')
readme.write_text(f'''{before}<!-- portal:end -->

### 收藏架

{picture('shelf','宝可梦、光之美少女、百合、碧蓝档案、折腾设备、Linux')}

### 项目分布

{picture('map','项目方向 · 桌面端、移动端、TV、网页脚本、后端')}

<!-- totals:start -->{stats}<!-- totals:end -->

### 精选作品

<img align="right" width="12%" src="./assets/note.webp" alt="诺亚">

'''+'\n'.join(links)+'\n\n<br clear="right">\n',encoding='utf8')
