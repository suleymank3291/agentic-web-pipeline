#!/usr/bin/env python3
"""
PALET KONTRAST ÖLÇER — göz kararı yerine sayı

    python3 palet-kontrast.py palet.json
    python3 palet-kontrast.py --ornek          # örnek dosya yazdırır

Palet kurarken ve **rengi sonradan değiştirirken** koşulur. Hex değişti ama
tablo güncellenmedi = ölçümsüz palet; o noktadan sonra "kontrastı iyidir"
demek tahmindir.

⚠️ ÜÇ AYRI EŞİK VAR, KARIŞTIRMA:
  4.5  normal metin (WCAG AA)
  3.0  büyük metin (≥24px veya ≥18.66px bold) VE
       **arayüz bileşeni sınırı** (WCAG 1.4.11) — form girdisi kenarı,
       seçilebilir kutu çerçevesi, ikon. Metin tablosu bunu göstermez;
       ayrı satır olarak yazılır.
  —    salt dekoratif bölücü çizgi: eşik yok.

⚠️ İKİ KÖR NOKTA (ikisi de sahada ihlale yol açtı, bkz. zanaat/tasarim.md):
  1. Fotoğraf üstündeki metin. Renk koyu zemine göre ölçülür, sonra fotoğrafın
     AÇIK bölgesine denk gelir. Kontrast tabanı perdeyle kurulur; bu araç
     `perde` alanıyla o tabanı hesaba katar.
  2. Kontrol kenarları. Bölücü hairline token'ı girdiye kenarlık yapılır ve
     1.4:1'de kalır. `arayuz` listesi bunu ayrı eşikle ölçer.

palet.json biçimi — `--ornek` ile üretilir.
"""
import json
import sys

ESIK = {"metin": 4.5, "buyuk": 3.0, "arayuz": 3.0}


def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def isik(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def oran(a, b):
    la, lb = isik(a), isik(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def uzerine(ust, alt, alfa):
    """Alfalı rengin, alt zemin üstündeki GERÇEK hex'i. rgba(x,y,z,.66) gibi
    token'lar doğrudan ölçülemez — önce zemine karıştırılır."""
    u, a = ust.lstrip("#"), alt.lstrip("#")
    return "#%02X%02X%02X" % tuple(
        round(int(u[i:i + 2], 16) * alfa + int(a[i:i + 2], 16) * (1 - alfa))
        for i in (0, 2, 4)
    )


def perde_uzeri(metin, perde_renk, perde_alfa, en_kotu_foto="#FFFFFF"):
    """Fotoğraf üstündeki metnin GARANTİ EDİLEN tabanı.

    Fotoğrafın altındaki piksel bilinmiyor, o yüzden en kötü hâl varsayılıyor:
    metin ne renkse ona en yakın zemin. Açık metin için en kötüsü beyaz kare."""
    return oran(metin, uzerine(perde_renk, en_kotu_foto, perde_alfa))


ORNEK = {
    "_not": "zemin/metin çiftleri; alfa'lı token'lar {renk, alfa, zemin} olarak yazılır",
    "renkler": {"zemin": "#F2ECE3", "murekkep": "#241C18", "visne": "#5A1E27"},
    "metin": [["murekkep", "zemin"], ["visne", "zemin"]],
    "arayuz": [["cizgi-etkilesim", "zemin"]],
    "alfa": {"cizgi-etkilesim": {"renk": "murekkep", "alfa": 0.54, "zemin": "zemin"}},
    "perde": [{"metin": "#FFFFFF", "perde": "#0A1413", "alfa": 0.86}],
}


def coz(ad, p):
    """Token adını hex'e çevirir: düz renk ya da alfa türevi."""
    if ad in p.get("renkler", {}):
        return p["renkler"][ad]
    a = p.get("alfa", {}).get(ad)
    if a:
        return uzerine(coz(a["renk"], p), coz(a["zemin"], p), a["alfa"])
    return ad  # doğrudan hex verilmiş


def calistir(p):
    kotu = 0
    for tur in ("metin", "buyuk", "arayuz"):
        ciftler = p.get(tur, [])
        if not ciftler:
            continue
        print(f"── {tur} (eşik {ESIK[tur]})")
        for on, arka in ciftler:
            v = oran(coz(on, p), coz(arka, p))
            ok = v >= ESIK[tur]
            kotu += not ok
            print(f"   {on:22s} / {arka:14s} {v:6.2f}  {'✓' if ok else '✗ DÜŞÜK'}")
    for kayit in p.get("perde", []):
        v = perde_uzeri(kayit["metin"], kayit["perde"], kayit["alfa"],
                        kayit.get("enKotuFoto", "#FFFFFF"))
        ok = v >= kayit.get("esik", 4.5)
        kotu += not ok
        print(f"── fotoğraf üstü (perde {kayit['alfa']})")
        print(f"   {kayit['metin']:22s} / en kötü kare  {v:6.2f}  {'✓' if ok else '✗ DÜŞÜK'}")
    print(f"\n{'TEMİZ' if not kotu else str(kotu) + ' ihlal'}")
    return kotu


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "--ornek":
        print(json.dumps(ORNEK, indent=2, ensure_ascii=False))
        sys.exit(0)
    sys.exit(1 if calistir(json.load(open(sys.argv[1]))) else 0)
