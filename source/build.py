"""Builds the static site into ../site.  Run: python source/build.py"""
import json
import re
from datetime import date
from html import escape
from pathlib import Path
from struct import unpack
from urllib.parse import quote, urlencode

from content import *

OUT = Path(__file__).resolve().parent.parent / "site"
ORG = MAIN + "/#organization"
P = {p["slug"]: p for p in PRODUCTS}
G = {g["slug"]: g for g in GUIDES}
P_NAMES = [(p["slug"], p["name"]) for p in PRODUCTS] + [("custom-silicone-parts", "Custom silicone parts")]
NAV = [("products", "Products"), ("industries", "Industries"), ("guides", "Guides"), ("about", "About"), ("contact", "Contact")]
WA_ICON = '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'
SHOWN_DATE = f"{date.fromisoformat(UPDATED):%d %B %Y}".lstrip("0")
pages = []


def low(name):
    """Product name inside a sentence."""
    return name if name.startswith("TC") else name[0].lower() + name[1:]


def wa(label, product="", cls=""):
    """WhatsApp link that opens a chat with the enquiry already started."""
    text = f"Hello Gayatri Industries, I need a price for {low(product)}.\nSize: \nQuantity: " if product else "Hello Gayatri Industries, I have a silicone enquiry.\nProduct: \nSize: \nQuantity: "
    return f'<a{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} href="https://wa.me/{WHATSAPP}?text={quote(text)}" target="_blank" rel="noopener">{label}</a>'


def webp_size(name):
    """Width and height from a WebP header, so every <img> reserves its space."""
    b = (OUT / f"assets/img/{name}.webp").read_bytes()
    if b[12:16] == b"VP8 ":
        w, h = unpack("<HH", b[26:30]); return w & 0x3FFF, h & 0x3FFF
    if b[12:16] == b"VP8L":
        n = int.from_bytes(b[21:25], "little"); return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
    return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1


def img(name, alt, lazy=True):
    w, h = webp_size(name)
    return f'<img src="assets/img/{name}.webp" alt="{escape(alt)}" width="{w}" height="{h}"' + (' loading="lazy" decoding="async">' if lazy else ' fetchpriority="high">')


def url(slug):
    return f"{DOMAIN}/" if slug == "index" else f"{DOMAIN}/{slug}.html"


def qa(faqs):
    return "".join(f"<details{' open' if i == 0 else ''}><summary><h3>{q}</h3></summary><p>{a}</p></details>" for i, (q, a) in enumerate(faqs))


def faq_html(faqs, title="Questions buyers ask"):
    return f'<section class="wrap faq"><h2>{title}</h2><div>{qa(faqs)}</div></section>'


def top(inner):
    """Blue opening band. page() puts the breadcrumb where the marker is."""
    return f'<div class="top"><!--trail-->{inner}</div>'


def ring_path(od, bore, s):
    c = lambda r: f"M{-r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0Z"
    return c(od / 2 * s) + c(bore / 2 * s)


