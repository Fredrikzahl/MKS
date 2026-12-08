#!/usr/bin/env python3
"""Bygger nettstedet fra src/ til public/ (Vercel) og art/ (forhåndsvisning).

Bilder, filmer, skrifter og js-biblioteker ligger fast i public/img, public/fonts og public/js;
byggesteget skriver bare HTML, CSS og skript på nytt."""
import os, re, shutil, sys

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)

def L(no, en):
    return f'<span class="no">{no}</span><span class="en">{en}</span>'

# Web3Forms-nøkkel for post@kurtsandnes.no (hentes gratis på web3forms.com). Tom = skjemaet viser e-post/SMS-reserven.
WEB3FORMS_KEY = '3777e1d9-5702-450e-980d-34c2da46d988'
TEL = 'tel:+4790555989'
SMS = 'sms:+4790555989?&body=Hei%20Kurt!%20'
MAIL = 'mailto:post@kurtsandnes.no?subject=Br%C3%B8yting%20%2F%20befaring'
_SV = '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
ICONS = {
    'phone': _SV + '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    'sms': _SV + '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
    'mail': _SV + '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
    'cal': _SV + '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
    'card': _SV + '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="12" r="2.5"/><path d="M14 10h5M14 14h4"/></svg>',
    'arrow': _SV + '<path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    'fb': _SV + '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>',
}
def I(n): return ICONS[n]

NAV = [('index.html', 'Hjem', 'Home'), ('om-oss.html', 'Om oss', 'About'), ('maskinpark.html', 'Maskinpark', 'Fleet'),
       ('referanser.html', 'Referanser', 'References'), ('galleri.html', 'Galleri', 'Gallery')]

def header(active, home):
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{L(n, e)}</a>' for h, n, e in NAV)
    cta = f'<a class="btn" href="{"#kontakt" if home else "index.html#kontakt"}">{L("Be om befaring", "Request a site visit")}</a>'
    return f'''<header class="top">
  <a class="brand" href="index.html" aria-label="Kurt Sandnes AS">
    <img src="img/logo-mks-sm.png" alt="Maskinentreprenør Kurt Sandnes AS" width="360" height="212">
  </a>
  <div class="right">
    <nav class="nav" id="nav" aria-label="Meny">{links}{cta}</nav>
    <a class="top-tel" href="{TEL}" aria-label="Ring Kurt på 905 55 989">{I("phone")}<span>905 55 989</span></a>
    <button class="lang" type="button">EN</button>
  </div>
</header>'''

FOOTER = lambda: f'''<footer>
  <div class="wrap">
    <div class="foot">
      <div class="lockup"><img src="img/logo-mks.png" alt="Maskinentreprenør Kurt Sandnes AS" width="720" height="424" loading="lazy"></div>
      <div><h4>{L("Kontakt", "Contact")}</h4><p>Kurt Sandnes<br><a href="{TEL}">{I("phone")}905 55 989</a><br><a href="{SMS}">{I("sms")}{L("Send SMS", "Send a text")}</a><br><a href="{MAIL}">{I("mail")}post@kurtsandnes.no</a><br><a href="https://www.facebook.com/sandneskurt/" rel="noopener" target="_blank">{I("fb")}Facebook</a><br><a href="kurt-sandnes.vcf" download>{I("card")}{L("Lagre kontakt", "Save contact")}</a></p></div>
      <div><h4>{L("Firmaadresse", "Company address")}</h4><p>Langsundveien 918<br>9130 Hansnes</p></div>
      <div><h4>{L("Verksted", "Workshop")}</h4><p>Alkevegen 10B<br>9015 Tromsø</p></div>
    </div>
    <div class="legal"><span>Org.nr. 989 510 800</span><span>{L("Etablert mars 1997", "Established March 1997")}</span><span>{L("Brøyting og vintervedlikehold i Tromsø", "Snow clearing and winter maintenance in Tromsø")}</span><a href="personvern.html">{L("Personvern", "Privacy")}</a></div>
  </div>
</footer>'''

