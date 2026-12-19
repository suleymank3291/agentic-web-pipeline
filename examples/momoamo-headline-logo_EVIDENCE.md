<!--
⚠️ BU DOSYA CODER'DAN GİZLİDİR — yalnız describer/yargıç görebilir. Kaynak kimliği içerir.
-->

# EVIDENCE PACK — momoamo.com Hero Headline→Logo Component

**Kaynak URL:** https://www.momoamo.com/  
**Framework:** Next.js (App Router), Framer Motion + GSAP karışık  
**Hedef component:** Hero section üst wordmark, scrollla küçülerek sabit floating logo'ya dönüşen sistem  
**Ölçüm tarihi:** 2026-06-14  
**Viewport'lar:** desktop 1440×900, desktop 1920×1080, mobile 390×844  

---

## Triage (ölçülen)

| Sinyal | Değer | Kaynak |
|--------|-------|--------|
| `window.gsap` | `false` (sayfa yükünde) | runtime.json load_1440 triage |
| GSAP (KAYNAK) | EVET — `r.os` alias ile GSAP context | page.js bundle, satır 250-330 |
| Framer Motion | EVET — `l.P.div` = `motion.div` | page.js bundle |
| ScrollTrigger | EVET — heroRef parallax | page.js bundle |
| Lenis | `false` | runtime triage |
| Swiper | `true` | runtime triage (başka section) |
| WAAPI animasyon sayısı | 6 | desktop_1440_top triage |
| Canvas | 0 | triage |

---

## 1. GEOMETRİ / LAYOUT

### Hero Section
- **tag:** `<section>` (aria: "Hero section")  
- **rect (desktop 1440, scrollY=0):** x=40, y=0, w=1360, h=872.39  
- **sınırlayıcı:** `max-w-[1360px] mx-auto`, sayfa genişliği 1440 → kenar boşlukları 40px/side  
- **yükseklik kaynağı:** `md:h-auto md:pb-[16vw]` fluid + `py-7` — desktop 1440'ta 872px rendered, **sabit değil**  
- **mobil:** `h-[840px]` explicit  
- **hero section → trigger:** Hero section'ın `bottom <= 0` IntersectionObserver → `outOfHero=true`

### Word (fixed wordmark wrapper)
Durum A (scrollY=0):
- **position:** fixed  
- **top (CSS):** 100px (desktop) / 70px (mobile)  
- **width (CSS):** 1360px (`max-w-[1360px] w-full`)  
- **height (CSS):** 172.27px (desktop) / 49.41px (mobile)  
- **rect:** x=40, y=100, w=1360, h=172.27 (desktop 1440)  
- **zIndex:** 30  
- **padding:** 0px 56px (desktop xl:px-14) / 0px 16px (mobile px-4)  
- **transformOrigin:** 680px 86.13px (center of element — CSS default)  

Durak durak ölçüm tablosu (desktop 1440):

| Durak | scrollY | CSS top | CSS scale | CSS translateY | rect.top | rect.w | Durum |
|-------|---------|---------|-----------|----------------|----------|--------|-------|
| top | 0 | 100px | 1 | 0 | 100 | 1360 | hero wordmark |
| first_scroll | 0 | 100px | 1 | 0 | 100 | 1360 | hero wordmark |
| title_scroll | 0 | 100px | 1 | 0 | 100 | 1360 | hero wordmark |
| out_down | 877 | -56px | 0.2 | -172.27px | -159.36 | 272 | gizli yukarıda |
| out_up | 777 | -56px | 0.2 | 0 | 12.91 | 272 | görünür küçük |
| out_down_again | 877 | -56px | 0.2 | -172.27px | -159.36 | 272 | gizli yukarıda |
| footer_before | 12435 | -56px | 0.2 | -172.27px | -159.36 | 272 | gizli yukarıda |
| footer_stop | 13048 | -56px | 0.2 | -172.27px | -159.36 | 272 | gizli yukarıda |
| footer_return | 13048 | -56px | 0.2 | -172.27px | -159.36 | 272 | gizli yukarıda |
| return_top | 214 | -56px | 0.2 | 0 | 12.91 | 272 | görünür küçük |
| page_end | 13661 | auto | 1 (static) | 0 | 653.97 | 1742.39 | FOOTER wordmark (farklı element) |

