#!/usr/bin/env python3
"""
SİTE ERİŞİLEBİLİRLİK TARAYICISI — render edilmiş HTML üzerinden

Kaynak koda değil, sunucunun GERÇEKTEN bastığı HTML'e bakar. Tarayıcı
otomasyonu KULLANMAZ (ev kuralı: Playwright yok) — curl + HTML çözümleme.

    python3 site-a11y-tara.py http://localhost:3030 / /hizmetler /iletisim
    python3 site-a11y-tara.py http://localhost:3030 --sitemap

Ne bakar (hepsi makineyle kesin karar verilebilen şeyler):
  · sayfada tam bir <h1>
  · başlık seviyesi atlaması (h2 → h4)
  · alt'sız <img>
  · adsız <a> ve <button>
  · etiketsiz form girdisi
  · html lang, <main>
  · yinelenen DOM id
  · target=_blank + rel=noopener

Ne BAKMAZ: kontrast, klavye sırası, odak görünürlüğü, ekran okuyucu
akışı. Bunlar elle bakılır; bu araç "temiz" derse site erişilebilir
DEMEK DEĞİLDİR, yalnız bu sekiz kural sağlanıyor demektir.

⚠️ İKİ YANLIŞ-POZİTİF TUZAĞI — ikisi de burada çözülü:
  1. SARMALAYAN <label>. `<label>Ad <input/></label>` geçerli örtük
     etiketlemedir; yalnız `for=`/`id=` eşleşmesi aranırsa bütün form
     "etiketsiz" görünür. Bu araç ata zincirine bakar.
  2. aria-hidden ATA. Bal küpü (honeypot) alanı `aria-hidden="true"`
     bir sarmalayıcının içindedir; kendi üstünde öznitelik yoktur.
     Ata zinciri kontrol edilmezse "etiketsiz girdi" diye raporlanır.
"""
import re
import subprocess
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

BOS_ETIKET = {"input", "img", "br", "hr", "meta", "link", "source",
              "area", "base", "col", "embed", "param", "track", "wbr"}


