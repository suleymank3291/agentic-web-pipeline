# SİSTEM ŞEMASI + KURULUM DEFTERİ — kuzey yıldızı (kafan karışınca BURAYI oku)

> Amaç: 3 agent'lık bir boru hattı kurmak ki kendi kendine YENİ, estetik component üretsin.
> Bu dosya: (A) hedef üretim sistemi, (B) şu an uğraştığımız KURULUM aşaması, (C) koşum geçmişi,
> (D) sabit kararlar.

## 📁 KLASÖR HARİTASI (bu klasör = `ccode projects/calibration/`)

```
README.md                  ← BU DOSYA (kuzey yıldızı: sistem + defter + koşum geçmişi)
BOARD.md                   ← AKTİF İŞ PANOSU — owner/status/lock/handoff burada tutulur
DEGISIKLIK-KAYDI.md        ← ⚠️ ORTAK İŞLEM DEFTERİ — her agent her aksiyonunu BURAYA yazar (önce oku, sonra yaz)
AGENTS.md / CLAUDE.md      ← agent turn-başı koordinasyon kuralı
agents/                    ← 4 skill MD kütüphanesi (agent gerekeni yükler — birini ya da birkaçını)
  1-decoder.md             · canlı siteyi GERÇEK koddan çöz (çözümleme beyni)
  2-describer.md           · çözüleni yoruma-kapalı ANLATIYA yaz (anlatı dili / format yasası)
  3-coder.md               · anlatı → çalışan kod (KAYNAK-KÖR craft)
  4-designer.md            · anlatı havuzundan YENİ anlatı tasarla (MOD A/B)
anlatilar/                 ← üretilen anlatı havuzu
  web/                     · decoder+describer çıktıları (gerçek sitelerden: happly, imperiale, driscolls...)
  designer/                · designer çıktıları (yeni1-7) — flawed yedekler _yedek/'te
arsiv/                     ← süreç/geçmiş (aktif değil)
  devir-notlari/           · GEMINI_DEVIR_NOTU, HANDOFF, LOG, describer-SYSTEM
  eski-rebuild-testleri/   · ilk 11 kalibrasyon (desc_v1/v2 + round*.tsx)
```

> **NOT:** Gerçek KOD `component-havuzu/` repo'sunda kalır — kalibrasyon test slotu
> `components/calibration/CalibrationTarget.tsx` + harness `app/calibration-test/page.tsx`.
> coder o repoda çalışır; bu klasör yalnız agent talimatları + anlatı havuzu + defterdir.
> Ev kodlama kuralları: `component-havuzu/CLAUDE.md` (H1–H11).

## Codex Surface Layer (2026-07-04)

Claude Code'dan tasinan MD'ler Codex'te birebir arac listesi degil, rol/niyet sozlesmesi olarak okunur.
Codex tarafinda bu calibration hattini destekleyen yeni yuzeyler:

- Skills: `site-craft-calibration`, `designer-critic`, `visual-qa-runner`.
- Web/design plugins: `build-web-apps`, `build-web-data-visualization`, `magicpath`, `figma`.
- Repo/deploy plugins: `github`, `vercel`, `netlify`, `cloudflare`, `render`.
- Media/plugins: `hyperframes`, `remotion`, `canva`, `fal`, `picsart`, `shutterstock`, `cloudinary`.
- Ops/quality plugins: `plugin-eval`, `codex-security`, `sentry`, `posthog`, `mixpanel`, `datadog`.

Kural: Agent, gorev acikca bu yuzeylerden birini gerektiriyorsa kullanicidan "bunu kullan" demesini beklemez;
uygun skill/plugin'i kendi secer ve finalde hangi yuzeyi kullandigini raporlar.


---

## A. ÜRETİM SİSTEMİ (kurulunca böyle işleyecek)

Üç agent, sırayla. **"Describe / anlatı" = bir component'i koda dökülebilecek kadar kesin betimleyen metin.**

```
   ÇÖZÜMLEYİCİ            DESIGNER                 KODLAYICI              SEN
  (analyzer)            (tasarımcı)              (coder)             (taste yargıcı)
  web → anlatı   →   anlatı havuzu → YENİ anlatı  →  anlatı → kod   →   beğeni / A-B
```

