"""Apply the approved payment / insurance layout to either landing language."""
import re

BRANDS = [('gnp-classic', 'GNP Seguros', 'gnp'), ('metlife', 'MetLife', 'metlife'),
          ('axa', 'AXA', 'axa'), ('monterrey', 'Seguros Monterrey New York Life', 'monterrey'),
          ('atlas', 'Seguros Atlas', 'atlas')]


def icon(kind):
    shape = ('<rect x="2" y="5" width="20" height="15" rx="3"/><path d="M2 10h20M6 16h4"/>'
             if kind == 'card' else '<path d="m12 2 9 4v6c0 5-9 10-9 10S3 17 3 12V6l9-4Z"/><path d="m8 12 3 3 5-6"/>')
    return ('<svg class="ev-finance-icon" width="28" height="28" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true" focusable="false">' + shape + '</svg>')


def insurers(english):
    label = 'Insurance companies' if english else 'Aseguradoras'
    more = 'and more' if english else 'y más'
    items = ''.join(f'<li class="ev-insurer-logo ev-insurer-logo--{key}"><img class="ev-insurer-image" '
                    f'src="/assets/insurers/{file}.png" alt="{name}" loading="lazy" decoding="async"></li>'
                    for file, name, key in BRANDS)
    return ('<!-- insurer-logos:start --><ul class="ev-insurer-logos" aria-label="' + label + '">' + items
            + '<li class="ev-insurer-more">' + more + '</li></ul><!-- insurer-logos:end -->')


def cards(english):
    label = 'Payment card brands' if english else 'Tarjetas de crédito'
    items = ''.join(f'<li class="ev-payment-logo ev-payment-logo--{key}"><img src="/assets/payments/{file}" '
                    f'alt="{name}" loading="lazy" decoding="async"></li>' for key, file, name in
                    [('mastercard', 'mastercard.svg', 'Mastercard'), ('visa', 'visa.png', 'Visa'),
                     ('amex', 'amex.svg', 'American Express')])
    return f'<ul class="ev-payment-logos" aria-label="{label}">{items}</ul>'


def payment_card(paragraphs, english):
    title = 'Interest-free installments' if english else 'Meses sin intereses'
    if not paragraphs:
        text = ('Ask about participating cards, terms and minimum amounts for your care.' if english else
                'Consulta tarjetas participantes, plazos y montos mínimos aplicables a tu atención.')
        paragraphs = '<p>' + text + '</p>'
    return ('<article class="ev-finance-card ev-finance-card--payment"><h3 class="ev-finance-heading">'
            + icon('card') + '<span>' + title + '</span></h3>' + paragraphs + cards(english) + '</article>')


def insurance_card(paragraphs, english):
    title = 'Insurance companies' if english else 'Aseguradoras'
    return ('<article class="ev-finance-card ev-finance-card--insurance"><h3 class="ev-finance-heading">'
            + icon('shield') + '<span>' + title + '</span></h3>' + insurers(english) + paragraphs + '</article>')


def paragraphs(html):
    return ''.join(re.findall(r'<p\b[^>]*>.*?</p>', html, re.S))


def update_payments(content):
    english = bool(re.search(r'<html[^>]+lang=[\"\']en', content))
    content = re.sub(r'(/insurance-logos\.css)(?:\?[^\"\']*)?', r'\1?v=20261224-payments-2', content)
    sections = [m for m in re.finditer(r'<section\b[^>]*>.*?</section>', content, re.S)
                if 'ev-insurer-logos' in m.group()]
    if len(sections) != 1:
        raise ValueError(f'Expected one insurance section, found {len(sections)}')
    match = sections[0]
    section = match.group()
    if 'ev-finance-card--payment' in section:
        return content
    articles = list(re.finditer(r'<article\b[^>]*>.*?</article>', section, re.S))
    if articles:
        if len(articles) not in (2, 3) or 'ev-insurer-logos' not in articles[1].group():
            raise ValueError('Payment cards are not in their expected order')
        replacements = [payment_card(paragraphs(articles[0].group()), english),
                        insurance_card(paragraphs(articles[1].group()), english)]
        if len(articles) == 3:
            replacements.append(articles[2].group().replace('<article', '<article class="ev-finance-detail"', 1))
        for article, replacement in reversed(list(zip(articles, replacements))):
            section = section[:article.start()] + replacement + section[article.end():]
        section, count = re.subn(r'(<div\b[^>]*class=[\"\'])(payment-grid|payments)([\"\'])',
                                r'\1\2 ev-finance-grid\3', section, count=1)
        if count != 1:
            raise ValueError('Payment grid was not found')
        opening = re.match(r'<section\b[^>]*>', section).group()
        if 'class=' in opening:
            new_opening = re.sub(r'class=([\"\'])', r'class=\1ev-finance-section ', opening, count=1)
        else:
            new_opening = opening[:-1] + ' class="ev-finance-section">'
        section = new_opening + section[len(opening):]
    else:
        title = 'Payment options.' if english else 'Facilidades de pago.'
        section = ('<section class="ev-insurance-section ev-finance-section" id="aseguradoras" '
                   'aria-labelledby="ev-insurance-title"><div class="ev-finance-wrap">'
                   f'<h2 id="ev-insurance-title">{title}</h2><div class="ev-finance-grid">'
                   + payment_card('', english) + insurance_card(paragraphs(section), english)
                   + '</div></div></section>')
    return content[:match.start()] + section + content[match.end():]