def finder(h, chart="tc-gasket-size-chart.html"):
    """Flange-width finder. Rendered complete for 64 mm so it reads correctly before (or without) JavaScript."""
    s, od, bore = 215 / 32, 64, 47.5
    data = json.dumps([{"od": o, "fits": [{"n": n, "b": b} for n, b in c]} for o, c in CLAMPS], ensure_ascii=False)
    q = lambda n: "contact.html?" + urlencode({"product": "tc-gaskets", "need": f"{n} TC gasket, 64 mm flange"})
    band = (od - bore) / 2 * s
    ghosts = "".join(f'<circle r="{o / 2 * s if o > od else 0:.1f}"/>' for o, _ in CLAMPS)  # only the sizes that go around this one
    ticks = "".join(f'<i style="--at:{(o - 15) / 215:.4f}"></i>' for o, _ in CLAMPS)
    form = f"""<form class="finder" data-finder action="tc-gasket-size-chart.html">
<div><{h} class="ft">Find your TC gasket size</{h}>
<label for="mm">Width across the flat clamp face</label>
<div class="mm"><input id="mm" name="mm" type="number" inputmode="decimal" autocomplete="off" min="15" max="230" step="0.1" value="64"><span>mm</span></div></div>
<div><div class="rule"><input id="mm-range" type="range" min="15" max="230" step="0.5" value="64" style="--at:{49 / 215:.4f}" aria-label="Width across the flat clamp face, slider"><span class="ticks" aria-hidden="true">{ticks}</span></div>
<div class="fits" role="group" aria-label="Sizes with this face width"><button type="button" aria-pressed="true">2 inch <small>bore 47.5</small></button><button type="button" aria-pressed="false">DN 50 <small>bore 50</small></button></div></div>
<div><p class="fr" aria-live="polite">A 64 mm face fits 2 inch or DN 50. Match your bore.</p>
<p class="fa"><a class="btn" href="{escape(q('2 inch'))}">Get a quote for 2 inch</a> <a href="{chart}">Full size chart</a></p></div>
<script type="application/json" class="sizes">{data}</script></form>"""
    art = f"""<div class="art"><svg class="gasket" viewBox="-300 -300 600 600" role="img" aria-label="TC gasket drawn to scale among the other clamp sizes">
<defs><radialGradient id="sil" gradientUnits="userSpaceOnUse" cx="-70" cy="-110" r="380"><stop offset="0" stop-color="#fff" stop-opacity=".78"/><stop offset=".55" stop-color="#dcecf0" stop-opacity=".42"/><stop offset="1" stop-color="#cfe6ee" stop-opacity=".62"/></radialGradient>
<radialGradient id="fade" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="500"><stop offset=".45" stop-color="#fff" stop-opacity=".42"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<path id="arc" d="M0 {(bore / 2 * s + band * .76):.1f}a{(bore / 2 * s + band * .76):.1f} {(bore / 2 * s + band * .76):.1f} 0 1 1 .1 0"/></defs>
<g class="ghosts">{ghosts}</g><path class="sil" fill-rule="evenodd" d="{ring_path(od, bore, s)}"/>
<circle class="bead" r="{bore / 2 * s + band * .4:.1f}" stroke-width="{band * .3:.1f}"/><circle class="shine" r="{bore / 2 * s + band * .4:.1f}"/>
<text class="mould" font-size="{band * .24:.1f}"><textPath href="#arc" startOffset="50%" text-anchor="middle">Gayatri silicone TC 2 inch</textPath></text>
<g class="mid"><text y="-2" class="nm">2 inch</text><text y="30" class="br">47.5 mm bore</text></g>
<g class="od"><path class="xt" d="M-215 36V250M215 36V250"/><path d="M-215 240H215M-215 240l14 -4.5v9zM215 240l-14 -4.5v9z"/><text y="272">64 mm</text></g></svg></div>"""
    return form, art


def quote_form(product="", title="Ask for a quote", h="h2", steps=True):
    sub = "h2" if h == "h1" else "h3"
    after = "" if not steps else f'<{sub}>What happens next</{sub}><ol class="next5">' + "".join(f"<li><strong>{a}.</strong> {b}</li>" for a, b in STEPS[1:]) + "</ol>"
    opts = "".join(f'<option value="{n}" data-slug="{s}"{" selected" if s == product else ""}>{n}</option>' for s, n in P_NAMES)
    return f"""<section class="quote" id="quote"><div class="wrap">
<div><{h}>{title}</{h}><p>Send what you have. A photo with one measurement is enough to start, and we will ask for the rest.</p>
<dl class="nap"><dt>Call</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd><dt>WhatsApp</dt><dd>{wa(PHONE, dict(P_NAMES).get(product, ""))}</dd><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd><dt>Visit</dt><dd>{ADDRESS}. <a href="{escape(MAP)}" rel="noopener">Open the map</a></dd><dt>Hours</dt><dd>{HOURS}</dd></dl>{after}</div>
<form class="qf" action="https://formsubmit.co/{FORM_EMAIL}" method="POST" enctype="multipart/form-data">
<p class="done" role="status" tabindex="-1" hidden>Your message has been sent. We will reply by phone or email with material, price and lead time.</p>
<input type="hidden" name="_subject" value="Silicone enquiry from the website"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="{DOMAIN}/contact.html?sent=1">
<input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
<fieldset class="w kind"><legend>What do you need?</legend><span><input type="radio" id="q-k1" name="type" value="Enquiry" checked><label for="q-k1">A price or advice</label></span><span><input type="radio" id="q-k2" name="type" value="Order"><label for="q-k2">To place an order</label></span></fieldset>
<div class="f"><label for="q-name">Your name</label><input id="q-name" name="name" required autocomplete="name"></div>
<div class="f"><label for="q-co">Company <span>(optional)</span></label><input id="q-co" name="company" autocomplete="organization"></div>
<div class="f"><label for="q-ph">Phone</label><input id="q-ph" name="phone" type="tel" required autocomplete="tel" pattern="[+0-9\\(][0-9 \\(\\)\\-]{{6,}}" title="Digits, spaces and + only"></div>
<div class="f"><label for="q-em">Email</label><input id="q-em" name="email" type="email" required autocomplete="email" spellcheck="false"></div>
<div class="f w"><label for="q-pr">Product</label><select id="q-pr" name="product"><option value="Not sure yet">Not sure yet</option>{opts}</select></div>
<div class="f w"><label for="q-need">Size, quantity and use</label><textarea id="q-need" name="requirement" rows="5" required aria-describedby="q-hint"></textarea><small id="q-hint">For example: bore 8 mm, wall 2 mm, 50 metres, for water at 60 °C. Name any certificate you need. For an order, add the delivery address and your quotation number if you have one.</small></div>
<div class="f w"><label for="q-file">Drawing or photo <span>(optional, up to 5 MB)</span></label><input id="q-file" name="attachment" type="file" accept=".jpg,.jpeg,.png,.webp,.pdf,.dwg,.dxf,.stp,.step"></div>
<div class="w send2"><button class="btn" type="submit">Send enquiry</button> {wa(WA_ICON + "Send on WhatsApp", dict(P_NAMES).get(product, ""), "btn wa")} <small>We use your details only to answer this enquiry. <a href="privacy.html">Privacy</a></small></div></form></div></section>"""


