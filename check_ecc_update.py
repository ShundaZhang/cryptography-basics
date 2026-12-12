"""Verify finite-field teaching arithmetic, named curve widths and page anchors."""
from pathlib import Path
from ecc_content import fold, toy_points

root=Path(__file__).resolve().parent
points=toy_points()
assert len(points)==18 and (5,1) in points and (5,16) in points

def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    x,y=P; X,Y=Q
    if x==X and (y+Y)%17==0: return None
    slope=((3*x*x+2)*pow(2*y,-1,17) if P==Q else (Y-y)*pow(X-x,-1,17))%17
    nx=(slope*slope-x-X)%17
    return nx,(slope*(x-nx)-y)%17

multiples=[None]
for i in range(20):
    multiples.append(add(multiples[-1],(5,1)))
assert set(multiples[:19])=={None,*points}
assert multiples[18:21]==[(5,16),None,(5,1)]
assert ((1<<256)-1)*((1<<256)+1)==(1<<512)-1
for k in (5,521):
    p=(1<<k)-1
    for x in [0,p-1,p,p+1,123,2*p-1,p*p-1,p*p,(p-1)**2]:
        assert fold(x,k)==x%p
n=521
assert ((n+7)//8,1+(n+7)//8,1+2*((n+7)//8))==(66,67,133)
for suffix in ('','.zh'):
    body=(root/f'public-key{suffix}.html').read_text()
    for anchor in ('ecc-parameters','p521','ecc-models','viz-ecc-toy','viz-ecc-p-n','viz-p521-fold'):
        assert body.count(f'id="{anchor}"')==1
        assert (f'aria-labelledby="{anchor}-title"' if anchor.startswith('viz-') else f'href="#{anchor}"') in body
    assert all(text in body for text in ('2⁵²¹−1','67 / 133','edwards25519','4a³+27b²','FIPS 186-5'))
print('PASS: 18 affine points, order 19, Mersenne reduction and SEC 1 sizes; both ECC pages')
