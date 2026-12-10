"""Local bilingual figures and worked examples for the hashing chapter."""
from html import escape
from hashlib import sha256
from diagram_core import node, arrow, frame, flow

HASH_SOURCES={
 'keccak':('Team Keccak: sponge and duplex','Keccak 团队：海绵与双工构造','https://keccak.team/sponge_duplex.html','ORIGINAL DESIGNERS'),
 'sha3-tools':('SP 800-185: cSHAKE, KMAC and related functions','SP 800-185：cSHAKE、KMAC 等函数','https://csrc.nist.gov/pubs/sp/800/185/final','FINAL NIST PUBLICATION'),
 'ct-tree':('RFC 9162 §2.1: Merkle trees','RFC 9162 §2.1：Merkle 树','https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1','EXPERIMENTAL RFC / CT V2'),
 'blake3':('BLAKE3 design specification','BLAKE3 设计规范','https://github.com/BLAKE3-team/BLAKE3-specs','ORIGINAL DESIGNERS'),
 'ascon-hash':('NIST: Ascon and lightweight cryptography','NIST：Ascon 与轻量密码','https://csrc.nist.gov/Projects/Lightweight-Cryptography','NIST PROJECT / SP 800-232'),
 'turboshake':('RFC 9861: KangarooTwelve and TurboSHAKE','RFC 9861：KangarooTwelve 与 TurboSHAKE','https://www.rfc-editor.org/rfc/rfc9861.html','INFORMATIONAL RFC'),
 'kem-use':('SP 800-227: Recommendations for KEMs','SP 800-227：密钥封装机制建议','https://csrc.nist.gov/pubs/sp/800/227/final','FINAL NIST PUBLICATION'),
}

def figure(lang, sources, ident, title, body, caption, ref):
    label=1 if lang=='zh' else 0
    return frame(lang,ident,title,body,caption,sources[ref][2],sources[ref][label])

def stages(items):
    out=[]
    for i,(title,desc) in enumerate(items):
        if i:
            out.append(arrow())
        out.append(node(escape(title),escape(desc),'mint' if i==len(items)-1 else ''))
    return flow(out)

def lane(title,items):
    return '<div class="viz-lane"><p class="viz-lane-label"><strong>'+escape(title)+'</strong></p>'+stages(items)+'</div>'

def state_bar(t, parts, label):
    return ('<div class="hash-state-bar" style="--state-columns:'+ ' '.join(f'{bits}fr' for bits,_,_ in parts)+'" role="img" aria-label="'+escape(label,quote=True)+'">'
            +''.join(f'<span class="{tone}" aria-hidden="true">{bits}</span>' for bits,_,tone in parts)+'</div><ul class="hash-state-key">'
            +''.join(f'<li><span class="{tone}" aria-hidden="true"></span>{escape(name)} · {bits} {t("bits","位")}</li>' for bits,name,tone in parts)+'</ul>')

def ct_values():
    def leaf(m):return sha256(b'\x00'+m).digest()
    def parent(left,right):return sha256(b'\x01'+left+right).digest()
    a,b,c,d=[leaf(bytes([x])) for x in b'ABCD']
    left,right=parent(a,b),parent(c,d)
    return parent(left,right),(a,right)

