"""Validate bilingual paths, diagram geometry, and runnable hash examples."""
from collections import Counter
from hashlib import sha256, sha3_256, shake_256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import subprocess
import xml.etree.ElementTree as ET
from hash_content import ct_values

class Page(HTMLParser):
    def __init__(self, name, text):
        super().__init__()
        self.name=name
        self.lang=None
        self.h1=0
        self.ids=[]
        self.links=[]
        self.figures=[]
        self.feed(text)

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag=='html': self.lang=a.get('lang')
        if tag=='h1': self.h1+=1
        if tag=='figure' and a.get('class')=='knowledge-viz': self.figures.append(a['id'])
        self.links.extend(a[k] for k in ['href','src'] if k in a)

root=Path(__file__).resolve().parent
pages={p.name:Page(p.name,p.read_text()) for p in root.glob('*.html')}
assert len(pages)==28
for name,doc in pages.items():
    assert doc.h1==1 and doc.lang==('zh-CN' if '.zh.' in name else 'en'),name
    assert len(doc.ids)==len(set(doc.ids)),(name,Counter(doc.ids))
    for link in doc.links:
        parsed=urlsplit(link)
        if parsed.netloc or parsed.scheme:continue
        file=unquote(parsed.path) or name
        assert (root/file).is_file(),(name,link)
        if parsed.fragment and file in pages:
            assert unquote(parsed.fragment) in pages[file].ids,(name,link)
safe_svg_nodes={'svg','defs','marker','path','rect','text','g'}
assets={'hash-layers','md-compression-vs-permutation','sponge-rate-capacity','sponge-absorb-squeeze','sponge-visible-state','dh-flow','kem-flow','key-transport-flow'}
for name in assets:
    file=root/'assets'/'discussion'/(name+'.svg')
    svg=ET.fromstring(file.read_bytes())
    assert svg.attrib['viewBox']
    for el in svg.iter():
        assert el.tag.rsplit('}',1)[-1] in safe_svg_nodes
        for k,v in el.attrib.items():
            assert not k.lower().startswith('on') and 'href' not in k.lower()
            assert 'url(' not in v or re.fullmatch(r'url\(#[\w-]+\)',v),(file,k,v)
print('PASS eight original assets are script-free, self-contained SVG')
ids=('hash-layers','merkle-damgard','sponge','xof','hash-boundaries','merkle-tree','hash-families','mac','kdf')
new_figures=['hash-structure-map','hash-md-chain','hash-sponge-state','hash-sponge-flow','hash-output-state','hash-ct-tree']
for suffix in ('','.zh'):
    guide=pages[f'hashes{suffix}.html']
    assert set(ids)<=set(guide.ids),guide.ids
    assert [a for a in guide.figures if a in new_figures]==new_figures
    pub=pages[f'public-key{suffix}.html']
    assert 'kem-twoparty' in pub.figures
    files=[u for u in guide.links+pub.links if u.startswith('assets/discussion/')]
    assert len(files)==16
    for name in assets:
        path=f'assets/discussion/{name}.svg'
        digest=sha256((root/path).read_bytes()).hexdigest()[:12]
        assert files.count(path+'?v='+digest)==2
    assert f'hashes{suffix}.html#merkle-damgard' in pages[f'index{suffix}.html'].links
    assert 'hash-designs' in pages[f'sources{suffix}.html'].ids
    body=(root/guide.name).read_text()
    assert '/Users/' not in body and 'chatgpt-conversation://' not in body
    svg=ET.fromstring(re.search(r'<svg class="hash-tree".*?</svg>',body,re.S)[0])
    _,_,width,height=map(int,svg.attrib['viewBox'].split())
    for rect in svg.findall('.//rect'):
        x,y,w,h=[int(rect.attrib[k]) for k in ('x','y','width','height')]
        assert 0<=x<x+w<=width and 0<=y<y+h<=height
    print(f'PASS {guide.name}: MD, sponge, XOF and tree anchors; six hash teaching figures; learning links and SVG bounds')

data=b'A'*80
padded=data+b'\x80'+bytes(39)+(640).to_bytes(8,'big')
assert len(padded)==128 and padded[-8:]==b'\0\0\0\0\0\0\x02\x80'
assert len(padded[64:80])==16 and padded[80]==128
assert len(b'A'*64+b'\x06'+bytes(70)+b'\x80')==136
assert 1088//8==136 and 200-136==64 and 1600-256-512==832
assert 256+832+512==1600
m=b'abc'
assert sha3_256(m).hexdigest()=='3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532'
xof=shake_256(m).digest(200)
assert len(xof)==200 and xof[:32]==shake_256(m).digest(32) and xof[:32]!=sha3_256(m).digest()
assert xof[:32].hex()=='483366601360a8771c6863080cc4114d8db44530f8f1e1ee4f94ea37e78b5739'
r,(a,v)=ct_values()
b=sha256(b'\x00B').digest()
u=sha256(b'\x01'+a+b).digest()
assert sha256(b'\x01'+u+v).digest()==r
assert sha256(b'\x01'+sha256(b'\x01'+b+a).digest()+v).digest()!=r
assert r.hex() in (root/'hashes.zh.html').read_text()
def hashes():return {p.name:sha256(p.read_bytes()).hexdigest() for p in root.glob('*.html')}
before=hashes()
subprocess.run(['python3','-B','build.py'],cwd=root,check=True)
assert before==hashes()
print('PASS 28-page graph, unique IDs, SHA-256 padding, SHA3/SHAKE vectors and 200-byte output, ordered Merkle path, deterministic build')

# Do not publish private discussion references or figure attribution banners.
for page in Path(__file__).parent.glob("*.html"):
    assert not any(term in page.read_text() for term in ("ChatGPT", "对话原图", "原对话", "保留对话")), page