def org_node():
    return {"@type": ["Organization", "LocalBusiness"], "@id": ORG, "name": "Gayatri Industries", "url": MAIN + "/", "foundingDate": "2004",
            "description": "Manufacturer of silicone and rubber components in Vasai East, Maharashtra, India, established in 2004.",
            "telephone": PHONE, "email": EMAIL, "logo": f"{DOMAIN}/assets/img/logo.png", "image": f"{DOMAIN}/assets/img/white-silicone-bellows-packed.webp",
            "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": CITY, "addressRegion": STATE, "postalCode": PIN, "addressCountry": "IN"},
            "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": PHONE, "email": EMAIL, "url": f"https://wa.me/{WHATSAPP}"},
            "sameAs": PROFILES, "hasMap": MAP, "taxID": GST,
            "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": OPENS, "closes": CLOSES}, "areaServed": {"@type": "Country", "name": "India"},
            "hasCertification": {"@type": "Certification", "name": "ISO 9001 quality management system"},
            "knowsAbout": [p["name"] for p in PRODUCTS] + ["Custom silicone moulding"], "subjectOf": {"@id": DOMAIN + "/#website"}}


def page(slug, title, desc, main, crumbs=(), faqs=(), extra=(), kind="WebPage", index=True):
    pics = re.findall(r'<img src="(assets/img/[^"]+)"', main)
    finds = '<script src="assets/gasket3d.js" defer></script>' if "data-finder" in main else ""
    u, og = url(slug), f"{DOMAIN}/assets/img/share.png"
    graph = [org_node(), {"@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/", "name": "Gayatri Industries Silicone", "publisher": {"@id": ORG}, "inLanguage": "en-IN"},
             {"@type": kind, "@id": u, "url": u, "name": title, "description": desc, "isPartOf": {"@id": DOMAIN + "/#website"}, "about": {"@id": ORG}, "dateModified": UPDATED, "inLanguage": "en-IN", **({"primaryImageOfPage": {"@type": "ImageObject", "url": f"{DOMAIN}/{pics[0]}"}} if pics else {})}, *extra]
    trail = ""
    if crumbs:
        full = [("index", "Home"), *crumbs]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": url(s)} for i, (s, n) in enumerate(full, 1)]})
        trail = '<nav class="wrap crumbs" aria-label="Breadcrumb"><ol>' + "".join(
            f'<li><a href="{"./" if s == "index" else s + ".html"}">{n}</a></li>' for s, n in full[:-1]) + f'<li aria-current="page">{full[-1][1]}</li></ol></nav>'
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")
    top = crumbs[0][0] if crumbs else slug
    nav = "".join(f'<a href="{s}.html"{" aria-current=page" if s == slug else " class=in" if s == top else ""}>{n}</a>' for s, n in NAV)
    chat = dict(P_NAMES).get(slug, "")
    robots = "" if index else '<meta name="robots" content="noindex">'
    head_urls = f'<link rel="canonical" href="{u}"><meta property="og:url" content="{u}">' if index else ""
    html = f"""<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{'<base href="/">' if slug == "404" else ""}<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">{robots}{head_urls}
<meta property="og:type" content="website"><meta property="og:site_name" content="Gayatri Industries"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="en_IN"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#085888"><link rel="icon" href="favicon.ico" sizes="32x32"><link rel="apple-touch-icon" href="assets/img/icon.png">
<link rel="preload" href="assets/font/archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="assets/style.css">{finds}<script src="assets/site.js" defer></script>
<script type="application/ld+json">{ld}</script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap"><a class="logo" href="./"><img src="assets/img/logo-light.webp" alt="Gayatri Industries, home" width="320" height="179"></a>
<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button><nav id="nav" aria-label="Main">{nav}<a class="tel" href="tel:{TEL}">{PHONE}</a><a class="btn" href="contact.html">Get a quote</a></nav></div></header>
<main id="main">{main.replace("<!--trail-->", trail)}</main>
<footer class="ftr"><div class="wrap"><div><img src="assets/img/logo-light.webp" alt="" width="320" height="179" loading="lazy"><p>Gayatri Industries manufactures silicone and rubber components in {CITY}, {STATE}. Established 2004. ISO&nbsp;9001 certified.</p><p>For rubber mounts, buffers, oil seals and automobile parts, visit <a href="{MAIN}/">gayatriindustries.biz</a>.</p></div>
<nav aria-label="Products"><h2>Products</h2>{"".join(f'<a href="{s}.html">{n}</a>' for s, n in P_NAMES)}</nav>
<nav aria-label="Guides"><h2>Guides</h2>{"".join(f'<a href="{g["slug"]}.html">{g["h1"].split(":")[0]}</a>' for g in GUIDES)}</nav>
<address><h2>Contact</h2>{ADDRESS}, India<br>{HOURS}<br><a href="tel:{TEL}">{PHONE}</a><br>{wa("WhatsApp us", chat)}<br><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="mailto:{FORM_EMAIL}">{FORM_EMAIL}</a><br>GST {GST}</address>
<p class="legal">© {UPDATED[:4]} Gayatri Industries. <a href="privacy.html">Privacy</a>. Product photos are for illustration. We confirm material, colour and size before production.</p></div></footer>
{wa(WA_ICON + "WhatsApp", chat, "wa float")}
<div class="bar"><a href="tel:{TEL}">Call</a>{wa(WA_ICON + "WhatsApp", chat, "wa")}<a class="btn" href="contact.html">Get a quote</a></div></body></html>"""
    (OUT / f"{slug}.html").write_text(html, encoding="utf-8", newline="\n")
    if index:
        pages.append((slug, title, desc, pics))


