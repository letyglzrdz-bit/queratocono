from pathlib import Path
from lxml import html, etree
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import json, re, shutil

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {".": "queratocono"}
common = json.loads((ROOT / "translations/en.json").read_text())
local = {".": {}}
CSS = '''/* Shared, keyboard-accessible language navigation. */
.language-switcher{display:inline-flex!important;align-items:center;gap:2px!important;padding:3px;border:1px solid #cbdde9;border-radius:999px;background:#fff;flex:0 0 auto;line-height:1.2;position:relative;z-index:3}
.language-switcher a{display:inline-flex!important;align-items:center;justify-content:center;min-height:36px;padding:8px 10px!important;border-radius:999px;color:#24465c!important;font-family:inherit;font-size:13px;font-weight:600;line-height:1.2;text-decoration:none!important;white-space:nowrap}
.language-switcher a[aria-current="page"]{background:#1266b1!important;color:white!important}
.language-switcher a:focus-visible{outline:3px solid #10a19c;outline-offset:3px}
.language-short{display:none}.header-inner{gap:clamp(10px,1.5vw,24px)}
html[lang="en"] .hero h1{overflow-wrap:normal}html[lang="en"] .button{white-space:normal;text-align:center}
@media(max-width:1100px){.header-inner{flex-wrap:wrap;row-gap:8px}.header-inner>.brand{margin-right:auto}.header-inner>.language-switcher{margin-left:auto}.header-inner>.header-cta,.header-inner>.header-book{display:none!important}}
@media(max-width:600px){.language-switcher a{min-width:38px;min-height:38px;padding:7px!important}.language-long{display:none}.language-short{display:inline}.header-inner{gap:8px!important;flex-wrap:nowrap!important}.header-inner>.brand{flex-shrink:1;min-width:0}.header-inner>.language-switcher{flex-shrink:0}.header-inner>.menu-toggle{flex-shrink:0}.header-inner>a.button{display:none!important}}
'''
SELECTOR_JS = '''document.querySelectorAll('.language-switcher a').forEach(link=>{link.addEventListener('click',()=>{const next=new URL(link.href);next.hash=location.hash;const current=new URL(location.href);for(const [key,value] of current.searchParams){if(/^utm_/.test(key)||['gclid','gbraid','wbraid','fbclid','ttclid'].includes(key))next.searchParams.set(key,value);}link.href=next.href;});});'''

def translate_text(value, mapping):
    if not value: return value
    stripped=value.strip()
    if stripped in mapping:
        return value[:len(value)-len(value.lstrip())]+mapping[stripped]+value[len(value.rstrip()):]
    return value

def english_href(value, host, topic):
    u=urlsplit(value)
    if u.hostname in ['wa.me','api.whatsapp.com','web.whatsapp.com']:
        q=dict(parse_qsl(u.query))
        if 'text' in q: q['text']=f'Hello, I would like information about {topic} at Enlace Visual. Could you help me arrange an appointment?'
        return urlunsplit((u.scheme,u.netloc,u.path,urlencode(q),u.fragment))
    if u.hostname in ['lasik.enlacevisual.com.mx', 'catarata.enlacevisual.com.mx', 'queratocono.enlacevisual.com.mx', 'estudios.enlacevisual.com.mx', 'ojoseco.enlacevisual.com.mx'] and u.path in ['', '/']:
        return urlunsplit((u.scheme,u.netloc,'/en/',u.query,u.fragment))
    return value

def translate_js(source,mapping):
    # Translate complete string literals without modifying identifiers or control flow.
    for es,en in sorted(mapping.items(),key=lambda x:len(x[0]),reverse=True):
        for quote in ["'",'"']:
            token=quote+es.replace('\\','\\\\').replace(quote,'\\'+quote)+quote
            source=source.replace(token,json.dumps(en,ensure_ascii=False))
    for es,en in {
      'Ampliar imagen de ${':'Enlarge image of ${','>Ampliar imagen<':'>Enlarge image<',
      'Ampliar imagen ${':'Enlarge image ${','Ver imagen ${':'View image ${',
      'Imagen ${':'Image ${',', imagen ${':', image ${','Ver fotografía ${':'View photograph ${',
      'Pregunta ${':'Question ${','} de ${':'} of ${','} de 4':'} of 4','} de 6':'} of 6',
      'Ver ${study.name}':'View ${study.name}','${count} estudios encontrados':'${count} tests found'
    }.items():source=source.replace(es,en)
    source=re.sub(r'(?<=[\'"`])assets/','/assets/',source)
    return source

def recursive_translate(x,mapping):
    if isinstance(x,str):
        if x.startswith('assets/'):return '/'+x
        return mapping.get(x,x)
    if isinstance(x,list):return [recursive_translate(v,mapping) for v in x]
    if isinstance(x,dict):return {k:recursive_translate(v,mapping) for k,v in x.items()}
    return x

