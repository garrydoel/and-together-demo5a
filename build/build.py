#!/usr/bin/env python3
"""Builds the static demo pages from build/pages/*.html.

Shared header, mobile menu and footer live here so every page stays identical.
Run from the repo root:  python3 build/build.py
Page bodies use these tokens:  {{R}} = path prefix to the site root ("" or "../"),
{{HOME}} = link to the homepage ("./" or "../").
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "build" / "pages"

# slug, output dir, title, nav section, meta description (page's own copy), dark header?
SITE = [
    ("home", "", "&amp;together – Financial freedom for founders and leaders (Demo)", None,
     "Financial planning with clarity, not complexity. Know when work becomes optional, exit when you're ready and live life on your terms.", True,
     '<link rel="stylesheet" href="assets/css/home.css">\n<link rel="stylesheet" href="assets/css/demo4.css">\n<script src="assets/js/demo4.js" defer></script>'),
    ("our-story", "our-story", "Our story – &amp;together (Demo)", "about",
     "Built around you. We started with one question: if we were the clients, what would we want? The answer shaped our independence, our fees and how we invest.", False,
     '<link rel="stylesheet" href="../assets/css/demo4.css">\n<script src="../assets/js/demo4.js" defer></script>'),
    # Our story now carries Our purpose too (Garry 14 Dec 16:13 UK, Option B). Pre-merge copy of Our story lives at /our-story-previous/ (noindex, unlinked, tag story-purpose-pre-merge).
    ("our-story-previous", "our-story-previous", "Our story (previous version) – &amp;together (Demo)", "about",
     "Built around you. We started with one question: if we were the clients, what would we want? The answer shaped our independence, our fees and how we invest.", False, "", "page-our-story"),
    ("our-team", "our-team", "Our team – &amp;together (Demo)", "about",
     "Matthew Abouzeid built and ran Vanguard’s largest European book of business. Mohneet Dhir led the design of Vanguard’s LifeStrategy funds.", False,
     '<link rel="stylesheet" href="../assets/css/our-team.css">\n<link rel="stylesheet" href="../assets/css/demo4.css">\n<script src="../assets/js/demo4.js" defer></script>'),
    # Founder profiles at the live URL structure (team-profiles-mock, Garry 13 Dec 2026); meta = live sentence from each profile
    ("matthew-abouzeid", "about-us/our-team/matthew-abouzeid", "Matthew Abouzeid – Our team – &amp;together (Demo)", "about",
     "Fifteen years inside Vanguard, with a front-row seat to how advice and investing really work.", False,
     '<link rel="stylesheet" href="../../../assets/css/founder-quotes.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/founder-expertise.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/youtube-strip.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/founder-matt-restructure.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/founder-press.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/youtube-16x9.css">'
     '\n<script src="../../../assets/js/youtube-16x9.js" defer></script>'),
    ("mohneet-dhir", "about-us/our-team/mohneet-dhir", "Mohneet Dhir – Our team – &amp;together (Demo)", "about",
     "Institutional portfolio architect. Former senior leader in Vanguard's multi-asset team.", False,
     '<link rel="stylesheet" href="../../../assets/css/founder-quotes.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/founder-expertise.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/mohneet-discipline-4up.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/youtube-strip.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/founder-press.css">'
     '\n<link rel="stylesheet" href="../../../assets/css/youtube-16x9.css">'
     '\n<script src="../../../assets/js/youtube-16x9.js" defer></script>'),
    ("our-approach", "our-approach", "Our approach – &amp;together (Demo)", "what",
     "Three parts, one plan. &amp;plan maps your money, business and goals. &amp;portfolio invests for the long term. &amp;together keeps it on track as life changes.", False,
     '<link rel="stylesheet" href="../assets/css/our-approach-v2.css">\n<link rel="stylesheet" href="../assets/css/demo4.css">\n<script src="../assets/js/demo4.js" defer></script>'),
    ("our-fees", "our-fees", "Our fees – &amp;together (Demo)", "what",
     "We believe great financial advice should come with clear, fair and transparent pricing. You'll always know what you're paying, what you're getting and why it matters.", False),
    ("faqs", "faqs", "FAQs – &amp;together (Demo)", "what",
     "Everything you might want to know before working with us, grouped so you can find your question fast.", False),
    ("about-you", "about-you", "About you – &amp;together (Demo)", "aboutyou",
     "Most people come to us when they're thinking about what comes next. You might be preparing to sell the business you've built, wondering when work could become optional, or looking forward to an exciting new chapter in your life.", False,
     '<link rel="preload" href="../assets/fonts/LibreCaslonText-Bold.woff2" as="font" type="font/woff2" crossorigin>'),
    # Copy of the About you page as it was before design 1b (Garry 14 Dec 16:06 UK 'Keep a copy of the old one in case we need to go back').
    # Not linked from anywhere, not in a sitemap, noindex like every demo page. To restore: copy build/pages/about-you-previous.html over about-you.html and rebuild.
    ("about-you-previous", "about-you-previous", "About you (previous version) – &amp;together (Demo)", "aboutyou",
     "We specialise in helping creative entrepreneurs turn business success into personal financial freedom.", False, "", "page-about-you"),
    # Retirement calculator (T-147, Garry 17 Dec 2026): source demo3/calculator-source/index.html, Demo3 header/footer, styles scoped under .calc
    ("calculator", "calculator", "When Can I Stop Working? – &amp;together (Demo)", "calculator",
     "See how your money might last through retirement.", False,
     '<link rel="stylesheet" href="../assets/css/calculator.css">'),
    ("contact", "contact", "Book an introductory call – &amp;together (Demo)", "contact",
     "In an introductory call, we'll get to know you and check we're the right fit.", False,
     '<style>/* T-158: underline on contact h1 "free" */\n'
     '.page-contact .ct-d2 h1 .ct-free{text-decoration:underline;text-decoration-color:rgba(255,255,255,.85);text-decoration-thickness:.045em;text-underline-offset:.14em;text-decoration-skip-ink:auto}</style>'),
]

ABOUT = [("our-story", "Our story"), ("our-team", "Our team")]
WHAT = [("our-approach", "Our approach"), ("our-fees", "Our fees"), ("faqs", "FAQs")]
# Inner pages rebuilt to the T-060 Malewicz mocks (Garry 13 Dec 10:50 UK); styles scoped under body.mw
MW = {"our-story", "our-story-previous", "our-team", "our-approach", "our-fees", "faqs", "matthew-abouzeid", "mohneet-dhir"}
MW_CLASS = " mw"
INERT = 'href="#" aria-disabled="true"'


def cur(slug, s):
    return ' aria-current="page"' if slug == s else ""


MCHEV = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>')


def header(slug, R, HOME, section, dark):
    logo = "04-logo-white.svg" if dark else "04-logo-olive.svg"
    cta = "#booking" if slug == "contact" else f"{R}contact/"

    def on(s):
        return ' class="on"' if section == s else ""

    def dd(key, label, items, top):
        # Garry 13 Dec 12:10 UK: the label is a link to the section's first page; a separate chevron button opens the submenu.
        lis = "".join(f'<li><a href="{R}{s}/"{cur(slug, s)}>{t}</a></li>' for s, t in items)
        chev = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" '
                'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>')
        return (f'<li class="dd"><a class="dd-link" href="{R}{top}/"{on(key)}>{label}</a>'
                f'<button type="button" class="dd-btn dd-toggle" aria-expanded="false" aria-controls="dd-{key}" aria-label="{label} pages">{chev}</button>'
                f'<ul class="dd-menu" id="dd-{key}">{lis}</ul></li>')

    nav = (f'<ul class="nav-list"><li><a href="{R}about-you/"{on("aboutyou")}{cur(slug, "about-you")}>About you</a></li>'
           + dd("about", "About us", ABOUT, "our-story") + dd("what", "What we do", WHAT, "our-approach")
           + f'<li><a href="{R}calculator/"{on("calculator")}{cur(slug, "calculator")}>Calculator</a></li>'
           + f'<li><a href="{R}insights/"{on("insights")}{cur(slug, "insights")}>&amp;insights</a></li>'
           + f'<li><a href="{R}contact/"{on("contact")}{cur(slug, "contact")}>Contact</a></li></ul>')

    msub = lambda items, grp: "".join(f'<li class="s" data-grp="{grp}"{f" id=\"m-{grp}\"" if i == 0 else ""}><a href="{R}{s}/"{cur(slug, s)}>{t}</a></li>' for i, (s, t) in enumerate(items))
    mmenu = (f'<div class="mmenu" id="mobile-menu" hidden role="dialog" aria-modal="true" aria-label="Menu">'
             f'<div class="mh"><a class="logo" href="{HOME}"><img src="{R}assets/img/04-logo-white.svg" alt="&amp;together" width="100" height="24"></a>'
             f'<button type="button" class="mclose" aria-label="Close menu">✕</button></div>'
             f'<nav aria-label="Mobile"><ul class="mlist"><li><a href="{R}about-you/"{cur(slug, "about-you")}>About you</a></li><li class="mgroup"><a href="{R}our-story/">About us</a><button type="button" class="m-toggle" aria-expanded="true" aria-controls="m-about" data-grp="about" aria-label="Show About us pages">{MCHEV}</button></li>{msub(ABOUT, "about")}'
             f'<li class="mgroup"><a href="{R}our-approach/">What we do</a><button type="button" class="m-toggle" aria-expanded="true" aria-controls="m-what" data-grp="what" aria-label="Show What we do pages">{MCHEV}</button></li>{msub(WHAT, "what")}<li><a href="{R}calculator/"{cur(slug, "calculator")}>Calculator</a></li><li><a href="{R}insights/"{cur(slug, "insights")}>&amp;insights</a></li>'
             f'<li><a href="{R}contact/"{cur(slug, "contact")}>Contact</a></li></ul></nav>'
             f'<div class="mlast"><a class="navcta" href="{cta}">Book a call</a></div></div>')

    cls = "site-header site-header--dark" if dark else "site-header"
    return (f'<a class="skip" href="#main">Skip to content</a>\n'
            f'<header class="{cls}"><div class="wrap hdr">'
            f'<a class="logo" href="{HOME}"><img src="{R}assets/img/{logo}" alt="&amp;together" width="116" height="28"></a>'
            f'<nav class="nav" aria-label="Main">{nav}</nav>'
            f'<div class="hdr-r"><a class="navcta" href="{cta}">Book a call</a>'
            f'<button type="button" class="burger" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu"><i></i><i></i><i></i></button></div>'
            f'</div>{mmenu}</header>\n')


def footer(R, HOME, credit=""):
    links = [("about-you", "About you"), ("our-story", "Our story"), ("our-team", "Our team"),
             ("our-approach", "Our approach"), ("our-fees", "Our fees"), ("faqs", "FAQs"), ("calculator", "Calculator"), ("insights", "&amp;insights"),
             ("contact", "Contact")]
    row = "".join(f'<li><a href="{R}{s}/">{t}</a></li>' if s else f'<li><a {INERT}>{t}</a></li>' for s, t in links)
    credit = f'\n<p class="credit">{credit}</p>' if credit else ""
    # Layout (Garry 13 Dec 10:42 UK, compact footer): one 12-column grid shared with the page.
    # Row 1: logo (cols 1-3) | page links (cols 4-12). Row 2: email, Privacy/Complaints/Instagram and the
    # home-page photo credit (cols 1-3) | risk warning (cols 4-8) | regulatory text (cols 9-12).
    return f'''<footer class="site-footer"><div class="wrap fgrid"><a class="logo" href="{HOME}"><img src="{R}assets/img/04-logo-olive.svg" alt="&amp;together" width="116" height="28"></a><nav class="fnav" aria-label="Footer"><ul class="flinks">{row}</ul></nav>
<div class="fmeta"><p class="email">hello@and-together.co.uk</p><ul class="legal"><li><a {INERT}>Privacy</a></li><li><a {INERT}>Complaints</a></li><li><a {INERT}>Instagram</a></li></ul></div>
<p class="frisk">Our services relate to certain investments whose prices are dependent on fluctuations in the financial markets beyond our control. Investments and the income from them may go down as well as up and you may get back less than the amount invested. Past performance cannot be used as a reliable prediction of future performance.</p>
<p class="freg">&amp;together Advisory Limited is an Appointed Representative of New Leaf Distribution Ltd which is authorised and regulated by the Financial Conduct Authority: FCA Number 460421. New Leaf Registered Office: 165–167 High Street, Rayleigh, Essex SS6 7QA. © 2026 &amp;together</p>{credit}</div></footer>
'''


# Demo 5A standard closing band, site-wide: mountain-range image with charcoal gradient and terracotta CTA button ("Book an introductory call")
D5_CTA_BG = ('<div class="d5-foot-cta-bg" aria-hidden="true"><picture>'
             '<source srcset="{R}assets/img/hero-mountains-1920.webp" type="image/webp">'
             '<img src="{R}assets/img/hero-mountains-1920.jpg" alt="" width="1920" height="1452" decoding="async">'
             '</picture></div>')
def cta_band(body, R, slug=""):
    cta_href = "#booking" if slug == "contact" else f"{R}contact/"
    default_h = "Ready to talk about your future?"
    default_sub = "Start with an informal, no-obligation conversation to see whether &amp;together is right for you."
    starts = [m.start() for m in re.finditer(r'<section\b', body)]
    replaced = False
    h_text = default_h
    sub_text = default_sub
    if starts:
        a = starts[-1]
        end_idx = body.find('</section>', a)
        if end_idx != -1:
            b = end_idx + len('</section>')
            sec = body[a:b]
            m = re.match(r'<section[^>]*class="([^"]*)"', sec)
            cls = m.group(1) if m else ""
            if any(k in cls for k in ("dark breather", "d4-cta-band", "d4-cta-card-sec", "closing")):
                hm = re.search(r'<h2[^>]*>([\s\S]*?)</h2>', sec)
                if hm:
                    h_text = hm.group(1).strip()
                pm = re.search(r'<p[^>]*class="(?:d4-cta-sub|lead|sub)"[^>]*>([\s\S]*?)</p>', sec)
                if pm:
                    sub_text = pm.group(1).strip()
                replaced = True
                trailing = body[b:]
                body = body[:a].rstrip() + "\n"
    newsletter = "" if slug == "home" else (
        f'<a class="d5-foot-cta-newsletter" href="{R}#newsletter">Sign up to our newsletter</a>'
    )
    cta_html = (
        f'<section class="d5-foot-cta" aria-label="Book an introductory call">'
        f'{D5_CTA_BG.replace("{R}", R)}'
        f'<div class="wrap"><div class="d5-foot-cta-box">'
        f'<span class="d5-foot-cta-line" aria-hidden="true"></span>'
        f'<h2>{h_text}</h2>'
        f'<p class="d5-foot-cta-sub">{sub_text}</p>'
        f'<div class="d5-foot-cta-acts">'
        f'<a class="d5-foot-cta-btn" href="{cta_href}">Book an introductory call <span aria-hidden="true">›</span></a>'
        f'{newsletter}'
        f'</div>'
        f'</div></div></section>'
    )
    if replaced:
        # Keep everything that followed the closing section (modals, scripts, wrapper closing tags).
        return body + cta_html + (trailing if trailing.strip() else "")
    return body.rstrip() + "\n" + cta_html

def calculator_full_width_bands(body):
    # Lift only the calculator's title banner and closing CTA out of its narrow wrapper.
    start = '<div class="calc"><div class="calc-main"><section class="hero"'
    assert body.count(start) == 1
    body = body.replace(start, '<div class="calc"><section class="hero"', 1)
    a = body.index('<section class="hero"')
    e = body.index('</section>', a) + len('</section>')
    body = body[:e] + '<div class="calc-main">' + body[e:]
    a = body.index('<section class="d5-foot-cta"')
    e = body.index('</section>', a) + len('</section>')
    cta = body[a:e]
    rest = body[e:]
    assert rest.startswith('</div><div class="footer">'), rest[:100]
    d = len('</div>')
    end = rest.index('</div>', d) + len('</div>')
    disclaimer = rest[d:end]
    assert rest[end:end + 6] == '</div>'
    rest = rest[end + 6:]
    return body[:a] + '</div></div>\n' + cta + '\n<div class="calc">' + disclaimer + '</div>' + rest


# T-086: self-referencing canonical on every summary page (its own Demo 5A URL), and sitemap.xml listing them.
DEMO_BASE = "https://garrydoel.github.io/and-together-demo5a/"
SUMMARY_PAGES = [
    "insights/videos/everything-i-learned-from-15-years-at-vanguard",
    "insights/videos/im-57-with-1-million-can-i-retire-and-spend-60000-year",
    "insights/videos/retirement-savings-before-april-2027",
    "insights/videos/the-7-step-exit-plan-every-founder-needs",
    "insights/videos/uk-government-bonds-gilts-for-savings",
    "insights/videos/60-with-900k-how-id-invest-it",
    "insights/videos/im-50-with-1-million-how-should-i-invest-it",
    "insights/videos/is-vanguards-new-fund-risky-for-retirees",
    "insights/videos/the-real-value-of-financial-advice",
    "together-investment-principles-what-makes-our-investing-approach-different",
    "3708-2",
    "together-investment-principles-2-why-trading-on-market-noise-quietly-erodes-returns",
    "together-investment-principles-3-why-we-dont-pick-stocks-the-case-for-a-strategic-approach",
    "together-investment-principles-4-why-staying-invested-consistently-beats-timing-markets",
    "the-together-difference",
    "independent-vs-restricted-financial-advice",
    "why-fees-matter-more-than-you-think",
    "why-financial-planning-matters-more-than-investments",
    "the-real-value-of-financial-advice",
    "choosing-the-right-financial-partner",
    "3726-2",
    "the-real-adviser-podcast-from-minute-55",
    "magnificent-seven-are-index-funds-too-tech-concentrated",
    "day-in-the-life-of-a-fund-manager-vanguards-mohneet-dhir",
    "matts-video",
    "investing-with-together",
    "how-to-be-a-great-investor",
    "all-eggs-one-basket",
    "when-can-i-stop-working-five-decisions-that-could-change-everything",
    "the-price-of-advice-the-value-of-partnership",
    "the-cost-of-waiting",
    "the-power-of-diversification",
    "why-staying-invested-matters",
    "3731-2",
    "personal-wealth-strategy-essential-when-building-a-business",
    "the-limits-of-market-narratives-why-resilient-portfolios-outperform-predictive-str",
    "insights/videos/how-much-do-you-need-to-retire-comfortably-60k-vs-100k",
    "insights/videos/you-just-sold-your-company-for-5m-what-happens-next",
    "insights/videos/the-biggest-money-mistake-i-ever-made-from-a-former-vanguard-manager",
    "insights/videos/what-business-owners-need-to-know-about-the-uk-state-pension-2027",
    "insights/videos/are-there-too-few-female-financial-advisors",
    "insights/videos/former-vanguard-fund-managers-best-money-advice",
]

def canonical(outdir):
    if outdir in SUMMARY_PAGES:
        return f'\n<link rel="canonical" href="{DEMO_BASE}{outdir}/">'
    return ""

def write_sitemap():
    urls = "".join(f"  <url><loc>{DEMO_BASE}{s}/</loc></url>\n" for s in SUMMARY_PAGES)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
        encoding="utf-8")
    print("wrote sitemap.xml")


def page(slug, outdir, title, section, desc, dark, extra_head="", bodycls="", body_html=None):
    # body_html (T-174): page body passed in by a generator (build/generate_video_pages.py) instead of build/pages/<slug>.html.
    depth = outdir.count("/") + 1 if outdir else 0
    R = "../" * depth
    HOME = R or "./"
    if body_html is None:
        body_html = (PAGES / f"{slug}.html").read_text(encoding="utf-8")
    body = body_html.replace("{{R}}", R).replace("{{HOME}}", HOME)
    body = cta_band(body, R, slug)
    if slug == "calculator":
        body = calculator_full_width_bands(body)
    html = f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">{canonical(outdir)}
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" type="image/svg+xml" href="{R}assets/img/04-logo-olive.svg">
<link rel="preload" href="{R}assets/fonts/LibreCaslonText-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}assets/css/site.css">
<script src="{R}assets/js/site.js" defer></script>
{extra_head}
<link rel="stylesheet" href="{R}assets/css/demo5.css">
<script src="{R}assets/js/demo5.js" defer></script>
</head>
<body class="page-{slug}{(" " + bodycls) if bodycls else ""}{MW_CLASS if slug in MW else ''}">
{header(slug, R, HOME, section, dark)}<main id="main" tabindex="-1">
{body.strip()}
</main>
{footer(R, HOME, "Hero and closing photo: Daniel Olah / Unsplash" if slug == "home" else "")}<a class="to-top" href="#main" aria-label="Back to top"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg><span class="to-top-tx" aria-hidden="true">Back to top</span></a>
</body>
</html>
'''
    out = ROOT / outdir / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    # Cache-busting version query on site.css / site.js (content hash), so returning visitors get new files
    # despite GitHub Pages' 10-minute cache (14 Dec 2026).
    import hashlib
    _v = hashlib.md5((ROOT / "assets/css/site.css").read_bytes() + (ROOT / "assets/js/site.js").read_bytes()).hexdigest()[:8]
    html = re.sub(r'(assets/css/site\.css)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _v + '"', html)
    html = re.sub(r'(assets/js/site\.js)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _v + '"', html)
    _vh = hashlib.md5((ROOT / "assets/css/home.css").read_bytes()).hexdigest()[:8]
    html = re.sub(r'(assets/css/home\.css)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _vh + '"', html)
    _vt = hashlib.md5((ROOT / "assets/css/our-team.css").read_bytes()).hexdigest()[:8]
    html = re.sub(r'(assets/css/our-team\.css)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _vt + '"', html)
    _vc = hashlib.md5((ROOT / "assets/css/calculator.css").read_bytes()).hexdigest()[:8]
    html = re.sub(r'(assets/css/calculator\.css)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _vc + '"', html)
    _vf = hashlib.md5((ROOT / "assets/css/founder-quotes.css").read_bytes()).hexdigest()[:8]
    html = re.sub(r'(assets/css/founder-quotes\.css)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _vf + '"', html)
    # Founder pages (T-153 / T-154 / T-156 / T-160): expertise pillars, the YouTube strip, Matt's restructure and the Citywire press strip; the YouTube strip is on the homepage too (T-161).
    for _asset in ("assets/css/founder-expertise.css", "assets/css/founder-matt-restructure.css", "assets/css/youtube-strip.css", "assets/css/founder-press.css", "assets/js/youtube-strip.js",
                   # T-162: 16:9 long-form YouTube strip (4-up compact) on the homepage and both founder pages
                   "assets/css/youtube-16x9.css", "assets/js/youtube-16x9.js",
                   # T-165: Mohneet-only 4-up Investment discipline row
                   "assets/css/mohneet-discipline-4up.css",
                   # T-173: /insights/videos/ #latest 4x2 YouTube grid + red Subscribe button (only that page links these)
                   "assets/css/videos-yt-4x2.css", "assets/js/videos-yt-4x2.js",
                   # T-174: the 8 #latest video pages at /insights/videos/<slug>/ (only those pages link it)
                   "assets/css/video-page.css",
                   # T-176/T-177/T-178: /our-approach/ plan body, Variant B stage bar and portfolio body (only that page links it)
                   "assets/css/our-approach-v2.css", "assets/css/demo4.css", "assets/js/demo4.js", "assets/css/demo5.css", "assets/js/demo5.js"):
        _va = hashlib.md5((ROOT / _asset).read_bytes()).hexdigest()[:8]
        html = re.sub(r'(' + re.escape(_asset) + r')(\?v=[0-9a-f]+)?"', lambda m, _va=_va: m.group(1) + "?v=" + _va + '"', html)
    _vj = hashlib.md5((ROOT / "assets/js/calculator.js").read_bytes()).hexdigest()[:8]
    html = re.sub(r'(assets/js/calculator\.js)(\?v=[0-9a-f]+)?"', lambda m: m.group(1) + "?v=" + _vj + '"', html)
    out.write_text(html, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    for p in SITE:
        page(*p)
    import json
    extra = ROOT / "build" / "extra-pages.json"   # written by build/gen_insights.py (About you aside: &insights hub, topics, articles)
    if extra.exists():
        for p in json.load(open(extra, encoding="utf-8")):
            page(*p)
    vids = ROOT / "build" / "extra-videos.json"   # Videos hub and video page (Garry 13 Dec 14:39 UK "Looks good")
    if vids.exists():
        for p in json.load(open(vids, encoding="utf-8")):
            page(*p)
    # T-174: the 8 "Latest from YouTube" video pages (data: build/latest-videos-pages.json)
    import sys
    sys.dont_write_bytecode = True   # keep build/ free of __pycache__
    import generate_video_pages
    generate_video_pages.build_all(page)
    write_sitemap()
