from pathlib import Path
from base64 import b64encode
from collections import Counter
from html import escape
import json,subprocess,sys
out=Path('assets')
out.mkdir(exist_ok=True)
def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
from datetime import datetime, timezone
import math,re
month=datetime.now(timezone.utc).month
preview='--preview' in sys.argv
if preview:
    month=int(sys.argv[-1])
i=(month%12//3-1)%4
season=['spring','summer','autumn','winter'][i]
pal=[['#cf5287','#4ba4d1','#ae78bb'],['#b96322','#309b9a','#e57c58'],['#ae4525','#c67b28','#87665c'],['#456bb6','#9466ab','#b33f63']][i]
highlight=['#ffaacb','#ffca83','#ffb782','#aecaff'][i]
def mix(color,dark,k):
    base='101724' if dark else 'ffffff'
    return '#'+''.join('%02x'%round(int(base[j:j+2],16)*(1-k)+int(color[j+1:j+3],16)*k) for j in (0,2,4))
def emit(name,w,h,body):
    (out/(name+'.svg')).write_text(svg(w,h,body),encoding='utf8')
def frame(name,file,w,h,x,y):
    data=b64encode(Path(file+'.png').read_bytes()).decode()
    emit(name,w,h,f'<image x="{-x}" y="{-y}" width="1499" height="1049" preserveAspectRatio="none" xlink:href="data:image/png;base64,{data}"/>')
frame('coast-chibi','chibi',746,519,752*(i%2),526*(i//2))
def train(theme,night):
    items=[]
    def rect(x,y,w,h,c):
        items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    rect(0,0,384,46,'#1c2854' if night else ['#cef2ff','#ffe3b2','#e9d8ce','#cce2ff'][i])
    for j in range(55):rect(j*97%384,j*13%21,1 if night else 9,1 if night else 2,'#fff9d9')
    for x in range(0,384,2):rect(x,round(15+5*math.sin(x*.067)+3*math.cos(x*.11)),2,25,'#394574' if night else ['#8dc5bd','#83b7b5','#b27550','#f7faff'][i])
    rect(0,24,384,15,'#354478' if night else '#6ec4dc')
    for j in range(42):rect(j*71%384,25+j*5%13,3,1,'#b7a6cd' if night else '#e2fff9')
    rect(0,38,384,8,'#414163')
    items.append('<g><animateTransform attributeName="transform" type="translate" from="384 0" to="-186 0" dur="9.12s" repeatCount="indefinite"/>')
    for x in range(0,180,60):
        rect(x,21,59,16,'#35334a')
        rect(x+1,22,57,14,'#fff0d7')
        rect(x+1,31,57,3,pal[0])
        for k in range(6):rect(x+3+k*9,24,7,6,'#ffce72' if night else '#5373a1')
    items.append('</g>')
    for x in range(8,384,96):
        rect(x,10,2,31,'#514c69')
        rect(x-5,12,13,2,'#514c69')
        rect(x,14,96,1,'#514c69')
    for j in range(155):rect(j*53%384,39+j%6,5,7,[['#ffb0d1','#ee78ab'],['#ffd856','#639d70'],['#e47039','#f1a331'],['#ffffff','#b0d4f7']][i][j%2])
    emit(theme+'-rail',384,46,'<g shape-rendering="crispEdges">'+''.join(items)+'</g>')
def activity(theme,night):
    raw=(out/('dark.svg' if night else 'snake.svg')).read_text(encoding='utf8')
    empty='#263248' if night else '#e8edf6'
    for key,val in zip(['cs','ce','c0','c1','c2','c3','c4'],[highlight if night else pal[0],empty,empty,mix(pal[1],night,.55),pal[1],pal[2],pal[0]]):
        raw=re.sub('--'+key+':#[a-fA-F0-9]+','--'+key+':'+val,raw)
    (out/(theme+'-snake.svg')).write_text(raw,encoding='utf8')
def api(*args):
    return json.loads(subprocess.check_output(['gh','api',*args]))
if '--preview' in sys.argv:
    repos=json.loads(Path('../repos.json').read_bytes())
    commits=44
else:
    repos=api('users/dran1kkk/repos?per_page=100&type=owner')
    commits=api('graphql','-f','query={user(login:"dran1kkk"){contributionsCollection{totalCommitContributions}}}')['data']['user']['contributionsCollection']['totalCommitContributions']
projects=[r for r in repos if r['name']!='dran1kkk']
langs=' / '.join(escape(k) for k,v in Counter(r['language'] for r in projects if r['language']).most_common(4))
stars=sum(r['stargazers_count'] for r in projects if not r['fork'])
for src,bg,fg,accent in [('coast','#f2f6ff','#272955','#7656ba'),('moon','#20233e','#fff6fc','#d6baff')]:
    night=src=='moon'
    bg=mix(pal[0],night,.10)
    accent=highlight if night else pal[0]
    train(src,night)
    activity(src,night)
    if season=='autumn':
        data=b64encode(Path('autumn.png').read_bytes()).decode()
        emit(src+'-original',1536,512,f'<image width="1536" height="1024" y="{-512*night}" xlink:href="data:image/png;base64,{data}"/>')
    body=f'<rect width="760" height="224" rx="24" fill="{bg}"/><g font-family="monospace" fill="{fg}">'
    body+=f'<text x="35" y="66" font-weight="bold" font-size="39" fill="{accent}">'
    for j,c in enumerate('Android · Wear OS · Web'):
        body+=f'<tspan>{c if c!=" " else "&#160;"}<animate attributeName="opacity" values="0;1" keyTimes="0;{.01+j*.011:.3f}" calcMode="discrete" dur="8s" repeatCount="indefinite"/></tspan>'
    body+='</text>'
    body+=f'<text x="35" y="118" font-size="29">{langs}</text><path d="M35 144H725" stroke="{accent}" opacity=".3"/><text x="35" y="192" font-size="25" font-weight="bold">{commits} commits / 12 months   ·   {len(projects)} projects   ·   {stars} stars</text></g>'
    (out/(src+'-info.svg')).write_text(svg(760,224,body),encoding='utf8')

cards = [
    ('wear-web-app', 'Java', 'Math for Wear OS', '#dbf3ff', '#172f49', '#3785b8',
     '<rect x="6" y="0" width="16" height="32" rx="4"/><rect x="1" y="5" width="26" height="22" rx="7" fill="BG"/><path d="M9 20l5-9 5 9Z"/>'),
    ('Komet-Legacy', 'Dart', 'Komet for older Android', '#f1e8ff', '#32284e', '#9467cc',
     '<circle cx="9" cy="22" r="7"/><path d="M3 18L21 1M14 28L31 11M18 12L28 2"/>'),
    ('asu', 'HTML', 'Information systems site', '#ffe8ef', '#43283f', '#cd628d',
     '<path d="M1 11L16 2L31 11ZM3 29H29M7 15V24M16 15V24M25 15V24"/>')
]
links=[]
for j,(name,lang,desc,light,dark,tint,icon) in enumerate(cards):
    for theme,bg,fg in [('coast',light,'#272955'),('moon',dark,'#fff5ff')]:
        tint=pal[j]
        bg=mix(tint,theme=="moon",.23 if theme=="moon" else .13)
        art=f"""<defs><clipPath id="panel"><rect width="360" height="188" rx="21"/></clipPath></defs>
<g clip-path="url(#panel)">
<rect width="360" height="188" fill="{bg}"/>
<path fill="{tint}" opacity=".17" d="M0 172Q75 143 143 164T299 151L360 123V190H0Z"/>
<path fill="{tint}" opacity=".26" d="M0 161Q68 184 165 168T360 155V190H0Z"/>
<g transform="translate(24 19)" stroke="{fg}" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.6">{icon.replace('BG',bg)}</g>
<g fill="{fg}" font-family="monospace">
<text x="68" y="43" font-size="22">{lang}</text>
<text x="22" y="95" font-size="35" font-weight="bold">{name}</text>
<text x="23" y="132" font-size="22" font-family="Arial,sans-serif">{desc}</text></g>
<path d="M311 43l21-21m-19 0h19v19" stroke="{fg}" stroke-width="3.5" fill="none"/>
</g>"""
        (out/f'{theme}-{name}.svg').write_text(svg(360,188,art),encoding='utf8')
    links.append(f'<a href="https://github.com/dran1kkk/{name}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/moon-{name}.svg"><img width="32%" src="assets/coast-{name}.svg" alt="{name} · {lang} — {desc}"></picture></a>')


def picture(light,dark,width,alt):
    return f'<a href="#"><picture><source media="(prefers-color-scheme: dark)" srcset="{dark}"><img width="{width}%" src="{light}" alt="{alt}"></picture></a>'
def pair(tag,width,alt):
    return picture('assets/coast-'+tag+'.svg','assets/moon-'+tag+'.svg',width,alt)
hero=pair('original',100,'Autumn coast') if i==2 else picture(season+'-day.png',season+'-night.png',100,season.title()+' coast')
row=pair('info',69,'Android · Wear OS · Web')+' <a href="#"><img width="29%" src="assets/coast-chibi.svg" alt="'+['Shikimori','Mashiro','Shizuka','Rias'][i]+' and cat"></a>'
readme=Path('README.md')
old=readme.read_text(encoding='utf8')
start=old.index('<a href="#">')
end=old.index('</div>',start)
readme.write_text(old[:start]+'\n\n'.join([hero,row,' '.join(links),pair('rail',100,'Coastal train'),pair('snake',100,'Contribution snake')])+'\n\n'+old[end:],encoding='utf8')
