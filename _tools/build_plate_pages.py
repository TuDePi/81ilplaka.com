#!/usr/bin/env python3
"""Build one page per province at /plaka/NN-slug/ and link them from the list page.

Run from anywhere:  python3 _tools/build_plate_pages.py
GitHub Pages (Jekyll) skips folders that start with "_", so this script is not published.
"""

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://81ilplaka.com"
APP_URL = "https://apps.apple.com/us/app/81-il-plaka/id6762311649"
APP_ID = "6762311649"
TODAY = date.today().isoformat()

NAMES = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Amasya", "Ankara", "Antalya", "Artvin", "Aydın",
    "Balıkesir", "Bilecik", "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı",
    "Çorum", "Denizli", "Diyarbakır", "Edirne", "Elazığ", "Erzincan", "Erzurum", "Eskişehir",
    "Gaziantep", "Giresun", "Gümüşhane", "Hakkari", "Hatay", "Isparta", "Mersin", "İstanbul", "İzmir",
    "Kars", "Kastamonu", "Kayseri", "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya",
    "Manisa", "Kahramanmaraş", "Mardin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu", "Rize", "Sakarya",
    "Samsun", "Siirt", "Sinop", "Sivas", "Tekirdağ", "Tokat", "Trabzon", "Tunceli", "Şanlıurfa", "Uşak",
    "Van", "Yozgat", "Zonguldak", "Aksaray", "Bayburt", "Karaman", "Kırıkkale", "Batman", "Şırnak",
    "Bartın", "Ardahan", "Iğdır", "Yalova", "Karabük", "Kilis", "Osmaniye", "Düzce",
]
assert len(NAMES) == 81

# The seven geographic regions, by where each province's centre is.
REGIONS = {
    "Marmara": ["Balıkesir", "Bilecik", "Bursa", "Çanakkale", "Edirne", "İstanbul", "Kırklareli",
                "Kocaeli", "Sakarya", "Tekirdağ", "Yalova"],
    "Ege": ["Afyonkarahisar", "Aydın", "Denizli", "İzmir", "Kütahya", "Manisa", "Muğla", "Uşak"],
    "Akdeniz": ["Adana", "Antalya", "Burdur", "Hatay", "Isparta", "Kahramanmaraş", "Mersin", "Osmaniye"],
    "İç Anadolu": ["Aksaray", "Ankara", "Çankırı", "Eskişehir", "Karaman", "Kayseri", "Kırıkkale",
                   "Kırşehir", "Konya", "Nevşehir", "Niğde", "Sivas", "Yozgat"],
    "Karadeniz": ["Amasya", "Artvin", "Bartın", "Bayburt", "Bolu", "Çorum", "Düzce", "Giresun",
                  "Gümüşhane", "Karabük", "Kastamonu", "Ordu", "Rize", "Samsun", "Sinop", "Tokat",
                  "Trabzon", "Zonguldak"],
    "Doğu Anadolu": ["Ağrı", "Ardahan", "Bingöl", "Bitlis", "Elazığ", "Erzincan", "Erzurum", "Hakkari",
                     "Iğdır", "Kars", "Malatya", "Muş", "Tunceli", "Van"],
    "Güneydoğu Anadolu": ["Adıyaman", "Batman", "Diyarbakır", "Gaziantep", "Kilis", "Mardin", "Siirt",
                          "Şanlıurfa", "Şırnak"],
}
REGION_OF = {n: r for r, ns in REGIONS.items() for n in ns}
assert sorted(REGION_OF) == sorted(NAMES)

# Provinces formed after 1989: year, the province whose district it was, and the year with its suffix.
NEW = {
    68: (1989, "Niğde"), 69: (1989, "Gümüşhane"), 70: (1989, "Konya"), 71: (1989, "Ankara"),
    72: (1990, "Siirt"), 73: (1990, "Siirt"), 74: (1991, "Zonguldak"), 75: (1992, "Kars"),
    76: (1992, "Kars"), 77: (1995, "İstanbul"), 78: (1995, "Zonguldak"), 79: (1995, "Gaziantep"),
    80: (1996, "Adana"), 81: (1999, "Bolu"),
}
YEAR_IN = {1989: "1989'da", 1990: "1990'da", 1991: "1991'de", 1992: "1992'de", 1995: "1995'te",
           1996: "1996'da", 1999: "1999'da"}