def mcta(home):
    k = '#kontakt' if home else 'index.html#kontakt'
    return (f'<nav class="mcta" aria-label="{"Kontakt Kurt"}">'
            f'<a class="mc call" href="{TEL}">{I("phone")}<span>{L("Ring Kurt", "Call")}</span></a>'
            f'<a class="mc" href="{SMS}">{I("sms")}<span>SMS</span></a>'
            f'<a class="mc" href="{MAIL}">{I("mail")}<span>{L("E-post", "Email")}</span></a>'
            f'<a class="mc" href="{k}">{I("cal")}<span>{L("Befaring", "Site visit")}</span></a></nav>')

def cta_band():
    return f'''<section class="band alt cta-band"><div class="wrap sec-head" style="margin-block:0">
  <p class="eyebrow">{L("Kontakt", "Contact")}</p>
  <h2>{L("Klar for vinteren?", "Ready for winter?")}</h2>
  <p class="lede">{L("Fortell oss hva du trenger, så avtaler vi en befaring.", "Tell us what you need and we will arrange a site visit.")}</p>
  <div class="ctas"><a class="btn" href="{TEL}">{I("phone")}{L("Ring Kurt · 905 55 989", "Call Kurt · +47 905 55 989")}</a><a class="btn ghost" href="index.html#kontakt">{I("cal")}{L("Be om befaring", "Request a site visit")}</a><a class="btn ghost" href="{SMS}">{I("sms")}{L("Send SMS", "Send a text")}</a></div>
</div></section>'''

def page(name):
    raw = open(os.path.join(SRC, 'pages', name), encoding='utf-8').read()
    m = re.match(r'<!--\s*title:(.*?)\|\s*desc:(.*?)\|\s*home:(\d)\s*-->\n', raw)
    title, desc, home = m.group(1).strip(), m.group(2).strip(), m.group(3) == '1'
    body = raw[m.end():]
    body = body.replace('{{L(', '{{L(')
    body = re.sub(r'\{\{L\("(.*?)",\s*"(.*?)"\)\}\}', lambda mm: L(mm.group(1), mm.group(2)), body, flags=re.S)
    body = body.replace('{{CTA}}', cta_band())
    body = re.sub(r'\{\{I:(\w+)\}\}', lambda mm: I(mm.group(1)), body)
    body = body.replace('{{TEL}}', TEL).replace('{{SMS}}', SMS).replace('{{MAIL}}', MAIL).replace('{{WEB3FORMS_KEY}}', WEB3FORMS_KEY)
    if '{{GALLERY}}' in body:
        import subprocess
        gdir = os.path.join(ROOT, 'public', 'img', 'g'); items = []
        names = sorted(os.listdir(gdir)); f = [n for n in names if n.startswith('f')]; c = [n for n in names if n.startswith('c')]
        order = []
        while f or c:
            order += f[:3]; f = f[3:]
            order += c[:1]; c = c[1:]
        for n in order:
            w, h = subprocess.check_output(['identify', '-format', '%w %h', os.path.join(gdir, n)]).decode().split()
            items.append(f'<li><button type="button" class="frame" aria-label="Vis bilde {len(items)+1} i stor størrelse"><img src="img/g/{n}" alt="Fra vinterdriften" data-alt-en="From the winter work" width="{w}" height="{h}" loading="lazy" decoding="async"></button></li>')
        body = body.replace('{{GALLERY}}', ''.join(items))
    return title, desc, home, header(name, home) + '\n<main id="main">\n' + body + '\n</main>\n' + FOOTER() + '\n' + mcta(home)