**NOT:** page_end'deki `word` FOOTER'ın içindeki farklı static element — position:static, farklı class. Fixed logo bu noktada DOM'dan kalkmaz ama footer logosu devreye girer.

**Scale faktörü doğrulama:**
- desktop: rect.w 1360 → 272 = 1/5 = 0.2 ✓  
- wordPaint: 1247.69 → 249.54 = 0.1999 ≈ 0.2 ✓  

### wordPaint (glyph çizilen sınır, viewport içi)

| Durak | scrollY | x | y | w | h | Notu |
|-------|---------|---|---|---|---|------|
| desktop_top (1440) | 0 | 96.15 | 92.1 | 1247.69 | 179.87 | tam wordmark |
| desktop_top (1920) | 0 | 336.15 | 92.1 | 1247.69 | 179.87 | aynı glyph, sayfa ortalaması farklı |
| out_down (1440) | 877 | 595.23 | -160.94 | 249.54 | 35.97 | küçük, görünür dışı |
| out_up (1440) | 777 | 595.23 | 11.33 | 249.54 | 35.97 | küçük, görünür içi |
| return_top (1440) | 214 | 609.79 | 11.33 | 220.41 | 35.97 | küçük |

desktop_top'ta: word rect.left=40, wordPaint.x=96.15 → glyph sol kenarı word padding'i geçiyor (56px padding + M glyph başlangıcı); word rect.right=1400, wordPaint.right=1343.84 → sağda da kırpma yok. Taşma: YOK.

### Cluster (harfler arası genişleyen span)
- **desktop_top:** w=843.64px, h=171.11px (word içinde sola yaslı pozisyon)  
- **out_down:** w=168.73px, h=34.22px (scale ile boyut değişimi)  
- **return_top:** w=139.6px, h=28.31px (azalan — tam animasyon henüz bitmemiş)  
- **clusterRatio:** 0.62 (tüm durak larda sabit)  
- **İlk yükleme genişliği:** width: 0 → `calc(var(--sumCluster)*100%/var(--sum))` (Framer Motion animasyonu)

### Mobile 390 (word)

| Durak | scrollY | CSS top | CSS scale | CSS ty | rect.top | rect.w |
|-------|---------|---------|-----------|--------|----------|--------|
| top | 0 | 70px | 1 | 0 | 70 | 390 |
| out_down | 845 | 10px | 0.35 | -49.41px | -23.35 | 136.5 |
| out_up | 765 | 10px | 0.35 | 0 | 26.06 | 136.5 |
| footer_stop | 11717 | 10px | 0.35 | -49.41px | -23.35 | 136.5 |
| return_top | 683 | 10px | 0.35 | 0 | 26.06 | 136.5 |

Mobile scale: 390 → 136.5 = 0.35 ✓  
Mobile wordPaint: 357.91 → 125.27 = 0.35 ✓  

---

## 2. TİPOGRAFİ