def tiles(slugs, big=False):
    out = ""
    for s in slugs:
        p = P[s]; pic = p["img"]
        out += f'<li{" class=big" if big and s == slugs[0] else ""}><a href="{s}.html"><span class="ph">{img(pic, dict(p["photos"])[pic])}</span><h3>{p["name"]}</h3><p>{p["card"]}</p></a></li>'
    return out


def steps_html():
    return '<ol class="steps">' + "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in STEPS) + "</ol>"


def service(name, desc, u, pic):
    return {"@type": "Service", "name": f"{name} manufacturing", "serviceType": f"{name} manufacturing", "description": desc, "url": u, "image": f"{DOMAIN}/assets/img/{pic}.webp", "provider": {"@id": ORG}, "areaServed": {"@type": "Country", "name": "India"}}


def guide_links(gs):
    return '<ul class="glist">' + "".join(f'<li><a href="{g["slug"]}.html"><h3>{g["h1"]}</h3><p>{g["card"]}</p></a></li>' for g in gs) + "</ul>"


# ------------------------------------------------------------------ home
form, art = finder("h2")
page("index", "Silicone Products Manufacturer, Vasai | Gayatri Industries",
     "Gayatri Industries makes silicone tubing, TC gaskets, bellows, caps, cords and sheets in Vasai East near Mumbai. ISO 9001 certified, established 2004.",
     f"""<section class="hero"><div class="wrap"><div class="hi"><h1>Silicone tubing, gaskets and bellows, made to your size</h1>
<p>Gayatri Industries manufactures silicone parts for pharmaceutical, food and laboratory equipment in Vasai East, near Mumbai. Send a drawing, a sample or one good measurement.</p></div>{art}{form}</div></section>
<section class="wrap trust"><h2>Our customers include</h2><ul><li>SWECO</li><li>Schlumberger</li><li>Prama Instruments</li><li>Shyam Industries</li><li>IIT Roorkee</li><li>IISc Bangalore</li></ul></section>
<section class="wrap sec"><h2>What we make in silicone</h2><ul class="tiles">{tiles(["silicone-bellows", "silicone-tubing", "tc-gaskets", "silicone-cords-profiles", "silicone-sheets", "silicone-caps", "silicone-seal-rings"], big=True)}<li class="own"><a href="custom-silicone-parts.html"><h3>Something else?</h3><p>Send a drawing or a worn part. We make silicone parts to order, from trial lots to bulk.</p><span class="btn">Custom silicone parts</span></a></li></ul></section>
<section class="shop"><figure>{img("white-silicone-bellows-packed", "White silicone bellows stacked and bagged for dispatch")}<figcaption>White bellows bagged for dispatch</figcaption></figure>
<div><h2>Making rubber and silicone parts since 2004</h2><p>Our quality controllers check raw material before production starts. For custom parts, you approve a sample before we run the order.</p><p>Gayatri Industries is ISO 9001 certified, and we send the certificate with your quotation when you ask for it.</p>
<p><a href="about.html">About the company and its quality system</a></p></div></section>
<section class="wrap sec"><h2>How an order runs</h2>{steps_html()}</section>
<section class="wrap sec"><h2>Is silicone the right material?</h2><p class="lede">Often, but not for every line. Silicone is strong on dry heat and cold. Steam, caustic and fuel are where it struggles.</p>{MATERIAL_TABLE}<p><a href="silicone-vs-epdm-gaskets.html">Read the full comparison</a></p></section>
<section class="wrap sec duo"><div><h2>Guides for buyers and maintenance teams</h2>{guide_links(GUIDES)}</div><div><h2>Questions buyers ask</h2>{qa(HOME_FAQ)}</div></section>
{quote_form(steps=False)}""", faqs=HOME_FAQ)

