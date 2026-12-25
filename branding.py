"""Apply the shared insurer logos after building either language of a landing."""
from pathlib import Path
import re

BRANDS = [('gnp', 'GNP Seguros'), ('metlife', 'MetLife'), ('axa', 'AXA'),
          ('monterrey', 'Seguros Monterrey New York Life'), ('atlas', 'Seguros Atlas')]


def insurer_logos(english=False):
    label = 'Insurance companies' if english else 'Aseguradoras'
    items = ''.join(
        f'<li class="ev-insurer-logo ev-insurer-logo--{key}"><img class="ev-insurer-image" '
        f'src="/assets/insurers/{key}.png" alt="{name}" loading="lazy" decoding="async"></li>'
        for key, name in BRANDS)
    return f'<!-- insurer-logos:start --><ul class="ev-insurer-logos" aria-label="{label}">{items}</ul><!-- insurer-logos:end -->'


def update_html(content):
    english = bool(re.search(r'<html[^>]+lang=[\"\']en', content))
    if 'insurance-logos.css' not in content:
        content = content.replace('</head>', '<link rel="stylesheet" href="/insurance-logos.css?v=20261224-1"></head>')
    if '<!-- insurer-logos:start -->' not in content:
        inserted = False

        def add_to_heading(match):
            nonlocal inserted
            plain = re.sub(r'<[^>]+>', '', match.group()).lower()
            if not inserted and re.search(r'aseguradoras|seguros (?:y|de)|\binsurance\b', plain):
                inserted = True
                return match.group() + insurer_logos(english)
            return match.group()

        content = re.sub(r'<h3\b[^>]*>.*?</h3>', add_to_heading, content, flags=re.S)
        if not inserted:
            title = 'Insurance companies' if english else 'Aseguradoras'
            text = ('We can help with medical paperwork. Coverage and approval depend on your policy and insurer.' if english else
                    'Te orientamos con la documentación médica. La cobertura y autorización dependen de tu póliza y aseguradora.')
            section = ('<section class="ev-insurance-section" id="aseguradoras" aria-labelledby="ev-insurance-title">'
                       '<div class="ev-insurance-panel"><div class="ev-insurance-copy">'
                       f'<h2 id="ev-insurance-title">{title}</h2><p>{text}</p></div>'
                       + insurer_logos(english) + '</div></section>')
            contact = re.search(r'<section\b[^>]*\bid=[\"\'](?:contacto|contact)[\"\'][^>]*>', content)
            if not contact:
                raise ValueError('No insurance heading or contact section was found')
            content = content[:contact.start()] + section + content[contact.start():]

    if 'glaucoma.enlacevisual.com.mx' in content and 'google-rating-badge' in content:
        if 'review-branding.css' not in content:
            content = content.replace('</head>', '<link rel="stylesheet" href="/review-branding.css?v=20261224-1"></head>')
        content = content.replace('<span class="google-g" aria-label="Google">G</span>',
                                  '<img class="google-mark" src="/assets/google-g.svg" width="24" height="24" alt="Google" loading="lazy">')
        content = content.replace('<b class="google-g">G</b>',
                                  '<img class="google-mark" src="/assets/google-g.svg" width="24" height="24" alt="" aria-hidden="true">')
        if 'class="reviews-overview"' not in content:
            def arrange_reviews(match):
                block = match.group()
                block = block.replace('<div class="wrap">', '<div class="wrap"><div class="reviews-overview">', 1)
                block, count = re.subn(r'</a>\s*<div class="reviews-grid">', '</a></div><div class="reviews-grid">', block, count=1)
                if count != 1:
                    raise ValueError('Review summary structure was not recognized')
                return block
            content = re.sub(r'<section\b[^>]*\bid="resenas"[^>]*>.*?</section>', arrange_reviews, content, count=1, flags=re.S)
    from payments import update_payments
    return update_payments(content)


def apply_branding(root=None):
    root = Path(root) if root else Path(__file__).resolve().parent
    for relative in ['dist/index.html', 'dist/en/index.html']:
        target = root / relative
        if target.exists():
            before = target.read_text()
            after = update_html(before)
            if after != before:
                target.write_text(after)


if __name__ == '__main__':
    apply_branding()