class Cozumleyici(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.yigin = []          # [(etiket, öznitelik-sözlüğü)]
        self.label_for = set()
        self.girdiler = []       # (etiket, öznitelik, sarmalayan_label, aria_hidden_ata)
        self.idler = []
        self.basliklar = []      # (seviye, metin)
        self.baslik_tampon = None
        self.imgler = []
        self.baglantilar = []    # (öznitelik, metin)
        self.bag_tampon = None
        self.butonlar = []
        self.buton_tampon = None
        self.main_var = False
        self.html_lang = None

    # ── yardımcılar ────────────────────────────────────────────
    def _ata_var(self, etiket):
        return any(e == etiket for e, _ in self.yigin)

    def _aria_gizli_ata(self):
        return any(o.get("aria-hidden") == "true" for _, o in self.yigin)

    # ── akış ───────────────────────────────────────────────────
    def handle_starttag(self, t, attrs):
        o = dict(attrs)
        if t == "html":
            self.html_lang = o.get("lang")
        if t == "main":
            self.main_var = True
        if "id" in o:
            self.idler.append(o["id"])
        if t == "label" and o.get("for"):
            self.label_for.add(o["for"])
        if t == "img":
            self.imgler.append(o)
        if t in ("input", "select", "textarea"):
            self.girdiler.append((t, o, self._ata_var("label"), self._aria_gizli_ata()))
        if re.fullmatch(r"h[1-6]", t):
            self.baslik_tampon = [int(t[1]), ""]
        # aria-hidden bağlantı/düğme erişilebilirlik ağacında YOK; adı
        # da aranmaz. Tipik hâl: kart küçük görselinin başlık bağlantısını
        # tekrarlayan `<a aria-hidden tabindex=-1>` kopyası — ekran
        # okuyucuda çift okunmasın diye ağaçtan çıkarılır, hata değildir.
        gizli = o.get("aria-hidden") == "true" or self._aria_gizli_ata()
        if t == "a" and not gizli:
            self.bag_tampon = [o, ""]
        if t == "button" and not gizli:
            self.buton_tampon = [o, ""]

        if t not in BOS_ETIKET:
            self.yigin.append((t, o))

    def handle_endtag(self, t):
        if re.fullmatch(r"h[1-6]", t) and self.baslik_tampon:
            self.basliklar.append(tuple(self.baslik_tampon)); self.baslik_tampon = None
        if t == "a" and self.bag_tampon:
            self.baglantilar.append(tuple(self.bag_tampon)); self.bag_tampon = None
        if t == "button" and self.buton_tampon:
            self.butonlar.append(tuple(self.buton_tampon)); self.buton_tampon = None
        for i in range(len(self.yigin) - 1, -1, -1):
            if self.yigin[i][0] == t:
                del self.yigin[i:]
                break

    def handle_data(self, d):
        for tampon in (self.baslik_tampon, self.bag_tampon, self.buton_tampon):
            if tampon is not None:
                tampon[1] += d


def getir(url):
    return subprocess.run(["curl", "-s", url], capture_output=True, text=True).stdout


def tara(temel, rota):
    h = getir(temel + rota)
    if not h:
        return ["sayfa boş döndü (sunucu ayakta mı?)"]
    c = Cozumleyici()
    c.feed(h)
    s = []

    h1 = [b for b in c.basliklar if b[0] == 1]
    if len(h1) != 1:
        s.append(f"h1 sayısı={len(h1)} (tam 1 olmalı)")
    onceki = 0
    for lv, tx in c.basliklar:
        if onceki and lv > onceki + 1:
            s.append(f"başlık atlaması h{onceki}→h{lv} ({tx.strip()[:40]})")
        onceki = lv

    for o in c.imgler:
        if "alt" not in o:
            s.append(f"alt'sız <img src={o.get('src','?')[:40]}>")

    for o, metin in c.baglantilar:
        if not metin.strip() and not (o.get("aria-label") or o.get("aria-labelledby")):
            s.append(f"adsız <a href={o.get('href','?')[:40]}>")
        if o.get("target") == "_blank" and "noopener" not in (o.get("rel") or ""):
            s.append(f"target=_blank ama rel=noopener yok ({o.get('href','?')[:40]})")

    for o, metin in c.butonlar:
        if not metin.strip() and not (o.get("aria-label") or o.get("aria-labelledby")):
            s.append("adsız <button>")

    for t, o, sarili, gizli in c.girdiler:
        if o.get("type") == "hidden" or gizli:
            continue
        if sarili or o.get("aria-label") or o.get("aria-labelledby"):
            continue
        if o.get("id") in c.label_for:
            continue
        s.append(f"etiketsiz <{t} name={o.get('name','?')}>")

    if c.html_lang != "tr":
        s.append(f"html lang={c.html_lang!r} (beklenen 'tr')")
    if not c.main_var:
        s.append("<main> yok")

    tekrar = {i for i in c.idler if c.idler.count(i) > 1}
    if tekrar:
        s.append("yinelenen id: " + ", ".join(sorted(tekrar))[:90])

    return sorted(set(s))


def sitemap_rotalari(temel):
    """⚠️ sitemap ÜRETİM adresini yazar (https://site.com/...), taranan
    sunucu ise localhost. Bu yüzden temel adresle karşılaştırma yapılmaz,
    URL'den yalnız YOL alınır. (İlk sürüm `u.replace(temel,"")` yapıyordu
    ve 62 rotanın 62'sini "sayfa boş döndü" diye raporluyordu.)"""
    x = getir(temel + "/sitemap.xml")
    yollar = {urlparse(u).path or "/" for u in re.findall(r"<loc>([^<]+)</loc>", x)}
    return sorted(yollar) or ["/"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    temel = sys.argv[1].rstrip("/")
    arg = sys.argv[2:]
    if not arg or arg[0] == "--sitemap":
        rotalar = sitemap_rotalari(temel)
        print(f"sitemap'ten {len(rotalar)} rota\n")
    else:
        rotalar = arg

    toplam = 0
    for r in rotalar:
        s = tara(temel, r)
        toplam += len(s)
        print(f"{r:38s} {'TEMİZ' if not s else str(len(s)) + ' sorun'}")
        for x in s:
            print("      ·", x)
    print(f"\nTOPLAM: {toplam} sorun / {len(rotalar)} rota")
    sys.exit(1 if toplam else 0)