# ------------------------------------------------------------------ products
rows = "".join(f'<li><a class="ph" href="{p["slug"]}.html" tabindex="-1" aria-hidden="true">{img(p["img"], "")}</a><div><h2><a href="{p["slug"]}.html">{p["name"]}</a></h2><p>{p["card"]} Used for {p["uses"][0][0].lower() + p["uses"][0][1:]} and {p["uses"][1][0].lower() + p["uses"][1][1:]}.</p></div><p class="send"><strong>Send us</strong> {", ".join(m[0][0].lower() + m[0][1:] for m in p["measure"][:3])}</p></li>' for p in PRODUCTS)
page("products", "Silicone Product Range and Sizes | Gayatri Industries",
     "The full silicone range from Gayatri Industries, Vasai East: tubing, TC gaskets, bellows, caps, cords, sheets and seal rings, with what to measure for each.",
     top('<header class="wrap head"><h1>Silicone products</h1><p class="lede">Seven product families, all made to your size. Each page shows what to measure and where silicone is the wrong choice.</p></header>') + f"""
<section class="wrap"><ul class="rows">{rows}</ul><p class="after">Need a shape that is not here? See <a href="custom-silicone-parts.html">custom silicone parts</a>.</p></section>{quote_form()}""",
     crumbs=[("products", "Products")], kind="CollectionPage",
     extra=[{"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": p["name"], "url": url(p["slug"])} for i, p in enumerate(PRODUCTS, 1)]}])

for p in PRODUCTS:
    g = G[p["guide"]]
    big, *small = [f"<figure>{img(n, a, i > 0)}</figure>" for i, (n, a) in enumerate(p["photos"])]
    find = ""
    if p["slug"] == "tc-gaskets":
        form, art = finder("h2")
        find = f'<section class="hero slim"><div class="wrap">{art}{form}</div></section>'
    others = [q for q in PRODUCTS if q is not p]
    i = PRODUCTS.index(p)
    page(p["slug"], p["title"], p["desc"], top(f"""<header class="wrap head prod"><div><h1>{p["name"]}</h1><p class="lede">{p["lead"]}</p>
<p class="cta"><a class="btn" href="#quote">Get a quote</a> <a href="tel:{TEL}">Call {PHONE}</a></p></div>{big}</header>""") + f"""
<section class="wrap spec"><dl class="facts">{"".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in p["facts"])}</dl><div class="shots">{"".join(small)}</div></section>{find}
<section class="paper"><div class="wrap measure"><div class="dw">{p["drawing"]()}</div><div><h2>What to measure</h2><dl>{"".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in p["measure"])}</dl></div></div></section>
<section class="wrap two"><div><h2>Where it is used</h2><ul>{"".join(f"<li>{x}</li>" for x in p["uses"])}</ul></div><div><h2>Where to be careful</h2><p>{p["limits"]}</p><p>Related guide: <a href="{g["slug"]}.html">{g["h1"]}</a></p></div></section>
{faq_html(p["faqs"])}<section class="wrap sec"><h2>Other silicone products</h2><ul class="tiles three">{tiles([others[(i + k) % len(others)]["slug"] for k in range(3)])}</ul></section>
{quote_form(p["slug"], f"Order or ask for a quote on {low(p['name'])}")}""",
         crumbs=[("products", "Products"), (p["slug"], p["name"])], faqs=p["faqs"], extra=[service(p["name"], p["desc"], url(p["slug"]), p["img"])])