# Codes 01-67 follow the alphabet of the names in use when the codes were handed out.
# (old name, old name + "was", year of rename with suffix)
RENAMED = {
    33: ("İçel", "İçel'di", "2002'de"),
    46: ("Maraş", "Maraş'tı", "1973'te"),
    63: ("Urfa", "Urfa'ydı", "1984'te"),
}

TR_FOLD = str.maketrans("çğıöşüâ", "cgiosua")
BACK = set("aıou")
VOWELS = set("aeıioöuü")


def lower_tr(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def slug(code, name):
    return f"{code:02d}-{lower_tr(name).translate(TR_FOLD)}"


def url(code):
    return f"/plaka/{slug(code, NAMES[code - 1])}/"


def last_vowel(name):
    return [c for c in lower_tr(name) if c in VOWELS][-1]


def genitive(name):  # Mersin'in, Ankara'nın, İstanbul'un, Bingöl'ün
    v = last_vowel(name)
    vowel = {"a": "ı", "ı": "ı", "e": "i", "i": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[v]
    n = "n" if lower_tr(name)[-1] in VOWELS else ""
    return f"{name}'{n}{vowel}n"


def dative(name):  # Mersin'e, Ankara'ya, Van'a, Düzce'ye
    v = "a" if last_vowel(name) in BACK else "e"
    y = "y" if lower_tr(name)[-1] in VOWELS else ""
    return f"{name}'{y}{v}"


def p(code):
    return f"{code:02d}"


def old_label(code):
    """How a province appeared in the 1-67 alphabet."""
    if code in RENAMED:
        return f'{RENAMED[code][0]} (bugün {NAMES[code - 1]}, {p(code)})'
    return f"{NAMES[code - 1]} ({p(code)})"


def link(code, text=None):
    return f'<a href="{url(code)}">{html.escape(text or NAMES[code - 1])}</a>'


def story(code):
    """Why this province has this code. Returns a list of paragraphs (HTML)."""
    name = NAMES[code - 1]
    paras = []
    if code in NEW:
        year, parent = NEW[code]
        paras.append(f"{name} {YEAR_IN[year]} il oldu. Ondan önce {genitive(parent)} bir ilçesiydi.")
        paras.append("01 ile 67 arasındaki kodlar eski illere alfabetik sırayla verilmişti. "
                     f"Sonradan il olan yerler 68'den başlayarak yeni kod aldı; {dative(name)} {p(code)} düştü.")
        same = [c for c, (y, _) in NEW.items() if y == year and c != code]
        if same:
            items = [f"{link(c)} ({p(c)})" for c in same]
            joined = items[0] if len(items) == 1 else ", ".join(items[:-1]) + " ve " + items[-1]
            paras.append(f"Aynı yıl {joined} de il oldu.")
        if code == 81:
            paras.append("81, bugüne kadar verilen en son il plaka kodu.")
        return paras

    if code in RENAMED:
        old, was, when = RENAMED[code]
        paras.append(f"Plaka kodları dağıtıldığında bu ilin adı {was}. "
                     f"Alfabede {old_label(code - 1)} ile {old_label(code + 1)} arasına düştüğü için {p(code)} aldı.")
        paras.append(f"Adı {when} {name} oldu, plaka kodu ise değişmedi. "
                     f"Bu yüzden {name} bugünkü alfabetik listede yerinden kaymış gibi durur.")
        return paras

    paras.append("01 ile 67 arasındaki kodlar, o dönemki 67 ilin adlarına göre alfabetik sırayla verildi.")
    if code == 1:
        paras.append("Adana alfabede ilk sırada olduğu için 01 aldı.")
    elif code == 67:
        paras.append(f"Zonguldak listenin sonunda, {old_label(66)} ilinden sonra geldiği için 67 aldı. "
                     "68 ve sonrası, 1989'dan beri il olan yerlere verildi.")
    else:
        paras.append(f"{name} alfabede {old_label(code - 1)} ile {old_label(code + 1)} arasında olduğu için {p(code)} aldı.")
    return paras


def faq(code):
    name = NAMES[code - 1]
    region = REGION_OF[name]
    items = [
        (f"{p(code)} plaka nerenin?", f"{p(code)} plaka kodu {dative(name)} aittir."),
        (f"{name} plaka kodu kaç?", f"{genitive(name)} plaka kodu {p(code)}."),
        (f"{name} hangi bölgede?", f"{name}, {region} Bölgesi'nde."),
    ]
    if code in NEW:
        year, parent = NEW[code]
        items.append((f"{name} ne zaman il oldu?", f"{YEAR_IN[year]}. Öncesinde {genitive(parent)} ilçesiydi."))
    if code in RENAMED:
        old, was, when = RENAMED[code]
        items.append((f"{name} plakası neden {p(code)}?",
                      f"Kodlar dağıtıldığında ilin adı {was} ve alfabede o sıraya denk geliyordu. "
                      f"Ad {when} değişti, kod aynı kaldı."))
    return items


HEADER = """  <header class="site-header">
    <div class="wrap">
      <a class="brand" href="/" aria-label="81 İl Plaka ana sayfa">
        <span class="mini-plate" aria-hidden="true"><i></i><b>81</b></span>
        <span>İL PLAKA</span>
      </a>
      <nav class="site-nav" aria-label="Bölümler">
        <a href="/plaka-kodlari.html">Bütün plakalar</a>
        <a href="/">Uygulama</a>
      </nav>
      <a class="btn btn-yellow btn-small" href="{app}" data-umami-event="appstore-click" data-umami-event-location="{loc}">İndir</a>
    </div>
  </header>"""

FOOTER = """  <footer class="site-footer">
    <div class="wrap">
      <span>© 2026 TuDePi · 81 İl Plaka</span>
      <nav aria-label="Alt bağlantılar">
        <a href="/plaka-kodlari.html">Plaka kodları listesi</a>
        <a href="/privacy-policy.html">Gizlilik Politikası</a>
        <a href="mailto:destek@81ilplaka.com">destek@81ilplaka.com</a>
      </nav>
    </div>
  </footer>"""

QUIZ_JS = """  <script>
    (function () {
      var pool = %s;
      var pad = function (n) { return (n < 10 ? "0" : "") + n; };
      var upper = function (s) { return s.toLocaleUpperCase("tr-TR"); };
      var codeEl = document.getElementById("quiz-code");
      var plateEl = document.getElementById("quiz-plate");
      var optionsEl = document.getElementById("quiz-options");
      var feedbackEl = document.getElementById("quiz-feedback");
      var scoreEl = document.getElementById("quiz-score");
      var nextEl = document.getElementById("quiz-next");
      var asked = 0, right = 0, current = null;

      function shuffle(a) { return a.slice().sort(function () { return Math.random() - 0.5; }); }

      function round() {
        var picks = shuffle(pool).slice(0, 4);
        current = picks[0];
        codeEl.textContent = pad(current[0]);
        plateEl.setAttribute("aria-label", "Plaka " + pad(current[0]));
        feedbackEl.textContent = "";
        nextEl.hidden = true;
        optionsEl.innerHTML = "";
        shuffle(picks).forEach(function (item, i) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "option";
          b.innerHTML = '<span class="letter">' + "ABCD"[i] + "</span><span></span>";
          b.lastChild.textContent = upper(item[1]);
          b.dataset.code = item[0];
          b.addEventListener("click", function () { answer(item[0]); });
          optionsEl.appendChild(b);
        });
      }

      function answer(code) {
        asked += 1;
        if (code === current[0]) right += 1;
        Array.prototype.forEach.call(optionsEl.children, function (b) {
          var c = Number(b.dataset.code);
          b.disabled = true;
          b.classList.add(c === current[0] ? "correct" : c === code ? "wrong" : "dim");
          var pair = document.createElement("span");
          pair.className = "pair";
          pair.textContent = pad(c);
          b.appendChild(pair);
        });
        feedbackEl.textContent = code === current[0]
          ? "Doğru! " + pad(current[0]) + " " + current[1] + "."
          : "Yanlış. " + pad(current[0]) + ", " + current[1] + " ilinin plakası.";
        scoreEl.textContent = "Doğru " + right + " / " + asked;
        nextEl.hidden = false;
        nextEl.focus();
      }

      nextEl.addEventListener("click", round);
      round();
    })();
  </script>"""


def page(code):
    name = NAMES[code - 1]
    region = REGION_OF[name]
    region_codes = sorted(NAMES.index(n) + 1 for n in REGIONS[region])
    page_url = SITE + url(code)
    title = f"{p(code)} Plaka Nerenin? {genitive(name)} Plaka Kodu {p(code)} | 81 İl Plaka"
    desc = (f"{p(code)} plaka kodu {dative(name)} ait. {name}, {region} Bölgesi'nde. "
            f"Kodun neden {p(code)} olduğu ve bölgedeki diğer {len(region_codes) - 1} ilin plakaları.")
    faqs = faq(code)
    prev_c = 81 if code == 1 else code - 1
    next_c = 1 if code == 81 else code + 1

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "81 İl Plaka", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "Plaka kodları", "item": SITE + "/plaka-kodlari.html"},
                    {"@type": "ListItem", "position": 3, "name": f"{p(code)} {name}", "item": page_url},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ],
            },
        ],
    }

    region_items = "\n".join(
        f'          <li class="code-item{" is-current" if c == code else ""}">'
        + (f'<span class="code-link" aria-current="page">' if c == code else f'<a class="code-link" href="{url(c)}">')
        + f'<span class="mini-plate mini-plate-ink" aria-hidden="true"><i></i><b>{p(c)}</b></span>'
        f'<span class="code-name">{html.escape(NAMES[c - 1])}</span><span class="sr-only">: {p(c)}</span>'
        + ("</span>" if c == code else "</a>")
        + "</li>"
        for c in region_codes
    )
    story_html = "\n".join(f"          <p>{s}</p>" for s in story(code))
    faq_html = "\n".join(
        f"          <details>\n            <summary>{html.escape(q)}</summary>\n            <p>{html.escape(a)}</p>\n          </details>"
        for q, a in faqs
    )
    pool = json.dumps([[c, NAMES[c - 1]] for c in region_codes], ensure_ascii=False)

    return f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}" />
  <meta name="robots" content="index,follow,max-image-preview:large" />
  <meta name="theme-color" content="#111111" />
  <meta name="apple-itunes-app" content="app-id={APP_ID}" />
  <script defer src="https://analytics.81ilplaka.com/script.js" data-website-id="ec311f61-91a3-4d0d-9b0e-4b673829f85f"></script>

  <link rel="canonical" href="{page_url}" />
  <link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png" />
  <link rel="icon" href="/icon-192.png" sizes="192x192" type="image/png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180" />
  <meta property="og:title" content="{html.escape(f'{p(code)} plaka: {name}')}" />
  <meta property="og:description" content="{html.escape(desc)}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:site_name" content="81 İl Plaka" />
  <meta property="og:locale" content="tr_TR" />
  <meta property="og:image" content="{SITE}/og-image.jpg" />
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="stylesheet" href="/style.css" />
  <script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
  </script>