1. **ÇÖZÜMLEYİCİ** — *describe ÜRETİR*
   - Görev: webden bir component'i GERÇEK koddan çöz (mekanik + yapı + fluid kural + dekor hareketi) → anlatı yaz.
   - Input: canlı URL + hedef section. Output: `*_anlati.md` (SCHEMA formatında).
   - Talimatı: `agents/1-decoder.md` (nasıl çözer) + `agents/2-describer.md` (anlatı formatı).

2. **DESIGNER** — *describe ALIR → YENİ describe verir*
   - Görev: anlatı HAVUZUNA bakarak YENİ bir component tasarla — **sadece düşünce/tasarım olarak, kod değil** — ve onu describe et.
   - Input: anlatı havuzu (çözümleyici'nin biriktirdiği referanslar). Output: YENİ bir anlatı.
   - Talimatı: `agents/4-designer.md` (MOD B) + `agents/2-describer.md`.

3. **KODLAYICI** — *describe ALIR → kod verir*
   - Görev: verilen anlatıyı anlatıya TAM uygun kodla; **kilit tasarım noktalarını bozmadan**, mevcut
     sayfanın küçük nüanslarına (navbar yüksekliği, komşu section, tema rengi/font) **entegre et**.
   - Input: bir anlatı. Output: çalışan `.tsx` + sayfaya entegre, build geçer.
   - Talimatı: `agents/3-coder.md` (anlatı→kod craft, KAYNAK-KÖR) + mevcut repo bağlamı
     (entegrasyon: navbar/tema/komşu section; ev `CLAUDE.md` H1–H11) + `agents/2-describer.md`.

> **KİLİT NOKTA:** Designer ve Kodlayıcı'nın İKİSİ de input olarak **anlatı** alır. Çözümleyici anlatı ÜRETİR.
> Estetik kaynağı = yeni web-anlatıları (32 ev-component klon riski taşır). Mekanik sözlüğü = 32 + yeniler.

---

## B. KURULUM AŞAMASI — ŞU AN BURADAYIZ

> Amaç: üç agent'ın da talimat MD'lerini, çıktılarını test ede ede mükemmelleştirmek. Her agent
> talimatından tek-atışta kabul edilebilir çıktı verene dek "düzelt → tekrar dene" döngüsü.

**Aktif koordinasyon katmanı (Faz 0):**
- `BOARD.md` güncel iş panosudur: task sahibi, durum, lock ve handoff notları burada tutulur.
- `DEGISIKLIK-KAYDI.md` tarihçedir: yapılan her somut aksiyon en üste kaydedilir.
- Claude Code/Codex turn-based çalışır; boş terminal bu panoyu kendiliğinden dinlemez. Her agent yeni turn aldığında önce `BOARD.md`, sonra `DEGISIKLIK-KAYDI.md` okur.
- Roller sabit değil; kullanıcı dispatcher'dır. Sabit olan tek şey: aynı task'ın aynı anda tek sahibi olur.
- Full MCP/SQLite hub ve supervisor Faz 0 değil; markdown pano çakışmaya başladığında aynı şema korunarak taşınır.

**Agent durumları:**
- **Anlatı DİLİ (SCHEMA): baseline doğrulandı** (11 tür kör-coder ~%95), **kalibrasyon bulgularıyla
  GELİŞİYOR** (Bucks sonrası ölçüm≠kural / asset davranışı / dekor / bağlam-bağımlı eklendi). Sabit değil.
- **ÇÖZÜMLEYİCİ: AKTİF KALİBRASYONDA.** Happly tam turu geçti ve havuza girdi. Waabi anlatısı tamamlandı; ikinci kör-coder artefaktı build geçti fakat canlı grade bekliyor.
- **DESIGNER: 2026-06-10 tarihinde kullanıcı kararıyla DONDURULDU.** Çözümleyici + coder farklı canlı türlerinde sağlamlaşınca devam edilecek.
- **KODLAYICI: İŞLEVSEL OLARAK DOĞRULANDI.** Driscolls 7/7 ve Happly tam tur geçti. Waabi ikinci build canlı/browser grade olmadan başarılı veya havuza hazır sayılmaz.

**Çözümleyici nasıl kalibre ediliyor (test koşumu):**
```
canlı web → ÇÖZÜMLEYİCİ → anlatı → KÖR KODLAYICI → çıkan kod ⟷ CANLI ORİJİNAL (kıyas)
                                                         │
                                    her sapma → YAPI düzeyinde ilgili MD'ye işle, tekrar dene
```
- **Neden anlatıyı kodlayıcıya veriyoruz?** Kodlayıcı burada bir **ÖLÇÜM ALETİ** — çözümleyici'nin web'i
  ne kadar doğru çözüp anlatıya döktüğünü görmek için. AMA çıkan koddaki sapma körü körüne "çözümleyici
  hatası" SAYILMAZ; her sapma ÖNCE üç kovaya SINIFLANDIRILIR (aşağıdaki Notlama yargısı + Temiz Ölçüm
  Kuralı). Ölçüm ancak alet (coder-MD) güvenilirse temizdir — bkz. "ÖNCE ALETİ GÜVEN".