### heroTitle (h1)
- **text:** "Votre prochain offsite commence ici" (Fransızca — CODER'A GİZLİ)  
- **fontFamily (computed):** `nichrome, "nichrome Fallback", system-ui, sans-serif`  
- **Kaynak font:** `nichrome` — özel/lisanslı font. Dosya: `/tmp/momoamo-zero/nichrome-700.otf` ve `nichrome-400.otf`  
- **fontWeight (computed):** 700 (bold)  
- **fontSize:** 72px (desktop md:) / 58px (mobile)  
- **lineHeight:** 72px (desktop) / 58px (mobile) — tight leading-none  
- **letterSpacing:** normal  
- **textTransform:** uppercase  
- **color (computed):** `rgb(222, 255, 78)` — lime/neon yeşili  
- **opacity (load):** 0 (CSS class ile) → animasyonla 1'e geçiyor  
- **renderedLines:** 2 (desktop 1440), 4 (mobile 390)  
- **rect desktop:** x=347.5, y=359, w=745, h=144 (scrollY=0)  
- **rect mobile:** x=16, y=209, w=358, h=232 (scrollY=0)  
- **maxWidth:** `max-w-full md:w-full` / `w-[367px]`  

**Font karakter (nichrome):**  
Geometrik display sans-serif. Geniş yapı, round/oval form, büyük x-height. Bold weight'te letterform simetrik ve dolgun. Kaynak dosya `nichrome-700.otf` mevcut — OTF format.  

**Describer'ın muadil önerisi:** → Bkz. `2-describer.md` görevi. Bu pakette sadece kaynak kimliği.

### heroDescription (p)
- **fontFamily (computed):** `generalSans, "generalSans Fallback", system-ui, sans-serif`  
- **Kaynak font:** `generalSans` — özel/lisanslı font. Dosya: `/tmp/momoamo-zero/general-300.otf`  
- **fontWeight:** 300 (light)  
- **fontSize:** 18px  
- **color:** `rgb(222, 255, 78)`  
- **rect desktop:** x=347.5, y=527, w=745, h=27  
- **lines:** 1 (desktop) — tek satır  
- **opacity (load):** 0 → animasyonla 1  

**Font karakter (generalSans):**  
Geometrik/grotesk sans-serif, light weight. Modern, nötr karakter. Kaynak dosya `general-300.otf` mevcut.

### heroButton
- **text:** "RÉSERVER VOTRE OFFSITE" (CTA)  
- **fontFamily (computed):** nichrome  
- **fontWeight:** 700  
- **fontSize:** 28px  
- **color:** `rgb(39, 58, 31)` — dark forest green  
- **background:** `rgb(222, 255, 78)` — lime green  
- **rect:** x=550, y=578, w=340, h=64  
- **padding:** 20px 24px  
- **borderWidth:** 1px  
- **hover:** bg→dark-green, text→lime-green (CSS class + GSAP scale:1.05 on enter)

### Wordmark (SVG glyph'ler — ASSET SEVİYESİ VERİ)
Wordmark tamamen SVG path'larından oluşuyor, metin değil. Fontla ilgisi yok.  
Tüm glyph fill: `#DEFF4E` (lime green, HTML HEX = `rgb(222, 255, 78)`)

**Glyph yapısı:** `M` + `[O M O A M]` (cluster) + `O` (tail) + `®` (sup)  
- m-lead: viewBox "0 0 200 187"  
- cluster içi: O (192x191), M (200x187), O (192x191), A (146x187), M (200x187)  
- o-tail: viewBox "0 0 192 191"  
- ® sup: viewBox "0 0 44 46"  

Cluster span initial width:0, animate to `calc(var(--sumCluster)*100%/var(--sum))` — letters accordion on reveal.

**Path'lar (M glyph):**  
`M0.210839 186.271L3.86919 0.182617H80.3122L100.078 108.179H100.843L119.899 0.182617H196.342L200 186.271H148.401L150.585 56.1729H150.039L124.103 186.271H74.6336L48.7522 56.1729H48.2062L50.3903 186.271H0.15625H0.210839Z`

**A glyph path:**  
`M0.933594 186.108L34.9508 0.728516H110.138L145.193 186.108H93.6481L90.6996 165.152H54.5529L51.386 186.108H0.933594ZM60.723 123.132H84.6388L72.9539 43.7308H72.4079L60.723 123.132Z`

O ve ® path'ları bundle'da mevcut (donut şekilli O, R-içinde-daire ®).

---

## 3. RENK / KONTRAST

| Element | Computed color | Computed background | Kaynak |
|---------|----------------|---------------------|--------|
| Body | - | `oklch(1 0 0)` = beyaz | runtime body |
| Ana sayfa wrapper div | - | `bg-dark-green` (class) | page.js bundle satır 3023 |
| rgb(39,58,31) | dark forest green | - | heroButton computed text color |
| rgb(222,255,78) | lime/neon green | - | heroTitle computed color |
| hero section | - | `rgba(0,0,0,0)` transparent | computed (parent bg-dark-green'den alır) |
| cluster | `oklch(0.145 0 0)` ≈ near-black | transparent | computed (kullanılmaz, SVG fill override eder) |
| SVG glyphs | fill: `#DEFF4E` | - | page.js kaynak |
| footer | - | `rgba(0,0,0,0)` (parent bg'den) | computed |

**Sayfa arkaplanı:** `bg-dark-green` = `rgb(39, 58, 31)` (görsel screenshot'tan doğrulandı)  
**Metin rengi:** `rgb(222, 255, 78)` = `#DEFF4E` lime green  
**Kontrast:** lime on dark green — görsel kontrast yüksek (screenshot'tan doğrulandı)

**body.background = oklch(1 0 0) paradoksu:** Sayfa body'si beyaz ama visual dark green. Nedeni: `<div class="bg-dark-green overflow-hidden">` wrapper, body'yi kaplar. Computed hero bg transparent — parent class gerçek rengi taşır.

---

## 4. LİFECYCLE / STATE

### State makinesi (bundle'dan — page.js)
İki ayrı React state:
1. **`isScroll` (boolean):** `window.scrollY > 0` → true; `scrollY <= 0` → false  
   Kaynak: eS component, scroll event listener  
2. **`outOfHero` (L, boolean):** `IntersectionObserver` → hero `boundingClientRect.bottom <= 0` → true  
   Kaynak: page.js satır 361-375

**Durum A — Hero Wordmark** (`isScroll=false`, scrollY=0):
- word: fixed, top=100px (desktop) / 70px (mobile), scale=1, y="0%"
- Wordmark tam genişlikte, hero başlığı gibi davranır

**Durum B — Floating Logo Görünür** (`isScroll=true`, `outOfHero=false`):
- word: fixed, top=-56px (desktop) / 10px (mobile), scale=0.2/0.35, y="0%"
- Küçük logo, viewport üstünde görünür pozisyonda (rect.top≈13px desktop / ≈26px mobile)
- Transition: Framer Motion animate, duration=0.3s (desktop) / 0.2s (mobile), ease="easeOut"

**Durum C — Logo Gizli** (`isScroll=true`, `outOfHero=true`, `direction="down"`):
- word: fixed, top=-56px, scale=0.2, y="-100%"
- Logo viewport yukarısına kayar (rect.top≈-159px desktop)
- y transition: delay=0.3s, duration=0.3s, ease="easeOut" (scroll down için)
- Durum C → B geçişi (scroll up, outOfHero=true → false): delay=0 (y geri gelince), scale/top ease="easeIn", delay=0.3s

**Durum C reverse (yön "up"):**
- word: fixed, top=-56px, scale=0.2, y="0%"
- Logo tekrar görünür olur, scale/top değişmez

**A → B geçişi geri (scrollY→0):**
- scale: 0.2→1, top: -56→100 (desktop), ease="easeIn", delay=0.3s (desktop)

### `stop` parametresi
Wordmark yalnızca `!stop && windowDimensions !== null` koşuluyla render olur. `stop` her zaman `false` → sadece SSR hydration boşluğunu önler. `null !== x` (window dimensions yüklendi) → client-side mount koruması.

### Footer (page_end'deki word)
Farklı bir `div.word` elementi — position:static, `px-[14px] md:px-0 md:!-ml-[9%] md:!w-[121%]`. Fixed wordmark ile aynı selectorı paylaşır ama farklı JSX element. Sayfanın en altında footer'da büyük statik wordmark.

---

## 5. TİMİNG / MOTİON

### Word (headline→logo) — Framer Motion animate

**A→B geçişi (desktop, scale down):**
```
animate: { scale: 0.2, top: -56, y: "0%" }
transition: { duration: 0.3, ease: "easeOut" }
y transition: { delay: 0.3, duration: 0.3, ease: "easeOut" }
```

**A→B geçişi (mobile, scale down):**
```
animate: { scale: 0.35, top: 10, y: "0%" }
transition: { duration: 0.2, ease: "easeOut" }
y transition: { delay: 0.1, duration: 0.2, ease: "easeOut" }
```

**Logo hide (direction="down", outOfHero=true):**
```
y: "-100%"
transition (y): { delay: 0.3 (desktop) / 0.1 (mobile), duration: 0.3/0.2, ease: "easeOut" }
```

**B→A geçişi (scroll up, "up" direction):**
```
animate: { scale: 1, top: 100 (desktop)/70 (mobile), y: "0%" }
transition: { delay: 0.3 (desktop / p=false), duration: 0.3/0.2, ease: "easeIn" }
y transition: { delay: 0, duration: 0.3/0.2 }
```

**Kaynak (page.js satır 65-87):**
```js
animate: {
  scale: t ? (p ? 0.35 : 0.2) : 1,           // t=isScroll, p=isMobile(width<768)
  top: t ? (p ? 10 : -56) : p ? 70 : 100,
  y: t && "down" === s && r ? "-100%" : "0%", // s=direction, r=outOfHero
},
transition: t || "up" !== s ? {
  duration: p ? 0.2 : 0.3,
  ease: "easeOut",
  y: { delay: t ? (p ? 0.1 : 0.3) : 0, duration: p ? 0.2 : 0.3, ease: "easeOut" }
} : {
  delay: 0.3 * !p,   // desktop=0.3, mobile=0 (geri dönüşte)
  duration: p ? 0.2 : 0.3,
  ease: "easeIn",
  y: { duration: p ? 0.2 : 0.3, delay: 0 }
}
```

**Not:** Bu Framer Motion `animate` prop — sabit süreli tween, SCRUB DEĞİL. Scroll pozisyonuna bağlı değil; scroll event'i state tetikler, state Framer'ı günceller.

### M-lead ve o-tail glyph animasyonu (sayfa ilk yüklenmesi)
```
Framer Motion animate: (implicit, initial:false → animasyonla gelir)
transition: { delay: 0.4, duration: 0.4, ease: "easeOut" }
```

### Cluster width animasyonu (sayfa ilk yüklenmesi)
```
initial: { width: 0 }
animate: { width: "calc(var(--sumCluster)*100%/var(--sum))" }
transition: { delay: 0.8, duration: 0.4, ease: [0.25, 0.1, 0.25, 1] }
```

### heroTitle reveal animasyonu (GSAP)
- header container: fromTo `{y:-100, opacity:0}` → `{y:0, opacity:1}`, duration:1, ease:"power3.out", delay:0.8
- h1 children (satır lar/karakterler): fromTo `{y:100, opacity:0}` → `{y:0, opacity:1}`, duration:1, ease:"power3.out", stagger:0.2, delay:0.8
- button: fromTo `{y:20, opacity:0}` → `{y:0, opacity:1}`, duration:0.4, ease:"power3.out", delay:1.2

### heroRef ScrollTrigger parallax (GSAP)
- target: lettersRef (hero içindeki yazı alanı)
- `y: -40` scrub parallax
- scrollTrigger: `{trigger: heroRef, start:"top top", end:"bottom top", scrub:1.2}`
- Hero scroll boyunca (872px) lettersRef 40px yukarı doğru kayar

**SCRUB DOĞRULAMASI:** `scrub:1.2` — smoothing var, anlık değil. Scroll pozisyonuna bağlı (scrubbed), sabit süreli tween değil. Bu parametreyi koruyun.

### letter_animation (hero içi özel animasyon)
```
fromTo: {width:0, height:0, opacity:0, scale:0.8, transformOrigin:"center center"}
     → {width:"auto", height:"auto", opacity:1, scale:1, transformOrigin:"center center"}
duration: 1.5, ease: "back.out(1.7)"
```

### Foto (images) animasyonu
5 foto: `animate: { opacity: 1 }` — Framer Motion, fade-in on mount. İlk opacity:0 (class ile).

### heroButton hover
GSAP: `scale:1.05` mouseenter, `scale:1` mouseleave, duration:0.3, ease:"power2.out"

---

## 6. RESPONSIVE

### Breakpoint: `md` = 768px

**Wordmark:**
| Özellik | Mobile (<768px) | Desktop (≥768px) |
|---------|----------------|-----------------|
| İlk top | 70px | 100px |
| Shrunk top | 10px | -56px |
| Shrunk scale | 0.35 | 0.2 |
| Animation duration | 0.2s | 0.3s |
| Animation delay (down) | 0.1s | 0.3s |
| Padding | 16px | 56px (xl:px-14=56) |

**heroTitle:**
| | Mobile | Desktop |
|---|--------|---------|
| fontSize | 58px | 72px |
| lineHeight | 58px | 72px |
| renderedLines | 4 | 2 |
| width | 358px (max-full, 390-32=358) | 745px |
| height | 232px | 144px |

**Hero section yüksekliği:**
- Mobile: `h-[840px]` explicit
- Desktop: `md:h-auto md:pb-[16vw]` → fluid. 1440'ta 872.39px ölçüldü.  
  pb=[16vw] = 16%×1440 = 230.4px. Bu sabit height değil, fluid.

**Word wrapper:**
- Mobile: `px-4` (16px) / `h-[70px]`
- Desktop: `xl:px-14` (56px) / `h-[200px]`

**Images responsive:**
- img[3] ve img[4]: `lg:block hidden` veya `hidden lg:block` — sadece desktop  
- img[0] desktop: `lg:w-[calc(50%-400px)] lg:aspect-[355/533]` = fluid width  
- img[1] desktop: `lg:w-[10%]` = fluid  

**1920 viewport doğrulama:**
- word rect: aynı w=1360 (max-w kısıtı), top=100, pos=fixed → max-width 1360 sabit tuttu  
- heroTitle: aynı w=745, fontSize=72px, lines=2 → değişmedi  
- wordPaint desktop 1440: x=96, w=1247; desktop 1920: x=336, w=1247 → glyph boyutu aynı, sayfa merkezinde yer değişti (1920 ortası = 960, wordPaint center = 336 + 1247/2 ≈ 960 ✓)

---

## 7. ASSET

### 5 Hero Fotoğrafı

| # | rect (desktop 1440, scrollY=0) | natural | z | Rol | Konum |
|---|-------------------------------|---------|---|-----|-------|
| img[0] | x=1064, y=242, w=280, h=420 | 592×757 webp | auto | Sağ üst dikey portre | hero sağı, üst yarı |
| img[1] | x=206, y=389, w=136, h=204 | 674×982 webp | 2 | Sol orta dikey | hero solu, orta |
| img[2] | x=248, y=530, w=181, h=272 | 563×707 jpg | 1 | Sol alt, img[1] arkasında | sol-alt, z=1 |
| img[3] | x=1223, y=537, w=177, h=265 | 500×750 webp | 1 | Sağ alt | hero sağ köşe, lg:only |
| img[4] | x=26, y=668, w=177, h=221 | 500×642 webp | auto | Sol kenar-aşan alt | hero sol dışı, lg:only |

Tüm imgler: `position:absolute`, `object-cover`, `overflow:clip`, `opacity:1` (Framer ile fade-in)  
Tema: açık hava aktiviteleri, grup fotoğrafları, doğal ortam  
Hareket: yok (transform:none tüm duraklar boyunca)  
Rol: FOTOĞRAF (kompozisyon elemanı, dekoratif değil içerik)

### Font Dosyaları
- `/tmp/momoamo-zero/nichrome-700.otf` — wordmark SVG'de kullanılmıyor (SVG path), ama heroTitle ve button fontFamily: nichrome
- `/tmp/momoamo-zero/nichrome-400.otf` — mevcut, regular weight
- `/tmp/momoamo-zero/general-300.otf` — heroDescription font

**NOT:** Wordmark glyph'ler SVG PATH olarak kodlanmış, font ile render edilmiyor. heroTitle (h1) ise gerçek text, nichrome font ile render ediliyor. Bu iki şey karıştırılmamalı.

---

## Eksik/İşaretlenen Kanıtlar

- `--sumCluster` ve `--sum` CSS custom property değerleri ölçülmedi — cluster genişlik hesabı JS tarafından dinamik olarak belirleniyor, bundle'da CSS variable olarak set ediliyor
- Küme animasyonunun scroll-based mi yoksa mount-based mi olduğu: **mount-based** (Framer Motion initial→animate, scroll yok)
- Hero background'un tam hex değeri runtime'dan alınamadı: `bg-dark-green` class Tailwind config'de tanımlı. Visual analysis: `rgb(39, 58, 31)` (heroButton text color ile aynı, "dark-green" alias)
- scrollY=0 ile scrollY=214 arasındaki tam tetik noktası bilinmiyor (büyük ihtimal ilk scroll event = scrollY>0 anında tetikleniyor, yani anlık)
- Cluster içi glyph O ve ® path stringleri bu dosyada tam olarak listelenmedi (M ve A verildi); kaynak bundle'da mevcut, asset-seviyesi veri

---

## Font Muadil Önerisi (Describer görevi)

**Kaynak:** `nichrome` (özel lisanslı, geometrik display bold sans-serif, geniş yapı, büyük x-height)  
**generalSans:** geometrik grotesk light sans-serif  

Describer muadil seçimini yapacak. Yönlendirme için kanıt:  
- nichrome 700 karakteri: küçük boşluklar, yuvarlak formlar, M harfinin özel yapısı (flat-top M)  
- heroTitle desktop: 72px, line-height=72, 2 satır, w=745px kutu → muadil bu ölçüde 2 satıra kırılmalı  
- heroTitle mobile: 58px, line-height=58, 4 satır, w=358px → muadil bu ölçüde 4 satıra kırılmalı  
- generalSans 300: 18px, 1 satır, w=745px (desktop)

---

*Kaynak: runtime.json (tüm durak ölçümleri) + page.js bundle (state mantığı, SVG path'lar, animation params) + desktop/mobile screenshots (renk doğrulama)*