</head>
<body class="province">
  <a class="skip" href="#icerik">İçeriğe geç</a>

{HEADER.format(app=APP_URL, loc="province-header")}

  <main id="icerik">
    <section class="hero province-hero">
      <div class="wrap">
        <div>
          <nav class="crumbs" aria-label="Konum">
            <a href="/">Ana sayfa</a> / <a href="/plaka-kodlari.html">Plaka kodları</a> / <span aria-current="page">{p(code)} {html.escape(name)}</span>
          </nav>
          <h1 class="display">{p(code)} plaka <em>nerenin?</em></h1>
          <p class="lead">{p(code)} plaka kodu <strong>{html.escape(dative(name))}</strong> aittir. {html.escape(name)}, {region} Bölgesi'nde.</p>
          <div class="plate-pager">
            <a href="{url(prev_c)}" rel="prev"><span aria-hidden="true">←</span> {p(prev_c)} {html.escape(NAMES[prev_c - 1])}</a>
            <a href="{url(next_c)}" rel="next">{p(next_c)} {html.escape(NAMES[next_c - 1])} <span aria-hidden="true">→</span></a>
          </div>
        </div>
        <div class="province-art" aria-hidden="true">
          <div class="plate plate-big">
            <span class="tr">TR</span>
            <span class="code">{p(code)}<small>___ ___</small></span>
          </div>
          <div class="road-sign">{html.escape(name)}</div>
        </div>
      </div>
    </section>

    <div class="hazard" role="presentation"></div>

    <section class="section" id="neden">
      <div class="wrap">
        <p class="kicker">Neden {p(code)}?</p>
        <h2 class="display">{html.escape(genitive(name))} plaka hikâyesi</h2>
        <div class="story">
{story_html}
        </div>
      </div>
    </section>

    <section class="section yellow" id="bolge">
      <div class="wrap">
        <p class="kicker" style="color: var(--ink)">Aynı bölge</p>
        <h2 class="display">{region} plakaları</h2>
        <p class="section-intro">{region} Bölgesi'nde {len(region_codes)} il var. {html.escape(name)} siyahla işaretli; diğer illerin sayfasına buradan geçebilirsin.</p>
        <ul class="code-grid">
{region_items}
        </ul>
      </div>
    </section>

    <section class="section dark try" id="dene">
      <div class="wrap">
        <div>
          <p class="kicker">Kendini dene</p>
          <h2 class="display">{region} plakalarını biliyor musun?</h2>
          <p class="section-intro" style="margin-bottom: 0">
            Sorular bu bölgenin illerinden geliyor. Bütün Türkiye ile yazarak cevaplama ve hız turu uygulamada.
          </p>
        </div>
        <div class="quiz">
          <p class="quiz-label">Bu plaka hangi ilin?</p>
          <div class="plate" role="img" id="quiz-plate" aria-label="Plaka">
            <span class="tr">TR</span>
            <span class="code"><span id="quiz-code">{p(code)}</span><small aria-hidden="true">___ ___</small></span>
          </div>
          <div class="options" id="quiz-options"></div>
          <p class="quiz-feedback" id="quiz-feedback" aria-live="polite"></p>
          <div class="quiz-foot">
            <span class="quiz-score" id="quiz-score">Doğru 0 / 0</span>
            <button class="btn btn-yellow quiz-next" id="quiz-next" type="button" hidden>Sonraki</button>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="sss">
      <div class="wrap">
        <p class="kicker">SSS</p>
        <h2 class="display">{p(code)} {html.escape(name)} hakkında</h2>
        <div class="faq">
{faq_html}
        </div>
      </div>
    </section>

    <section class="section yellow cta">
      <div class="wrap">
        <h2 class="display">Kalan 80 ili de ezberle.</h2>
        <p>81 İl Plaka her gün 10 soru sorar ve takıldığın illeri tekrar karşına çıkarır. Uygulama ücretsiz ve reklamsız; internet olmadan da çalışır.</p>
        <a class="btn btn-red" href="{APP_URL}" data-umami-event="appstore-click" data-umami-event-location="province-cta">App Store'dan indir</a>
      </div>
    </section>
  </main>

