"""Check the toy mathematics, chapter routing, source data and reused asset."""
from hashlib import sha256
from html.parser import HTMLParser
from math import gcd
from pathlib import Path
from xml.etree import ElementTree as ET
from ecc_safety import SOURCES, count_rows, real_plot, singular
from ecc_reference import CURVES

root=Path(__file__).resolve().parent
for p in (5,7,17,31):
    models={(a,b) for a in range(p) for b in range(p)}
    rejected={(a,b) for a,b in models if singular(a,b,p)}
    assert rejected=={(-3*r*r%p,2*r**3%p) for r in range(p)}
    assert len(rejected)==p
    assert {b for a,b in rejected if a==p-3}=={2,p-2}
    classes={min((a*u**4%p,b*u**6%p) for u in range(1,p)) for a,b in models-rejected}
    assert len(classes)==2*(p-2)+gcd(4,p-1)+gcd(6,p-1)
assert singular(1,1,31)
assert pow(3,8,17)==16
a,b=2,2; p=17; d=3
a2,b2=a*d*d%p,b*d**3%p
assert (a2,b2)==(1,3)
rows=count_rows(p,a,b)
twist=count_rows(p,a2,b2)
assert next(ys for x,_,ys in rows if x==5)==(1,16)
N,Nt=(1+sum(map(lambda row:len(row[2]),r)) for r in (rows,twist))
assert (N,Nt)==(19,17) and N+Nt==2*(p+1)
t=p+1-N
assert t*t<=4*p and p+1-Nt==-t
assert t*t-4*p==-67
assert pow(121666,-1,2**255-19)*-121665%(2**255-19)==int(
    next(c for c in CURVES if c['name'].lower()=='edwards25519')['values']['d'],16)
c=next(c for c in CURVES if c['name'].lower()=='curve25519')
x=c['values'];p=int(x['p'],16);n=int(x['n'],16);h=x['h'];N=h*n;Nt=2*(p+1)-N
assert p==2**255-19 and int(x['A'],16)==486662 and int(x['Gx'],16)==9 and h==8 and Nt%4==0
assert Nt//4==2**253-55484635554744707071703875581767296995
assert .0056<1/(256*__import__('math').log(2))<.0057

class Page(HTMLParser):
    def __init__(self,s):
        super().__init__();self.starts=[];self.feed(s)
    def handle_starttag(self,tag,attrs):self.starts.append((tag,dict(attrs)))
sections=('ecc-security','ecc-screen-workflow','ecc-count-group','ecc-screen-structure','ecc-twist-input','ecc-search-scale','ecc-pick-named')
figures=('viz-ecc-search','viz-ecc-discriminant','viz-ecc-return','viz-ecc-twist','viz-ecc-cosets','viz-ecc-25519-selection')
file='assets/lesson-figures/ecc-twist-branch.svg'
raw=(root/file).read_bytes()
assert len(list(ET.fromstring(raw)))==2
link=file+'?v='+sha256(raw).hexdigest()[:12]
assert ET.fromstring(real_plot(1,1,False)).tag=='svg'
assert ET.fromstring(real_plot(1,0,True)).tag=='svg'
for lang in ('en','zh'):
    s=(root/('public-key'+('.zh' if lang=='zh' else '')+'.html')).read_text()
    page=Page(s)
    ids=[a['id'] for _,a in page.starts if 'id' in a]
    assert all(ids.count(i)==1 for i in sections+figures)
    assert all(f'href="#{i}"' in s for i in sections)
    assert all(f'aria-labelledby="{i}-title"' in s for i in figures)
    assert all(v[2] in s for v in SOURCES.values())
    assert any(tag=='img' and a['src']==link and a['alt']=='' for tag,a in page.starts)
    assert all(x in s for x in ('1,956','<td>15</td>','A=486662, u(G)=9','8n','4a³+27b²','−67'))
    assert not any(x in s for x in ('chatgpt-conversation://','ChatGPT','/Users/','对话原图'))
print('PASS: model counts, all F17 points including its anomalous twist, verified Curve25519/Edwards constants, bilingual anchors, six figures and linked sources')
