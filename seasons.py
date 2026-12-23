from pathlib import Path
from datetime import datetime,timezone
from base64 import b64encode
from collections import Counter
from html import escape
import json,subprocess,sys
out=Path('assets')
out.mkdir(exist_ok=True)
season=datetime.now(timezone.utc).month%12//3
def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
def banner(src):
    data=b64encode(Path(src+'.png').read_bytes()).decode()
    body=f'<image width="1200" height="400" xlink:href="data:image/png;base64,{data}"/>'
    shape=['<circle r="2.8" fill="white"/>','<path fill="#ffb4d7" d="M0 0Q-12-5-5-11L-3-9L0-12Q6-8 0 0"/>','<path fill="#fffac5" d="M0-6L2-1L6 0L2 1L0 6L-2 1L-6 0L-2-1Z"/>','<path fill="#ffa65d" d="M0 0Q-11-3-8-15Q4-11 0 0"/>'][season]
    for i in range(42):
        x=i*331%1230-45
        t=8+i%9
        body+=f'<g opacity=".82"><animateMotion dur="{t}s" begin="-{i*2.37:.2f}s" repeatCount="indefinite" path="M{x} -15 q80 90 45 210 t55 225"/><g>{shape}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{4+i%5}s" repeatCount="indefinite"/></g></g>'
    for i in range(19):
        body+=f'<path fill="white" opacity="0" transform="translate({120+i*139%470} {255+i*71%40})" d="M0-5L1-1L6 0L1 1L0 5L-1 1L-6 0L-1-1Z"><animate attributeName="opacity" values="0;1;0;0;0" begin="-{i*.37:.2f}s" dur="{2+i%4}s" repeatCount="indefinite"/></path>'
    (out/(src+'.svg')).write_text(svg(1200,400,body))
def api(*args):
    return json.loads(subprocess.check_output(['gh','api',*args]))
if '--preview' in sys.argv:
    repos=json.loads(Path('../repos.json').read_bytes())
    commits='–'
else:
    repos=api('users/dran1kkk/repos?per_page=100&type=owner')
    commits=api('graphql','-f','query={user(login:"dran1kkk"){contributionsCollection{totalCommitContributions}}}')['data']['user']['contributionsCollection']['totalCommitContributions']
projects=[r for r in repos if r['name']!='dran1kkk']
langs=' / '.join(escape(k) for k,v in Counter(r['language'] for r in projects if r['language']).most_common(4))
stars=sum(r['stargazers_count'] for r in projects if not r['fork'])
for src,bg,fg,accent in [('coast','#f2f6ff','#272955','#7656ba'),('moon','#20233e','#fff6fc','#d6baff')]:
    banner(src)
    body=f'<rect width="760" height="224" rx="24" fill="{bg}"/><g font-family="monospace" fill="{fg}">'
    for i,line in enumerate(['Hello, world!','Android · Wear OS · Web']):
        body+=f'<text x="35" y="66" font-weight="bold" font-size="39" fill="{accent}" opacity="{1-i}"><animate attributeName="opacity" values="{1-i};{i};{1-i}" keyTimes="0;0.5;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/>'
        for j,c in enumerate(line):
            body+=f'<tspan opacity="0">{c if c!=" " else "&#160;"}<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{.01+j*.013:.3f};0.48;1" calcMode="discrete" dur="12s" begin="{i*6}s" repeatCount="indefinite"/></tspan>'
        body+='</text>'
    body+=f'<text x="35" y="118" font-size="29">{langs}</text><path d="M35 144H725" stroke="{accent}" opacity=".3"/><text x="35" y="192" font-size="26" font-weight="bold">{commits} commits / 12 mo   ·   {len(projects)} projects   ·   {stars} stars</text></g>'
    (out/(src+'-info.svg')).write_text(svg(760,224,body),encoding='utf8')
readme=Path('README.md')
s=readme.read_text(encoding='utf8')
if 'assets/coast-info.svg' not in s:
    def pic(name,alt,width):
        return f'<a href="#"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/moon{name}.svg"><img width="{width}%" src="assets/coast{name}.svg" alt="{alt}"></picture></a>'
    header=pic('','Coastal railway',100)+'\n\n'+pic('-info','Android · Wear OS · Web — GitHub stats',69)+' <a href="#"><img width="29%" src="friends.gif" alt="Anime and pixel cat"></a>'
    old='<a href="#"><img width="100%" src="sea.png" alt="dran1kkk"></a>'
    if old in s:
        links=' &nbsp; · &nbsp; '.join(f'<a href="https://github.com/dran1kkk/{name}">{name}</a>' for name in ('wear-web-app','Komet-Legacy','asu'))
        s=s.replace(old,header)
        s='\n'.join(links if '0-night.svg' in row else row for row in s.splitlines())
        readme.write_text(s+'\n',encoding='utf8')
