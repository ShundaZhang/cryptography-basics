"""Render local bilingual teaching SVGs without embedding active markup."""
from hashlib import sha256
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent

def figures(lang, *panels):
    """Panel: (asset key, localized title, localized explanation)."""
    body = []
    open_label = '打开完整 SVG' if lang == 'zh' else 'Open full SVG'
    for key, title, caption in panels:
        path = f'assets/lesson-figures/{key}'+('.en' if lang=='en' else '')+'.svg'
        data = (ROOT/path).read_bytes()
        _, _, width, height = ET.fromstring(data).attrib['viewBox'].split()
        url = path+'?v='+sha256(data).hexdigest()[:12]
        body.append(
            f'<figure class="lesson-art" id="art-{key}" aria-labelledby="art-{key}-caption">'
            f'<a href="{url}" aria-label="{escape(open_label+" · "+title)}">'
            f'<img src="{url}" alt="{escape(title)}" width="{width}" height="{height}" loading="lazy" decoding="async"></a>'
            f'<figcaption id="art-{key}-caption"><strong>{escape(title)}</strong>'
            f'<p>{escape(caption)}</p></figcaption></figure>')
    layout = ' lesson-art-pair' if len(panels)>1 else ''
    return f'<div class="lesson-art-grid{layout}">'+''.join(body)+'</div>'