CUSTOM_FAQ = [("What do you need to quote a custom silicone part?", "A drawing, a sample or a clear photo with dimensions, plus the quantity and how the part is used. If you do not know the hardness or compound, describe the job and we will recommend one."),
              ("Do I pay for a mould?", "A new shape usually needs its own mould. We tell you the tooling cost, if there is one, along with the part price before you commit."),
              ("Can you work from a broken part?", "Yes. Send all the pieces. We measure what is left, ask you to confirm the dimensions that wore away, and make a sample for approval."), ("What is the smallest quantity you make?", QTY_ANSWER)]
page("custom-silicone-parts", "Custom Silicone Parts Made to Drawing or Sample",
     "Custom silicone parts moulded to your drawing, sample or worn part in Vasai East, Maharashtra. Sample approval before production. Trial lots to bulk orders.",
     top(f"""<header class="wrap head prod"><div><h1>Custom silicone parts</h1><p class="lede">Gayatri Industries makes silicone parts to a drawing, a sample or a worn original. You choose the size, shape, hardness, colour and finish. We confirm the price and lead time first, and production starts after you approve a sample.</p>
<p class="cta"><a class="btn" href="#quote">Send your drawing</a> <a href="tel:{TEL}">Call {PHONE}</a></p></div><figure>{img("white-plug-and-cap", "White silicone plug beside a larger matching cap, made to order", False)}</figure></header>""") + f"""
<section class="wrap spec"><div class="two one"><h2>What you can specify</h2><ul><li>Size, shape and wall thickness</li><li>Hardness, in Shore A</li><li>Colour and surface finish</li><li>Quantity now, and expected repeats</li><li>Documents you need with the delivery</li></ul></div><div class="shots"><figure>{img("red-silicone-seal-ring-flat", "Red-brown lipped seal ring")}</figure><figure>{img("clear-glass-vessel-cap", "Clear flexible vessel cap made to order, held in the hand")}</figure></div></section>
<section class="wrap sec"><h2>From drawing to delivery</h2>{steps_html()}</section>
<section class="wrap two one"><div><h2>File types we can open</h2><p>PDF, DWG, DXF, STEP and photos, up to 5 MB each through the form. Email larger files to <a href="mailto:{FORM_EMAIL}">{FORM_EMAIL}</a>. A hand sketch with dimensions works too.</p></div></section>
{faq_html(CUSTOM_FAQ)}{quote_form("custom-silicone-parts", "Send your drawing or sample details", steps=False)}""",
     crumbs=[("products", "Products"), ("custom-silicone-parts", "Custom silicone parts")], faqs=CUSTOM_FAQ, extra=[service("Custom silicone part", "Silicone parts moulded to a customer's drawing, sample or worn part.", url("custom-silicone-parts"), "white-plug-and-cap")])

# ------------------------------------------------------------------ industries
page("industries", "Silicone for Pharma, Food and Labs | Gayatri Industries",
     "Silicone tubing, gaskets, bellows and caps for pharmaceutical, food and beverage, and laboratory equipment. What each industry orders and what to specify.",
     top('<header class="wrap head"><h1>Silicone parts for pharma, food and laboratories</h1><p class="lede">Each of these industries asks for something different. Here is what to order for each one, and what to tell us when you do.</p></header>')
     + "".join(f'<section class="wrap ind" id="{i}"><h2>{n}</h2><div><p>{t}</p><ul>{"".join(f"<li><a href={s}.html>{P[s]["name"]}</a>: {u[0].lower() + u[1:]}</li>" for s, u in items)}</ul><p>{note}</p></div></section>' for i, n, t, items, note in INDUSTRIES)
     + f'<section class="wrap ind"><h2>Other industries</h2><div><p>Gayatri Industries also supplies automobile, engineering, marine and chemical customers. For rubber mounts, buffers, oil seals and automobile boots, see <a href="{MAIN}/">our main website</a>.</p></div></section>' + quote_form(),
     crumbs=[("industries", "Industries")])

