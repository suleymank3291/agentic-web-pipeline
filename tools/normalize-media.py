#!/usr/bin/env python3
"""
normalize-media.py — Site Üretim Hattı · İstasyon 1.5 aracı.

AMAÇ: IG/AI cutout görsellerinde GÖMÜLÜ dama deseni (checkerboard) temizliği +
boyut/optimize. "Şeffaf sanılan ama aslında opak" PNG sorununu YARI-otomatik çözer.
(z-burger 1. tur dersi: bu temizlik build'e sızıp en pahalı sürtünmeyi yarattı.)

KULLANIM (önce dry-run = sadece rapor + önizleme, üzerine YAZMAZ):
    python3 normalize-media.py "<medya_klasoru>"
    python3 normalize-media.py "<medya_klasoru>" --apply              # *_cleaned.png yazar
    python3 normalize-media.py "<medya_klasoru>" --apply --max-dim 2400

ÇIKTI:
    <klasor>/_normalize_rapor.json       — her dosya: durum / karar / kaldırılan oran
    <klasor>/_normalize_onizleme/*.png   — düzeltilen her görselin KIRMIZI zemin önizlemesi
                                           → GÖZLE DOĞRULA. Reçete körlemesine replace ETME.

PRENSİP (bkz. ~/.claude bellek `site-build-gotchas` #4):
  1) Önce UCUZ gereklilik kontrolü — sadece "opak PNG" (RGB ya da alpha hep-255) şüpheli.
     Gerçekten şeffaf / JPG / temiz → DOKUNMA, geç.
  2) "opak" olsa bile dama imzası (kenar bandında dual-tone) yoksa → temizleme, sadece flag.
  3) Renkli görsel  : kenara-bağlı low-sat+light bileşenleri şeffaflaştır (iç highlight korunur).
  4) Gri-tonlu görsel (EN ZOR): dual-tone connected-components + open(7) köprü-kopar +
     dilate geri-büyüt + bölge-sınırlı saf-beyaz iyileştirme.
  5) ASLA otomatik üzerine yazma — *_cleaned.png + önizleme üret, kararı insan/agent verir.

NOT: Eşikler (236/18/0.22 ...) z-burger kadınlar görselinde kalibre edildi. Yeni görselde
önizlemeye bak; gerekirse aşağıdaki SABİTLER bloğunu o görsele göre oynat. cv2 gerekir
(scipy/skimage YOK varsayımıyla yazıldı — yalnız cv2 + numpy + PIL).
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# ─── Kalibre eşikler (gerekirse görsele göre ayarla) ────────────────────────
GRAY_LIGHT_MIN = 236      # gri-ton: "açık" eşiği (g >= bu)
GRAY_SAT_MAX = 18         # gri-ton: "düşük doygunluk" eşiği (max-min <= bu)
GRAY_SQ_LO, GRAY_SQ_HI = 240, 248   # dama GRİ karesi aralığı
WHITE_SQ_MIN = 251        # dama BEYAZ karesi eşiği
DUAL_FRAC = 0.22          # bir bileşen "dama" sayılması için hem gri hem beyaz oranı eşiği
OPEN_K = 7                # köprü-koparma morfolojik open çekirdeği
COLOR_SAT_MAX = 24        # renkli: düşük doygunluk (max-min <= bu)
COLOR_LIGHT_MIN = 150     # renkli: açık (max >= bu)
BORDER_FRAC = 0.06        # kenar bandı kalınlığı (dama imzası kontrolü için)
RED_BG = (40, 26, 190)    # önizleme zemini (BGR ≈ #BE1A1A)
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def imread_unchanged(path: Path):
    """BGRA ya da BGR olarak oku (alpha varsa korunur)."""
    data = np.fromfile(str(path), dtype=np.uint8)  # Türkçe/boşluklu yol güvenli
    img = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
    return img


def split_bgr_alpha(img):
    if img is None:
        return None, None
    if img.ndim == 2:  # tek kanal gri
        bgr = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        return bgr, None
    if img.shape[2] == 4:
        return img[:, :, :3].copy(), img[:, :, 3].copy()
    return img[:, :, :3].copy(), None


def is_suspect(path: Path, alpha):
    """UCUZ gereklilik kontrolü: sadece opak PNG şüpheli."""
    if path.suffix.lower() != ".png":
        return False  # JPG/webp zaten şeffaf değil → cutout beklentisi yok
    if alpha is not None and int(alpha.min()) < 255:
        return False  # gerçek şeffaflık var → temiz
    return True        # RGB ya da alpha hep-255 → gömülü dama riski


def chan_stats(bgr):
    mx = bgr.max(axis=2).astype(np.int16)
    mn = bgr.min(axis=2).astype(np.int16)
    sat = mx - mn
    return mx, mn, sat


def looks_like_checkerboard(bgr):
    """Kenar bandında dual-tone (gri kare + beyaz kare) imzası var mı?
    Opak ama dama OLMAYAN düz fotoğrafı elemek için."""
    h, w = bgr.shape[:2]
    bh, bw = max(1, int(h * BORDER_FRAC)), max(1, int(w * BORDER_FRAC))
    band = np.zeros((h, w), dtype=bool)
    band[:bh, :] = band[-bh:, :] = True
    band[:, :bw] = band[:, -bw:] = True
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.int16)
    _, _, sat = chan_stats(bgr)
    lowsat = sat <= GRAY_SAT_MAX
    gray_sq = (g >= GRAY_SQ_LO) & (g <= GRAY_SQ_HI) & lowsat & band
    white_sq = (g >= WHITE_SQ_MIN) & lowsat & band
    n = max(1, band.sum())
    fg, fw = gray_sq.sum() / n, white_sq.sum() / n
    # dama = kenarda HEM gri HEM beyaz kareler belirgin oranda
    return fg > 0.08 and fw > 0.08


def border_labels(mask_u8):
    """Kenara değen connected-component etiketleri."""
    num, labels = cv2.connectedComponents(mask_u8, connectivity=8)
    border = np.concatenate(
        [labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]]
    )
    keep = set(int(x) for x in np.unique(border)) - {0}
    return labels, keep


def clean_colored(bgr):
    """Kenara-bağlı low-sat+light bileşenleri şeffaflaştır."""
    mx, _, sat = chan_stats(bgr)
    candidate = ((sat <= COLOR_SAT_MAX) & (mx >= COLOR_LIGHT_MIN)).astype(np.uint8)
    labels, bg = border_labels(candidate)
    remove = np.isin(labels, list(bg)) if bg else np.zeros(bgr.shape[:2], bool)
    alpha = np.where(remove, 0, 255).astype(np.uint8)
    return alpha


def clean_grayscale(bgr):
    """Dual-tone connected-components reçetesi (en zor vaka)."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.int16)
    _, _, sat = chan_stats(bgr)

    light = ((g >= GRAY_LIGHT_MIN) & (sat <= GRAY_SAT_MAX)).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (OPEN_K, OPEN_K))
    light_open = cv2.morphologyEx(light, cv2.MORPH_OPEN, k)  # bluz↔zemin köprüsünü kopar

    num, labels, stats, _ = cv2.connectedComponentsWithStats(light_open, connectivity=8)
    gray_sq = (g >= GRAY_SQ_LO) & (g <= GRAY_SQ_HI)
    white_sq = g >= WHITE_SQ_MIN

    remove = np.zeros(g.shape, dtype=bool)
    for l in range(1, num):
        comp = labels == l
        area = max(1, int(stats[l, cv2.CC_STAT_AREA]))
        fg = (gray_sq & comp).sum() / area   # gri kare oranı
        fw = (white_sq & comp).sum() / area  # beyaz kare oranı
        if fg >= DUAL_FRAC and fw >= DUAL_FRAC:  # dama = dual-tone
            remove |= comp

    # kaldırılanı light içinde geri büyüt (kenar ısırığını topla)
    remove_u8 = (remove.astype(np.uint8)) * 255
    remove_grown = cv2.dilate(remove_u8, k) > 0
    remove = remove_grown & (light > 0)

    # bölge-sınırlı saf-beyaz iyileştirme (global YAPMA → çerçeve olur)
    region = cv2.dilate((remove.astype(np.uint8)) * 255, k) > 0
    keep = (~remove).astype(np.uint8)
    for _ in range(2):
        kept_frac = cv2.boxFilter(keep.astype(np.float32), -1, (9, 9))
        extra = region & (g >= 250) & (sat <= 10) & (kept_frac < 0.6) & (~remove)
        if not extra.any():
            break
        remove |= extra
        keep = (~remove).astype(np.uint8)

    alpha = np.where(remove, 0, 255).astype(np.uint8)
    return alpha