def ct_figure(lang,t,fig):
    # Scale to the viewport; all node titles and connectors remain in the viewBox.
    svg='<svg class="hash-tree" viewBox="0 0 540 248" role="img" aria-labelledby="hash-ct-svg-title"><title id="hash-ct-svg-title">'+t(
      'Root R; parents U and V; leaves A, B, C and D. Path for B uses sibling L_A and subtree V.',
      '根 R，父节点 U、V，叶 A、B、C、D。验证 B 需同层兄弟 L_A 及右子树根 V。')+'</title>'
    svg+='<path class="hash-tree-edge" d="M270 35 L135 109 M270 35 L405 109 M135 109 L66 187 M135 109 L204 187 M405 109 L336 187 M405 109 L474 187"/>'
    for x,y,label,tone in [(270,35,'R','active'),(135,109,'U','active'),(405,109,'V','proof'),(66,187,'L_A','proof'),(204,187,'L_B','active'),(336,187,'L_C',''),(474,187,'L_D','')]:
        svg+=f'<g class="hash-tree-node {tone}"><rect x="{x-38}" y="{y-19}" width="76" height="38" rx="8"/><text x="{x}" y="{y+1}">{label}</text></g>'
    for x,letter in [(66,'A'),(204,'B'),(336,'C'),(474,'D')]:
        svg+=f'<text class="hash-tree-leaf" x="{x}" y="224">{letter}</text>'
    svg+='</svg>'
    return fig('hash-ct-tree',t('Four records; prove only that B is included','四条记录，只证明 B 在其中'),svg,t(
      'Blue nodes are recomputed on the path from B; the amber pair (L_A, V) is supplied as the inclusion proof. The root must already be trusted.',
      '蓝色节点从 B 出发逐层重算；橙色的 (L_A, V) 是证明里提供的两个兄弟摘要。根必须事先可信。'),'ct-tree')