# ------------------------------------------------------------------ guides
page("guides", "Silicone Buying Guides and Size Charts | Gayatri Industries",
     "Guides from Gayatri Industries on TC gasket sizes, silicone and EPDM, tubing, Shore A hardness, and food and pharma documents. Sources listed on every page.",
     top('<header class="wrap head"><h1>Guides</h1><p class="lede">Size charts and material advice for people who buy, fit and replace silicone parts. We list the sources at the end of each guide.</p></header>') + f'<section class="wrap sec">{guide_links(GUIDES)}</section>{quote_form()}',
     crumbs=[("guides", "Guides")], kind="CollectionPage")
for g in GUIDES:
    find = ""
    if g["finder"]:
        form, art = finder("h2", "#chart")
        find = f'<section class="hero slim"><div class="wrap">{art}{form}</div></section>'
    s = g["product"]; pname = dict(P_NAMES)[s]; pic = P[s]["img"] if s in P else "white-plug-and-cap"
    heads = re.findall(r'<h2(?: id="(\w+)")?>(.*?)</h2>', g["body"]); anchor = lambda h: re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")
    body = re.sub(r"<h2>(.*?)</h2>", lambda m: f'<h2 id="{anchor(m[1])}">{m[1]}</h2>', g["body"])
    toc = '<nav class="toc" aria-label="On this page"><h2>On this page</h2>' + "".join(f'<a href="#{i or anchor(h)}">{h}</a>' for i, h in heads) + "</nav>"
    page(g["slug"], g["title"], g["desc"], "<article>" + top(f"""<header class="wrap head"><h1>{g["h1"]}</h1><p class="lede">{g["lead"]}</p><p class="by">By Gayatri Industries, silicone and rubber manufacturer. Updated <time datetime="{UPDATED}">{SHOWN_DATE}</time>.</p></header>""") + f"""{find}
<div class="wrap read">{toc}<div class="prose">{body}<p class="next">Ready to order? See <a href="{s}.html">{low(pname)}</a> or <a href="contact.html?product={s}">ask for a quote</a>.</p></div></div>
{faq_html(g["faqs"], "Short answers")}
<section class="wrap read src"><h2>Sources</h2><div class="prose"><ul>{"".join(f'<li><a href="{SRC[k][1]}" rel="noopener">{SRC[k][0]}</a></li>' for k in g["src"])}</ul><p>Figures are for guidance. We confirm sizes and material for your part before production.</p></div></section></article>{quote_form(s)}""",
         crumbs=[("guides", "Guides"), (g["slug"], g["h1"].split(":")[0])], faqs=g["faqs"],
         extra=[{"@type": "Article", "headline": g["h1"], "description": g["desc"], "datePublished": PUBLISHED, "dateModified": UPDATED, "author": {"@id": ORG}, "publisher": {"@id": ORG}, "mainEntityOfPage": {"@id": url(g["slug"])}, "image": f"{DOMAIN}/assets/img/{pic}.webp", "citation": [SRC[k][1] for k in g["src"]]}])

# ------------------------------------------------------------------ about, contact, privacy, 404
page("about", "About Gayatri Industries, ISO 9001 Silicone Manufacturer",
     "Gayatri Industries has made rubber and silicone parts in Vasai East, Maharashtra since 2004. How we check material, approve samples and use ISO 9001.",
     top('<header class="wrap head"><h1>About Gayatri Industries</h1><p class="lede">Gayatri Industries is a manufacturer of silicone and rubber components in Valiv, Vasai East, Maharashtra. Established in 2004, we make moulded rubber and rubber-to-metal bonded parts, and silicone tubing, gaskets, bellows, caps, cords and sheets.</p></header>') + f"""
<section class="shop"><figure>{img("white-bellows-flanged-ends", "Two white silicone bellows with flanged ends")}<figcaption>White bellows with flanged ends</figcaption></figure><div><h2>How we control quality</h2><p>Our quality controllers check raw material before it goes into production. We agree the compound, hardness and dimensions with you in writing. For a custom part, we make a sample and wait for your approval.</p><p>Gayatri Industries is ISO 9001 certified. The standard covers how we manage quality: what we record, how we deal with a fault and how we review it. Ask for the certificate with your quotation.</p></div></section>
<section class="wrap two"><div><h2>What ISO 9001 does not tell you</h2><p>It does not certify a material for food or drug contact. That needs a test report for the compound itself. We would rather say so now than after your audit. <a href="food-pharma-silicone-documents.html">Read which documents to ask for</a>.</p></div>
<div><h2>Who buys from us</h2><p>Our customers include SWECO, Schlumberger, Prama Instruments Pvt. Ltd., Shyam Industries, IIT Roorkee and IISc Bangalore.</p></div></section>
<section class="wrap measure plain"><div><h2>Company details</h2><p>Other Indian companies trade under similar names. These details identify us.</p></div><dl><dt>Name</dt><dd>Gayatri Industries</dd><dt>Established</dt><dd>2004</dd><dt>Address</dt><dd>{ADDRESS}, India</dd><dt>Opening hours</dt><dd>{HOURS}</dd><dt>GST number</dt><dd>{GST}</dd><dt>Phone</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd><dt>Main website</dt><dd><a href="{MAIN}/">www.gayatriindustries.biz</a></dd></dl></section>{quote_form()}""",
     crumbs=[("about", "About")], kind="AboutPage")
