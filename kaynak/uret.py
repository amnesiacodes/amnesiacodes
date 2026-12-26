"""Profil görsellerini üretir:  pip install fonttools brotli  &&  python kaynak/uret.py

Yazılar, renkler ve diziliş aşağıdaki AYARLAR bölümünde. Harfler çizgiye çevrildiği için GitHub'da
font yüklemek gerekmez. Bir yazıyı değiştirirsen README.md'deki alt metnini de güncelle.
"""
from functools import cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

# --- AYARLAR ---------------------------------------------------------------------
SOLAN, KALAN = "amnesia", "codes"  # kullanıcı adının unutulan ve akılda kalan yarısı
SLOGAN = ["I code", "so I don't", "forget."]
TANITIM = ("Two reasons I do this: to build add-ons that help gamers, "
           "and to bring different programming languages together.")

PROJE = "FM27 Analyzer"
PROJE_ACIKLAMA = ["Reads your Football Manager squad", "and finds the two tactics that fit it best."]
PROJE_NOT = ["Dot: in possession, 3-2-4-1", "Trail: out of possession, 4-1-4-1"]
PROJE_DETAY = ("It scores players by role, picks the best XI, suggests separate formations in and out of possession, "
               "and explains why it chose them. Still in development, and the code is public.")
PROJE_ARACLAR = "Built with Python, Streamlit, pandas, SciPy and Matplotlib."

PENCERE = {"kapak": "About", "proje": "Project"}  # pencere başlıkları

BAGLANTILAR = {"proje": "View the project", "kurulum": "Install on Windows", "oneri": "Report a bug or idea"}

# Oyuncu başına: topa sahipken (ileri, yan) -> top rakipteyken (ileri, yan). 0-100, hücum sağa.
# Kaynak: FM27Analyzer, roles_config.FORMATIONS + tactic_engine.pair_slots("3241", "4141")
DIZILIS = [
    (6, 50, 6, 50),
    (22, 25, 29, 11),
    (22, 50, 22, 65),
    (22, 75, 29, 89),
    (41, 35, 22, 35),
    (41, 65, 41, 50),
    (71, 11, 63, 11),
    (59, 31, 54, 35),
    (59, 69, 54, 65),
    (71, 89, 63, 89),
    (87, 50, 87, 50),
]

# Zeminler koyudan açığa, yazılar açıktan koyuya
SIYAH, KOMUR, FUME, GRAFIT = "#0d0d0d", "#121212", "#1a1a1a", "#222222"
CIZGI, SAHA_CIZGI = "#2e2e2e", "#3d3d3d"
CUBUK = ["#2f2f2f", "#262626"]  # pencerenin başlık çubuğu
ISIKLAR = ["#8c8c8c", "#707070", "#575757"]  # kapat, küçült, büyüt; renkli istersen: "#ff5f57", "#febc2e", "#28c840"
VURGU, BASLIK, METIN, IKINCIL = "#f5f5f5", "#e5e5e5", "#a3a3a3", "#8c8c8c"  # VURGU yalnızca "codes" için
IZ = ["#c8c8c8", "#a0a0a0", "#808080"]  # hafızanın solması: gümüşten griye

# Sayfa açılınca parçaların belirme sırası (saniye). Önce isim, sonra diğerleri.
SIRA = {"isim": 0.1, "silinme": 1.5, "slogan": 1.4, "tanitim": 1.8,
        "kart": 2.5, "baslik": 2.7, "aciklama": 3.0, "saha": 3.4, "notlar": 3.8, "detay": 4.1, "araclar": 4.7,
        "dugme-proje": 5.1, "dugme-kurulum": 5.25, "dugme-oneri": 5.4}
BELIRME = 0.8  # her parçanın belirme süresi
HARF_BELIRME = 0.55  # tek harfin belirme süresi
PARLAMA_BASLA, PARLAMA = 7, 2.5  # düğmelerin sırayla parlaması: ilk başlangıç, düğme başına süre
HARF_ADIM, HARF_TOPLAM = 0.05, 0.9  # iki harf arası bekleme; uzun metinde toplam bu süreyi aşmaz
# ---------------------------------------------------------------------------------