def add_hash_lessons(lang, sources, add, p, math, code, table, note):
    t=lambda en,zh:zh if lang=='zh' else en
    def fig(ident,title,body,caption,ref):
        return figure(lang,sources,ident,title,body,caption,ref)
    add('hash-layers',t('Read a hash design at three different layers','先把哈希设计分成三个层次'),
      t('The same word “structure” can describe the internal engine, the message-processing rule, or the way many records are organized.',
        '“哈希结构”可能指内部计算核心，也可能指长消息怎么处理，或多条记录怎么组织。'),
      fig('hash-structure-map',t('Core → construction → use','计算核心 → 构造 → 应用'),
        stages([(t('Internal core','内部核心'),t('SHA-256 compression or a Keccak permutation; inside are rotates, XORs and other operations.','SHA-256 压缩函数或 Keccak 置换；内部再由旋转、异或等运算组成。')),
                (t('Message construction','消息构造'),t('Merkle–Damgård or sponge: process inputs of many lengths with a fixed-width core.','Merkle–Damgård 或海绵：让固定宽度的核心处理不同长度的消息。')),
                (t('Use and data organization','用途与数据组织'),t('A Merkle tree uses hashes to commit to records. A MAC uses a secret key to authenticate.','Merkle 树用哈希承诺多条记录；MAC 使用秘密密钥认证。'))]),
        t('Adapted from the discussion’s layer map. Merkle–Damgård and a Merkle tree are not two names for the same construction.','改绘自讨论中的分层图。Merkle–Damgård 和 Merkle 树不是同一个构造的两个名字。'),'book')
      +p(t('Think of compression as combining a fixed-size message block and chaining value into a new chaining value. A permutation instead rearranges a fixed-width state bijectively; any length reduction belongs to the outer sponge interface, not to its permutation.',
           '压缩函数把固定大小的消息块和链值合成新的链值。置换则是固定宽度状态上的双射；如果最终输出变短，那是外层海绵接口的选择，不是置换把状态压小了。')),
      ['book','sha2','sha3','keccak','ct-tree'])
    add('merkle-damgard',t('Merkle–Damgård: pass one chaining value through all blocks','Merkle–Damgård：让一个链值走过每个消息块'),
      t('The inner compression function accepts one block. Iteration and padding make it a hash for long messages.',
        '内部压缩函数一次接收一块。靠迭代和填充，整个哈希才能处理长消息。'),
      fig('hash-md-chain',t('SHA-256 example: an 80-byte message becomes two blocks','以 SHA-256 为例：80 字节消息填充为两块'),
        stages([('h₀ = IV',t('The SHA-256 initial chaining value is fixed and public.','SHA-256 初始链值固定且公开。')),
                ('F(h₀, M₀) → h₁',t('M₀ is the first 64 bytes; F compresses a 256-bit state plus a 512-bit block.','M₀ 是前 64 字节；F 的输入是 256 位链值和 512 位消息块。')),
                ('F(h₁, M₁) → h₂',t('M₁ contains the remaining 16 message bytes and the padding. SHA-256 returns h₂.','M₁ 含剩余 16 字节和填充；SHA-256 返回 h₂。'))]),
        t('Every block consumes the previous block’s chaining value. A block can contain message bytes and padding together.','每块使用上一块产生的链值。一块内可以同时有原始消息与填充。'),'sha2')
      +math('SHA-256 · 80 byte input = 640 bits\nM₀ = first 64 bytes\nM₁ = last 16 bytes ∥ 80(hex) ∥ 39 zero bytes ∥ uint64_be(640)\n16 + 1 + 39 + 8 = 64 bytes')
      +p(t('The hexadecimal byte 80 begins the “1 then zeros” padding for a byte-aligned input. The final eight bytes encode the original bit length, not the padded length. Internally, each compression call runs 64 SHA-256 rounds; two message blocks mean two calls, not a 128-round variant.',
           '对于字节对齐输入，十六进制字节 80 开始“1 后接若干 0”的填充；末尾八字节记录原消息的位长度，而不是填充后的长度。SHA-256 每调用一次压缩函数执行 64 轮；两个消息块是调用两次，不是所谓 128 轮 SHA-256。'),
         t('SHA-256 and SM3 share this outer style. Their message schedules, round operations and feed-forward are different. The last step in classic SHA-256 exposes the full chaining value; truncated SHA-2 variants must not be described as exposing their full internal state.',
           'SHA-256 和 SM3 共用这种外层结构，但消息扩展、轮函数和前馈不同。SHA-256 返回完整链值；不能因此说截断版 SHA-2 也暴露了完整内部状态。'))
      +p('<a href="https://shundazhang.github.io/gm-sm-atlas/'+('hash-compare.zh.html' if lang=='zh' else 'hash-compare.html')+'#sha256-datapath">'+t('Continue with the SM3 versus SHA-256 round and feed-forward diagrams','继续看 SM3 与 SHA-256 的消息扩展和前馈图')+'</a>'),
      ['sha2','book'])
    r_label=t('Rate r: absorb and squeeze here','速率 r：从这里吸收和挤出')
    c_label=t('Capacity c: not directly read or written by the external interface','容量 c：对外接口不直接读写')
    bars=state_bar(t,[(1088,r_label,'rate'),(512,c_label,'capacity')],t('1600-bit state, split into 1088-bit rate and 512-bit capacity','1600 位状态分为 1088 位速率和 512 位容量'))
    add('sponge',t('Sponge: absorb input, permute the whole state, squeeze output','海绵：吸收输入、置换整个状态、挤出输出'),
      t('The outer sponge controls input and output; Keccak-p[1600,24] is the 24-round state-mixing core used by SHA-3 and SHAKE.',
        '外层海绵决定如何输入和输出；SHA-3 与 SHAKE 内部用 Keccak-p[1600,24] 做 24 轮状态混合。'),
      fig('hash-sponge-state',t('The state is 1,600 bits; only the rate touches the interface','状态共 1,600 位；只有 rate 接触输入输出接口'),bars,t(
        'The SHA3-256 and SHAKE256 settings share r=1088, c=512, but use different domain suffixes. Adapted from the discussion’s state split.',
        'SHA3-256 与 SHAKE256 同为 r=1088、c=512，但域后缀不同。改绘自讨论里的状态分区图。'),'sha3')
      +fig('hash-sponge-flow',t('Absorb arrives in blocks; squeeze consumes output blocks','吸收按块输入，挤出按块取结果'),
        lane(t('Absorb','吸收'),[(t('Start at zero','初始全零'),t('Append the function’s domain suffix and padding; split into r-bit blocks.','添加所选函数的域后缀并填充，再按 r 位分块。')),
          (t('XOR the next block into rate','下一块异或进 rate'),t('No external input is XORed into capacity.','不直接向 capacity 异或外部输入。')),
          (t('Permute the complete state','置换完整状态'),t('The permutation mixes both rate and capacity; repeat for every input block.','置换同时混合 rate 和 capacity；每个输入块都重复。'))])+
        lane(t('Squeeze (after the final absorption permutation)','挤出（在最后一个吸收置换之后）'),[
          (t('Read rate from the current state','从当前状态读取 rate'),t('The first output is available immediately after the last absorb permutation.','最后一次吸收置换完成后即可读取第一段输出。')),
          (t('More output needed? Permute again','还需要更多？再置换一次'),t('No new input in this phase. Read rate again, then stop at the requested length.','这一阶段不再输入数据。再次读取 rate，取够所需长度即停。'))]),
        t('A sponge never dumps the entire 1,600-bit state. Capacity is not an unchanging storage compartment: every permutation mixes it with rate.',
          '海绵不会直接导出完整 1,600 位状态。capacity 也不是固定不动的隔间：每次置换都将其和 rate 混合。'),'keccak')
      +math('S starts at 0^(r+c)\nAbsorb each padded block Pᵢ:   S ← f(S ⊕ (Pᵢ ∥ 0^c))\nSqueeze:   read first r bits of S; if more are needed, set S ← f(S) and repeat')
      +p(t('Worked input example: SHA3-256 absorbs a 200-byte message in two 136-byte blocks. The first block is all message; the second consists of 64 message bytes, the delimited suffix byte 0x06, 70 zero bytes and a final 0x80. After those two permutations it takes 32 bytes from rate; it does not need a third permutation to produce that digest.',
           '吸收算例：SHA3-256 处理 200 字节消息时，要吸收两个 136 字节分组。第一组全是原消息；第二组含 64 字节原消息、一个域后缀字节 0x06、70 个零字节及末尾 0x80。两次置换后，从 rate 直接取 32 字节摘要，不用第三次置换。'),
         t('Keccak is the underlying family, not a generation after SHA-3. The common 1,600-bit state has 5×5 lanes of 64 bits. A round combines θ (column mixing), ρ (rotation), π (lane rearrangement), χ (nonlinearity) and ι (round constant). A particular hash or XOF chooses the rate, capacity, domain suffix and output rule. At fixed state width, increasing capacity reduces the amount of input/output per permutation.',
           'Keccak 是底层家族，不是 SHA-3 的下一代。常用的 1,600 位状态有 5×5 条 64 位 lane；一轮包括 θ（列混合）、ρ（旋转）、π（重排）、χ（非线性）和 ι（轮常量）。具体 Hash 或 XOF 再规定 rate、capacity、域后缀及输出规则。总状态宽度固定时，增大 capacity 就会减少每次置换能处理的输入输出量。')),
      ['sha3','keccak'])
    add('xof',t('Why SHAKE can output 200 bytes when SHA3-256 outputs 32','为什么 SHAKE 能取 200 字节，而 SHA3-256 固定取 32 字节'),
      t('An extendable-output function (XOF) uses the same absorbed state to generate a stream-like output. It is not a stream cipher.',
        '可扩展输出函数（XOF）从已经吸收完输入的状态继续生成输出流；这不是流密码。'),
      p(t('SHAKE256 has r=1088 bits = 136 bytes. To request 200 bytes, read 136 after absorption, apply one more permutation, and read 64 of the next 136. Requesting a longer output for the same SHAKE input preserves the shorter output as a prefix. It does not automatically give an independent key or raise security without bound.',
           'SHAKE256 的 r=1088 位，即 136 字节。需要 200 字节时，先读 136，再置换一次，从下一段 136 字节取前 64。相同 SHAKE 输入的短输出是长输出的前缀；只把输出加长，不会自动得到独立密钥或无限提高安全强度。'))
      +code('from hashlib import sha3_256, shake_256\n\nmessage = b"abc"\nfixed = sha3_256(message).digest()\nshort = shake_256(message).digest(32)\nlong = shake_256(message).digest(200)\nassert len(fixed) == 32 and len(long) == 200\nassert short == long[:32]  # two lengths of the same XOF\nassert fixed != short     # different functions and domain suffixes')
      +note(t('Same rate does not mean the same function','rate 相同，不代表算法相同'),t(
         'SHA3-256 and SHAKE256 have different domain suffixes. APIs called Keccak-256 often refer to the older instantiation used by Ethereum, not FIPS 202 SHA3-256. The empty or abc test vector and the exact API name are good interoperability checks. For byte-aligned implementations, a suffix byte may include the first padding bit; it is not a new delimiter to append by hand.',
         'SHA3-256 与 SHAKE256 的域后缀不同。叫 Keccak-256 的 API 往往指以太坊使用的旧实例，不是 FIPS 202 的 SHA3-256。互操作时核对 API 名称和空串或 abc 向量；字节实现中的后缀字节可能已包含首个填充位，不要手工再拼一份。')),
      ['sha3','keccak','sha3-tools'])
    s3_vis=state_bar(t,[(256,t('Digest exposed','公开摘要'),'digest'),(832,t('Remainder of rate not returned','未输出的其余 rate'),'rate'),(512,t('Capacity not returned','未输出的 capacity'),'capacity')],t(
      'SHA3-256 publishes 256 of the 1600 state bits; 832 rate bits and 512 capacity bits not returned',
      'SHA3-256 输出 1600 位状态中的 256 位；832 位其余 rate 和 512 位 capacity 未输出'))
    md_vis=state_bar(t,[(256,t('Entire final chaining value returned','返回整个最终链值'),'digest')],t(
      'SHA-256 publishes its entire 256-bit chaining value','SHA-256 返回完整的 256 位最终链值'))
    add('hash-boundaries',t('What a digest exposes — and what “more secure” means','摘要暴露什么？怎样理解“更安全”？'),
      t('Sponge designs avoid the classic full-state length-extension behavior of SHA-256. That is not a blanket ranking of both hashes.',
        '海绵避免了 SHA-256 的经典完整状态长度扩展问题，但这不是两种哈希的全面安全排名。'),
      fig('hash-output-state',t('Compare the published output with each internal state','对照公开输出与内部状态'),
        '<div class="viz-lane"><h4>SHA-256 · 256 '+t('bits of state','位状态')+'</h4>'+md_vis+'</div><div class="viz-lane"><h4>SHA3-256 · 1,600 '+t('bits of state','位状态')+'</h4>'+s3_vis+'</div>',
        t('Adapted from the discussion’s visible/hidden-state comparison. Bar widths compare fractions within each state, not absolute size across the two algorithms.',
          '改绘自讨论中的可见 / 未输出状态对比。条宽显示各自内部的比例，不比较两种算法的绝对状态大小。'),'sha3')
      +p(t('A SHA-256 digest gives the final chaining value of the padded message. This is why a simple secret-prefix digest such as SHA-256(key ∥ message) is not a safe MAC design. SHA3-256 does not publish a state from which the same continuation argument follows. Do not invent a secret-prefix MAC for either family; use a specified keyed construction such as HMAC or KMAC.',
           'SHA-256 摘要就是填充后最终的链值，所以 SHA-256(key ∥ message) 这种朴素的密钥前缀摘要不是安全的 MAC 设计。SHA3-256 并不公开能用同一论证继续运算的完整状态。两类都不要自创密钥前缀 MAC，应使用规定的带密钥构造，如 HMAC 或 KMAC。'),
         t('The 1,344 bits not returned by SHA3-256 are not “1,344 bits of security.” Output length, idealized capacity bounds, the concrete permutation and the attack goal all matter. As an ideal classical comparison, a 256-bit digest has collision work around 2¹²⁸ and preimage work around 2²⁵⁶; neither describes AES key size or proves security for every usage. Compare full algorithms under the same goal, not SHA-256’s 64 compression rounds to Keccak’s 24 permutation rounds.',
           'SHA3-256 未返回的 1,344 位不是“1,344 位安全强度”。输出长度、理想容量界、具体置换及攻击目标都会影响结论。按理想经典模型，256 位摘要的碰撞工作量约 2¹²⁸，原像约 2²⁵⁶；这既不是 AES 密钥位数，也不是对一切用法的安全证明。应对齐目标并比较完整算法，不能把 SHA-256 压缩的 64 轮与 Keccak 置换的 24 轮直接比较。')),
      ['sha2','sha3','hmac','sha3-tools','keccak'])
    root,proof=ct_values()
    add('merkle-tree',t('A Merkle tree organizes records; it is not a hash core','Merkle 树组织数据，不是哈希计算核心'),
      t('A root commits to ordered records. An inclusion proof only carries the siblings needed to rebuild that root.',
        '一个根承诺一组有顺序的记录；包含性证明只带沿途重算根所需的兄弟摘要。'),
      ct_figure(lang,t,fig)
      +math('Lᵢ = H(0x00 ∥ recordᵢ)\nU = H(0x01 ∥ L_A ∥ L_B),   V = H(0x01 ∥ L_C ∥ L_D)\nR = H(0x01 ∥ U ∥ V)\nProof for B: (L_A, V) + the position and tree size')
      +p(t('In the illustrated Certificate Transparency-style tree, the record bytes are exactly ASCII A, B, C and D. With SHA-256, proof digests begin ',
           '示例采用证书透明度的树规则，四条记录分别只有 ASCII 字节 A、B、C、D。用 SHA-256，两个证明摘要的开头分别为 ')
         +f'<code>{proof[0].hex()[:12]}…</code> / <code>{proof[1].hex()[:12]}…</code>'
         +t('; the root is ', '；完整根为：'))
      +code(root.hex())
      +p(t('The 0x00 and 0x01 prefixes separate leaves from internal nodes. Left/right order matters. A verifier also needs the leaf position, tree-size/shape rules and an authenticated root. Inclusion proves membership relative to that root; it does not demonstrate that the record is true or logs cannot show different views.',
           '0x00 与 0x01 把叶子和内部节点区分开；左右顺序不能交换。验证还需要叶位置、树大小与树形规则，以及可信来源的根。包含性证明只能说明记录在这个根所承诺的集合中，不证明记录内容为真，也不单独排除日志对不同读者展示不同视图。')),
      ['ct-tree'])
    add('hash-families',t('A map of hash families and related functions','主流哈希和相关函数怎么归类'),
      t('Start with the required algorithm identifier and security property. An XOF, a MAC and a tree hash are not drop-in replacements for a fixed digest.',
        '先看协议规定的精确算法标识和安全属性。XOF、MAC、树形哈希不能随意替代定长摘要。'),
      table([t('Family','家族'),t('Construction','构造'),t('What to remember','阅读要点')],[
       ('SHA-256 / SHA-512',t('SHA-2, iterated compression','SHA-2，迭代压缩'),t('Different block and word sizes; 64 vs 80 rounds per block. SHA-512/256 is a separately specified variant with its own IV.','分块尺寸、字长不同；每块 64/80 轮。SHA-512/256 是另有 IV 的独立规格。')),
       ('SM3',t('Merkle–Damgård-style iterated compression','Merkle–Damgård 类迭代压缩'),t('Same 256-bit digest length as SHA-256, different schedule and feed-forward.','输出也为 256 位，但消息调度与前馈不同。')),
       ('SHA3-256 / SHAKE128 / SHAKE256',t('Keccak sponge','Keccak 海绵'),t('Fixed output versus XOF; SHAKE128 has r=1344, c=256; SHAKE256 has r=1088, c=512.','定长摘要与 XOF；SHAKE128 的 r=1344、c=256；SHAKE256 的 r=1088、c=512。')),
       ('cSHAKE / KMAC',t('SHA-3-derived functions','SHA-3 衍生函数'),t('Customization/domain separation and keyed authentication, respectively. Do not treat raw SHAKE as a MAC.','分别用于定制/域分离和带密钥认证。不要把裸 SHAKE 当成 MAC。')),
       ('TurboSHAKE / KangarooTwelve',t('Keccak-based XOF / tree mode','基于 Keccak 的 XOF / 树形模式'),t('RFC 9861 describes 12-round-permutation-based designs with their own formats; not simply “SHA-3 with fewer rounds” as an interchangeable option.','RFC 9861 描述基于 12 轮置换的设计及自身格式；不能视作可互换的“少几轮 SHA-3”。')),
       ('Ascon-Hash256 / Ascon-XOF128',t('Sponge with a different permutation','使用不同置换的海绵'),t('SP 800-232 lightweight profiles use a 320-bit state; Ascon is not Keccak.','SP 800-232 的轻量规范使用 320 位状态；Ascon 不是 Keccak。')),
       ('BLAKE3',t('Tree hashing with a compression core','带压缩核心的树形哈希'),t('Processes chunks in parallel, has a default 32-byte digest and supports extended output. XOF capability is not exclusive to sponges.','可并行处理数据块，默认摘要 32 字节并支持可扩展输出。海绵并不是实现 XOF 的唯一方法。'))])
      +p(t('MD5 and SHA-1 belong in the history of hash design, not in a choice for new collision-resistant signatures. For a newly reported result, check full versus reduced rounds, standard versus chosen IV, collision versus preimage, and measured versus estimated cost before drawing a deployment conclusion.',
           'MD5 和 SHA-1 可用于学习历史，不适合需要抗碰撞性的新签名方案。看到“哈希被破解”的报道，要先问是完整轮还是缩减轮、标准 IV 还是可选 IV、碰撞还是原像、成本实测还是估算，再判断对部署有无影响。')),
      ['sha2','sha3','sha3-tools','keccak','ascon-hash','turboshake','blake3'])