page("contact", "Order or Get a Quote, Vasai East | Gayatri Industries",
     f"Order silicone parts or ask for a price. WhatsApp or call {PHONE}, email a drawing, or send the form. Valiv, Vasai East {PIN}.",
     "<!--trail-->" + quote_form(title="Get a quote or place an order", h="h1") + faq_html(CONTACT_FAQ, "Before you send"), crumbs=[("contact", "Contact")], faqs=CONTACT_FAQ, kind="ContactPage")
page("privacy", "Privacy | Gayatri Industries", "How Gayatri Industries uses the details you send through the enquiry form on this website.",
     top('<header class="wrap head"><h1>Privacy</h1></header>') + f"""<section class="wrap prose"><h2>What we collect</h2><p>The enquiry form collects your name, company, phone number, email address, your requirement and any file you attach. This site sets no advertising or analytics cookies.</p><h2>How we use it</h2><p>We use your details to answer your enquiry, prepare a quotation and complete an order if you place one. We do not sell them.</p><h2>Who handles it</h2><p>FormSubmit (formsubmit.co) forwards the form to our email inbox. Your message then sits in our email account like any other email. If you choose WhatsApp, your message goes through WhatsApp under its own privacy policy, and we reply there.</p><h2>Ask us to delete it</h2><p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we will delete your enquiry, except records that tax law requires us to keep.</p><p>Updated {SHOWN_DATE}.</p></section>""",
     crumbs=[("privacy", "Privacy")])
page("404", "Page not found | Gayatri Industries", "This page does not exist.",
     top(f'<header class="wrap head"><h1>This page does not exist</h1><p class="lede">The link may be old. Try <a href="products.html">all silicone products</a>, the <a href="tc-gasket-size-chart.html">TC gasket size chart</a>, or call <a href="tel:{TEL}">{PHONE}</a>.</p></header>'), index=False)

# ------------------------------------------------------------------ machine-readable files
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "".join(f"<url><loc>{url(s)}</loc><lastmod>{UPDATED}</lastmod>{''.join(f'<image:image><image:loc>{DOMAIN}/{i}</image:loc></image:image>' for i in dict.fromkeys(pics))}</url>\n" for s, _, _, pics in pages) + "</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text(f"# Search engines and AI assistants are welcome to read and cite this site.\nUser-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
line = lambda s: next(f"- [{t.split(' | ')[0]}]({url(s)}): {d_}" for x, t, d_, _ in pages if x == s)
(OUT / "llms.txt").write_text(f"""# Gayatri Industries, silicone products

> Gayatri Industries manufactures silicone tubing, TC (tri-clamp) gaskets, bellows, caps, cords and profiles, sheets, seal rings and O-rings in Vasai East, Maharashtra, India. Established 2004. ISO 9001 certified. Parts are made to a customer's drawing, sample or dimensions, from trial lots to bulk orders.

- Address: {ADDRESS}, India
- Phone and WhatsApp: {PHONE}
- Opening hours: {HOURS}
- Email: {EMAIL}
- GST: {GST}
- Main website (rubber mounts, buffers, seals, automobile parts): {MAIN}/
- Orders and prices: quoted per enquiry, in writing. Send size, quantity and use by WhatsApp, email or {url("contact")}
- Compliance: ISO 9001 covers the quality system. Food or pharma documents depend on the compound and must be confirmed per part.

## Products
{chr(10).join(line(s) for s, _ in P_NAMES)}

## Guides
{chr(10).join(line(g["slug"]) for g in GUIDES)}

## Company
{chr(10).join(line(s) for s in ("industries", "about", "contact"))}
""", encoding="utf-8")
print(f"Built {len(pages) + 1} pages in {OUT}")
