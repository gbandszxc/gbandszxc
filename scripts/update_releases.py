"""Daily job. Retain the existing workflow entry point, updating V4 public counters."""
import json
import subprocess
from pathlib import Path

README = Path(__file__).resolve().parents[1] / 'README.md'

def update():
    output = subprocess.check_output([
        'gh','api','--paginate','--slurp','users/gbandszxc/repos?type=owner&per_page=100'
    ], text=True, timeout=90)
    stars = [int(repo['stargazers_count']) for page in json.loads(output) for repo in page
             if not repo['private'] and not repo['fork'] and repo['name'] != 'gbandszxc']
    if not stars:
        raise RuntimeError('Missing public repositories')
    start,end = '<!-- totals:start -->','<!-- totals:end -->'
    source = README.read_text(encoding='utf8')
    if source.count(start)!=1 or source.count(end)!=1 or source.index(start)>source.index(end):
        raise RuntimeError('Invalid profile markers')
    totals = (f'<p align="center"><b>{len(stars)}</b>　公开项目　　 ·　　 '
              f'<b>{sum(stars)}</b>　收到的 Stars　　 ·　　 '
              f'<b>{sum(x>0 for x in stars)}</b>　获星项目</p>')
    new = source.split(start)[0]+start+'\n'+totals+'\n'+end+source.split(end)[1]
    if new != source:
        README.write_text(new,encoding='utf8')

if __name__ == '__main__':
    update()
