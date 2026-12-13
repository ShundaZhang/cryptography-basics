"""Build a bilingual, static named-curve reference from checked public constants."""
from html import escape
from json import loads
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CURVES=loads((ROOT/'ecc_parameters.json').read_text(encoding='utf-8'))
# The first eight are explicit named parameters, not generated curves.
# See data sources below and RFC 7748 §§4.1–4.2 / RFC 8032 §§5.1–5.2.
EXTRA_SOURCES={
 'ecc-sec2':('SEC 2 v2.0: secp256k1','SEC 2 v2.0：secp256k1','https://www.secg.org/sec2-v2.pdf','SEC 2 / DOMAIN PARAMETERS'),
 'ecc-sm2':('RFC 8998 §3.2.1: curveSM2','RFC 8998 §3.2.1：curveSM2','https://www.rfc-editor.org/rfc/rfc8998.html#section-3.2.1','INFORMATIONAL RFC'),
}

def slug(name):
    return 'ecc-curve-'+name.lower()

def add_curve_reference(lang,add,p,table,sources):
    t=lambda en,zh:zh if lang=='zh' else en
    shapes={'W':t('Short Weierstrass','短 Weierstrass'),'M':'Montgomery','E':t('Edwards family','Edwards 家族')}
    label_alias=t('Name / algorithm','别名／所用算法')
    body=table([t('Curve','曲线'),t('Model','形式'),label_alias,t('p · bits','p · 位'),t('n · bits','n · 位'),t('h · cofactor','h · 余因子'),t('Classical strength (bits)','经典强度（位）')],[
        (f'<a href="#{slug(c["name"])}-values">{escape(c["name"])}</a>',
         shapes[c['model']],c['alias'] or '—',str(int(c['values']['p'],16).bit_length()),
         str(int(c['values']['n'],16).bit_length()),str(c['values']['h']),
         c['strength']+(t(' · legacy',' · 遗留用途') if c['name']=='P-192' else ''))
        for c in CURVES])
    body+=p(t('Widths are integer bit lengths, not byte lengths or algorithm key formats. Curves sharing a field can have different orders or coefficients. X25519/Ed25519 and X448/Ed448 are algorithm names, not alternate names for identical encodings. P-192 is included for reading old systems, not as a new-design recommendation.',
              '位宽是整数的二进制长度，不是密钥编码的字节数。同一坐标域可以有不同的阶或方程系数。X25519／Ed25519 和 X448／Ed448 是算法名，不是相同编码的别名。P-192 仅供阅读遗留系统，不推荐新设计采用。'),
            t('Expand a row below for exact hexadecimal coordinates and coefficients reduced to 0…p−1. Leading zeros on field elements are only width padding. G is the full published base point, not necessarily the wire encoding (for example, X25519 sends only u).',
              '展开下方条目可查完整十六进制坐标及约减到 0…p−1 的系数。前导零仅用于补齐位宽。G 是标准给出的完整基点，不等于传输编码（例如 X25519 只传 u）。'))
    for c in CURVES:
        v=c['values'];name=c['name'];id=slug(name)
        summary=escape(name)+(f' · {escape(c["alias"])}' if c['alias'] else '')
        form=c['prime']
        lead=(f'<p><code>p = {form}</code></p>' if form else '')
        targets={'Gx':'Gᵤ' if c['model']=='M' else 'Gₓ','Gy':'Gᵥ' if c['model']=='M' else 'Gᵧ'}
        def value(k,x):
            if k=='h':return str(x)
            return '<code>0x'+'<wbr>'.join(x[i:i+8] for i in range(0,len(x),8))+'</code>'
        markup=table([t('Parameter','参数'),t('Exact value','精确值')],[
            (targets.get(k,k),value(k,x)) for k,x in v.items()])
        s=sources[c['source']]
        ref=f'<p class="references"><a href="{escape(s[2],quote=True)}">{escape(s[1 if lang=="zh" else 0])} ↗</a></p>'
        body+=f'<details id="{id}" class="ecc-curve-entry"><summary>{summary}</summary><div id="{id}-values">{lead}{markup}{ref}</div></details>'
    add('ecc-curve-table',t('Compare 12 named curves and open their full parameters','12 条常见曲线对照：展开查看完整参数'),
        t('Read p, equation coefficients, the full base point, subgroup order n and cofactor h side by side.',
          '先对照位宽与余因子，再查 p、方程系数、基点坐标、阶 n 和余因子 h 的完整数值。'),
        body,['ecc-domain','ecc-sec2','ecc-sm2','ecc-brainpool','x25519','eddsa'])
