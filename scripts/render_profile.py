"""Build the GitHub-safe artwork from the standalone page using only the standard library."""
import ast
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
site = (ROOT/'docs/index.html').read_text(encoding='utf8')
shelf = ast.literal_eval(site.split(',data=',1)[1].split('\nlet index=',1)[0])
groups = ast.literal_eval(site.split('const groups=',1)[1].split('\n',1)[0])
works = re.findall(r'<a href="(https://github.com/gbandszxc/[^"]+)"><em>(.*?)</em><b>(.*?)</b><span>(.*?)</span>',site)
assert len(shelf)==6 and len(works)==4
dest=ROOT/'assets/rooftop'
dest.mkdir(exist_ok=True)

def svg(name,w,h,body):
    (dest/(name+'.svg')).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, Noto Sans CJK SC, sans-serif">
<style>.ink{{fill:#122b51}}.hint{{fill:#426183}}.accent{{fill:#175986}}@media(prefers-color-scheme:dark){{.ink{{fill:#f0f6ff}}.hint{{fill:#adc0dd}}.accent{{fill:#99d9ff}}}}</style>
{body}
</svg>
''',encoding='utf8')

def heading(title,subtitle):
    return f'<path d="M8 27h23" stroke="#67b7ef" stroke-width="3"/><text class="accent" x="45" y="33" font-size="17" font-weight="bold" letter-spacing="2">{title}</text><text x="830" y="33" text-anchor="end" class="hint" font-size="15" letter-spacing="2">{subtitle}</text>'

art=heading('01　ON MY SHELF','お気に入り')+'''
<style>
@keyframes swap{0%,46%{opacity:1}50%,96%{opacity:0}100%{opacity:1}}
.first{animation:swap 13s infinite}.second{opacity:0;animation:swap 13s -6.5s infinite}
@media(prefers-reduced-motion:reduce){.first,.second{animation:none}}
</style>'''
for i,(tag,title,sub,bg,accent,paths) in enumerate(shelf):
    x=4+279*(i%3)
    side='first' if i<3 else 'second'
    art+=f'''<g class="{side}" transform="translate({x} 56)">
<rect width="273" height="176" rx="14" fill="{bg}"/>
<g fill="{accent}"><text x="16" y="28" font-size="12" letter-spacing="1.4">{tag}</text>
<circle cx="34" cy="84" r="1.4"/><circle cx="87" cy="52" r="1.3"/><circle cx="240" cy="143" r="1.4"/>
<text x="16" y="138" font-weight="bold" fill="white" font-size="23">{title}</text>
<text x="16" y="161" font-size="14" letter-spacing="1">{html.escape(sub)}</text></g>
<g transform="translate(196 67)" color="{accent}" stroke="{accent}" stroke-width="2.8" fill="none" stroke-linejoin="round" stroke-linecap="round">{paths}</g></g>'''
svg('shelf',840,238,art)
art=heading('02　PROJECT MAP','開発の記録')
n=sum(len(items) for _,_,items in groups)
x=8
for i,(label,color,items) in enumerate(groups):
    w=824*len(items)/n
    art+=f'<rect x="{x:.2f}" y="57" height="14" width="{w-3:.2f}" fill="{color}" rx="3"/><circle cx="{19+i*165}" cy="101" r="5" fill="{color}"/><text x="{33+i*165}" y="107" font-size="17" class="ink">{label}　{len(items)}</text>'
    x+=w
svg('map',840,125,art)
svg('works',840,52,heading('03　SELECTED WORKS','作品リスト'))
links=[]
for url,tag,title,sub in works:
    path='assets/rooftop/'+tag.lower()+'.svg'
    svg(tag.lower(),704,53,f'''<text x="6" y="33" font-size="14" font-weight="bold" class="accent">{tag}</text>
<text x="88" y="33" font-weight="bold" font-size="17" class="ink">{title}</text>
<text x="335" y="33" font-size="16" class="hint">{sub}</text>
<path d="M674 32l12 -12m-12 0h12v12" stroke="#71b6e5" stroke-width="2" fill="none"/>
<path d="M5 52H698" stroke="#7492bb" opacity=".35"/>''')
    links.append(f'<a href="{url}"><img width="82%" src="./{path}" alt="{title} · {sub}"></a><br>')
readme=ROOT/'README.md'
old=readme.read_text(encoding='utf8')
before=old.split('</picture>')[0]+'</picture>'
stats=old.split('<!-- totals:start -->')[1].split('<!-- totals:end -->')[0] if '<!-- totals:start -->' in old else '\n<p align="center"><b>13</b>　公开项目　　 ·　　 <b>24</b>　收到的 Stars　　 ·　　 <b>5</b>　获星项目</p>\n'
portal=old.split('<!-- portal:start -->')[1].split('<!-- portal:end -->')[0] if '<!-- portal:start -->' in old else '\n'
readme.write_text(f'''{before}

<!-- portal:start -->{portal}<!-- portal:end -->

<img width="100%" src="./assets/rooftop/shelf.svg" alt="宝可梦、光之美少女、百合、碧蓝档案、折腾设备、Linux">

<img width="100%" src="./assets/rooftop/map.svg" alt="项目方向 · 桌面端、移动端、TV、网页脚本、后端">

<!-- totals:start -->{stats}<!-- totals:end -->

<img width="100%" src="./assets/rooftop/works.svg" alt="精选项目">

<img align="right" width="12%" src="./assets/note.webp" alt="诺亚">

'''+'\n'.join(links)+'\n\n<br clear="right">\n',encoding='utf8')