{FOOTER}

{QUIZ_JS % pool}
</body>
</html>
"""


def patch_list_page():
    path = ROOT / "plaka-kodlari.html"
    text = path.read_text(encoding="utf-8")

    def li(m):
        code = int(m.group(2))
        return f'{m.group(1)}<a class="code-link" href="{url(code)}">{m.group(3)}</a></li>'

    text = re.sub(
        r'(<li class="code-item" data-name="[^"]*" data-code="(\d\d)">)(?!<a )(.*?)</li>', li, text)

    def item(m):
        code = int(m.group(1))
        if not 1 <= code <= 81 or m.group(2) != NAMES[code - 1]:
            return m.group(0)  # an FAQ question like "34 plaka neresi?", not a list item
        return f'"name": "{m.group(1)} {m.group(2)}",\n          "url": "{SITE}{url(code)}"'

    text = re.sub(r'"name": "(\d\d) ([^"]+)"(?!,\s*"url")', item, text)
    return write_if_changed(path, text)


def write_if_changed(path, text):
    """Write the file only when its content differs. Returns True if it changed."""
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def write_sitemap(changed):
    """Keep each URL's old lastmod unless this run changed it, so dates mean something to crawlers."""
    path = ROOT / "sitemap.xml"
    old = dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", path.read_text(encoding="utf-8"))) if path.exists() else {}
    static = [("/", "1.0"), ("/plaka-kodlari.html", "0.9"), ("/privacy-policy.html", "0.3")]
    rows = [(u, pr) for u, pr in static] + [(url(c), "0.7") for c in range(1, 82)]

    def lastmod(u):
        return TODAY if u in changed or SITE + u not in old else old[SITE + u]

    body = "\n".join(
        f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{lastmod(u)}</lastmod>\n    <priority>{pr}</priority>\n  </url>"
        for u, pr in rows
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "\n</urlset>\n",
        encoding="utf-8")


def main():
    changed = set()
    for code in range(1, 82):
        if write_if_changed(ROOT / url(code).strip("/") / "index.html", page(code)):
            changed.add(url(code))
    if patch_list_page():
        changed.add("/plaka-kodlari.html")
    write_sitemap(changed)
    print(f"{len(changed)} page(s) changed; sitemap.xml updated")


if __name__ == "__main__":
    main()