KOK = Path(__file__).resolve().parent
CIKTI = KOK.parent / "gorsel"
GOVDE, KALIN = 450, 700
FERAH, SIKI = -0.004, -0.022  # harf arası: küçük yazılar, başlıklar


@cache
def fontlar(agirlik):
    return [TTFont(KOK / "fontlar" / f"inter-{k}-{agirlik}.woff2") for k in ("latin", "latin-ext")]


def yazi(metin, boy, agirlik=GOVDE, x=0.0, y=0.0, aralik=0.0):
    """Metnin tamamını tek çizgi olarak verir; (çizgi, sol kenar, sağ kenar) döner."""
    cizgiler, sol, sag = harf_harf(metin, boy, agirlik, x, y, aralik)
    return "".join(cizgiler), sol, sag


def harf_harf(metin, boy, agirlik=GOVDE, x=0.0, y=0.0, aralik=0.0):
    """Metni harf başına bir SVG çizgisine çevirir; (çizgiler, sol kenar, sağ kenar) döner. aralik: boyun oranı."""
    cizgi, sol = [], None
    for harf in metin:
        font = next((f for f in fontlar(agirlik) if ord(harf) in f.getBestCmap()), None)
        if font is None:
            raise SystemExit(f"Fontta olmayan karakter: {harf!r}")
        ad = font.getBestCmap()[ord(harf)]
        oran = boy / font["head"].unitsPerEm
        genislik, bosluk = font["hmtx"][ad]
        if sol is None:
            sol = x + bosluk * oran
        harfler = font.getGlyphSet()
        kalem = SVGPathPen(harfler, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        harfler[ad].draw(TransformPen(kalem, (oran, 0, 0, -oran, x, y)))
        cizgi.append(kalem.getCommands())
        x += genislik * oran + aralik * boy
    return [c for c in cizgi if c], sol, x - aralik * boy


def sigdir(metin, genislik, agirlik=KALIN, aralik=0.0):
    """Metnin verilen genişliği tam dolduracağı yazı boyu."""
    _, sol, sag = yazi(metin, 100, agirlik, aralik=aralik)
    return genislik / (sag - sol) * 100


def sar(metin, boy, genislik):
    """Metni verilen genişliğe sığan satırlara böler."""
    liste = [""]
    for kelime in metin.split():
        aday = f"{liste[-1]} {kelime}".strip()
        if liste[-1] and yazi(aday, boy, aralik=FERAH)[2] > genislik:
            liste.append(kelime)
        else:
            liste[-1] = aday
    return liste


def belirt(harfler, renk, adim=None, ilk=0.0):
    """Harfleri sırayla beliren ayrı çizgiler olarak yazar."""
    adim = adim or min(HARF_ADIM, HARF_TOPLAM / len(harfler))
    return (f'<g class="h" fill="{renk}">'
            + "".join(f'<path style="--i:{ilk + i * adim:.3f}s" d="{h}"/>' for i, h in enumerate(harfler)) + "</g>")


def satirlar(liste, boy, x, y, renk, agirlik=GOVDE, oran=1.3):
    aralik = FERAH if agirlik == GOVDE else SIKI
    return belirt([h for i, s in enumerate(liste) for h in harf_harf(s, boy, agirlik, x, y + i * boy * oran, aralik)[0]], renk)


def gecis(kimlik, renkler, x1, y1, x2, y2):
    duraklar = "".join(f'<stop offset="{i / (len(renkler) - 1):.2f}" stop-color="{r}"/>' for i, r in enumerate(renkler))
    return (f'<linearGradient id="{kimlik}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f"{duraklar}</linearGradient>")


# Hareketi azalt ayarı açıksa ya da animasyon desteklenmiyorsa her şey baştan görünür.
BELIR_STIL = ("<style>@media (prefers-reduced-motion:no-preference){"
              ".b{animation:belir %ss ease-out var(--s) backwards}"
              ".h path{animation:belir %ss ease-out calc(var(--s) + var(--i)) backwards}}"
              "@keyframes belir{from{opacity:0}}</style>" % (BELIRME, HARF_BELIRME))


def belir(ad, ic):
    return f'<g class="b" style="--s:{SIRA[ad]}s">{ic}</g>'


def pencere(g, y, cubuk, baslik):
    """macOS penceresi: yuvarlak köşe, başlık çubuğu, üç düğme, ince parlak kenar ve altta yumuşak gölge."""
    k = max(1, g / 850)  # görsel küçültülünce çizgiler en az bir piksel kalsın
    r = cubuk * 0.3
    golge = "".join(f'<rect x="{i * 3 * k:.1f}" y="{y - 40}" width="{g - i * 6 * k:.1f}" height="{40 + (6 - i) * 2 * k:.1f}" '
                    f'rx="{r:.1f}" fill="#000" opacity=".1"/>' for i in range(1, 6))
    isiklar = "".join(f'<circle cx="{cubuk * (.5 + i * .5):.1f}" cy="{cubuk / 2}" r="{cubuk * .152:.1f}" fill="{renk}"/>'
                      for i, renk in enumerate(ISIKLAR))
    boy = cubuk * 0.34
    _, sol, sag = yazi(baslik, boy, aralik=FERAH)
    ad = yazi(baslik, boy, x=(g - sag - sol) / 2, y=cubuk / 2 + boy * .36, aralik=FERAH)[0]
    return (f'{golge}<rect width="{g}" height="{y}" rx="{r:.1f}" fill="url(#z)"/>'
            f'<path d="M0 {cubuk}V{r:.1f}A{r:.1f} {r:.1f} 0 0 1 {r:.1f} 0H{g - r:.1f}A{r:.1f} {r:.1f} 0 0 1 {g} {r:.1f}V{cubuk}z" fill="url(#c)"/>'
            f'<path d="M0 {cubuk}H{g}" stroke="#0a0a0a" stroke-width="{k:.2f}"/>{isiklar}<path fill="{METIN}" d="{ad}"/>'
            f'<rect x="{k / 2:.2f}" y="{k / 2:.2f}" width="{g - k:.2f}" height="{y - k:.2f}" rx="{r - k / 2:.1f}" fill="none" '
            f'stroke="url(#k)" stroke-width="{k:.2f}"/>')


def panel(g, y, pay, zemin, ad, baslik, ic, sira=None):
    """İçeriği pencereye yerleştirir; içerik kenarlardan pay kadar içeride başlar."""
    cubuk = 40 if g == 400 else 56
    y = round(y) + cubuk
    tam = y + round(12 * max(1, g / 850))
    cerceve = pencere(g, y, cubuk, PENCERE[ad])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g} {tam}" width="{g}" height="{tam}" role="img">'
            f'<title>{baslik}</title>{BELIR_STIL}<defs>{gecis("z", zemin, 0, cubuk, 0, y)}{gecis("c", CUBUK, 0, 0, 0, cubuk)}'
            f'{gecis("k", ["#565656", "#383838", "#333333"], 0, 0, 0, cubuk * 2)}</defs>'
            f'{belir(sira, cerceve) if sira else cerceve}<g transform="translate({pay} {cubuk + pay})">{ic}</g></svg>\n')


