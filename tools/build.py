# -*- coding: utf-8 -*-
"""Generates the DigitalByD pages from tools/catalog.py.

Run from the repository root:  python3 tools/build.py
Writes: index.html, shop.html, contact.html, cosul-meu.html, 404.html,
invitatii.html and js/catalog.js. Edit the catalog or the templates here,
never the generated files, or the next build will overwrite the change.
"""
import json
import hashlib
import re
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(__file__))
from catalog import CATEGORIES, FEATURED, PACKAGE_SUMMARY, PRODUCTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://digitalbyd.com"
FORM_ENDPOINT = "https://formspree.io/f/mvkkqonk"


def _digest(paths):
    """Short content hash, so browsers fetch a file again as soon as it changes."""
    h = hashlib.sha1()
    for path in paths:
        full = os.path.join(ROOT, path)
        files = [full] if os.path.isfile(full) else sorted(
            os.path.join(d, f) for d, _, fs in os.walk(full) for f in fs
            if f.endswith((".html", ".css", ".js")))
        for f in files:
            with open(f, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()[:10]


VERSION = _digest(["css/site.css", "js/site.js", "storefront.js", "tools/catalog.py", "tools/build.py"])

BY_KEY = {p["key"]: p for p in PRODUCTS}
CAT = {c["slug"]: c for c in CATEGORIES}


def e(text):
    return escape(str(text), quote=True)


# ---------------------------------------------------------------- icons
def icon(name, cls="icon"):
    paths = {
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "arrow-up": '<path d="M7 17 17 7M8 7h9v9"/>',
        "bag": '<path d="M6 8h12l-1 12H7L6 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
        "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
        "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>',
        "rsvp": '<path d="M4 6.5h16v11H4z"/><path d="m4 7 8 6 8-6"/>',
        "music": '<path d="M9 18V6l11-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
        "spark": '<path d="M12 3.5 14.4 9l5.6.5-4.3 3.7 1.3 5.6L12 15.9 7 18.8l1.3-5.6L4 9.5 9.6 9z"/>',
        "qr": '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4z"/><path d="M14 14h2v2h-2zM18 14h2M14 18h2v2M18 18h2v2h-2"/>',
        "menu": '<path d="M4 8h16M4 16h16"/>',
        "chev": '<path d="m9 6 6 6-6 6"/>',
        "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
        "card": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3 10h18"/>',
        "chat": '<path d="M4.5 19.5 6 15.6A7.5 7.5 0 1 1 9 18.6z"/><path d="M9.5 9.5c0 2.5 2.5 5 5 5"/>',
        "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            f'{paths[name]}</svg>')


# -------------------------------------------------------------- helpers
def price_from(p):
    if "packages" in p:
        return min(pr for _, pr, _ in p["packages"])
    return p["price"]


def price_label(p, short=False):
    if "packages" in p:
        return f"de la {price_from(p)} lei"
    unit = f" / {p['unit']}" if p.get("unit") else ""
    return f"{p['price']} lei{unit}"


def tier_range(name):
    prices = [pr for p in PRODUCTS for n, pr, _ in p.get("packages", []) if n == name]
    lo, hi = min(prices), max(prices)
    return (f"{lo}", None) if lo == hi else (f"{lo}–{hi}", None)


def products_in(cat):
    return [p for p in PRODUCTS if p["cat"] == cat]


# ------------------------------------------------------------ fragments
def head(title, description, path, prefix="", noindex=False, extra=""):
    canonical = f"{SITE}/{path}" if path else f"{SITE}/"
    robots = '\n    <meta name="robots" content="noindex, follow">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="ro">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{e(title)}</title>
    <meta name="description" content="{e(description)}">{robots}
    <meta name="theme-color" content="#FBF8F3">
    <link rel="canonical" href="{canonical}">
    <link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
    <link rel="icon" href="{prefix}favicon-32.png" type="image/png" sizes="32x32">
    <link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="DigitalByD Studio">
    <meta property="og:locale" content="ro_RO">
    <meta property="og:title" content="{e(title)}">
    <meta property="og:description" content="{e(description)}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{SITE}/img/og-digitalbyd.jpg">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="DigitalByD Studio – invitații digitale pentru nuntă și botez">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{prefix}css/site.css?v={VERSION}">
    <script src="{prefix}js/site.js?v={VERSION}" defer></script>{extra}
</head>"""


NAV = [
    ("nunta", "Nuntă", "shop.html#nunta"),
    ("botez", "Botez", "shop.html#botez"),
    ("evenimente", "Evenimente", "shop.html#evenimente"),
    ("extra", "QR & extra", "shop.html#extra"),
    ("preturi", "Prețuri", "index.html#preturi"),
    ("contact", "Contact", "contact.html"),
]


def header(active="", prefix=""):
    links = []
    for key, label, href in NAV:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{prefix}{href}" data-nav="{key}"{cur}>{label}</a>')
    nav = "\n                ".join(links)
    home = prefix or "index.html"
    return f"""<body>
<a class="skip-link" href="#main">Sari la conținut</a>
<div class="topbar">
    <div class="wrap topbar-inner">
        <span>{icon("eye")} Previzualizare gratuită pentru fiecare model</span>
        <span class="topbar-sep" aria-hidden="true"></span>
        <span>{icon("card")} Fără plată online</span>
        <span class="topbar-sep" aria-hidden="true"></span>
        <span>{icon("clock")} Răspuns în 1–2 zile</span>
    </div>
</div>
<header class="site-header" data-header>
    <div class="wrap header-inner">
        <a href="{home}" class="brand" aria-label="DigitalByD Studio – pagina principală">
            <span class="brand-word">digital<em>by</em>d</span>
            <span class="brand-sub">Invitation Studio</span>
        </a>
        <nav class="main-nav" id="mainNav" aria-label="Navigare principală">
            <div class="main-nav-links">
                {nav}
            </div>
            <div class="main-nav-foot">
                <a href="{prefix}contact.html" class="btn btn-dark">Comandă personalizată {icon("arrow")}</a>
                <p>Previzualizare gratuită · Fără plată online · Răspuns în 1–2 zile</p>
            </div>
        </nav>
        <div class="header-actions">
            <a href="{prefix}contact.html" class="btn btn-outline btn-sm header-cta">Comandă personalizată</a>
            <a href="{prefix}cosul-meu.html" class="cart-button" data-cart-link aria-label="Coșul meu">
                {icon("bag")}
                <span class="cart-count is-empty" data-cart-count>0</span>
            </a>
            <button class="menu-toggle" type="button" data-menu-toggle aria-expanded="false" aria-controls="mainNav" aria-label="Deschide meniul">
                <span></span><span></span>
            </button>
        </div>
    </div>
</header>"""


def footer(prefix=""):
    home = prefix or "index.html"
    cols_collection = "".join(
        f'\n                <a href="{prefix}shop.html#{c["slug"]}">{e(c["title"])}</a>' for c in CATEGORIES)
    return f"""<footer class="site-footer">
    <div class="wrap footer-cta">
        <div>
            <p class="eyebrow">Invitația voastră, creată de la zero</p>
            <h2>Nu găsiți exact ce vă doriți?<br><em>Îl creăm împreună.</em></h2>
        </div>
        <a href="{prefix}contact.html" class="btn btn-light">Cere o ofertă personalizată {icon("arrow")}</a>
    </div>
    <div class="wrap footer-main">
        <div class="footer-about">
            <a href="{home}" class="brand brand-light" aria-label="DigitalByD Studio">
                <span class="brand-word">digital<em>by</em>d</span>
                <span class="brand-sub">Invitation Studio</span>
            </a>
            <p>Invitații digitale pentru nuntă, botez și evenimente speciale, create cu grijă pentru momentele pe care vrei să le ții minte.</p>
        </div>
        <nav class="footer-col" aria-label="Colecție">
            <span class="footer-title">Colecție</span>{cols_collection}
        </nav>
        <nav class="footer-col" aria-label="Informații">
            <span class="footer-title">Informații</span>
            <a href="{prefix}index.html#cum-functioneaza">Cum funcționează</a>
            <a href="{prefix}index.html#preturi">Pachete și prețuri</a>
            <a href="{prefix}index.html#intrebari">Întrebări frecvente</a>
            <a href="{prefix}contact.html">Comandă personalizată</a>
            <a href="{prefix}cosul-meu.html">Coșul meu</a>
        </nav>
    </div>
    <div class="wrap footer-bottom">
        <span>© 2026 DigitalByD Studio. Toate drepturile rezervate.</span>
        <a href="#main" class="back-top">Înapoi sus {icon("arrow-up")}</a>
    </div>
</footer>"""


def preview_modal():
    return f"""<div class="preview" id="preview" role="dialog" aria-modal="true" aria-labelledby="previewTitle" hidden>
    <div class="preview-backdrop" data-preview-close></div>
    <div class="preview-dialog" tabindex="-1">
        <button class="preview-close" type="button" data-preview-close aria-label="Închide">{icon("close")}</button>
        <div class="preview-media" data-preview-media>
            <div class="device">
                <span class="device-notch" aria-hidden="true"></span>
                <div class="device-screen" data-preview-screen>
                    <iframe data-preview-frame title="Previzualizare" src="about:blank" sandbox="allow-same-origin allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox allow-downloads" loading="lazy" hidden></iframe>
                    <img data-preview-image alt="" hidden>
                </div>
            </div>
            <p class="preview-hint" data-preview-hint>{icon("phone")} Derulează și încearcă: e invitația reală, cu confirmare</p>
        </div>
        <div class="preview-info">
            <p class="eyebrow" data-preview-category></p>
            <h2 id="previewTitle" data-preview-title></h2>
            <p class="preview-desc" data-preview-desc></p>
            <fieldset class="package-picker" data-preview-packages hidden>
                <legend>Alege pachetul</legend>
                <div class="package-options" data-preview-options></div>
            </fieldset>
            <ul class="preview-includes" data-preview-includes hidden></ul>
            <div class="preview-buy">
                <div class="preview-price">
                    <span>Total</span>
                    <strong data-preview-price></strong>
                </div>
                <button type="button" class="btn btn-dark btn-block" data-preview-add>Adaugă în coș {icon("bag")}</button>
                <div class="preview-added" data-preview-added hidden>
                    <span>{icon("check")} Adăugat în coș</span>
                    <a href="cosul-meu.html" class="link-arrow">Finalizează comanda {icon("arrow")}</a>
                </div>
                <p class="preview-note">Nu plătești nimic online. Te contactăm în 1–2 zile pentru confirmare și personalizare.</p>
            </div>
            <div class="preview-share">
                <span>Arată modelul cuiva</span>
                <a class="share-btn share-wa" href="#" target="_blank" rel="noopener" data-share-wa>{icon("chat")} WhatsApp</a>
                <button type="button" class="share-btn" data-share-copy>{icon("link")} <span data-share-copy-label>Copiază linkul</span></button>
            </div>
            <details class="preview-details" data-preview-details-wrap>
                <summary>Ce include și cum se personalizează</summary>
                <div data-preview-details></div>
            </details>
        </div>
    </div>
</div>"""


def scripts(prefix="", catalog=False, store=True):
    out = []
    if catalog:
        out.append(f'<script src="{prefix}js/catalog.js?v={VERSION}"></script>')
    if store:
        out.append(f'<script src="{prefix}storefront.js?v={VERSION}"></script>')
    return "\n".join(out) + "\n</body>\n</html>\n"


def product_card(p, heading="h3"):
    cat = CAT[p["cat"]]
    if "image" not in p:
        items = "".join(f"<li>{icon('check')}{e(i)}</li>" for i in p["includes"])
        featured = " is-featured" if p.get("featured") else ""
        return f"""<article class="plan-card{featured}">
                    <div class="plan-card-top">
                        <span class="chip">{e(p["style"])}</span>
                        <{heading} class="card-title">{e(p["name"])}</{heading}>
                        <p>{e(p["description"])}</p>
                    </div>
                    <ul class="check-list">{items}</ul>
                    <div class="plan-card-foot">
                        <span class="card-price">{price_label(p)}</span>
                        <button type="button" class="btn btn-dark btn-sm" data-preview="{p["key"]}">Comandă {icon("arrow")}</button>
                    </div>
                </article>"""
    phone = " card-media-phone" if p.get("page") else ""
    action = "Previzualizează" if p.get("page") else "Vezi detalii"
    return f"""<article class="product-card">
                    <button type="button" class="card-media{phone}" data-preview="{p["key"]}" aria-label="{action}: {e(p["name"])}">
                        <img src="{p["image"]}" alt="{e(p["name"])} – {e(cat["title"].lower())}" loading="lazy" decoding="async">
                        <span class="card-media-cta">{icon("eye")} {action}</span>
                    </button>
                    <div class="card-body">
                        <div class="card-meta"><span>{e(p["style"])}</span><span>{e(cat["tab"])}</span></div>
                        <{heading} class="card-title"><button type="button" data-preview="{p["key"]}">{e(p["name"])}</button></{heading}>
                        <p class="card-text">{e(p["short"])}</p>
                        <div class="card-foot">
                            <span class="card-price">{price_label(p)}</span>
                            <button type="button" class="link-arrow" data-preview="{p["key"]}">{action} {icon("arrow")}</button>
                        </div>
                    </div>
                </article>"""


# --------------------------------------------------------------- pages
def tiers_html(link_prefix=""):
    rows = []
    meta = {
        "Basic": ("Esențial", ["Detaliile esențiale ale evenimentului", "Confirmări prin contact direct", "Design din colecția DigitalByD"]),
        "Standard": ("Cel mai ales", ["Structură completă și interactivă", "Formular RSVP pentru invitați", "Potrivit pentru majoritatea evenimentelor"]),
        "Premium": ("Experiența completă", ["Personalizare avansată", "RSVP, animații și muzică", "Efecte vizuale extra"]),
    }
    for name in ("Basic", "Standard", "Premium"):
        badge, items = meta[name]
        rng, _ = tier_range(name)
        featured = name == "Standard"
        lis = "".join(f"<li>{icon('check')}{i}</li>" for i in items)
        btn = "btn-light" if featured else "btn-outline"
        rows.append(f"""<article class="tier{' is-featured' if featured else ''}" data-reveal>
                    <div class="tier-head"><span class="tier-name">{name}</span><span class="tier-badge">{badge}</span></div>
                    <p class="tier-price"><span>{rng}</span> lei</p>
                    <p class="tier-sub">în funcție de model</p>
                    <ul class="check-list">{lis}</ul>
                    <a href="{link_prefix}shop.html#nunta" class="btn {btn} btn-block">Alege un model {icon("arrow")}</a>
                </article>""")
    return "\n                ".join(rows)


def faq_items():
    b, s, p = tier_range("Basic")[0], tier_range("Standard")[0], tier_range("Premium")[0]
    return [
        ("Ce este o invitație digitală?",
         "Este o invitație interactivă, gândită pentru telefon: invitații o deschid direct pe ecran și găsesc acolo toate detaliile evenimentului. La pachetele Standard și Premium pot confirma prezența online."),
        ("Pot vedea modelul înainte să comand?",
         "Da. Fiecare model are o previzualizare completă: o deschizi din colecție și o derulezi exact ca pe un telefon, înainte să decizi."),
        ("Care este diferența dintre pachete?",
         f"Basic ({b} lei) conține detaliile esențiale, cu confirmări prin contact. Standard ({s} lei) adaugă o structură completă, interactivă, și formular RSVP. Premium ({p} lei) include personalizare avansată, RSVP, animații, muzică și efecte vizuale extra. Prețul exact depinde de model."),
        ("Cum se face plata?",
         "Pe site nu plătești nimic. După ce trimiți comanda din coș, te contactăm în 1–2 zile pe email sau telefon pentru confirmare, plată și detaliile personalizării."),
        ("Pot cere un design complet personalizat?",
         "Da. Completează formularul de comandă personalizată, spune-ne ce stil îți dorești și revenim cu propunerea potrivită."),
        ("Cum funcționează QR-urile pentru amintiri?",
         "Invitații scanează codul QR de pe masă sau de la intrare și îți trimit pozele și videoclipurile de la eveniment. Codurile se livrează tipărite pe carton gros, cu suport inclus."),
    ]


def build_index():
    cats = [
        ("nunta", "Nuntă", "img/invitatii/minimalist-premium-preview.webp", "Invitații de nuntă"),
        ("botez", "Botez", "img/invitatii/baby-pastel-preview.webp", "Invitații de botez"),
        ("evenimente", "Evenimente", "img/18.webp", "Baluri, aniversări, petreceri"),
        ("extra", "QR & extra", "img/qr-previews/qr-floral-ivory-preview.webp", "QR, Save the Date, Planner"),
    ]
    tiles = []
    for slug, label, img, sub in cats:
        if slug == "extra":
            items = [p for p in PRODUCTS if CAT[p["cat"]].get("extra")]
        else:
            items = products_in(slug)
        lo = min(price_from(p) for p in items)
        tiles.append(f"""<a href="shop.html#{slug}" class="cat-tile" data-reveal>
                <span class="cat-tile-media"><img src="{img}" alt="" loading="lazy" decoding="async"></span>
                <span class="cat-tile-body">
                    <span class="cat-tile-count">{len(items)} modele · de la {lo} lei</span>
                    <span class="cat-tile-title">{label}</span>
                    <span class="cat-tile-sub">{sub} {icon("arrow")}</span>
                </span>
            </a>""")
    featured = "\n                ".join(product_card(BY_KEY[k]) for k in FEATURED)
    steps = [
        ("Alegi modelul", "Răsfoiești colecția și deschizi orice invitație în previzualizare, exact cum o vor vedea invitații."),
        ("Trimiți comanda", "Adaugi modelul și pachetul în coș și ne lași datele de contact. Nu plătești nimic online."),
        ("Stabilim detaliile", "Te contactăm în 1–2 zile pentru confirmare, plată și toate detaliile personalizării."),
        ("Pregătim designul", "Începem realizarea invitației după ce confirmăm împreună toate informațiile."),
    ]
    steps_html = "".join(f"""
                <li class="step" data-reveal>
                    <span class="step-num">0{i + 1}</span>
                    <h3>{t}</h3>
                    <p>{d}</p>
                </li>""" for i, (t, d) in enumerate(steps))
    faq = "".join(f"""
                <details class="faq-item"{' open' if i == 0 else ''}>
                    <summary>{q}<span class="faq-icon" aria-hidden="true"></span></summary>
                    <div class="faq-answer"><p>{a}</p></div>
                </details>""" for i, (q, a) in enumerate(faq_items()))
    total_models = len([p for p in PRODUCTS if p["cat"] in ("nunta", "botez")])
    ld = {
        "@context": "https://schema.org", "@type": "Organization",
        "name": "DigitalByD Studio", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png",
        "description": "Invitații digitale pentru nuntă, botez și evenimente speciale.",
    }
    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items()],
    }
    extra = (f'\n    <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
             f'\n    <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>')
    html = head("DigitalByD Studio | Invitații digitale pentru nuntă și botez",
                "Invitații digitale elegante pentru nuntă, botez și evenimente private. Previzualizare gratuită, RSVP online și personalizare completă.",
                "", extra=extra)
    html += "\n" + header("home") + f"""
<main id="main">
    <section class="hero">
        <div class="wrap hero-grid">
            <div class="hero-copy">
                <p class="eyebrow">Studio de invitații digitale</p>
                <h1>Invitații digitale<br><em>pentru momentele care contează.</em></h1>
                <p class="hero-lead">Designuri elegante pentru nuntă, botez și evenimente private, gândite pentru telefon, cu confirmări online și personalizare completă.</p>
                <div class="hero-actions">
                    <a href="shop.html" class="btn btn-dark">Descoperă colecția {icon("arrow")}</a>
                    <button type="button" class="btn btn-ghost" data-preview="elegant">{icon("eye")} Previzualizează un model</button>
                </div>
                <ul class="hero-points">
                    <li>{icon("check")} {total_models} modele de nuntă și botez</li>
                    <li>{icon("check")} RSVP online inclus de la Standard</li>
                    <li>{icon("check")} Fără plată online</li>
                </ul>
            </div>
            <div class="hero-visual" aria-hidden="true">
                <div class="hero-arch"></div>
                <div class="device device-hero">
                    <span class="device-notch"></span>
                    <div class="device-screen"><img class="auto-scroll" src="img/invitatii/elegant-preview.webp" alt="" width="1000" height="6923" fetchpriority="high"></div>
                </div>
                <div class="hero-card hero-card-a">
                    <img src="img/invitatii/minimalist-premium-preview.webp" alt="" loading="lazy">
                </div>
                <div class="hero-badge hero-badge-a">{icon("rsvp")}<span><strong>RSVP online</strong>Confirmări într-un singur loc</span></div>
                <div class="hero-badge hero-badge-b">{icon("music")}<span><strong>Muzică & animații</strong>În pachetul Premium</span></div>
            </div>
        </div>
    </section>

    <section class="section section-tight" aria-labelledby="catTitle">
        <div class="wrap">
            <div class="section-head" data-reveal>
                <div>
                    <p class="eyebrow">Colecția</p>
                    <h2 id="catTitle">Ce sărbătoriți?</h2>
                </div>
                <a href="shop.html" class="link-arrow">Toată colecția {icon("arrow")}</a>
            </div>
            <div class="cat-grid">
            {"".join(tiles)}
            </div>
        </div>
    </section>

    <section class="section" aria-labelledby="featuredTitle">
        <div class="wrap">
            <div class="section-head" data-reveal>
                <div>
                    <p class="eyebrow">Cele mai iubite</p>
                    <h2 id="featuredTitle">Modele care <em>impresionează.</em></h2>
                </div>
                <p class="section-lead">Deschide orice model și derulează-l ca pe un telefon. Alegi pachetul și îl adaugi în coș direct din previzualizare.</p>
            </div>
            <div class="product-grid product-grid-4">
                {featured}
            </div>
            <div class="center-row" data-reveal>
                <a href="shop.html" class="btn btn-outline">Vezi toate modelele {icon("arrow")}</a>
            </div>
        </div>
    </section>

    <section class="section section-dark" id="cum-functioneaza" aria-labelledby="processTitle">
        <div class="wrap">
            <div class="section-head" data-reveal>
                <div>
                    <p class="eyebrow">Cum funcționează</p>
                    <h2 id="processTitle">De la idee <em>la invitație.</em></h2>
                </div>
                <p class="section-lead">Patru pași simpli. Noi ne ocupăm de design, voi vă bucurați de pregătiri.</p>
            </div>
            <ol class="steps">{steps_html}
            </ol>
        </div>
    </section>

    <section class="section section-sand" id="preturi" aria-labelledby="pricingTitle">
        <div class="wrap">
            <div class="section-head section-head-center" data-reveal>
                <p class="eyebrow">Pachete și prețuri</p>
                <h2 id="pricingTitle">Alegeți nivelul <em>potrivit pentru voi.</em></h2>
                <p class="section-lead">Fiecare invitație de nuntă și botez este disponibilă în trei pachete. Prețul exact apare la fiecare model.</p>
            </div>
            <div class="tier-grid">
                {tiers_html()}
            </div>
            <p class="tier-foot" data-reveal>Evenimente private și Save the Date: 100 lei · QR pentru amintiri: 20 lei / buc. · Wedding Planner: de la 80 lei</p>
        </div>
    </section>

    <section class="section" id="intrebari" aria-labelledby="faqTitle">
        <div class="wrap faq-layout">
            <div class="faq-intro" data-reveal>
                <p class="eyebrow">Întrebări frecvente</p>
                <h2 id="faqTitle">Tot ce vrei <em>să știi.</em></h2>
                <p>Nu găsești răspunsul? Scrie-ne și revenim cât mai repede.</p>
                <a href="contact.html" class="link-arrow">Trimite o întrebare {icon("arrow")}</a>
            </div>
            <div class="faq-list" data-reveal>{faq}
            </div>
        </div>
    </section>
</main>

{footer()}

{preview_modal()}
""" + scripts(catalog=True)
    return html


def build_shop():
    tabs = ['<button type="button" class="tab is-active" data-filter="all" aria-pressed="true">Toate <span>' + str(len(PRODUCTS)) + '</span></button>']
    for c in CATEGORIES:
        n = len(products_in(c["slug"]))
        tabs.append(f'<button type="button" class="tab" data-filter="{c["slug"]}" aria-pressed="false">{e(c["tab"])} <span>{n}</span></button>')
    sections = []
    for i, c in enumerate(CATEGORIES):
        items = products_in(c["slug"])
        cards = "\n                ".join(product_card(p) for p in items)
        grid = "plan-grid" if c["slug"] == "planner" else "product-grid"
        pkg = ""
        if c["slug"] in ("nunta", "botez"):
            rows = "".join(
                f'<li><strong>{n}</strong><span>{tier_range(n)[0]} lei</span><p>{PACKAGE_SUMMARY[n]}</p></li>'
                for n in ("Basic", "Standard", "Premium"))
            pkg = f"""
            <details class="package-note">
                <summary>{icon("spark")} Fiecare model are 3 pachete: Basic, Standard și Premium. <span>Ce include fiecare?</span></summary>
                <ul>{rows}</ul>
            </details>"""
        sections.append(f"""<section class="catalog-section" id="{c["slug"]}" data-cat="{c["slug"]}"{' data-extra' if c.get('extra') else ''} aria-labelledby="t-{c["slug"]}">
            <div class="catalog-head">
                <div>
                    <p class="eyebrow">{len(items)} {'model' if len(items) == 1 else 'modele'}</p>
                    <h2 id="t-{c["slug"]}">{e(c["title"])}</h2>
                </div>
                <p>{e(c["lead"])}</p>
            </div>{pkg}
            <div class="{grid}">
                {cards}
            </div>
        </section>""")
    legacy = {old: c["slug"] for c in CATEGORIES for old in c["legacy"]}
    legacy.update({"pachete": "nunta", "cerere-personalizata": "@contact"})
    html = head("Colecția | Invitații digitale DigitalByD Studio",
                "Toată colecția DigitalByD: invitații digitale de nuntă și botez, evenimente private, QR pentru amintiri, Save the Date și Wedding Planner.",
                "shop.html")
    html += "\n" + header("shop") + f"""
<main id="main">
    <section class="page-hero">
        <div class="wrap">
            <nav class="breadcrumb" aria-label="Breadcrumb"><a href="index.html">Acasă</a><span aria-hidden="true">/</span><span aria-current="page">Colecție</span></nav>
            <h1>Colecția <em>DigitalByD.</em></h1>
            <p class="page-lead">Alege categoria, deschide modelul preferat în previzualizare și adaugă-l în coș. Totul se personalizează pe evenimentul vostru.</p>
        </div>
    </section>

    <div class="tabs-bar" data-tabs-bar>
        <div class="wrap">
            <div class="tabs" role="toolbar" aria-label="Filtrează colecția">
                {"".join(tabs)}
            </div>
        </div>
    </div>

    <div class="wrap catalog" data-catalog data-legacy='{json.dumps(legacy)}'>
        {"".join(sections)}
    </div>
</main>

{footer()}

{preview_modal()}
""" + scripts(catalog=True)
    return html


def build_contact():
    options = [
        ("Invitatie digitala", "Invitație digitală"),
        ("Pachet personalizat", "Design complet personalizat"),
        ("Eveniment privat", "Eveniment privat"),
        ("QR pentru poze si videoclipuri", "QR pentru amintiri"),
        ("Save the Date", "Save the Date"),
        ("Wedding Planner", "Wedding Planner"),
        ("Intrebare", "Am o întrebare"),
    ]
    opts = "".join(f'<option value="{v}">{l}</option>' for v, l in options)
    html = head("Comandă personalizată | DigitalByD Studio",
                "Spune-ne ce invitație îți dorești. Revenim în 1–2 zile cu o propunere personalizată pentru nuntă, botez sau eveniment privat.",
                "contact.html")
    html += "\n" + header("contact") + f"""
<main id="main">
    <section class="page-hero">
        <div class="wrap">
            <nav class="breadcrumb" aria-label="Breadcrumb"><a href="index.html">Acasă</a><span aria-hidden="true">/</span><span aria-current="page">Contact</span></nav>
            <h1>Hai să creăm <em>invitația voastră.</em></h1>
            <p class="page-lead">Spune-ne despre eveniment și stilul dorit. Revenim în 1–2 zile cu o propunere, fără nicio obligație.</p>
        </div>
    </section>

    <section class="section section-flush">
        <div class="wrap contact-layout">
            <div class="form-card">
                <form class="form" action="{FORM_ENDPOINT}" method="POST" data-email-form data-contact-form>
                    <input type="hidden" name="subject" value="Cerere personalizată DigitalByD">
                    <div class="form-grid">
                        <label class="field">
                            <span>Nume complet <b aria-hidden="true">*</b></span>
                            <input type="text" name="name" autocomplete="name" required>
                        </label>
                        <label class="field">
                            <span>Email <b aria-hidden="true">*</b></span>
                            <input type="email" name="email" autocomplete="email" required>
                        </label>
                        <label class="field">
                            <span>Telefon</span>
                            <input type="tel" name="phone" autocomplete="tel" placeholder="07xx xxx xxx">
                        </label>
                        <label class="field">
                            <span>Data evenimentului</span>
                            <input type="text" name="event-date" placeholder="Ex.: 12 septembrie 2027">
                        </label>
                        <label class="field field-wide">
                            <span>Ce te interesează? <b aria-hidden="true">*</b></span>
                            <select name="interest" required data-contact-interest>{opts}</select>
                        </label>
                        <label class="field field-wide">
                            <span>Detalii <b aria-hidden="true">*</b></span>
                            <textarea name="message" rows="6" required data-contact-message placeholder="Tipul evenimentului, stilul dorit, culori, modelul care ți-a plăcut sau orice idee ai."></textarea>
                        </label>
                    </div>
                    <button type="submit" class="btn btn-dark btn-block">Trimite cererea {icon("arrow")}</button>
                    <p class="form-note">Datele tale sunt folosite doar pentru a-ți răspunde la cerere.</p>
                </form>
                <div class="form-result" data-email-result hidden role="status" aria-live="polite"></div>
            </div>
            <aside class="contact-aside">
                <h2>Ce urmează</h2>
                <ol class="mini-steps">
                    <li><span>01</span><div><strong>Citim cererea ta</strong><p>Analizăm stilul, evenimentul și detaliile trimise.</p></div></li>
                    <li><span>02</span><div><strong>Revenim în 1–2 zile</strong><p>Pe email sau telefon, cu propunerea și prețul potrivit.</p></div></li>
                    <li><span>03</span><div><strong>Creăm designul</strong><p>Începem după ce stabilim împreună toate detaliile.</p></div></li>
                </ol>
                <div class="aside-card">
                    <p class="eyebrow">Ai ales deja un model?</p>
                    <p>Adaugă-l în coș cu pachetul dorit și trimite comanda direct de acolo.</p>
                    <a href="shop.html" class="link-arrow">Vezi colecția {icon("arrow")}</a>
                </div>
            </aside>
        </div>
    </section>
</main>

{footer()}
""" + scripts()
    return html


def build_cart():
    html = head("Coșul meu | DigitalByD Studio",
                "Revizuiește produsele alese și trimite comanda ta către DigitalByD Studio.",
                "cosul-meu.html", noindex=True)
    html += "\n" + header("cart") + f"""
<main id="main" class="cart-page">
    <section class="page-hero page-hero-compact">
        <div class="wrap">
            <ol class="checkout-steps" aria-label="Pașii comenzii">
                <li class="is-active"><span>1</span> Coș</li>
                <li class="is-active"><span>2</span> Datele tale</li>
                <li><span>3</span> Confirmare în 1–2 zile</li>
            </ol>
            <h1>Coșul <em>tău.</em></h1>
            <p class="page-lead">Verifică produsele alese și lasă-ne datele de contact. Nu plătești nimic acum: te contactăm pentru confirmare și personalizare.</p>
        </div>
    </section>

    <section class="section section-flush">
        <div class="wrap cart-layout">
            <section class="cart-panel" aria-labelledby="cartProductsTitle">
                <div class="cart-panel-head">
                    <div>
                        <h2 id="cartProductsTitle">Produse alese</h2>
                        <p data-cart-items-count>0 produse</p>
                    </div>
                    <button class="text-button" type="button" data-clear-cart onclick="DigitalByDStore.clearCart()">Golește coșul</button>
                </div>
                <div class="cart-empty" data-cart-empty>
                    <span class="cart-empty-icon">{icon("bag")}</span>
                    <h3>Coșul tău este gol.</h3>
                    <p>Alege un model din colecție, deschide previzualizarea și adaugă-l în coș cu pachetul dorit.</p>
                    <a class="btn btn-dark" href="shop.html">Descoperă colecția {icon("arrow")}</a>
                </div>
                <div class="cart-items-list" data-cart-items aria-live="polite"></div>
                <a class="link-arrow link-back" href="shop.html">{icon("arrow")} Continuă cumpărăturile</a>
            </section>

            <aside class="checkout-panel" aria-labelledby="checkoutTitle">
                <h2 id="checkoutTitle">Finalizează comanda</h2>
                <dl class="totals">
                    <div><dt>Subtotal</dt><dd data-cart-subtotal>0 RON</dd></div>
                    <div class="totals-total"><dt>Total estimativ</dt><dd data-cart-total>0 RON</dd></div>
                </dl>
                <p class="totals-note">Prețul final se confirmă împreună, după stabilirea detaliilor.</p>

                <div class="checkout-success" data-checkout-success hidden tabindex="-1">
                    <span class="success-icon">{icon("check")}</span>
                    <h3>Mulțumim pentru comandă!</h3>
                    <p data-checkout-success-copy>Comanda ta se trimite acum.</p>
                    <a class="btn btn-dark btn-block" href="shop.html">Înapoi la colecție {icon("arrow")}</a>
                </div>

                <form class="form" action="{FORM_ENDPOINT}" method="POST" data-checkout-form>
                    <input type="hidden" name="subject" value="Comandă nouă DigitalByD">
                    <textarea name="order-summary" hidden></textarea>
                    <input type="hidden" name="order-total" value="">
                    <input type="hidden" name="order-count" value="">
                    <div class="form-grid">
                        <label class="field field-wide">
                            <span>Nume complet <b aria-hidden="true">*</b></span>
                            <input type="text" name="name" autocomplete="name" required>
                        </label>
                        <label class="field">
                            <span>Email <b aria-hidden="true">*</b></span>
                            <input type="email" name="email" autocomplete="email" required>
                        </label>
                        <label class="field">
                            <span>Telefon <b aria-hidden="true">*</b></span>
                            <input type="tel" name="phone" autocomplete="tel" placeholder="07xx xxx xxx" required>
                        </label>
                        <label class="field">
                            <span>Tipul evenimentului <b aria-hidden="true">*</b></span>
                            <select name="event-type" required>
                                <option value="Nunta">Nuntă</option>
                                <option value="Botez">Botez</option>
                                <option value="Eveniment privat">Eveniment privat</option>
                                <option value="Save the Date">Save the Date</option>
                                <option value="Wedding Planner">Wedding Planner</option>
                            </select>
                        </label>
                        <label class="field">
                            <span>Data evenimentului</span>
                            <input type="text" name="event-date" placeholder="Ex.: 14 iunie 2027">
                        </label>
                        <label class="field field-wide">
                            <span>Mesaj sau preferințe</span>
                            <textarea name="message" rows="3" placeholder="Nume, culori, locație sau alte detalii utile."></textarea>
                        </label>
                    </div>
                    <button class="btn btn-dark btn-block" type="submit" data-cart-submit>Trimite comanda {icon("arrow")}</button>
                    <p class="dd-checkout-note form-note">Fără plată online. Te contactăm pentru confirmare și detalii.</p>
                </form>
            </aside>
        </div>
    </section>
</main>

{footer()}
""" + scripts()
    return html


def build_404():
    p = "/"
    html = head("Pagina nu a fost găsită | DigitalByD Studio",
                "Pagina căutată nu există.", "404.html", prefix=p, noindex=True)
    html += "\n" + header("", prefix=p) + f"""
<main id="main" class="notfound">
    <div class="wrap">
        <p class="notfound-num" aria-hidden="true">404</p>
        <p class="eyebrow">Pagină negăsită</p>
        <h1>Această pagină <em>nu mai există.</em></h1>
        <p class="page-lead">Poate a fost mutată sau adresa conține o greșeală. Te ajutăm să găsești invitația potrivită.</p>
        <div class="hero-actions">
            <a href="/shop.html" class="btn btn-dark">Vezi colecția {icon("arrow")}</a>
            <a href="/" class="btn btn-outline">Pagina principală</a>
        </div>
    </div>
</main>

{footer(p)}
""" + scripts(prefix=p)
    return html


def build_redirect():
    return """<!DOCTYPE html>
<html lang="ro">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="0; url=shop.html#nunta">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Colecția DigitalByD</title>
    <meta name="robots" content="noindex, follow">
    <link rel="canonical" href="https://digitalbyd.com/shop.html">
    <script>window.location.replace("shop.html#nunta");</script>
</head>
<body>
    <p><a href="shop.html#nunta">Mergi la colecția de invitații</a></p>
</body>
</html>
"""


def build_catalog_js():
    data = {}
    for p in PRODUCTS:
        c = CAT[p["cat"]]
        item = {
            "id": p["id"], "name": p["name"], "category": c["title"],
            "description": p["description"],
            "cartCategory": p["cart_category"],
        }
        if p.get("image"):
            item["image"] = p["image"]
        if p.get("page"):
            item["page"] = p["page"] + "?v=" + _digest([os.path.dirname(p["page"])])
        if p.get("details"):
            item["details"] = p["details"]
        if p.get("includes"):
            item["includes"] = p["includes"]
        if "packages" in p:
            item["packages"] = [{"name": n, "price": pr, "note": note} for n, pr, note in p["packages"]]
            item["defaultPackage"] = "Standard"
        else:
            item["price"] = p["price"]
            item["unit"] = p.get("unit", "")
            item["cartName"] = p["cart_name"]
            item["cartNote"] = p["cart_note"]
        data[p["key"]] = item
    return ("/* Generated by tools/build.py from tools/catalog.py. Do not edit by hand. */\n"
            "window.DD_CATALOG = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n")


def _version_images(content):
    """Add a content hash to every local image URL, so a changed image is fetched again at once."""
    def repl(m):
        path = m.group(1)
        return path + "?v=" + _digest([path]) if os.path.isfile(os.path.join(ROOT, path)) else path
    return re.sub(r'(?<![\w/.:-])(img/[\w/.-]+\.(?:webp|jpe?g|png|svg))(?=["\')\s,])', repl, content)


def write(name, content):
    content = _version_images(content)
    path = os.path.join(ROOT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print("wrote", name)


if __name__ == "__main__":
    write("index.html", build_index())
    write("shop.html", build_shop())
    write("contact.html", build_contact())
    write("cosul-meu.html", build_cart())
    write("404.html", build_404())
    write("invitatii.html", build_redirect())
    write("js/catalog.js", build_catalog_js())