def is_grayscale(bgr):
    _, _, sat = chan_stats(bgr)
    return float(sat.mean()) < 12.0


def composite_on_red(bgr, alpha):
    a = (alpha.astype(np.float32) / 255.0)[:, :, None]
    red = np.zeros_like(bgr, dtype=np.float32)
    red[:] = RED_BG
    out = bgr.astype(np.float32) * a + red * (1 - a)
    return out.astype(np.uint8)


def resize_if_needed(bgr, alpha, max_dim):
    h, w = bgr.shape[:2]
    if max(h, w) <= max_dim:
        return bgr, alpha, False
    s = max_dim / max(h, w)
    nw, nh = int(round(w * s)), int(round(h * s))
    bgr = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)
    if alpha is not None:
        alpha = cv2.resize(alpha, (nw, nh), interpolation=cv2.INTER_AREA)
    return bgr, alpha, True


def save_rgba(path: Path, bgr, alpha):
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    if alpha is None:
        Image.fromarray(rgb).save(str(path))
    else:
        rgba = np.dstack([rgb, alpha])
        Image.fromarray(rgba).save(str(path))


def main():
    ap = argparse.ArgumentParser(description="İstasyon 1.5 medya normalizasyon")
    ap.add_argument("folder", help="flat medya klasörü")
    ap.add_argument("--apply", action="store_true", help="*_cleaned.png yaz (yoksa dry-run)")
    ap.add_argument("--max-dim", type=int, default=0, help="bu pikselden büyükse küçült (0=kapalı)")
    args = ap.parse_args()

    root = Path(args.folder)
    if not root.is_dir():
        raise SystemExit(f"Klasör yok: {root}")

    prev_dir = root / "_normalize_onizleme"
    if args.apply:
        prev_dir.mkdir(exist_ok=True)

    report = []
    for path in sorted(root.iterdir()):
        if path.suffix.lower() not in IMG_EXT or path.name.endswith("_cleaned.png"):
            continue
        img = imread_unchanged(path)
        bgr, alpha = split_bgr_alpha(img)
        if bgr is None:
            report.append({"file": path.name, "durum": "okunamadi"})
            continue

        entry = {"file": path.name, "boyut": list(bgr.shape[:2])}

        if not is_suspect(path, alpha):
            entry["durum"] = "temiz/atlandi"
        elif not looks_like_checkerboard(bgr):
            entry["durum"] = "opak_ama_dama_yok_FLAG"  # gözle kontrol et
        else:
            gri = is_grayscale(bgr)
            new_alpha = clean_grayscale(bgr) if gri else clean_colored(bgr)
            removed = float((new_alpha == 0).mean())
            entry.update({
                "durum": "temizlendi",
                "tip": "gri-tonlu" if gri else "renkli",
                "kaldirilan_oran": round(removed, 3),
            })
            # şüpheli sonuç → elle bakım flag'i
            if removed < 0.01 or removed > 0.6:
                entry["uyari"] = "ELLE_KONTROL (kaldırılan oran şüpheli)"
            if args.apply:
                save_rgba(prev_dir / f"{path.stem}__onizleme.png",
                          composite_on_red(bgr, new_alpha), None)
                save_rgba(root / f"{path.stem}_cleaned.png", bgr, new_alpha)
            alpha = new_alpha

        # boyut/optimize (bağımsız) — sadece apply'da yaz
        if args.max_dim and args.apply:
            bgr_r, alpha_r, did = resize_if_needed(bgr, alpha, args.max_dim)
            if did:
                entry["resize"] = list(bgr_r.shape[:2])
                # temizlenmişse _cleaned'i, değilse _resized'i yaz
                tgt = (root / f"{path.stem}_cleaned.png") if entry.get("durum") == "temizlendi" \
                    else (root / f"{path.stem}_resized.png")
                save_rgba(tgt, bgr_r, alpha_r)

        report.append(entry)

    (root / "_normalize_rapor.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    n_fix = sum(1 for e in report if e.get("durum") == "temizlendi")
    n_flag = sum(1 for e in report if "FLAG" in e.get("durum", "") or "uyari" in e)
    mode = "APPLY" if args.apply else "DRY-RUN (yazmadı)"
    print(f"[{mode}] {len(report)} görsel · {n_fix} temizlendi · {n_flag} elle-kontrol")
    print(f"Rapor: {root / '_normalize_rapor.json'}")
    if args.apply:
        print(f"Önizlemeler (GÖZLE DOĞRULA): {prev_dir}")
    else:
        print("Yazmak için --apply ekle. Sonra önizlemeleri kontrol edip _cleaned'leri kullan.")


if __name__ == "__main__":
    main()