def ayirici(y, g, kalinlik):
    return f'<path d="M0 {y:.1f}H{g}" stroke="{CIZGI}" stroke-width="{kalinlik}"/>'


def kapak(mobil):
    """Kullanıcı adı: üst satır soldan sağa ince dilimlere ayrılıp unutulur, alt satır net kalır."""
    tam, pay, n = (400, 24, 80) if mobil else (1200, 52, 120)
    g = tam - 2 * pay
    adim = g / n
    aralik = -0.035
    boy = sigdir(SOLAN, g, aralik=aralik)
    ust, alt = boy * 0.75, boy * 1.4
    _, sol, _ = yazi(SOLAN, boy, KALIN, aralik=aralik)
    solan, _, _ = harf_harf(SOLAN, boy, KALIN, -sol, ust, aralik)
    _, _, sag = yazi(KALAN, boy, KALIN, aralik=aralik)
    kalan, _, _ = harf_harf(KALAN, boy, KALIN, g - sag, alt, aralik)

    dilimler = []
    for i in range(n):
        u = i / n
        t = max(0.0, (u - 0.16) / 0.84)
        dolu = 1 - 0.8 * t ** 0.8
        en = adim * dolu + (1.5 if dolu > 0.99 else 0)
        dilimler.append(f'<rect x="{i * adim:.2f}" y="0" width="{en:.2f}" height="{ust + boy * .1:.0f}" '
                        f'style="--b:{(adim + 1.5) / en:.2f};animation-delay:{SIRA["silinme"] + u * 0.9:.2f}s"/>')
    stil = ("<style>@media (prefers-reduced-motion:no-preference){#d rect{transform-box:fill-box;transform-origin:0 0;"
            "animation:unut 1.4s cubic-bezier(.6,0,.2,1) backwards}}"
            "@keyframes unut{from{transform:scaleX(var(--b))}}</style>")
    if mobil:
        slogan = satirlar([" ".join(SLOGAN)], 20, 0, alt + 44, IKINCIL)
        cizgi, tboy = alt + 68, 18.4
    else:
        slogan = satirlar(SLOGAN, 38, 2, alt - 2 * 38 * 1.2, IKINCIL, oran=1.2)
        cizgi, tboy = alt + 48, 25
    tanitim = sar(TANITIM, tboy, g if mobil else g * .84)
    ilk = cizgi + tboy * 2
    son = ilk + (len(tanitim) - 1) * tboy * 1.5
    return panel(tam, son + pay * 1.9, pay, [SIYAH, KOMUR], "kapak", SOLAN + KALAN,
                 f'{stil}<defs>{gecis("g", IZ, 0, 0, g, 0)}<clipPath id="d">{"".join(dilimler)}</clipPath></defs>'
                 + belir("isim", f'<g clip-path="url(#d)">{belirt(solan, "url(#g)", 0.08)}</g>'
                         + belirt(kalan, VURGU, 0.08, len(solan) * 0.08))
                 + belir("slogan", slogan)
                 + belir("tanitim", ayirici(cizgi, g, max(1, tam / 850)) + satirlar(tanitim, tboy, 0, ilk, METIN, oran=1.5)))