- **Reproduction nüansı (önemli, karıştırma):** Production'da orijinali YENİDEN KURMAYACAĞIZ (designer yeni
  üretecek). Bu rebuild **yalnızca kurulum aşamasında** çözümleyici kalitesini ölçmek için bir araç.
- **Notlama yargısı — sapmaları DÖRT kovaya ayır:** (1) anlatı/SCHEMA eksiği, (2) çözümleme/web-analiz
  eksiği, (3) kodlama/coder-MD eksiği, (4) **tekil agent uygulama hatası / model varyansı** (bilgi hem
  anlatıda hem coder-MD'de AÇIKTI ama agent atladı). Kova 1-3'te ilgili MD'ye YAPI düzeyinde kural ekle.
  **Kova 4'te MD'yi HEMEN şişirme** → önce yeni kör agentla bir kez TEKRARLA; hata tekrar ederse o zaman
  ilgili MD'yi güçlendir (tek koşumun rastgele kaçırması yüzünden MD'yi over-fit etme).

**TEMİZ ÖLÇÜM KURALI (kodlayıcı = ölçüm aleti):**
- **Kodlayıcı KAYNAK-SİTEYE kör, PROJEYE değil.** Girdisi =
  (i) kodlanacak **anlatı** + (ii) genel **coder-MD** (`agents/3-coder.md` — orijinalle
  bağlantısız craft) + (iii) **mevcut repo bağlamı** (yapı, navbar, tema, yardımcılar — entegrasyon için
  okuyabilir). **Göremeyeceği:** kaynak URL, kaynak kod/bundle, orijinal screenshot, çözümleyici notları.
- **Yargıç DAİMA orijinali görür** (kıyas öyle yapılır) → "orijinale baktık" bir sinyal DEĞİLDİR. Doğru
  sınıflandırma:
  - Düzeltme için gereken bilgi anlatıda **YOK veya YANLIŞ** → **çözümleyici / SCHEMA hatası.**
  - Bilgi anlatıda **açıkça VARDI ama kodlayıcı uygulamadı** → **coder-MD hatası.**
- **KIYAS = INVARIANTS, kod/piksel DEĞİL.** Answer-key (örn. `DriscollsDial.tsx`) birebir kopya hedefi
  değil **REFERANS uygulamadır.** Yargı: tasarımın değişmez nitelikleri korunmuş mu — mekanik formülü,
  katman sırası, native-scroll+sticky ayrımı, doğru progress/easing, responsive + taşmasız entegrasyon.
  Picsum/placeholder kullanımı (gerçek asset yerine) HATA SAYILMAZ.
