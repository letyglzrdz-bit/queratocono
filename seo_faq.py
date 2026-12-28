"""Source-controlled bilingual FAQs and footer styling; run after rendering."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
SECTION = re.compile(r'<section\b[^>]*>[\s\S]*?</section\s*>', re.I)
FOOTER = re.compile(r'<footer\b[^>]*>[\s\S]*?</footer\s*>', re.I)
ANCHOR = re.compile(r'<a\b[^>]*>[\s\S]*?</a\s*>', re.I)
NETWORKS = ('facebook', 'instagram', 'tiktok')
CSS = re.compile(r'<style\b[^>]*id=["\']ev-footer-social-colors["\'][^>]*>[\s\S]*?</style>', re.I)

def render(source, page):
    wanted = page['section']
    tag = wanted.split('>', 1)[0] + '>'
    ident = re.search(r'\bid="([^"]+)"', tag).group(1)
    matches = []
    for m in SECTION.finditer(source):
        section = m.group()
        head = section.split('>', 1)[0] + '>'
        if (re.search(r'\bid=["\']'+re.escape(ident)+r'["\']', head)
                or (page.get('marker') not in (None, '<section>') and head == page.get('marker'))
                or '<summary>'+page.get('first','__EV_NO_MATCH__')+'</summary>' in section):
            matches.append(m)
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one FAQ section ({ident}), got {len(matches)}')
    m = matches[0]
    source = source[:m.start()] + wanted + source[m.end():]
    footers = list(FOOTER.finditer(source))
    if len(footers) != 1:
        raise ValueError(f'Expected one footer, got {len(footers)}')
    f = footers[0]
    footer = CSS.sub('', f.group())
    seen = set()
    def replace_link(m):
        link = m.group()
        head = link.split('>', 1)[0]
        href = re.search(r'\bhref=(["\'])(.*?)\1', head, re.I)
        if not href:
            return link
        from urllib.parse import urlsplit
        host = (urlsplit(href.group(2)).hostname or '').lower()
        network = next((n for n in NETWORKS if host == n+'.com' or host.endswith('.'+n+'.com')), None)
        if not network:
            return link
        if network in seen:
            return ''
        seen.add(network)
        # Preserve original tracking, classes, target and destination; change only visual icon and marker.
        head = re.sub(r'\sdata-ev-social=(["\']).*?\1', '', head)
        inner = page['social'][network].split('>',1)[1]
        return head + f' data-ev-social="{network}">' + inner
    footer = ANCHOR.sub(replace_link, footer)
    missing = [page['social'][n] for n in NETWORKS if n not in seen]
    if missing:
        footer = re.sub(r'</footer\s*>$', lambda _: '<div class="ev-footer-social">'+''.join(missing)+'</div></footer>', footer, flags=re.I)
    opening = footer.split('>',1)[0]
    opening = re.sub(r'\sdata-ev-social-footer=(["\']).*?\1', '', opening)
    footer = opening+' data-ev-social-footer="20261228">'+page['css']+footer.split('>',1)[1]
    return source[:f.start()]+footer+source[f.end():]

def apply_seo_faq(dist=None, languages=('es','en')):
    dist = Path(dist) if dist is not None else ROOT/'dist'
    config = json.loads((ROOT/'seo_faq_content.json').read_text(encoding='utf-8'))
    outputs = []
    for language in languages:
        path = dist/('en/index.html' if language=='en' else 'index.html')
        data = config['/en/' if language=='en' else '/']
        original = path.read_text(encoding='utf-8')
        result = render(original,data)
        if render(result,data) != result:
            raise ValueError(f'FAQ render is not idempotent: {path}')
        outputs.append((path,result))
    for path,result in outputs:
        path.write_text(result,encoding='utf-8')
    return [path for path,_ in outputs]

if __name__ == '__main__':
    apply_seo_faq()
