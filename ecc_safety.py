"""Bilingual lesson: curve evidence, small point counts, and protocol selection."""
from hashlib import sha256
from html import escape
from math import sqrt
from pathlib import Path

from diagram_core import arrow, flow, frame, node

ROOT=Path(__file__).resolve().parent
SEC1='https://www.secg.org/sec1-v2.pdf'
RFC7748='https://www.rfc-editor.org/rfc/rfc7748.html#appendix-A'
SOURCES={
 'ecc-rfc7748-a':('RFC 7748 Appendix A: generating curves','RFC 7748 附录 A：曲线生成',RFC7748,'RFC / DESIGN RULES'),
 'ecc-safecurves':('Bernstein & Lange: SafeCurves criteria','Bernstein 与 Lange：SafeCurves 评估准则','https://cr.yp.to/papers/safecurves-20240809.pdf','RESEARCH CRITERIA, NOT A STANDARD'),
 'ecc-rigidity':('SafeCurves: parameter rigidity','SafeCurves：参数生成刚性','https://safecurves.cr.yp.to/rigid.html','RESEARCH CRITERION'),
 'ecc-point-count':('SageMath: elliptic-curve point counting','SageMath：椭圆曲线点计数','https://sagemath.gitlab.io/documentation/html/en/thematic_tutorials/explicit_methods_in_number_theory/elliptic_curves.html','COMPUTER ALGEBRA DOCUMENTATION'),
 'ecc-twin-study':('David Leon Gil: elliptic twins (2015)','David Leon Gil：椭圆孪生曲线（2015）','https://arxiv.org/abs/1506.07269','NUMERICAL EXPERIMENT, NOT A SECURITY AUDIT'),
 'ecc-koblitz':('Zywina: a refinement of Koblitz’s conjecture','Zywina：Koblitz 猜想的修正','https://arxiv.org/abs/0909.5280','RESEARCH / CONDITIONAL ASYMPTOTIC'),
 'ecc-galbraith':('Galbraith: elliptic curves over finite fields','Galbraith：有限域上的椭圆曲线','https://www.math.auckland.ac.nz/~sgal018/crypto-book/main.pdf#page=172','TEXTBOOK / CHAPTER 9'),
 'ecc-tls-validation':('RFC 8446: TLS 1.3 ECDH validation','RFC 8446：TLS 1.3 ECDH 校验','https://www.rfc-editor.org/rfc/rfc8446.html#section-7.4.2','STANDARDS TRACK / TLS 1.3'),
}

def count_rows(p,a,b):
    """Exhaustive affine point buckets for toy-sized fields only."""
    if not 3<p<=97:
        raise ValueError('toy field only')
    return [(x,(x**3+a*x+b)%p,tuple(y for y in range(p) if (y*y-x**3-a*x-b)%p==0)) for x in range(p)]

def singular(a,b,p):
    return (4*a**3+27*b*b)%p==0

def real_plot(a,b,singular_case):
    """Real-valued shapes as illustrations; not a finite-field point plot."""
    def xy(x,y):return (100+x*32,66-y*17)
    s='<svg viewBox="0 0 200 132" width="200" height="132" class="ecc-shape" aria-hidden="true"><path d="M15 66H185 M100 8V124" fill="none" stroke="#a8b6ba"/>'
    start=-1 if singular_case else -.6823278038
    for sign in (-1,1):
        coords=[]
        for i in range(71):
            x=start+(2.05-start)*i/70
            if singular_case and i==23:x=0
            y=sign*sqrt(max(0,x**3+a*x*x+b)) if singular_case else sign*sqrt(max(0,x**3+a*x+b))
            cx,cy=xy(x,y)
            coords.append(f'{cx:.2f},{cy:.2f}')
        s+='<polyline points="'+' '.join(coords)+'" fill="none" stroke="'+('#a14c22' if singular_case else '#19756c')+'" stroke-width="2"/>'
    if singular_case:s+='<circle cx="100" cy="66" r="4" fill="#a14c22"/>'
    return s+'</svg>'