def add_kem_lesson(lang, sources, add, p, table):
    t=lambda en,zh:zh if lang=='zh' else en
    vis=figure(lang,sources,'kem-twoparty',t('A KEM sends the encapsulation ciphertext, not the shared secret','KEM 发送封装密文，不发送共享秘密'),
      stages([(t('Recipient: KeyGen','接收方：KeyGen'),t('Create (ek, dk). Publish ek through an authenticated context; keep dk private.','生成 (ek, dk)。经可信渠道公开 ek；保密 dk。')),
              (t('Initiator: Encaps(ek)','发起方：Encaps(ek)'),t('Obtain (c, K). Send c; keep K locally.','得到 (c, K)。发送 c，K 留在本地。')),
              (t('Recipient: Decaps(dk, c)','接收方：Decaps(dk, c)'),t('Recover the matching K for a valid encapsulation.','对合法封装恢复相同的 K。'))]),
      t('Adapted from the discussion’s two-party diagram. Authentication and key derivation belong to the protocol.',
        '改绘自讨论中的双方流程图。认证和密钥派生由协议负责。'),'kem-use')
    add('kem-vs-dh',t('KEM and DH are both ways to establish a shared secret','KEM 和 DH 都能建立共享秘密'),
      t('Compare what crosses the wire and whether the primitive encapsulates or accepts an existing message.',
        '比较线路上传输了什么，以及原语是封装共享秘密还是接受已有消息。'),
      vis+table([t('Primitive','原语'),t('Public data','公开数据'),t('Result','结果')],[
       ('DH / ECDH',t('Two public shares (schematically A and B)','双方公开份额（图意上是 A、B）'),t('Both use their own private scalar and the other side’s share; no encapsulation ciphertext.','双方用自己的私有标量和对方份额计算；不产生封装密文。')),
       ('KEM',t('Encapsulation key and ciphertext c','封装公钥和封装密文 c'),t('Encaps creates the shared secret; no application plaintext input.','Encaps 生成共享秘密；没有应用明文输入。')),
       (t('Public-key encryption','公钥加密'),t('Encryption key and ciphertext','加密公钥和密文'),t('Encrypt accepts a chosen plaintext, which might be a key in a specified key-transport protocol.','Encrypt 接受选定明文，在规定的密钥传输协议中它可能是一把密钥。'))])
      +p(t('A raw shared secret is not a complete authenticated channel. Use the protocol’s peer authentication, transcript and key schedule. Derive traffic keys under distinct context labels rather than repurposing raw keying material.',
           '得到共享秘密不等于建立了认证信道。还需由协议规定对端认证、转录绑定与密钥派生；不同用途用不同上下文标签派生流量密钥，不直接挪用原始密钥材料。')),
      ['kem-use','x25519','mlkem','hpke'])