def fonts_css():
    faces = [('Big Shoulders Display', 'big-shoulders-display', [('600','normal'),('800','normal'),('900','normal')]),
             ('Barlow', 'barlow', [('400','normal'),('400','italic'),('500','normal'),('600','normal')]),
             ('IBM Plex Mono', 'ibm-plex-mono', [('400','normal'),('500','normal')])]
    out = []
    for fam, slug, vs in faces:
        for w, st in vs:
            for sub, rng in (('latin', 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'),):
                fn = f'{slug}-{sub}-{w}-{st}.woff2'
                out.append(f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:swap;src:url(fonts/{fn}) format('woff2');unicode-range:{rng}}}")
    return '\n'.join(out), [(slug, f'{slug}-latin-{w}-{st}.woff2') for fam, slug, vs in faces for w, st in vs]

GFONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@600;800;900&family=Barlow:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap">'
CDN = ['https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js', 'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js', 'https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js']
LOCAL = ['js/gsap.min.js', 'js/ScrollTrigger.min.js', 'js/lenis.min.js']

def build(target):
    out = os.path.join(ROOT, target)
    css = open(os.path.join(SRC, 'site.css'), encoding='utf-8').read()
    sitejs = open(os.path.join(SRC, 'site.js'), encoding='utf-8').read()
    filmjs = open(os.path.join(SRC, 'film.js'), encoding='utf-8').read()
    pub = os.path.join(ROOT, 'public')
    if target == 'public':
        ff, files = fonts_css()
        open(os.path.join(out, 'site.css'), 'w', encoding='utf-8').write(ff + '\n' + css)
        open(os.path.join(out, 'site.js'), 'w', encoding='utf-8').write(sitejs)
        open(os.path.join(out, 'film.js'), 'w', encoding='utf-8').write(filmjs)
    else:
        if os.path.isdir(out): shutil.rmtree(out)
        shutil.copytree(os.path.join(pub, 'img'), os.path.join(out, 'img'))
    for name in sorted(os.listdir(os.path.join(SRC, 'pages'))):
        title, desc, home, body = page(name)
        libs = LOCAL if target == 'public' else CDN
        scripts = ''.join(f'<script src="{s}"></script>' for s in libs)
        if target == 'public':
            head = f'<link rel="preload" href="fonts/big-shoulders-display-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="site.css">'
            scripts += '<script src="site.js"></script>' + ('<script src="film.js"></script>' if home else '')
        else:
            head = GFONTS + f'<style>{css}</style>'
            scripts += f'<script>{sitejs}</script>' + (f'<script>{filmjs}</script>' if home else '')
        cls = 'home' if home else 'sub'
        meta = f'<title>{title}</title><meta name="description" content="{desc}"><meta name="claude:viewport-fit-sides" content="cover"><meta name="theme-color" content="#0C1626"><meta name="google-site-verification" content="lVLMou-ygOiH3DfQYFlweeve9Ye1BeIrxDxHJrf4130" /><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://kurtsandnes.no/img/og.jpg"><meta property="og:type" content="website"><meta property="og:locale" content="nb_NO"><meta name="twitter:card" content="summary_large_image">'
        # forhåndsvisningen (art) får hjem-siden uten eget dokument-skall
        if target == 'art' and home:
            html = f'{meta}{head}\n{body}<script>document.body.classList.add("{cls}")</script>{scripts}'
        else:
            html = f'<!doctype html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">{meta}<link rel="icon" href="img/favicon.png">{head}</head><body class="{cls}"><a class="skip" href="#main">{L("Hopp til innhold", "Skip to content")}</a>{body}{scripts}</body></html>'
        open(os.path.join(out, name), 'w', encoding='utf-8').write(html)
    if target == 'public':
        base = 'https://kurtsandnes.no/'
        open(os.path.join(out, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
        urls = ''.join(f'<url><loc>{base}{"" if n == "index.html" else n}</loc></url>' for n in sorted(os.listdir(os.path.join(SRC, 'pages'))))
        open(os.path.join(out, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    print('built', target)

if __name__ == '__main__':
    for t in (sys.argv[1:] or ['public']): build(t)