def add_selection(lang,add,p,math,table,source_registry):
    t=lambda en,zh:zh if lang=='zh' else en
    key='ecc-security'
    def h(ident,en,zh):
        return f'<h3 id="{ident}">{t(en,zh)}</h3>'
    def fig(ident,en,zh,art,caption,ref):
        s=source_registry[ref]
        return frame(lang,ident,t(en,zh),art,escape(caption),s[2],escape(s[1 if lang=='zh' else 0]))
    def pair(*items):
        return '<div class="viz-two">'+''.join(items)+'</div>'
    def jump(anchor,en,zh):
        return f'<a href="#{anchor}">{t(en,zh)}</a>'

    body=p(t('Selecting a curve for a protocol is not the same as inventing one. For production, start with a named group specified by the protocol and a maintained implementation. The research question is different: how do we reject weak candidates and justify the exact domain parameters (p,a,b,G,n,h)?',
             '给协议选曲线，不等于自己设计一条曲线。工程上先选协议认可的命名群与持续维护的实现；研究上才问：怎样排除弱候选、怎样论证这组域参数 (p,a,b,G,n,h)？'))
    cards=[('ecc-screen-workflow','Search workflow','筛选流程'),('ecc-count-group','Point count and order','点计数与阶'),
           ('ecc-screen-structure','Structural checks','特殊结构筛查'),('ecc-twist-input','Twist and inputs','扭曲曲线与输入'),
           ('ecc-search-scale','How many candidates?','候选有多少？'),('ecc-pick-named','Choose a named group','工程上怎么选？')]
    body+='<nav class="jump-links" aria-label="'+t('Curve selection topics','曲线选择小节')+'">'+' '.join(jump(*x) for x in cards)+'</nav>'
    body+=h(*cards[0])
    body+=fig('viz-ecc-search','From field choice to a reviewed candidate','从选域到得到可评审的候选',
        flow([
           node(t('1 · Choose a field and rules','1 · 先定坐标域与规则'),t('Security target, prime p, curve model and deterministic search order','目标强度、素数 p、曲线形式、候选顺序')),
           arrow(),node(t('2 · Count and screen','2 · 数点并筛查'),t('Reject singular equations, count N, check n and h, trace, transfers and twist','排除奇点、求 N、核对 n 与 h、迹、转移及扭曲曲线')),
           arrow(),node(t('3 · Fix the base point and review','3 · 确定基点并评审'),t('Prove its order, publish generation evidence, then review encoding and implementation','证明 G 的阶、公开生成依据，再审查编码和实现'),'protected')]),
        t('A failed mathematical check discards the candidate. Passing the checklist does not prove there are no unknown weaknesses.',
          '数学筛查不通过就丢弃；通过全部筛查也不证明不存在未知弱点。'),'ecc-rfc7748-a')
    body+=p(t('An efficient prime helps coordinate arithmetic, not the abstract hardness of a prime-order subgroup. Compare P-256 and curveSM2 (different 256-bit sparse primes), Curve25519 (2²⁵⁵−19), secp256k1 (2²⁵⁶−2³²−977) and P-521 (2⁵²¹−1) in the full parameter table. In research one might fix a=−3 and enumerate b; that is a search choice, not a universal security requirement.',
             '形状特殊的素数便于坐标模约减，不会自动提高素数阶子群的离散对数难度。P-256 与 curveSM2 是两个不同的 256 位稀疏素数，Curve25519 用 2²⁵⁵−19，secp256k1 用 2²⁵⁶−2³²−977，P-521 用 2⁵²¹−1，完整值见参数表。研究时可以固定 a=−3 搜索 b；这只是选参路线，并非所有安全曲线都须如此。')
         +' '+jump('ecc-curve-table','Compare the actual constants →','对照实际参数 →'))
    shape=pair(
      node(t('Smooth over the reals','实数域中无奇点'), 'y²=x³+x+1 · 4a³+27b²=31'+real_plot(1,1,False),'protected'),
      node(t('A node at (0,0)','在 (0,0) 处相交'), 'y²=x³+x²'+real_plot(1,0,True),'outside'))
    body+=fig('viz-ecc-discriminant','Why the equation must be nonsingular','曲线不是有个方程就够了',shape,
        t('Shapes over the reals are only illustrations. Over Fₚ with p>3, check 4a³+27b² ≠ 0 mod p for a short Weierstrass equation. Even the left equation is singular at p=31.',
          '实数域的形状只是示意。短 Weierstrass 方程在 p>3 时必须满足 4a³+27b² ≠ 0 (mod p)。左式在 p=31 也会变成奇异方程。'),'ecc-sec1')

    body+=h(*cards[1])
    body+=p(t('Count the whole group, then identify its large prime-order subgroup. For each x over a tiny field, evaluate f(x) and count roots of y²=f(x): 2 for a nonzero square, 1 for zero, and 0 for a nonsquare. Add the point at infinity once. A count of 19 is not a security result; it only makes the example easy to verify.',
             '先数完整点群，再确认其中的大素数阶子群。玩具域里逐个代入 x，算 f(x)，再数 y²=f(x) 的解：非零平方剩余有 2 个，零有 1 个，非平方剩余有 0 个。最后加上一个无穷远点。这里数出 19 只为便于复核，不代表安全。'))
    rows=count_rows(17,2,2)
    body+='''
    <div class="ecc-order-tiles">
      <div><strong>p = 17</strong><small>{field}</small></div>
      <div><strong>N = 19</strong><small>{order}</small></div>
      <div><strong>n = 19, h = 1</strong><small>{subgroup}</small></div>
    </div>'''.format(field=t('Coordinate field','坐标域'),order=t('18 affine points + O','18 个仿射点＋O'),subgroup=t('The chosen subgroup is the whole group','所选子群就是整个点群'))
    body+=('<details class="ecc-count-rows"><summary>'+t('Expand: all 17 x values for y²=x³+2x+2 mod 17','展开验算：y²=x³+2x+2 (mod 17) 的 17 个 x')+'</summary>'+
      table(['x','f(x) mod 17',t('Allowed y','可用 y'),t('Number of points','点数')],[(str(x),str(v),', '.join(map(str,ys)) or '—',str(len(ys))) for x,v,ys in rows])+'</details>')
    body+=math('N = 1 + Σₓ #{ y ∈ Fₚ : y²=f(x) } = p+1−t\n|t| ≤ 2√p      Hasse bound\np=17, N=19: t=−1')
    body+=p(t('Hasse narrows the interval, not the exact count. At real field sizes, Schoof computes the Frobenius trace t modulo several small primes and reconstructs it with the Chinese remainder theorem once the combined modulus exceeds the interval width. SEA (Schoof–Elkies–Atkin) speeds up general point counting; SageMath and PARI/GP document practical implementations. CM-based construction works in the other direction, starting from order/discriminant constraints; its outputs still need review.',
             'Hasse 定理缩小范围，但不直接给出点数。实际域上，Schoof 先算若干小素数下 Frobenius 迹 t 的剩余，合并模数超过区间宽度后，用中国剩余定理唯一还原 t。SEA（Schoof–Elkies–Atkin）加速了通用点计数，SageMath 和 PARI/GP 有相关实现。CM 构造则反过来从群阶与判别式条件出发造曲线，得到候选后照样要审查。'))
    body+=fig('viz-ecc-return','The base point is the step; the identity is the start','基点是一步，单位元是起点',
        flow([node('O = [0]G',t('Identity','单位元')),arrow('+G', 'right'),node('G, [2]G, …',t('Distinct points before the first return','第一次回到单位元前，各点互不相同')),arrow(),node('[18]G = −G',t('One step remains','还差一步')),arrow('+G','right'),node('[19]G = O',t('[20]G = G','[20]G 又回到 G'),'protected')]),
        t('Order is the smallest positive return time. Reducing the scalar modulo its period n keeps the point unchanged; it is unrelated to reducing x or y modulo p.',
          '阶是最小正返回周期。标量模 n 不改变表示的点；与坐标模 p 是两回事。'),'ecc-sec1')
    body+=p(t('If n is prime, G belongs to the curve, G≠O and [n]G=O, then the order of G is exactly n. When N=hn and gcd(h,n)=1, a research generator can choose a point P and project with [h]P, discarding O and checking the result. The map d mod n ↦ [d]G is an isomorphism onto ⟨G⟩, but computing the inverse map is the ECDLP. P and −P are not the identity. The identity is at infinity in Weierstrass/Montgomery coordinates and is (0,1) in twisted Edwards coordinates.',
             '若 n 是素数，G 在曲线上且 G≠O、[n]G=O，就能断定 G 的阶恰好为 n。若 N=hn 且 h 与 n 互素，研究时可取曲线点 P，计算 [h]P 投到子群，排除 O 并核对结果。从整数模 n 到 ⟨G⟩ 的 d↦[d]G 是同构，反算 d 却是 ECDLP。P 的逆元 −P 不是单位元：Weierstrass／Montgomery 形式的单位元在无穷远处，扭曲 Edwards 形式则是 (0,1)。'))
    body+=table([t('Toy group shape','群阶结构示意'),t('Generic classical interpretation','经典通用攻击量级怎么看')],[
       (t('N=n, n a prime near 2²⁵⁶','N=n，n 是接近 2²⁵⁶ 的素数'),t('h=1; no smaller subgroup to use in the curve group; Pollard rho is on the order of √n group operations.','h=1，曲线群中没有非平凡真子群；在这个阶上 Pollard ρ 约需 √n 次群运算。')),
       ('N = 8n, n ≈ 2²⁵²',t('The large subgroup can still be suitable (roughly 2¹²⁶ generic operations); follow the protocol’s cofactor and input rules.','大子群仍可用（通用量级约 2¹²⁶）；须遵守协议的余因子与输入处理规则。')),
       (t('N composed of many small prime powers','N 由多个小素数幂组成'),t('Pohlig–Hellman decomposes a discrete log into smaller order problems. Bit length of N alone is not a strength measure.','Pohlig–Hellman 将离散对数分解到各素数幂阶；N 位宽大不等于安全。'))])
    body+=p(t('The scalar domain 1…n−1 describes ordinary prime-order Weierstrass keys, not the wire format of every algorithm. Ed25519 expands a seed; X25519 decodes and clamps a scalar as specified. Do not replace either rule with a generic reduction mod n.',
             '1…n−1 是常见素数阶 Weierstrass 方案的有效私钥标量范围，不是所有算法的密钥字节格式。Ed25519 展开种子，X25519 按规范解码并修整标量位，不能自行用模 n 代替。'))

    body+=h(*cards[2])
    body+=table([t('Check','检查项'),t('What to check and why','检查什么，为什么')],[
       (t('Trace and anomalies','迹与反常曲线'),t('Reject N=p, equivalently t=1: special p-adic reductions make ECDLP easy even when n is a large prime. RFC 7748’s general-purpose generation rules also reject t=0.','排除 N=p，即 t=1：即使 n 是大素数，仍存在高效的特殊归约。RFC 7748 的通用曲线生成准则还排除 t=0。')),
       (t('Embedding degree','嵌入度'),t('For prime n distinct from p, k=ordₙ(p) is the first positive k with pᵏ≡1 mod n. Pairings allow MOV/Frey–Rück-style transfers to the multiplicative group of Fₚᵏ. Small k may make the resulting field DLP too easy. RFC 7748 and Brainpool use k>(n−1)/100 as a conservative screen, not a universal minimum. Pairing-friendly curves deliberately choose smaller k and size both groups for their own threat model.','对不等于 p 的素数 n，k=ordₙ(p) 是使 pᵏ≡1 (mod n) 成立的最小正整数。MOV／Frey–Rück 一类配对转移可将问题带到 Fₚᵏ 的乘法群；k 太小，转移后的有限域离散对数可能容易。RFC 7748 与 Brainpool 用 k>(n−1)/100 作保守筛查，并非所有曲线的统一下界。配对友好曲线刻意选较小 k，并按自己的威胁模型同时定好两边的大小。')),
       (t('CM field discriminant','复乘域判别式'),t('For an ordinary curve, start with Δπ=t²−4p. Use the fundamental discriminant of Q(√Δπ), not the singularity check 4a³+27b² and not the unreduced Δπ. RFC 7748 and SafeCurves apply |D|>2¹⁰⁰; Brainpool instead sets a class-number condition. secp256k1 has CM field discriminant −3, which by itself is not a break.','对普通曲线，从 Δπ=t²−4p 得到二次域 Q(√Δπ)，取其基本判别式；它既不是非奇异检查用的 4a³+27b²，也不等于未经约化的 Δπ。RFC 7748 和 SafeCurves 采用 |D|>2¹⁰⁰；Brainpool 用的是类数条件。secp256k1 的复乘域判别式为 −3，仅凭这一点不能说它已被攻破。'))])
    body+=p(t('For example in our ordinary toy curve, t²−4p=−67, already a fundamental discriminant. Passing a test designed to avoid a specific known weakness is not proof of ECDLP hardness. A mandatory condition for one profile should be read in the scope of that profile.',
             '例如本页玩具曲线的 t²−4p=−67，恰好已是基本判别式。满足一项排除已知弱点的条件，不等于证明 ECDLP 困难；某个配置里的强制条件要按其适用范围理解。'))

    body+=h(*cards[3])
    art='assets/lesson-figures/ecc-twist-branch.svg'
    href=art+'?v='+sha256((ROOT/art).read_bytes()).hexdigest()[:12]
    fork=f'<div class="ecc-twist-fork"><strong>Fₚ</strong><img src="{href}" alt="" width="320" height="32" loading="lazy"></div>'
    body+=fig('viz-ecc-twist','A curve and its quadratic twist share a field','同一个有限域，原曲线与二次扭曲曲线',
       fork+pair(
          node('E · N=p+1−t=hn',t('Main curve: use the chosen subgroup of order n','原曲线：用选定的 n 阶子群'),'protected'),
          node('E′ · N′=p+1+t=h′n′',t('Quadratic twist: count and factor it separately','二次扭曲曲线：单独核对点数和分解'),'neutral')),
       t('Their traces are opposite. A nonsquare twist factor exchanges which nonzero right-hand sides have square roots; N+N′=2(p+1).',
         '两边的迹互为相反数。非平方扭曲因子互换哪些非零右式有平方根，所以 N+N′=2(p+1)。'),'ecc-rfc7748-a')
    body+=p(t('Try it over F₁₇. Take nonsquare d=3; the twist of (a,b)=(2,2) can be written with coefficients (ad²,bd³)≡(1,3). Count again: 19 points on the curve, 17 on the twist, 36 together. Both orders are prime but the toy twist is anomalous (N′=p). Prime order alone is not enough. For Curve25519 the main curve has cofactor 8, the twist 4, and both have large prime-order subgroups.',
             '用 F₁₇ 验算：取非平方 d=3，(a,b)=(2,2) 的扭曲曲线可写成 (ad²,bd³)≡(1,3)。重新数点：原曲线 19 点，扭曲曲线 17 点，合起来 36 点。两边都是素数阶，但玩具扭曲曲线是反常曲线（N′=p），可见素数阶本身不够。Curve25519 的原曲线余因子为 8，扭曲曲线为 4，两边都有大素数阶子群。'))
    body+=fig('viz-ecc-cosets','Cofactor 8 means eight cosets, not eight subgroups','余因子 8 是八个陪集，不是八个子群',
       '<div class="ecc-cosets">'+''.join(node('⟨G⟩' if i==0 else f'P<sub>{i}</sub>+⟨G⟩',
         t('The subgroup: contains O','唯一画出的子群，包含 O') if i==0 else t('A coset of n points','含 n 个点的陪集'),'protected' if i==0 else 'neutral') for i in range(8))+'</div>',
       t('All cosets have n points; nontrivial cosets need not be small subgroups. h=1 simplifies validation, but h=8 does not by itself make a correctly specified scheme insecure.',
         '每个陪集都有 n 个点，另七组不是七个小子群。h=1 能简化校验，但 h=8 不代表按规范实现的方案不安全。'),'ecc-sec1')
    body+=p(t('Full validation for a conventional curve point checks encoding and coordinate ranges, membership in the named curve, not being the identity, and subgroup membership when required. For prime-order h=1 curves, every valid nonidentity point is already in the required subgroup. Do not transplant that SEC 1 checklist onto X25519: the X25519 function works with a single u-coordinate and its protocol governs the all-zero shared-result check. RFC 7748 §6 permits the check; TLS 1.3 requires aborting on all-zero. Ed25519 verification has its own decoding and cofactor rules.',
             '传统曲线点的完整校验包括编码与坐标范围、是否位于指定曲线、是否为单位元，以及所需的子群检查。素数阶、h=1 时，合法非单位元点本来就在所需子群。不要把 SEC 1 的检查机械套给 X25519：它输入的是单个 u 坐标；是否必须检查全零共享结果由使用协议决定。RFC 7748 §6 允许检查，而 TLS 1.3 要求遇到全零时终止。Ed25519 验签另有自己的解码与余因子规则。'))

    body+=h(*cards[4])
    body+=p(t('At a fixed prime p>3 there are p² coefficient pairs (a,b), but exactly p are singular in the short model. The singular pairs are (−3r²,2r³) for r∈Fₚ; r is the repeated root. Fix a=−3 and only b=±2 is singular. The counts p²−p and p−2 refer to equations, not independent choices of groups: after Fₚ-isomorphism there are about 2p classes, and an ordinary j-value generally corresponds to two Fₚ-classes related by twisting (except j=0 or 1728).',
             '固定素数 p>3 后，短 Weierstrass 的 (a,b) 有 p² 组，恰好有 p 组奇异，对应 (−3r²,2r³)，r∈Fₚ 是重根。若固定 a=−3，只有 b=±2 奇异。p²−p 和 p−2 数的是方程，不是互不等价的群：按 Fₚ 同构去重后约有 2p 类；一般的 j 值在 Fₚ 上对应原曲线和扭曲曲线两个类，j=0、1728 是例外。'))
    body+=math('P-256 field: p² ≈ 2⁵¹² coefficient pairs\nFixed a=−3: p−2 ≈ 2²⁵⁶ nonsingular equations\nRandom-integer heuristic near 2²⁵⁶: 1/log(2²⁵⁶) ≈ 0.56%')
    body+=p(t('The prime-number heuristic above is for uniform integers, not for curve orders. Curve orders are constrained by the field, parameter selection and congruences; neither a fixed number of trials nor a count of all cryptographically suitable curves follows from 0.56%. David Leon Gil’s preliminary 2015 experiment sampled 0&lt;j&lt;2²⁰, excluding 1728. In that range it reported:',
             '上面的素数密度只是均匀随机整数的启发式。曲线阶受域、选参和同余条件影响，不能用 0.56% 承诺试多少次就能找到，也不能据此清点所有合格曲线。David Leon Gil 的 2015 年初步实验取 0&lt;j&lt;2²⁰、排除 1728，在该范围内报告：'))
    body+=table([t('Field used in experiment','实验采用的坐标域'),t('Prime-order curves found','找到的素数阶曲线'),t('Prime-order curve and prime-order twist','原曲线与扭曲曲线均为素数阶')],[
       ('P-224','2,790','31'),('P-256','1,956','15'),('P-384','1,131','20')])
    body+=p(t('These are counts in the experiment, not a security audit or a proof of abundance under every filter. The pool is finite at fixed p or fixed bit length; without a size bound elliptic curves as mathematical objects are infinite. Infinitely many acceptable curves under a particular simultaneous screening policy is a different statement. Koblitz’s conjecture concerns prime-order reductions of a fixed curve at varying primes, with possible congruence obstructions; it does not prove the broader claim.',
             '这些数字只统计实验范围，不是安全评估，也不能证明每种筛选条件下都很丰富。固定 p 或限制位宽，候选总数有限；不限制大小，数学上的椭圆曲线有无限多条。指定一揽子条件后是否仍有无限多条，是另一个问题。Koblitz 猜想讨论固定曲线在变化的素数下能否反复得到素数阶，可能有同余障碍；它不能证明一般的安全曲线数量结论。'))

    body+=h(*cards[5])
    body+=p(t('A reproducible search pins its seed or starting point, ordering, rejection rules and choice of base point. An announced seed can make a derivation verifiable without explaining why that seed was selected. This is why formal verifiability and rigidity (little room for undisclosed choices) are different. Questions about P-256’s seed choice do not establish a backdoor. Brainpool documents its own generation design; for curveSM2 use the published constants and do not infer how candidates were selected from the final equation alone.',
             '可复现的搜索要固定种子或起点、顺序、拒绝条件以及基点选择方法。公布种子能让人复算，却不一定说明种子为何被选中。因此可验证派生与生成刚性（未公开选择空间够小）是两件事。对 P-256 种子来源的疑问不等于发现后门。Brainpool 公开了自己的生成规则；curveSM2 可核对公开参数，不能只凭最终方程倒推筛选过程。'))
    body+=fig('viz-ecc-25519-selection','Curve25519: a concrete reproducible parameter choice','Curve25519：一套可复算的参数选择',
       flow([node('p=2²⁵⁵−19',t('p≡1 mod 4; use Montgomery form','p≡1 (mod 4)，使用 Montgomery 形式')),
             arrow(),node('A=6,10,14,…',t('Search A>2 with A−2 divisible by 4; require cofactors 8/4 and prime quotients.','按 A>2 且 A−2 被 4 整除搜索；两边余因子取 8／4，商都须为素数。')),
             arrow(),node('A=486662, u(G)=9',t('Select the prescribed base point; check trace, embedding degree and CM conditions.','按规则选择基点；核对迹、嵌入度及复乘条件。'),'protected')]),
       t('RFC 7748 Appendix A separates the search and base-point selection from the other design checks. Curve448 uses p≡3 mod 4 and cofactors 4/4.',
         'RFC 7748 附录 A 分开写了参数搜索、基点选择与其余设计检查。Curve448 的 p≡3 (mod 4)，两边余因子都取 4。'),'ecc-rfc7748-a')
    body+=table([t('Curve or algorithm','曲线或算法'),t('What to use it with','怎样用于工程选择')],[
       ('P-256 / P-384 / P-521',t('Named Weierstrass groups; select the required ECDHE or signature profile and trust-store support. The advertised field length is not the security strength.','标准 Weierstrass 命名群；选协议要求的 ECDHE 或签名配置，并核对信任库支持。域位宽并非安全强度。')),
       ('curveSM2',t('Use where the specified ShangMi protocol or compliance profile calls for it; not interchangeable with P-256.','按具体商密协议或合规配置选用，不可与 P-256 互换。')),
       ('Curve25519 / Edwards25519',t('Related by a birational map, not interchangeable keys. X25519 is key agreement; Ed25519 is a signature scheme. Similar classical strength classes do not imply matching encodings or key-generation rules.','通过双有理映射关联，不表示密钥互通。X25519 用于协商，Ed25519 用于签名。经典强度档位接近，不表示编码或建钥规则相同。')),
       ('Brainpool / secp256k1',t('Select only in protocols and ecosystems that specify or support them; inspect point formats, library support and policy separately.','仅在明确规范或支持它们的协议与生态中选用，分别核对点编码、库支持和策略。'))])
    body+=math('Edwards25519: −x² + y² = 1 + d·x²y²,   d = −121665 / 121666 mod p')
    body+=p(t('Finding an acceptable research candidate and solving its ECDLP are different problems. Deployability also requires review of constant-time arithmetic, validated formulas and parsing, interoperability, side-channel and fault behavior, and ongoing maintenance. A larger classical curve does not make ECDLP resistant to Shor on a sufficiently capable fault-tolerant quantum computer.',
             '找到合格候选和求解它的 ECDLP 是两件事。能否部署还要看恒定时间、点运算和解析规则、互操作性、侧信道与故障行为，以及后续维护。换成更大的经典曲线，也不能抵抗足够强的容错量子计算机运行 Shor 算法。'))
    add(key,t('How to choose a secure elliptic curve','怎样选择一条安全的椭圆曲线？'),
        t('Separate mathematical screening, transparent generation and selecting a named group for a protocol.',
          '分清候选曲线的数学筛选、可复现的生成过程，以及工程上如何选命名群。'),
        body,['ecc-domain','ecc-sec1','ecc-rfc7748-a','ecc-brainpool','ecc-safecurves','ecc-rigidity','ecc-point-count','ecc-twin-study','ecc-koblitz','ecc-galbraith','ecc-tls-validation','x25519','eddsa','ecc-sm2'])
