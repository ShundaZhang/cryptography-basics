"""Prime-field curve parameters and models, with a finite-field teaching example."""
from diagram_core import arrow, flow, frame, node
from ecc_reference import EXTRA_SOURCES

NIST='https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-186.pdf'
ECC_SOURCES={
 'ecc-domain':('NIST SP 800-186: Elliptic curve domain parameters','NIST SP 800-186：椭圆曲线域参数',NIST,'NIST / DOMAIN PARAMETERS'),
 'ecc-sec1':('SEC 1 v2.0: ECC and point encoding','SEC 1 v2.0：椭圆曲线与点编码','https://www.secg.org/sec1-v2.pdf','SEC 1 / ENCODING'),
 'ecc-dss':('FIPS 186-5: ECDSA and EdDSA','FIPS 186-5：ECDSA 和 EdDSA','https://csrc.nist.gov/pubs/fips/186-5/final','NIST / DIGITAL SIGNATURES'),
 'ecc-brainpool':('RFC 5639: Brainpool curves','RFC 5639：Brainpool 曲线','https://www.rfc-editor.org/rfc/rfc5639.html#section-3.7','INFORMATIONAL RFC'),
}
ECC_SOURCES.update(EXTRA_SOURCES)

def toy_points():
    return [(x,y) for x in range(17) for y in range(17) if (y*y-x**3-2*x-2)%17==0]

def fold(x, k):
    """Fold modulo 2^k−1 using its binary representation (nonnegative toy input)."""
    prime=(1<<k)-1
    while x>prime:
        x=(x>>k)+(x&prime)
    return 0 if x==prime else x

def toy_diagram(lang,t):
    art='<svg viewBox="0 0 250 240" width="250" height="240" style="display:block;max-width:100%;height:auto;margin:0 auto" aria-hidden="true">'
    for i in range(17):
        pos=28+i*11
        art+=f'<path d="M{pos} 23V199 M28 {23+i*11}H204" stroke="#d0dedf" stroke-width="1" />'
    for x,y in toy_points():
        tone='#c56222' if (x,y)==(5,1) else '#206675'
        art+=f'<circle cx="{28+11*x}" cy="{199-11*y}" r="3" fill="{tone}"/>'
    art+='<g font-size="10" fill="#29424c"><text x="24" y="215">0</text><text x="197" y="215">16</text><text x="9" y="27">16</text><text x="221" y="199">x</text><text x="27" y="14">y</text></g></svg>'
    return frame(lang,'viz-ecc-toy',t('A finite-field curve is a set of points, not a drawn oval','有限域曲线是一组点，不是一条椭圆线'),art,
        t('For y² = x³+2x+2 over F₁₇, these are all 18 affine points. Including the identity O gives 19 group elements. Orange marks G=(5,1); O has no affine coordinates and is not plotted.',
          '对 F₁₇ 上的 y² = x³+2x+2，这里画出全部 18 个普通点；加上单位元 O 一共 19 个。橙色是 G=(5,1)；O 没有仿射坐标，图里不画。'),NIST,'SP 800-186 · §3')