def saha(x, y, g, h, r):
    """Yatay saha. Her oyuncu, top rakipteyken durduğu yerden kalkıp arkasında küçülen bir iz bırakır."""
    orta = x + g / 2
    ceza, alan = g * 0.15, h * 0.56
    cizgi = (f'<g fill="none" stroke="{SAHA_CIZGI}" stroke-width="{r * .13:.1f}">'
             f'<rect x="{x}" y="{y}" width="{g}" height="{h}" fill="{KOMUR}"/>'
             f'<path d="M{orta} {y}v{h}M{x} {y + (h - alan) / 2:.1f}h{ceza:.1f}v{alan:.1f}h-{ceza:.1f}'
             f'M{x + g} {y + (h - alan) / 2:.1f}h-{ceza:.1f}v{alan:.1f}h{ceza:.1f}"/>'
             f'<circle cx="{orta}" cy="{y + h / 2}" r="{h * .14:.1f}"/></g>')
    izler, noktalar = [], []
    for ileri, yan, ileri2, yan2 in DIZILIS:
        ax, ay = x + g * ileri / 100, y + h * yan / 100
        bx, by = x + g * ileri2 / 100, y + h * yan2 / 100
        uzun = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
        adim, n = r * 0.62, 0
        while uzun and (n + 1) * adim < uzun:
            n += 1
            t = n * adim / uzun
            izler.append(f'<circle cx="{ax + (bx - ax) * t:.1f}" cy="{ay + (by - ay) * t:.1f}" r="{r * (.62 - .46 * t):.1f}"/>')
        noktalar.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{r}"/>')
    return (f'<defs>{gecis("g", IZ, x + g, 0, x, 0)}</defs>{cizgi}<g fill="#6b6b6b">{"".join(izler)}</g>'
            f'<g fill="url(#g)">{"".join(noktalar)}</g>')