- **İlk çıktı ELLE YAMALANMAZ.** İlgili MD düzeltilir → **YENİ kör agent ile SIFIRDAN tekrar koşulur**
  (yamamak hatayı maskeler). (Coder token maliyeti HENÜZ ÖLÇÜLMEDİ — ~90k describer'ın web-araştırma
  ölçümüydü; coder farklı iş yapar, ilk koşumda usage'dan ölç.)
- **ÖNCE ALETİ GÜVEN (bootstrap — ZORUNLU, ATLANMAZ):** üç-kova sınıflandırması ancak diğer iki taraf
  güvenilirse çalışır. SCHEMA baseline doğrulandı (11 tür). AMA **11 eski test yeni coder-MD'yi
  DOĞRULAMAZ** — kör sözleşme, repo allowlist, sabit test slotu, entegrasyon kuralları orada test
  edilmedi; yalnız genel coder yeteneğine güven verir. O yüzden: **bilinen-doğru bir anlatıyla** (elle
  mükemmelleştirilmiş ya da 11 desc'ten biri) **TEK bootstrap koşumu** yap; coder onu sadık kuruyorsa
  ANCAK O ZAMAN kodlayıcı temiz bir ölçüm aletidir. Atlayıp happly'ye geçmek = aleti yine varsayımla
  güvenilir saymak.

**DOĞRU SIRA:** coder-MD düzelt ✓ → **bootstrap ✓ (driscolls 7/7)** → **happly anlatısını yeni kör coder'a
ver** → ana-agent python-playwright ile canlı gethapply.com'a kıyaslar → sapmaları 4 kovaya ayırır.

**"Çözümleyici yeterli" sayılma kriteri:** birbirinden FARKLI türlerde, anlatı→kör-kodlayıcı→canlı kıyas
tek-atışta temiz (kilit mekanik + yapı + fluid davranış sağ) geçmeli. Hedef: ardışık 2 farklı tür temiz.

---

## C. KOŞUM GEÇMİŞİ

### Koşum 1 — Bucks Sauce (pin-stacking cards)
- İlk anlatı **baya hatalı** → düzeltildi → **3 hata kaldı**: (1) üst section ile beyaz boşluk,
  (2) arka plan resimleri hareket etmiyordu (float + scroll-parallax + imleç-takip eksik),
  (3) navbar/section alt sınırından taşma + ölçek hataları. **Üçü de düzeltildi.**
- Gereken MD düzeltmeleri (üç agente de):
  - **Anlatı/SCHEMA:** ÖLÇÜM≠KURAL (fluid kural→breakpoint→örnek), asset DAVRANIŞI, "dekor statik değil",
    bağlam-bağımlı değer flag'i, teslim checklist, describer rubriği.
  - **Çözümleme/web-analiz:** fluid kural zorunlu, dekoratif katmanın ayrı animasyon sistemini ara,
    entegrasyon kapsam dışı, token banner.
  - **Kodlama/CLAUDE.md:** H11 (pin section viewport-fit + bağlam değerleri + dekor hareketi).
- Durum: throwaway test (Bucks teslim edilmeyecek — font/görsel hotlink fragile).

### Koşum 2 — happly "new to happly?" (scatter-from-center + scroll-scrub kolaj)
- Kör çözümleyici (sonnet, SIFIR ipucu, sadece 2 MD) → anlatı kalitesi **çok iyi**: gerçek GSAP
  `from()` timeline (scrub:0, scale:1.6, rotation i%2?-20:20, stagger:0.04, back.inOut(1), progress(0.2)),
  Lenis wheelMultiplier 1→0.3→1, iki foto-kümesinin breakpoint başına % konumları, fluid font, z-index,
  buton hover-label. Doğru section'ı buldu (`.b-ctaimages`).
- Durum: **OKUMA-onaylı (rubrik geçti) ama BUILD-onayı BEKLİYOR** — henüz kör kodlayıcıya verilmedi.
  Gerçek onay = anlatı→kör-kodlayıcı→canlı kıyas (Playwright dönünce veya designer aşamasında).
- Token: 92.7k (banner per-describe maliyeti düşürmedi; ~90k taban kabul edildi).

### Koşum 3 — Bootstrap (driscolls, coder-MD/alet doğrulama) — 2026-06-09
Amaç: happly ile çözümleyici'yi ölçmeden ÖNCE aleti (coder-MD) doğrula. Kör coder (sonnet, sıfır ipucu)
→ `arsiv/eski-rebuild-testleri/driscolls/desc_v1.md` (bilinen-doğru anlatı) → `components/calibration/CalibrationTarget.tsx`; sabit
harness `app/calibration-test/page.tsx` (Navbar + slot, ana agent kurdu).
- **SONUÇ: KOŞULLU GEÇİŞ** (henüz "doğrulandı" DEME). Mekanik invariants TAM (sınır-ışını+redistribution,
  5 bitişik dilim, merkez→tam ekran, native scroll+sticky 320vh, easeInOut/p÷0.95, katman sırası
  ORTA-üstte, font-size büyüme, stroke 1−cg, rozet formülü, içerik/renkler). Picsum (kural — hata değil).
- **reduced-motion — ÇÖZÜLDÜ (kova-4 doğrulandı):** 1. agent atlamıştı; coder-MD DEĞİŞMEDEN 2. kör coder
  koşuldu → 2. agent `prefers-reduced-motion`'ı EKLEDİ. Yani agent varyansıydı, coder-MD eksikliği değil →
  **coder-MD değiştirilmedi** (doğru karar; tek koşuma over-fit önlendi). Codex'in "önce tekrarla" ısrarı haklı çıktı.
- **Build:** ana agent HER İKİ artefaktta çalıştırdı, geçti ✓ (gerçek component).
- **Coder token:** iki örnek **46k & 55k** (~2-3dk, 10-11 tool). n=2 → genelleme yok, "≈46–55k aralığı".
- **Doğrulanamayan (TODO):** subagent'ın yasak dosyaları (DriscollsDial.tsx/section/route) okumadığı
  ana-agent'tan görülemez; yalnız öz-rapor (güvenilmez). Sağlam teyit için tool-call görünürlüğü / path-kısıtı gerek.
- **GÖRSEL/GEOMETRİ KONTROLÜ YAPILDI (python-playwright çalışıyor — MCP düştü ama paket kurulu):**
  **6/7 invariant TEMİZ** (bitişiklik, boşluk yok, merkez köşeler dahil tam-ekran, simetrik sıfırlama,
  pin sonrası doğal scroll, mobil yatay taşma yok). **#7 NAVBAR ✗:** sticky `top:0; height:100vh` →
  sabit Navbar (80/64px) component üstünü örtüyor. **İki koşumda da tekrarladı → kova-3** (coder-MD
  vurgusu yetersiz, agent varyansı DEĞİL) → coder-MD'ye **FIXED NAVBAR KURALI** eklendi. **3. kör coder
  tekrar koşumu bekliyor; happly'ye GEÇİLMEDİ.** Mekanik-fidelity ✓; tek sorun entegrasyon kuralıydı, düzeltildi.
- **✅ NAVBAR ÇÖZÜLDÜ (3. tekrar) → BOOTSTRAP 7/7 GEÇTİ:** güçlendirilmiş MD ile yeni kör coder sticky
  `top:80/64` + `height:calc(100dvh−navbar)` + geometri section kutusundan uyguladı. Ana-agent
  python-playwright ile doğruladı: desktop stickyTop=80/H=820, mobil 64/780, overflowX=0; final'de merkez
  tüm alanı kaplıyor, orta'da boşluk yok. **Coder-MD DOĞRULANDI.** Coder token 3. örnek 62k (~46–62k).
- **AÇIK TODO (güven sınırı, engellemez):** körlük ARAÇ DÜZEYİNDE kanıtlanmadı — subagent tool-call'ları
  ana-agent'tan görülemiyor, öz-rapora dayanıyor (çözüm: tool-call görünürlüğü / path-kısıtı).

### Koşum 4 — happly build-grade (İLK ÇÖZÜMLEYİCİ ÖLÇÜMÜ) — 2026-06-09
happly anlatısı → kör coder (67k) → `CalibrationTarget.tsx` → ana-agent python-playwright ile canlı
gethapply.com (`.b-ctaimages`) ile kıyas (yaş kapısı `c-button__solid--light[aria-label=yes]` ile geçildi).
build ≈ anlatı (coder doğrulandı) → sapma = ÇÖZÜMLEYİCİ hatası.
- **İKİ GERÇEK ÇÖZÜMLEYİCİ HATASI (okuma-onayı yakalamamıştı, build yakaladı):**
  1. **Başlık rengi BEYAZ vs canlı SİYAH** — anlatı "metin #fff (.white class)" demiş; o `.white` aslında
     kırmızı footer'a ait, hero başlığı siyah. → describer rengi **class adından** çıkarmış, **hedef elemanın
     computed style'ından değil.** KOVA 1.
  2. **8 karttan 6'sı 0px'e çöküyor** — anlatı kartları `max-width:%X` + foto `position:absolute;width:100%`
     vermiş; `width` temeli yok → abs-children genişliği 0. → anlatı **width eksik.** KOVA 1 (+ikincil:
     coder görsel-doğrulama yapsaydı yakalardı).
- **DÜZELTME UYGULANDI (Codex onayı + keskinleştirme):**
  - **Kural A** (web-analiz + SCHEMA): renk/değer hedef elemanın **computed style'ından**; normal/hover/scroll
    karıştırma; pseudo `getComputedStyle(el,"::before")` ayrı; ölçülen eleman+durum+değer kaydet.
  - **Kural B** (web-analiz + SCHEMA): görünür taşıyıcı box **beklenen durumda >0** (kasıtlı 0 hariç);
    boyut TEMELİ (width/flex-basis/grid/aspect/intrinsic) taşı; **`max-width` temel değil, üst sınır.**
  - **Coder backstop** (coder-MD): beklenen durumda temel öğe 0×0 → build başarısız; düzeltme DEĞİL, RAPOR.
  - **Ayrım:** width temeli anlatıda eksik = çözümleyici/SCHEMA; coder'ın 0×0'ı raporlamaması = coder-MD.
- **✅ KAPANDI (düzeltme KANITLANDI):** Kural A/B eklendikten sonra happly YENİDEN çözüldü (96k) → yeni kör
  coder (62k) → ana-agent build-grade: başlık `rgb(28,28,28)` ✓, 8/8 kart görünür (0 collapse) ✓. **İki hata
  da gitti.** Component `components/sections/HapplyHero.tsx` olarak **HAVUZA + app/page.tsx'e eklendi**
  (localhost:3002, BucksSauceCards sonrası). Buggy v1 yedek: `happly-hero_anlati_v1_buggy.md`.
- **SIRADAKİ:** genellenebilirlik → FARKLI türde yeni component ile aynı döngü (describe→coder→build-grade).

### Koşum 5 — DESIGNER Koşum 1 (ilk yaratıcı tur — GEÇMEDİ) — 2026-06-09
Kör designer (sonnet, 70k) → agents/4-designer.md MOD B + agents/2-describer.md + 5 küratör anlatı → `anlatilar/designer/yeni1_anlati.md`
("Manifesto Perde": koyu perde + kendini çizen monogram + 3 metin reveal).
- **RUBRİK temiz GEÇMEDİ.** (Ana-agent önce "5/5" dedi = FAZLA CÖMERT; Codex satır-satır 6 kusur buldu, haklı):
  z-index çelişkisi (1≠10), perde geometrisi muğlak (hangi eleman sticky belirsiz), **odak monogram coder'a
  DEVREDİLMİŞ** ("XIV/01/harf — coder seçsin"), "path tahmin etme"+"coder path üretsin" çelişkisi, "ne spring"+
  overshoot tutarsızlığı, IO semantiği yanlış (rootMargin≠%85).
- **İYİ YANI:** kombinasyon ÖZGÜN (perde+stroke-draw+reveal, referanslarda yok); Kural B/bağlam-flag/clip
  uygulanmış → SCHEMA dersleri designer'a da geçiyor.
- **DÜZELTME:** designer-MD'ye 4 genellenebilir kural eklendi → (a) odak eleman KONSEPTE commit (coder'a
  devretme; asset-level ise yalnız ham veri işaretle — Claude'un rafinasyonu, Codex onayladı), (b) iç
  tutarlılık denetimi, (c) ödünç primitifin TAM mekaniği, (d) tetik/IO doğru semantik. Eski anlatı ELLE
  düzeltilmedi → yeni kör designer MD etkisini ölçecek. Buggy v1 yedek: `anlatilar/designer/_yedek/yeni1_anlati_v1_flawed.md`.
- **DEĞER:** "okununca mükemmel" happly anlatısı build'de 2 gizli hata verdi → build-grade'in neden şart
  olduğunun kanıtı. Describer'ın gerçek kalite metriği = build-vs-canlı, rubrik-okuma değil.

### Koşum 6 — DESIGNER Koşum 2 (yeni kurallar etkisi — GEÇMEDİ) — 2026-06-09
Kör designer → güncel agents/4-designer.md + agents/2-describer.md + aynı 5 küratör anlatı → `anlatilar/designer/yeni2_anlati.md`
("Process Orrery": tutulma diski + dört orbital süreç plakası + iris fotoğraf geçişi).
- **Koşum 1 dersleri ÇALIŞTI:** odak konsepti kesin, asset kararı coder'a devredilmedi; z-index/karakter
  çelişkisi yok; pin/rotary/counter-rotation mekaniği açık; sürücü formülü doğru.
- **AMA RUBRİK GEÇMEDİ:** iki bağımsız inceleme aynı temel açıkları buldu: mobilde ve 768px desktop alt
  sınırında aktif sağ plaka viewport dışına taşıyor; iris katman tarifi yeni fotoğraf/kehribar görünürlüğüyle
  çelişiyor; ham `idx` anında aktifleşirken halka sonradan lerp ettiği için "sağ-ortadaki aktif" semantiği
  bozuluyor; hızlı index değişiminde clip/z/opacity cleanup durum makinesi eksik; rAF `k=0.075` dt'siz ve
  frame-rate bağımlı; kısa viewport'ta `min-height` sahneyi taşırıyor.
- **DÜZELTME:** designer-MD'ye 4 genellenebilir kural eklendi: (5) breakpoint + kısa viewport için sayısal
  viewport-fit cebiri, (6) çok-katmanlı geçiş için tam durum makinesi + interruption cleanup, (7) hedef index
  ile görünen/yerine ulaşmış durum ayrımı, (8) dt-normalize rAF veya sabit süreli tween.
- Eski anlatı ELLE düzeltilmedi; yedek: `anlatilar/designer/_yedek/yeni2_anlati_v1_flawed.md`. Yeni kör Designer Koşum 3,
  güncel MD etkisini ölçecek. Coder'a hatalı spec verilmedi.


### Designer Run 6 — Relay Crossing (özgün ama FAIL) — 2026-06-10
Kör designer → güncel agents/4-designer.md + küratörlü anlatılar + negatif parmak izleri → `anlatilar/designer/yeni6_anlati.md`
("Relay Crossing": iki diyagonal yayın bandı + merkez içerik sahnesi).
- **ÖZGÜN ve ilerlemişti:** önceki perde/orbit/press arketiplerini tekrarlamadı; `dtSeconds` dönüşümü,
  iki yön için modulo işareti, oranlı resize phase aktarımı ve tam reduced-motion alternatifi doğruydu.
- **AMA BAĞIMSIZ İNCELEMEDE FAIL:** transformlu track uzunluğu AABB ile ölçülmüş; sabit iki kopya geniş
  viewport'u kapsamıyor; `100% + padding` kutu modeli belirsiz; breakpoint DOM reparent varsayıyor;
  outgoing içerik state'i eksik; klon pointer/a11y politikası çelişkili; pager aktif a11y/touch hedefi eksik.
- **DÜZELTME:** designer disiplinine 7 genellenebilir kural eklendi (28–34): layout-axis ölçüm sahibi,
  dinamik seamless kapsam, açık box-sizing, kalıcı responsive wrapper, outgoing snapshot/state,
  inert dekor klon + tek interaktif katman, pager name/aktif ARIA/44×44 hedef.
- Relay anlatısı ELLE düzeltilmedi; değişmeden arşiv: `anlatilar/designer/_yedek/yeni6_anlati_v1_flawed.md`.
---

## D. SABİT KARARLAR / KURALLAR

- **Token:** ~90k/describe kabul; kalite düşürülmez; tasarruf = describe SAYISINI kürate etmek (az ama öz).
- **Kör test:** agente SADECE MD + hedef verilir, İPUCU BESLENMEZ. (happly'de inline tahminim `b-hero`
  yanlıştı; kör agent doğru `.b-ctaimages`'i buldu → ipucu besleseydim testi kirletirdim.)
- **Frugality öz-raporu güvenilmez** — token dışarıdan (usage) ölçülür.

### Koşum 7 — Waabi Road (çözümleyici + coder genellenebilirlik turu) — 2026-06-10/11
- Kapsam: `waabi.ai`; “We built our own road.” başlangıcından “Unlocking scale in the real world.” açıklaması sonuna kadar; Safe/Scalable/Practical kapsam dışı.
- İlk çözümleyici teslimi ana mekaniği buldu ama kelime opacity, mobil, kısa viewport, reduced motion ve 17 slot eksikti; coder öncesi Kova-2 tamamlamaya döndü.
- Tamamlayıcı analiz: `whileInView` opacity `0.1→1`, `0.1s linear`, `0.07s` stagger; `390×844`, `1440×650`, `1920×1080` runtime; 17 slot; stacking; reduced-motion kanıtı.
- Gemini anlatıya GEÇER dedi ancak revizyonda düşen slot #16 konumunu kaçırdı. Canlıdan desktop `top:400px`, mobil `translateY(20svh)` doğrulanıp anlatıya eklendi. Güncel dosya: `anlatilar/web/waabi-road_anlati.md`.
- Coder tur 1 build geçti ama GEÇMEDİ: merkez tahmini ve Framer Motion yerine rAF ikamesi; elle yama yok.
- Coder tur 2 yeni kör agentla sıfırdan çalıştı; Framer Motion kurmasına izin verildi; `CalibrationTarget.tsx`, `package.json`, `package-lock.json` değişti; build geçti.
- Henüz kod inceleme, browser geometri/motion, canlı invariant kıyası ve Gemini build eleştirisi yapılmadı; havuza eklenmedi.
- **SIRADAKİ TEK ADIM:** ikinci coder artefaktını değiştirmeden grade et: 17 slot/kolon, dış kolon hareketi, kelime stagger, slot16, kare→büyük medya scale+X/Y, desktop sticky/navbar, mobil flow, 0×0/yatay taşma.
- **Mekanik GERÇEK koddan** (golden rule); bundle `Read` edilmez (grep/sed pencere).
- **Sapma → MD'ye işle:** her hata, ilgili agentin talimatına YAPI düzeyinde kural olarak geri döner.
  Component'i elle yamamak semptomu çözer; asıl kazanç MD'nin güncellenmesidir.

- **TEK AGENT KURALI (2026-06-11):** Aynı anda yalnız bir görev agentı; eleştirmen sonra ve sırayla; paralel alt-agent yok.
- **KULLANICI RAPORU:** Her ana adım sonunda: Ne yapıldı · Ne geçti · Ne kaldı · Sıradaki tek adım.
- **BUILD TEK BAŞINA BAŞARI DEĞİL:** anlatı inceleme → kör coder → build → browser/canlı invariant grade tamamlanmadan geçti/havuza hazır denmez.

### Overfit temizliği — coder MD → describer (agents/2-describer.md) (2026-06-11, Claude geri döndü)
Codex çevrimdışı dönemde + Gemini, coder-MD'ye 3 **overfit** kural eklemişti (tek component'ten genel kural):
marker-izolasyon mimarisi, `scrub:0→scrub:true` çevirisi, döngüde `a=index+1`. Bunlar (a) coder'ın
"her parametreyi anlatıdan AYNEN al" emriyle çelişiyordu, (b) describer kusurunu coder'a yamalıyordu,
(c) 0-tabanlı formül gibi durumlarda zarar veriyordu.
- **Gemini üçünü coder-MD'den SİLDİ** (doğru ama yarım iş).
- **Claude doğru katmana TAŞIDI:** `scrub` (instant=`scrub:true`, asla `0`; scrubbed vs toggle doğrula) ve
  index-formül tabanı (0/1 tanımla + örnekle doğrula) → **SCHEMA ANA YASA + TESLİM CHECKLIST'e** genel ilke
  olarak eklendi. Artık describer yoruma yer bırakmadan yazar, coder aynen kopyalar. Marker'da relocate
  yok (saf coder-implementasyon overfit'iydi; describer zaten scroll→ilerleme formülünü veriyor).
- **İLKE:** coder anlatıyı "çevirmek/yorumlamak" zorunda kalıyorsa = describer kusuru (kova 1/2), coder kuralı değil.