untranslated={}
for repo,host in HOSTS.items():
    dist=ROOT/repo/'dist';en_dir=dist/'en';en_dir.mkdir(exist_ok=True)
    mapping={**common,**local[repo]}
    original=(dist/'index.html').read_text()
    topic={'lasik':'laser vision correction','catarata':'cataract surgery','queratocono':'keratoconus care','estudios':'eye tests','ojoseco':'dry eye care'}[host]
    for lang in ['es','en']:
        doc=html.fromstring(original)
        doc.set('lang','en' if lang=='en' else 'es-MX')
        head=doc.find('head');body=doc.find('body')
        for old in doc.xpath('//*[@class="language-switcher"] | //link[@href="/language-switcher.css"] | //script[@src="/language-switcher.js"]'):
            old.getparent().remove(old)
        for old in head.xpath('./link[@rel="canonical" or @hreflang]'):old.getparent().remove(old)
        url=f'https://{host}.enlacevisual.com.mx/'
        head.append(etree.Element('link',rel='canonical',href=url+('en/' if lang=='en' else '')))
        for code,suffix in [('es',''),('en','en/'),('x-default','')]:head.append(etree.Element('link',rel='alternate',hreflang=code,href=url+suffix))
        head.append(etree.Element('link',rel='stylesheet',href='/language-switcher.css'))
        script=etree.Element('script',src='/language-switcher.js',defer='defer');script.text='';head.append(script)
        if lang=='en':
            for node in doc.iter():
                if not isinstance(node.tag,str):continue
                if node.tag not in ['script','style']:
                    node.text=translate_text(node.text,mapping)
                node.tail=translate_text(node.tail,mapping)
                for k,v in list(node.attrib.items()):
                    if k in ['alt','title','aria-label','aria-roledescription','placeholder','data-caption','data-filter','data-category']:
                        node.set(k,mapping.get(v,v))
                    if k=='content' and (node.get('name')=='description' or node.get('property') in ['og:title','og:description']):node.set(k,mapping.get(v,v))
                    if k in ['src','href','data-zoom','data-full']:
                        if v.startswith(('assets/','styles.css','refinements.css')):node.set(k,'/'+v)
                        elif v.endswith('.js') and not urlsplit(v).scheme and not v.startswith('/'):node.set(k,'/en/'+v)
                        elif k=='href' and node.tag=='a':node.set(k,english_href(v,host,topic))
                if node.tag=='meta' and node.get('property')=='og:image':
                    path=urlsplit(node.get('content','')).path
                    if path.startswith('/assets/'):node.set('content',url.rstrip('/')+path)
                if node.tag=='meta' and node.get('property')=='og:locale':node.set('content','en_US')
            if repo=='estudios':
                # The original filters use human-readable categories as their data values.
                pass
        switch=etree.Element('div',{'class':'language-switcher','role':'navigation','aria-label':'Language' if lang=='en' else 'Idioma'})
        for code,label,short,path in [('es','Español','ES','/'),('en','English','EN','/en/')]:
            a=etree.SubElement(switch,'a',href=path,hreflang=code,lang=code,title=label)
            if code==lang:a.set('aria-current','page')
            etree.SubElement(a,'span',{'class':'language-long'}).text=label
            etree.SubElement(a,'span',{'class':'language-short'}).text=short
        header=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," header-inner ")]')[0]
        # Keep the selector outside the collapsible mobile navigation.
        menu=header.xpath('./button[contains(@class,"menu-toggle")]')
        header.insert(header.index(menu[0]) if menu else len(header),switch)
        output=html.tostring(doc,encoding='unicode',method='html',doctype='<!doctype html>')
        (en_dir/'index.html' if lang=='en' else dist/'index.html').write_text(output)
    (dist/'language-switcher.css').write_text(CSS)
    (dist/'language-switcher.js').write_text(SELECTOR_JS)
    for source in dist.glob('*.js'):
        if source.name=='language-switcher.js':continue
        (en_dir/source.name).write_text(translate_js(source.read_text(),mapping))
    for source in dist.glob('*.json'):
        (en_dir/source.name).write_text(json.dumps(recursive_translate(json.loads(source.read_text()),mapping),ensure_ascii=False,indent=2))
    sitemap = '<' + '?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
    for suffix in ['', 'en/']:
        sitemap += f'<url><loc>{url}{suffix}</loc><xhtml:link rel="alternate" hreflang="es" href="{url}"/><xhtml:link rel="alternate" hreflang="en" href="{url}en/"/></url>'
    (dist/'sitemap.xml').write_text(sitemap + '</urlset>\n')
    if not (dist/'robots.txt').exists():
        (dist/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {url}sitemap.xml\n')
print('Spanish and English landing pages built.')

# Apply the approved bilingual FAQ and footer after language generation.
import sys
sys.path.insert(0, str(ROOT))
from seo_faq import apply_seo_faq
apply_seo_faq(ROOT / "dist")
