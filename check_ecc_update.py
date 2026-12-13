"""Verify finite-field teaching arithmetic, named curve widths and page anchors."""
from pathlib import Path
from ecc_content import fold, toy_points
from ecc_reference import CURVES, slug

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
assert multiples[2:4]==[(6,3),(10,6)] and multiples[7]==(0,6)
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
    for anchor in ('ecc-basics','ecc-parameters','p521','ecc-models','ecc-curve-table','viz-ecc-direction','viz-ecc-toy','viz-ecc-p-n','viz-p521-fold'):
        assert body.count(f'id="{anchor}"')==1
        if anchor not in ('viz-ecc-direction','viz-p521-fold'):
            assert (f'aria-labelledby="{anchor}-title"' if anchor.startswith('viz-') else f'href="#{anchor}"') in body
    assert all(text in body for text in ('2⁵²¹−1','67 / 133','edwards25519','4a³+27b²','FIPS 186-5'))
    for row in CURVES:
        anchor=slug(row['name']); values=f'{anchor}-values'
        assert body.count(f'id="{anchor}"')==1 and body.count(f'id="{values}"')==1 and f'href="#{values}"' in body
print('PASS: 18 affine points, order 19, Mersenne reduction and SEC 1 sizes; both ECC pages')


def base_order(row):
    v={k:(x if isinstance(x,int) else int(x,16)) for k,x in row['values'].items()}
    p,x,y,n,h=[v[k] for k in ('p','Gx','Gy','n','h')]
    assert 0<=x<p and 0<=y<p and abs(h*n-(p+1))**2<=4*p
    model=row['model']
    if model=='E':
        a,d=v['a'],v['d']
        assert (a*x*x+y*y-1-d*x*x*y*y)%p==0
        identity=(0,1)
        def plus(S,T):
            u,v=S;U,V=T
            s=d*u*U*v*V%p
            return ((u*V+v*U)*pow(1+s,-1,p)%p,(v*V-a*u*U)*pow(1-s,-1,p)%p)
    else:
        if model=='M':
            A=v['A'];assert v['B']==1
            assert (y*y-x**3-A*x*x-x)%p==0
            inv3=pow(3,-1,p)
            x=(x+A*inv3)%p
            a=(1-A*A*inv3)%p
            b=(2*A**3*pow(27,-1,p)-A*inv3)%p
        else:
            a,b=v['a'],v['b']
        assert (y*y-x**3-a*x-b)%p==0 and (4*a**3+27*b*b)%p!=0
        identity=None
        def plus(S,T):
            if S is None:return T
            if T is None:return S
            u,v=S;U,V=T
            if u==U and (v+V)%p==0:return None
            lam=((3*u*u+a)*pow(2*v,-1,p) if S==T else (V-v)*pow(U-u,-1,p))%p
            nx=(lam*lam-u-U)%p
            return nx,(lam*(u-nx)-v)%p
    total=identity; point=(x,y)
    assert point!=identity
    for k in bin(n)[2:]:
        total=plus(total,total)
        if k=='1':total=plus(total,point)
    assert total==identity,row['name']
    return p.bit_length(),n.bit_length(),h

assert len(CURVES)==12
assert [base_order(c) for c in CURVES]==[
    (192,192,1),(224,224,1),(256,256,1),(384,384,1),(521,521,1),(256,256,1),(256,256,1),(512,512,1),
    (255,253,8),(448,446,4),(255,253,8),(448,446,4)]
print('PASS: all 12 full base-point coordinates on their curve, [n]G=O, bit widths, cofactors and bilingual table anchors')