def add_ecc(lang,add,p,math,table):
    t=lambda en,zh:zh if lang=='zh' else en
    basics=p(t('ECC starts with a group of points satisfying an equation. The usual short Weierstrass model over a prime field p > 3 has points (x,y) with y²=x³+ax+b mod p, plus O, the identity. The curve must be nonsingular. The addition rule maps two points back to a point on the same curve; this is not coordinate-wise addition.',
                'ECC 从一组满足方程的点出发。在 p > 3 的素数域，常见的短 Weierstrass 形式是 y²=x³+ax+b (mod p)，再加上作为单位元的无穷远点 O；曲线必须无奇点。点加会得到同一曲线上的点，但不是分别相加 x、y 坐标。'))
    basics+=table([t('Operation','操作'),t('How to read it','怎样理解'),t('On this toy curve','在本页玩具曲线上的例子')],[
        (t('Identity and inverse','单位元与逆元'),t('O+P=P; negate y modulo p to get −P.','O+P=P；将纵坐标取反并模 p，得到 −P。'),'G=(5,1), −G=(5,16), G+(−G)=O'),
        (t('Point doubling','倍点'),t('Add a point to itself using the tangent slope.','用切线的斜率把一个点与自身相加。'),'[2]G=(6,3)'),
        (t('Point addition','点加'),t('For distinct x coordinates use the secant slope.','横坐标不同时，用连接两点的直线斜率。'),'G+[2]G=(10,6)'),
        (t('Scalar multiplication','标量乘法'),t('[d]G is repeated point addition, not multiplication of x and y by d.','[d]G 是重复点加，不是把 x 与 y 分别乘 d。'),'[7]G=[4]G+[2]G+G=(0,6)')])
    basics+=math('For G=(5,1), p=17, a=2:\nλ = (3·5²+2)·(2·1)⁻¹ ≡ 13 (mod 17)\nx([2]G) ≡ λ²−2·5 ≡ 6\ny([2]G) ≡ λ(5−6)−1 ≡ 3')
    basics+=p(t('The inverse here is modular: 2⁻¹=9 mod 17. For distinct x coordinates replace the slope by (y₂−y₁)·(x₂−x₁)⁻¹. Opposite points instead add to O, including doubling when y=0. The worked example is mathematical, not an implementation recipe.',
                '这里求的是模逆，例如模 17 下 2⁻¹=9。若两点的横坐标不同，斜率换成 (y₂−y₁)·(x₂−x₁)⁻¹。若两点互为逆元，则相加为 O；y=0 的点倍点也是这种情况。这里只用于手算，不是实现代码。'))
    basics+=frame(lang,'viz-ecc-direction',t('The forward operation is easy; the reverse is ECDLP','正向好算，反向是椭圆曲线离散对数'),
        flow([node(t('Private scalar d','私钥标量 d'),t('Choose a valid scalar for the scheme','按方案选取有效标量')),arrow(t('compute','计算')),
              node('Q=[d]G',t('Public point from scalar multiplication','标量乘法得到公钥点'),'accent'),arrow(t('reverse?','反推？')),
              node(t('Given G and Q, recover d','给 G 与 Q，求 d'),t('Easy to try on the tiny example; designed to be hard in real groups.','玩具群可以试出来，真实组需要让反向问题足够难。'))]),
        t('The security problem is the elliptic-curve discrete logarithm problem. These group operations are shared by many schemes; the equation alone does not define key encoding, key agreement or signature verification.',
          '反向问题叫椭圆曲线离散对数。很多方案共用这类点运算，但曲线方程本身并未规定密钥如何编码、如何协商或如何验签。'),NIST,'SP 800-186 · §3')
    add('ecc-basics',t('What is ECC? Start at points and scalar multiplication','什么是 ECC？从点、点加与标量乘法开始'),
        t('Use one small curve for the definitions and the calculation.','用同一条小曲线理解定义和计算。'),basics,['ecc-domain','ecc-sec1'])
    body=p(t('For a short Weierstrass curve over a prime field, read (p, a, b, G, n, h) as two layers. p defines the field; a and b define the equation. G is a base point, n is its order, and h tells how many times that subgroup fits into the whole group.',
             '读素数域短 Weierstrass 曲线的 (p, a, b, G, n, h)，可以分成两层：p 定义坐标域，a、b 定义方程；G 是基点，n 是基点的阶，h 是整个群大小与子群阶的比。'))
    body+=math('y² ≡ x³ + ax + b (mod p)\nord(G) = n:  [n]G = O,   #(E(Fₚ)) = h·n')
    body+=toy_diagram(lang,t)
    body+=p(t('In the example the coordinates wrap at 17, but [18]G=(5,16), [19]G=O and [20]G=G. For the standard prime-order base points discussed here a private scalar is in 1…n−1. Hasse bounds the whole curve size near p+1, not the subgroup size directly: |#E(Fₚ)−(p+1)| ≤ 2√p. With h=1, n is close to p but generally not equal.',
             '小例子里坐标模 17 约减，但 [18]G=(5,16)、[19]G=O、[20]G=G。对这里讨论的标准素数阶基点，私钥标量在 1…n−1。Hasse 界说的是整条曲线的点数接近 p+1，不直接约束子群：|#E(Fₚ)−(p+1)| ≤ 2√p。h=1 时 n 接近 p，但通常并不相等。'))
    stripe=flow([node('R = [k]G',t('Point addition and doubling use mod p','点加与倍点用模 p'),'accent'),arrow(t('take x(R)','取 x(R)')),
        node('r = x(R) mod n',t('Convert a coordinate to a scalar','把坐标约减成标量')),arrow(),
        node('s = k⁻¹(z + r·d) mod n',t('Inversion and arithmetic in the scalar field','标量模逆、模加和模乘'),'accent')])
    body+=frame(lang,'viz-ecc-p-n',t('An ECDSA signature crosses from mod p to mod n','一份 ECDSA 签名如何从模 p 走到模 n'),stripe,
        t('Here d is the private scalar, k a per-message scalar and z the specified hash-to-integer value. This is only the arithmetic skeleton; the standard defines nonce generation, exclusions and encoding.',
          'd 是私钥标量，k 是每条消息的标量，z 按规范由摘要换算。这里只画运算骨架；生成 k、异常值和编码以规范为准。'),ECC_SOURCES['ecc-dss'][2],'FIPS 186-5')
    add('ecc-parameters',t('Elliptic curves: two moduli, two jobs','椭圆曲线：模 p 与模 n 各管什么'),
        t('A coordinate wraps in the field; a scalar wraps at the period of the base point.','坐标在有限域里取模，标量按基点的周期取模。'),body,['ecc-domain','ecc-dss'])
    body=p(t('P-521 (secp521r1) has a 521-bit field prime p=2⁵²¹−1. The name denotes the field width, not the signature size or the security level. A 512-bit prime field is perfectly possible (RFC 5639’s brainpoolP512r1 is an example); what is impossible is using the specific 2⁵¹²−1 as a prime, since it factors into (2²⁵⁶−1)(2²⁵⁶+1).',
             'P-521（secp521r1）的域模数 p=2⁵²¹−1，恰好是 521 位。名称指域位宽，不是签名长度，也不是安全强度。512 位素数域完全可以构造，RFC 5639 的 brainpoolP512r1 就是例子；不能直接选 2⁵¹²−1，因为它等于 (2²⁵⁶−1)(2²⁵⁶+1)，不是素数。'))
    body+=frame(lang,'viz-p521-fold',t('A Mersenne prime lets the high half fold into the low half','梅森素数让高位可以折回低位'),
        flow([node('x = Hi·2⁵²¹ + Lo',t('Split the product at bit 521','把乘积在 521 位处拆开')),arrow(),node('2⁵²¹ ≡ 1 (mod p)',t('Replace the power of two by one','把高位的权重换成 1'),'accent'),arrow(),node('x mod p = (Hi+Lo) mod p',t('Reduce the smaller sum','对较小的和作最终约减'))]),
        t('Try the same idea at p=31: 123 = 3·32+27, so its remainder is 30. This shortcut uses the shape of p, not just its width. P-521’s order n is a different prime and does not have this Mersenne form.',
          '用 p=31 手算同样的过程：123=3·32+27，余数是 30。这个技巧依赖 p 的具体形状，不只是位宽；P-521 的基点阶 n 是另一素数，不能套用同样的梅森约减。'),NIST+'#page=65','SP 800-186 · Appendix G')
    body+=p(t('P-256 follows the same naming convention: its field prime is 2²⁵⁶−2²²⁴+2¹⁹²+2⁹⁶−1. This sparse form also supports fast reduction, but by a different identity from the single fold used for P-521.',
            'P-256 的命名同理：域素数为 2²⁵⁶−2²²⁴+2¹⁹²+2⁹⁶−1；这种稀疏形式也有利于快速约减，但用的不是 P-521 的单项折叠恒等式。'))
    body+=table([t('Curve','曲线'),t('Field bits / order bits','p 位数／n 位数'),t('Fixed scalar (B)','定长私钥标量 (B)'),t('SEC 1 compressed / uncompressed (B)','SEC 1 压缩／非压缩公钥 (B)'),t('NIST classical strength','NIST 经典强度')],[
        ('P-256','256 / 256','32','33 / 65','128 bit'),
        ('P-384','384 / 384','48','49 / 97','192 bit'),
        ('P-521','521 / 521','66','67 / 133','256 bit')])
    body+=p(t('Each P-521 coordinate fits in 66 bytes, seven bits of which are unused in the high byte. A compressed SEC 1 point adds a prefix to x; an uncompressed point adds a prefix to x and y. These are raw sizes, not PEM/DER container or signature sizes. 256 bits is NIST’s classical strength category for this curve, not post-quantum protection.',
             'P-521 的每个坐标使用 66 字节，首字节的高 7 位不使用。SEC 1 压缩点是前缀加 x，非压缩点是前缀加 x 和 y。这里是裸编码长度，不是 PEM／DER 容器或签名的大小。256 位是 NIST 给这条曲线的经典强度，不代表抗量子。'))
    add('p521',t('Why P-521, not P-512?','为什么叫 P-521，而不是 P-512？'),
        t('521 describes the field; 66 bytes describes a raw scalar encoding; 256 bits describes a strength class.','521 是域位宽，66 字节是裸标量编码长度，256 位是安全强度档位。'),body,['ecc-domain','ecc-sec1','ecc-brainpool'])
    body=table([t('Model','曲线形式'),t('Equation over a prime field','素数域上的方程'),t('Examples and use','例子与用途')],[
        ('Short Weierstrass','y² = x³ + ax + b',t('P-256, P-384, P-521; secp256k1 is a different curve with a=0, b=7.','P-256、P-384、P-521；secp256k1 是另一条曲线，a=0、b=7。')),
        ('Montgomery','By² = x³ + Ax² + x',t('Curve25519 underlies X25519 key agreement; the ladder computes with the u-coordinate.','Curve25519 用于 X25519 密钥协商；梯形算法只跟踪 u 坐标。')),
        ('Twisted Edwards','ax² + y² = 1 + dx²y²',t('edwards25519 underlies Ed25519 signatures; complete addition formulas are available for these parameters.','edwards25519 用于 Ed25519 签名，这组参数可使用完备点加公式。'))])
    body+=p(t('“Short” comes from simplifying the general Weierstrass equation in characteristic other than 2 or 3; it means fewer terms, not a shorter key. Non-singularity requires 4a³+27b²≠0 mod p. Efficient formulas help implementations but do not automatically make code constant-time.',
             '在特征非 2、3 的域上，一般 Weierstrass 方程可化成项更少的短形式；「短」不指密钥长度。还须满足 4a³+27b²≠0 (mod p)，排除奇点。高效公式有利于实现，但不自动保证恒定时间。'),
        t('Curve25519 and edwards25519 are related models over p=2²⁵⁵−19. X25519 and Ed25519 are different algorithms with different encodings and key handling; do not swap them because both contain “25519”. Not every curve has every form over the same field: Montgomery form has the nontrivial two-torsion point (0,0), while P-256 has odd prime group order.',
          'Curve25519 与 edwards25519 是同一素数域 p=2²⁵⁵−19 上彼此相关的表示。X25519 和 Ed25519 分别用于协商和签名，编码和密钥处理不同，不能因都有「25519」就互换。不是每条曲线都能在原域上换成每种形式：Montgomery 形式有阶为 2 的非平凡点 (0,0)，而 P-256 的整群阶是奇素数。'))
    body+=p(t('The curve parameters and signature scheme are also standardized separately: SP 800-186 specifies Edwards25519, while FIPS 186-5 specifies EdDSA. RFC 7748 specifies X25519; that is not a signature profile.',
            '曲线参数和签名算法也由不同文档规范：SP 800-186 给出 Edwards25519 参数，FIPS 186-5 规范 EdDSA；RFC 7748 的 X25519 则是密钥协商函数，不是签名规范。'))
    add('ecc-models',t('Weierstrass, Montgomery and Edwards are curve models','Weierstrass、Montgomery、Edwards 是曲线形式'),
        t('Separate the field, the equation, and the algorithm that uses the curve.','把所用的域、曲线方程、用曲线的算法分开。'),body,['ecc-domain','ecc-dss','x25519','eddsa'])