def proje(mobil):
    if mobil:
        tam, pay, cizgi, tboy, kboy = 400, 24, 424, 19, 17
        g = tam - 2 * pay
        ic = (belir("baslik", satirlar([PROJE], 36, 0, 30, BASLIK, KALIN)) + belir("aciklama", satirlar(PROJE_ACIKLAMA, 19, 0, 64, METIN))
              + belir("saha", saha(0, 112, g, 232, 8)) + belir("notlar", satirlar(PROJE_NOT, 16, 0, 370, IKINCIL, oran=1.4)))
    else:
        tam, pay, cizgi, tboy, kboy = 1200, 52, 424, 25, 21
        g = tam - 2 * pay
        ic = (belir("baslik", satirlar([PROJE], 58, 0, 46, BASLIK, KALIN)) + belir("aciklama", satirlar(PROJE_ACIKLAMA, 24, 0, 96, METIN))
              + belir("notlar", satirlar(PROJE_NOT, 21, 0, 340, IKINCIL, oran=1.45)) + belir("saha", saha(g - 610, 0, 610, 378, 13)))
    detay, arac = sar(PROJE_DETAY, tboy, g), sar(PROJE_ARACLAR, kboy, g)
    ilk = cizgi + tboy * 2
    ikinci = ilk + len(detay) * tboy * 1.5 + kboy * 0.7
    son = ikinci + (len(arac) - 1) * kboy * 1.5
    ic += (belir("detay", ayirici(cizgi, g, max(1, tam / 850)) + satirlar(detay, tboy, 0, ilk, METIN, oran=1.5))
           + belir("araclar", satirlar(arac, kboy, 0, ikinci, IKINCIL, oran=1.5)))
    return panel(tam, son + pay * 1.9, pay, [FUME, "#161616"], "proje", PROJE, ic, "kart")


def baglanti(ad, metin):
    """Düğme. Açılıştan sonra sırası gelince yavaşça aydınlanıp söner (README'de fareye tepki verilemiyor)."""
    asil = ad == "proje"
    boy, h, pay = 13, 34, 10
    harfler, _, sag = harf_harf(metin, boy, x=pay, y=h / 2 + boy * .36, aralik=FERAH)
    g = round(sag + pay)

    def kutu(zemin, kenar):
        return f'<rect x=".5" y=".5" width="{g - 1}" height="{h - 1}" rx="7" fill="{zemin}" stroke="{kenar}"/>'

    ic = kutu(GRAFIT if asil else KOMUR, "#4a4a4a" if asil else CIZGI) + belirt(harfler, BASLIK if asil else METIN, 0.025)
    n = len(BAGLANTILAR)
    basla = PARLAMA_BASLA + list(BAGLANTILAR).index(ad) * PARLAMA
    stil = ("<style>@media (prefers-reduced-motion:no-preference){"
            f".p{{animation:parla {n * PARLAMA}s ease-in-out {basla}s infinite}}}}"
            f"@keyframes parla{{0%,{120 / n:.0f}%,100%{{opacity:0}}{40 / n:.0f}%,{75 / n:.0f}%{{opacity:1}}}}</style>")
    parlak = f'<g class="p" opacity="0">{kutu("#303030", IKINCIL)}<path fill="{VURGU}" d="{"".join(harfler)}"/></g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g} {h + 6}" width="{g}" height="{h + 6}" role="img">'
            f'<title>{metin}</title>{BELIR_STIL}{stil}{belir(f"dugme-{ad}", ic)}{parlak}</svg>\n')


if __name__ == "__main__":
    CIKTI.mkdir(exist_ok=True)
    dosyalar = {f"{ad}-{ekran}": ciz(ekran == "mobil") for ad, ciz in {"kapak": kapak, "proje": proje}.items()
                for ekran in ("masaustu", "mobil")}
    dosyalar |= {f"baglanti-{ad}": baglanti(ad, metin) for ad, metin in BAGLANTILAR.items()}
    for ad, icerik in dosyalar.items():
        (CIKTI / f"{ad}.svg").write_text(icerik, encoding="utf-8")
        print(f"{ad}.svg  {len(icerik) / 1024:.0f} KB")
