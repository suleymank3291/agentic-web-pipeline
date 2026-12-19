# Anlatı: Hero Headline → Floating Logo Dönüşümü

**Component tipi:** Sayfa girişi hero section. Ekranın tamamını kaplayan koyu arka planlı alan; üstte dev wordmark + üst nav çubuk bileşeni, merkezde büyük başlık + açıklama + CTA butonu (ok ikonuyla), etrafta 5 fotoğraf. Scroll başlar başlamaz wordmark küçülerek sabit yüzen küçük logoya dönüşür; hero section viewport dışına çıkınca logo yukarıya kayarak saklanır.

---

## 1. Kimlik & Ruh

Hero, sayfanın ilk izlenimidir. Büyük, cesur, koyu zemin üzerinde neon-yeşil ekrana-bakan bir wordmark — scroll öncesi "kapı", scroll başlayınca küçülen ama her zaman sabit kalan bir floating logo. Sayfanın en üstünde, wordmark wrapper'ın bir parçası olarak, solda 2 sosyal bağlantı + sağda 2 CTA linki içeren üst nav çubuk yer alır — bu host-navbar değil, bu component'in kendi parçasıdır.

İki ana DOM parçası birbiriyle doğrudan ilişkili:

1. **`data-calibration-role="word"`** — sabit (fixed) wordmark/logo wrapper (üst nav çubuğunu da içerir)
2. **`data-calibration-role="hero"`** — hero section (scroll trigger'ı)

---

## 2. Renk & Tipografi

**Zemin:** `rgb(39, 58, 31)` koyu orman yeşili. Sayfa genelinde bu renk hâkim; hero section transparent, parent wrapper bu rengi taşır.

**Vurgu/Metin rengi:** `rgb(222, 255, 78)` — neon lime yeşil. Wordmark SVG fill, h1 metin rengi ve açıklama metni bu renkte.

**Buton:** Zemin `rgb(222, 255, 78)`, metin `rgb(39, 58, 31)` — zıt renkler.

**Üst nav linkleri:** Zemin transparent, metin `rgb(222, 255, 78)` (lime yeşil), sağdaki CTA buton `rgb(222, 255, 78)` zemin + `rgb(39, 58, 31)` metin.

### Başlık h1 — Tipografi

**Hedef karakter:** Geniş geometrik display bold sans-serif. Geniş/dolgun form, round oval şekil, büyük x-height, flat-top M harfi. Kaynak özel bir lisanslı display fontu (kaynak adı: "nichrome"); hedef projede yüklü değil, aşağıdaki muadil kullanılacak:

**Muadil: "Bricolage Grotesque" (Google Fonts, ücretsiz, weight 800)**
- Display grotesk; **geniş/dolgun form, yüksek x-height, expressive** — kaynağın "geniş geometrik dolgun bold display" karakterine en yakın eşleşme.
- `next/font/google` ile yüklenir; koyu zeminde güçlü, `text-transform: uppercase` uygulanır.
- ⚠️ Condensed/dar fontlar (Bebas Neue, Oswald vb.) UYGUN DEĞİLDİR — kaynak font geniş ve dolgundur, dar değil.

**Painted ölçü doğrulaması (muadil buna uymalı):**
- Desktop 1440px'te ölçülen: `font-size: 72px`, `line-height: 72px`, bounding box w=745px, h=144px → **2 satır**
- Mobile 390px'te ölçülen: `font-size: 58px`, `line-height: 58px`, box w=358px → **4 satır**
- `text-transform: uppercase`, `letter-spacing: normal`

Muadil font uygulanınca bu satır sayıları korunmalı; farklı satır sayısı veriyorsa font boyutu veya tracking ayarlanmalı, satır sayısı sabit tutulmalı.

### Açıklama metni (p) — Tipografi

**Hedef karakter:** Geometrik grotesk light (300 weight) sans-serif. Modern, nötr.

**Muadil: "DM Sans" weight:300 (Google Fonts)**
- Geometrik, light weight, nötr modern karakter
- Alternatif: "Inter" 300, "Outfit" 300

- `font-size: 18px`, `font-weight: 300`
- Desktop 1 satır, w=745px kutuda

### Buton — Tipografi

Aynı display font (wordmark'la tutarlı, "nichrome" → muadil Bricolage Grotesque 800), `font-size: 28px`, `font-weight: 700`

---

## 3. Statik İskelet

### Sayfa yapısı (önemli katmanlar)

```
body
 └── div[bg-dark-green]    ← rgb(39,58,31) arka plan
      └── [word component - data-calibration-role="word"]   ← fixed wordmark wrapper (z=30)
           ├── [top-nav - data-calibration-role="top-nav"]  ← üst nav çubuk (bu component'in parçası)
           └── [wordmark SVG grubu]
      └── section[data-calibration-role="hero"]    ← hero section
           └── header[data-calibration-role="hero-content"]
                └── h1[data-calibration-role="hero-title"]
                └── p[data-calibration-role="hero-description"]
                └── button[data-calibration-role="hero-button"]
           └── 5x img — her birine AYRI rol: data-calibration-role="photo-1" .. "photo-5"
```

### Üst Nav Çubuk (top-nav) — word wrapper'ın içinde, wordmark'ın üstünde

Bu bar wordmark ile aynı fixed container içinde yer alır; host-navbar değildir. Desktop 1440px viewport'ta ölçülen kesin rect'ler (viewport koordinatları):

| Eleman | Tag | Rol | x | y | w | h |
|--------|-----|-----|---|---|---|---|
| Sol sosyal link 1 | A | `data-calibration-role="nav-social-1"` | 96 | 41 | 86 | 18 |
| Sol sosyal link 2 | A | `data-calibration-role="nav-social-2"` | 206 | 41 | 68 | 18 |
| Sağ CTA link 1 | A | `data-calibration-role="nav-cta-1"` | 1002 | 28 | 159 | 44 |
| Sağ CTA buton | BUTTON | `data-calibration-role="nav-cta-2"` | 1185 | 28 | 159 | 44 |

**Sol sosyal linkler (nav-social-1, nav-social-2):**
- Sayfanın sol üstünde, y≈41 (nav çubuğunun orta hizası)
- `height: 18px` — küçük, sadece metin link
- İki link arasında yatay boşluk: x=96→(96+86=182) ve x=206 → aralarında ~24px boşluk
- Metin lime yeşil, transparent zemin

**Sağ CTA elemanlar (nav-cta-1, nav-cta-2):**
- y=28, `height: 44px` — daha büyük, pill/buton formatı
- nav-cta-1 (yatırım/invest benzeri metin): x=1002, w=159 — metin link veya outline stil
- nav-cta-2 (rezervasyon/rezerve benzeri metin): x=1185, w=159 — dolu buton, zemin lime yeşil, metin koyu
- İki eleman arasında boşluk: x=1002+159=1161 → x=1185 → ~24px
- Metinleri jenerik: sol = "BAŞVUR" / "YATIRIM" tarzı, sağ = "REZERVASYON" tarzı; coder kendi yazar, yapı+boyut kesin

### Word (fixed logo wrapper)

**Başlangıç durumu (scrollY=0):**
- `position: fixed`, `z-index: 30`
- `top: 100px` (desktop 1440) / `70px` (mobile 390)
- `left: 50%`, `translateX: -50%` (yatay ortala)
- `max-width: 1360px`, `width: 100%`
- `height: 172px` (desktop rendered) / `49px` (mobile rendered)
- `padding: 0 56px` (desktop) / `0 16px` (mobile)
- `display: flex`, `justify-content: center`

Visual painted bounds (scrollY=0, desktop 1440): x≈96, y≈92, w≈1248, h≈180

**Küçülmüş durum (scroll başlayınca, isScrolled=true):**
- `top: -56px` (desktop) / `10px` (mobile)
- `scale: 0.2` (desktop) / `scale: 0.35` (mobile)
- Ölçülen visual rect.top ≈ 13px (desktop) / ≈26px (mobile)
- CSS width değişmez (1360px), ama scale ile visual painted w ≈ 272px (desktop)

**Gizli durum (hero section viewport dışına çıktı + scroll yönü aşağı):**
- Ek olarak `translateY: "-100%"` — element kendi CSS yüksekliğinin negatifi kadar yukarı
- Visual: rect.top ≈ -159px (desktop) — viewport yukarısında görünmez

### Hero Section

Desktop 1440: `max-width: 1360px`, yatay merkez (margin: 0 auto), `x: 40, y: 0, w: 1360, h: 872px`
Kaynak kural: `py-7` (28px üst padding) + `md:pb-[16vw]` fluid alt boşluk (1440px'te = 230px) → total h ≈ 872px
Mobile: `height: 840px` explicit

Hero section `position: relative` — içindeki absolute fotoğraflar hero'ya göre konumlanır.

### heroTitle (h1)

Desktop 1440px ölçümü (viewport koordinatları): `x: 347.5, y: 359, w: 745, h: 144`
- Yatay merkez: section x=40, section w=1360 → section merkezi x=720 → h1 x=347.5, w=745 → merkez 347.5+372.5=720 ✓
- `max-width: 100%`, `overflow: visible`

Mobile 390px: `width: 358px` (mobile class), y≈209

### heroDescription (p)

Desktop: `width: 745px`, y≈527 (h1 bottom=503, +24px margin)
1 satır, 18px, lime yeşil

### heroButton

Desktop 1440px ölçümü: `x: 550, y: 578, w: 340, h: 64`
- Yatay merkez: x=550, w=340 → merkez=720 ✓
- `padding: 20px 24px`
- `display: flex`, `align-items: center`, `gap: 8px` (text + ok ikonu)
- Metin + ok ikonu YAN YANA: metin solda, ok sağda

**CTA butonundaki ok ikonu:**
- Buton metninin sağında bir ok SVG ikonu — `→` karakteri veya SVG path
- SVG boyutu: `width: 24`, `height: 24` (viewBox 0 0 24 24)
- `fill: none`, stroke tabanlı ok çizgisi
- Kaynak class'a göre: `scale-130` ile hafif büyütülmüş, `transition-all duration-300 ease-in`
- Ölçülen SVG rect (1440px viewport): x≈829, y≈594, w≈31, h≈31
- `data-calibration-role="hero-button-icon"`

### 5 Fotoğraf (hero içinde absolute, kesin rect'ler)

Tüm fotoğraflar `position: absolute`, `object-fit: cover`, `overflow: clip`. Koordinatlar hero section'a göre DEĞİL, viewport'a göre aşağıda verilmiştir (scrollY=0, desktop 1440px):

| Rol | Viewport rect (x, y, w, h) | z | Responsive |
|-----|---------------------------|---|------------|
| `photo-1` | x=1064, y=242, w=280, h=420 | auto | Sağ üst; `right: 56px`'e göre absolute; lg+ fluid: `calc(50%-400px)` genişlik, `aspect-ratio: 355/533` |
| `photo-2` | x=206, y=389, w=136, h=204 | 2 | Sol orta; lg+ fluid: `10%` genişlik, `aspect-ratio: 162/243` |
| `photo-3` | x=248, y=530, w=181, h=272 | 1 | Sol alt; photo-2'nin arkasında; lg+ fluid: `12.33%` genişlik, `aspect-ratio: 200/300` |
| `photo-4` | x=1223, y=537, w=177, h=265 | 1 | Sağ alt; **sadece lg+ (`hidden lg:block`)** |
| `photo-5` | x=26, y=668, w=177, h=221 | auto | Sol kenar dışı, en alt; **sadece lg+ (`hidden lg:block`)**; `left: -1%` ile hero'nun dışına taşar |

Fotoğraf teması: açık hava aktiviteleri, grup, doğal/pastoral mekan. Gerçek fotoğraf kullanılmalı (`naturalWidth > 0`).

**Responsive not:** photo-4 ve photo-5 `< 1024px`'te görünmez. photo-1 yalnız genişlik hesabı fluid.

### Wordmark SVG yapısı

Wordmark metin değil SVG path'lardan oluşuyor — birden fazla glyph, lime green fill, flex container içinde yan yana:

```
[word wrapper - fixed]
  [top-nav]                   ← üst sosyal + CTA linkler
  [wordmark flex row]
    [m-lead glyph span]       ← M harfi SVG (viewBox 200×187) — ilk beliren
    [cluster span]            ← O M O A M harfleri accordion açılır
      [o glyph]               ← O (viewBox 192×191) — delikli/donut topoloji
      [m glyph]               ← M (viewBox 200×187)
      [o glyph]               ← O
      [a glyph]               ← A (viewBox 146×187)
      [m glyph]               ← M
    [o-tail glyph span]       ← son O (viewBox 192×191) — delikli/donut topoloji
    [sup.reg]                 ← ® küçük simge (viewBox 44×46)
```

**Wordmark ölçümleri (desktop 1440, scrollY=0):**
- m-lead (M glyph): width ≈ 184px
- cluster span (OMOAM): x=280, y=100, w=844, h=171
- o-tail (O glyph): width ≈ 173px
- sup.reg (®): width ≈ 41px
- Tüm wordmark painted: x≈96, y≈92, w≈1248, h≈180

Tüm SVG fill: `rgb(222, 255, 78)` yani `#DEFF4E`

---

### O Glyph — Delik (Counter) Topolojisi

**Kritik:** O harfi dolu bir daire/oval DEĞİLDİR. Gerçek bir counter (boşluk) içerir; iç kısım zeminden (koyu yeşil) görünür — yani O harfi şeffaf delikli bir halka/donut formudur.

**SVG'de gerçek delik için:**
- Tek path içinde dış kontur + iç kontur birlikte tanımlanmalı, `fill-rule="evenodd"` kullanılmalı — ya da dış ve iç path'lar `<mask>` veya `<clipPath>` ile birleştirilmeli.
- `fill-rule="evenodd"`: dış path saat yönünde, iç (counter) path saat yönünün tersine → kesişim alanı boş/şeffaf.
- **Dolu daire + beyaz daire üst katman yapma** — zemin rengi değişirse veya arka planda bir fotoğraf varsa içi kapatılmış görünür, gerçek delik olmaz.
- Kaynak O path'ının dış kontur başlangıcı: `M96.0619 190.673C76.9511 190.673 60.1883 186.689 45.8279 178.721C31.6313 170.754...` (viewBox 192×191 üzerinde)
- Bu bir asset-seviyesi veridir; coder path'ı kaynaktan almalı veya yaklaşık geometrik yuvarlak-delik path üretmeli — ama **topoloji delik** olmalı, `fill-rule="evenodd"` korunmalı.

### M path (m-lead ve cluster içi m glyph'ler):
`M0.210839 186.271L3.86919 0.182617H80.3122L100.078 108.179H100.843L119.899 0.182617H196.342L200 186.271H148.401L150.585 56.1729H150.039L124.103 186.271H74.6336L48.7522 56.1729H48.2062L50.3903 186.271H0.15625H0.210839Z`

### A path:
`M0.933594 186.108L34.9508 0.728516H110.138L145.193 186.108H93.6481L90.6996 165.152H54.5529L51.386 186.108H0.933594ZM60.723 123.132H84.6388L72.9539 43.7308H72.4079L60.723 123.132Z`

---

## 4. Tetik & Scroll Modeli

**Sürücü:** Native scroll + React state + IntersectionObserver. Event-hijack YOK, preventDefault YOK, smooth scroll YOK.

**İki bağımsız tetik:**

1. **`isScrolled` state** — `window.scrollY > 0` → true. Herhangi bir scroll hareketiyle (ilk pixel) tetiklenir. scroll event listener ile güncellenir. `scrollY === 0`'a dönünce false.

2. **`outOfHero` state** — `IntersectionObserver` hero section üzerinde. `boundingClientRect.bottom <= 0` olduğunda true (hero section viewport'un tamamen üstüne çıktı). threshold:0, rootMargin:"0px".

**Scroll direction** (`direction` state): scroll her eventinde `scrollY > prevScrollY ? "down" : "up"` belirlenir.

**Logo davranışı bu üç sinyalin kombinasyonu:**
```
if !isScrolled       → büyük hero wordmark (A)
if isScrolled && !outOfHero  → küçük floating logo görünür (B)
if isScrolled && outOfHero && direction=down → küçük logo gizli (C)
if isScrolled && outOfHero && direction=up  → küçük logo görünür (B*)
```

**Alt navbar (desktopNav):** Sayfa altında sabit bottom bar (position:fixed, bottom:16px) — hero ile bağlantısız tetik. scrollY=0'da opacity:0, translateY:50px (gizli). İlk scroll sonrası opacity:1, translateY:0 animasyonu. Bu component'in anlatı kapsamı dışında; bağımsız kendi tetik mekanizması var.

**Pin sistemi: YOKTUR.** Hero section normal document flow'da, scroll-linked animasyon yok. Tek parallax heroTitle'da.

---

## 5. Geçiş Karakteri

**Logo boyut dönüşümü (A→B):** Sabit süreli tween, scroll'a yapışık DEĞİL. State değişince Framer Motion animate prop güncellenir.

```
Desktop:
  scale: 1 → 0.2
  top: 100px → -56px
  duration: 300ms
  ease: easeOut (cubic-bezier ~0.25, 0.1, 0.25, 1)

Mobile:
  scale: 1 → 0.35
  top: 70px → 10px
  duration: 200ms
  ease: easeOut
```

**Logo gizlenme (B→C, y: "-100%"):**
```
Desktop: delay 300ms, duration 300ms, ease: easeOut
Mobile: delay 100ms, duration 200ms, ease: easeOut
```

**Logo geri dönüşü (B→A, scrollY=0'a dönünce):**
```
Desktop: delay 300ms, duration 300ms, ease: easeIn
Mobile: delay 0ms, duration 200ms, ease: easeIn
y geri: delay 0ms, duration 300ms/200ms
```

**easeIn / easeOut ayrımı:**
- Scroll aşağı (küçülme): `easeOut` — hızlı başlar, yavaş biter (snappy küçülme)
- Scroll yukarı (büyüme): `easeIn` — yavaş başlar, hızlı biter (momentum geri dönüş)

**Scrub: HAYIR.** Bu animasyon scrub DEĞİL. `scrub:true` YAZMA. State toggle + fixed-duration tween.

### Hero Başlık Parallax (heroTitle)

GSAP ScrollTrigger, scrubbed (scroll'a yapışık):
```
trigger: hero section (h≈872px desktop)
start: "top top"   (scrollY≈0)
end: "bottom top"  (scrollY≈872)
y: 0 → -40px
scrub: 1.2  ← smooth lag; bu değeri koru, scrub:0 YAZMA (GSAP'ta falsy → animasyon scrubsuz toggle olur)
ease: "power2.out"
```
Başlık hero içinden yukarı hafifçe yüzüyor, scroll hızının 1.2 saniye gerisinde.

---

## 6. Eleman Bazında Davranış

### Word (logo wrapper) — sabit (position:fixed)

- CSS `width` değişmez (1360px). Küçülme görüntüsü tamamen `transform: scale()` ile.
- `transform-origin`: element merkezi (default 50% 50%: 680px/86px desktop). Bu koordinat korunmalı.
- `y="-100%"` mekanizması: CSS yüksekliğinin (172px desktop / 49px mobile) negatifi kadar yukarı kayma. Scale sonrasına göre DEĞİL, CSS height'a göre. Desktop: y=-172px → visual kayma ≈ -34px (scale=0.2 ile).

### Cluster span — genişleyen harfler animasyonu (mount)

```
initial: { width: 0 }
animate: { width: "calc(var(--sumCluster)*100%/var(--sum))" }
transition: { delay: 800ms, duration: 400ms, ease: cubic-bezier(0.25, 0.1, 0.25, 1) }
```
Bu accordion efekti — harflerin sağa açılması. CSS variable hesaplaması: `--sumCluster` = cluster içindeki glyph genişlik toplamı, `--sum` = tüm wordmark glyph toplamı.

### M-lead ve o-tail glyph'ler (mount)

```
transition: { delay: 400ms, duration: 400ms, ease: easeOut }
```
Cluster'dan önce belirir (400ms vs 800ms). Alphabet sırası: M (lead) → [cluster açılır] → O (tail). ® sup statik.

### heroTitle (h1) — sayfa yükleme reveal

Satır bazlı stagger, GSAP. Her satır (veya kelime grubu) kendi `overflow:clip` sarmalayıcısında; alt kırpılma için sarmalayıcı gerekli:
```
children: y:100→0, opacity:0→1
duration: 1000ms, ease: "power3.out", stagger: 200ms, delay: 800ms
```
`overflow: clip` sarmalayıcısı olan çocukların her biri ayrı tween, 200ms arayla gelir.

### header wrapper — reveal

```
y: -100→0, opacity:0→1, duration:1000ms, ease:"power3.out", delay:800ms
```

### CTA button — reveal

```
y: 20→0, opacity:0→1, duration:400ms, ease:"power3.out", delay:1200ms
```
Button hover: `scale: 1→1.05` mouseenter (300ms, power2.out), `scale: 1.05→1` mouseleave (300ms, power2.out). **GSAP ile, Framer ile değil.**

**Ok ikonu hover davranışı:** Buton hover'da ok SVG `scale-130` class'ı zaten var (kaynak); ek transition-all duration-300 ease-in. Hover'da ok hafif büyür veya sağa kayar efekti verilebilir.

### 5 Fotoğraf — reveal

```
animate: { opacity: 0→1 }   (Framer Motion mount animate)
```
Yaklaşık: her fotoğraf 0.4-0.6s fade-in, kesin delay bilgisi mevcut kanıtta yok.

---

## 7. İçerik

**Üst nav metinleri:** Coder jenerik/nötr metin yazar. Sol: 2 sosyal platform adı (ör. "Instagram", "LinkedIn"). Sağ: iki kısa eylem (ör. "BAŞVUR" / "REZERVE ET"). Yapı ve boyut kesin, metin jenerik.

**h1:** Büyük harf, 2 satır (desktop) / 4 satır (mobile). Kısa ve iddialı başlık. Coder kendi yazar — kaynak metin verilmez.

**Açıklama (p):** Tek satır, 18px, light, aynı lime yeşil. Kısa açıklama. Coder yazar.

**CTA:** Büyük harf, kısa eylem çağrısı + ok ikonu. Coder yazar.

**Wordmark:** Coder için placeholder glyph veya birkaç harf — yapı önemli, marka adı verilmez.

**5 Fotoğraf:** Açık hava / grup / doğa temalı fotoğrafik içerik — `naturalWidth > 0` olmalı.

---

## 8. Önleyici Notlar

1. **`scrub: 0` YAZMA.** Logo animasyonu scroll'a yapışık değil, state-driven sabit tween. GSAP kullanılıyorsa bu parametreyi hiç koyma. heroTitle parallax'ında `scrub: 1.2` yazılmalı — `scrub: 0` GSAP'ta falsy, scrub'ı kapatır ve toggle animasyona döner.

2. **Word wrapper'ın CSS `width`'ini değiştirme.** Küçülme görüntüsü `transform: scale()` ile, CSS width her zaman 1360px. Width değiştirilirse glyph'ler bozulur.

3. **`transform-origin` eksik bırakma.** Default (50% 50%) zorunlu. Özel transformOrigin set edilirse animasyon merkezden kaymaz.

4. **`y: "-100%"` gizlenme:** CSS yüksekliğini baz alır (scale öncesi). Desktop CSS height 172px → y=-172px.

5. **footer'daki wordmark farklı element.** Sayfa sonunda `position:static` ile büyük format logo var — fixed logoyla karıştırılmamasın.

6. **`easeIn` vs `easeOut` yönü:** Aşağı kaydırma = `easeOut`, yukarı dönüş = `easeIn`. Ters yazılırsa his kaybolur.

7. **IntersectionObserver `rootMargin` yok.** `"0px"`, threshold `[0]`. rootMargin ile erken/geç tetikleme yapma.

8. **SSR koruması:** window dimensions null iken word render edilmez. Framer'da `initial={false}` veya benzeri mount koruması gerekli.

9. **Fotoğraflar `position:absolute` hero section'a göre.** Hero `position:relative`. Fotoğrafları hero dışında absolute kılma.

10. **O glyph dolu OLMAMALI.** İç counter/delik şeffaf zemin göstermeli. `fill-rule="evenodd"` veya mask kullan. Dolu daire + üstüne koyu daire yerleştirme — zemin rengi değişirse patlıyor.

11. **Üst nav buton sağ CTA yüksekliği:** h=44px — metinden büyük; padding-y ile büyütülmüş pill/buton görüntüsü. Sol sosyal linkler ise h=18px salt metin.

12. **Üst nav word wrapper'ın içinde, scrollla birlikte scale oluyor.** `scale: 0.2` uygulanınca nav çubuğu da küçülür (aynı wrapper). Bu kasıtlı — small state'te nav görünmez hale gelir.

---

## ACCEPTANCE MANIFEST

Coder bu testleri kendi dev server'ında python-playwright ile çalıştırmalı, tüm testler geçmeden teslim edilmemeli.

```python
# Selector yöntemi: querySelectorAll('[data-calibration-role="xxx"]')

# --- DESKTOP (1440×900) ---

# [A] scrollY=0: word büyük, hero wordmark durumu
- [word] scrollY=0
  → position === "fixed"
  → getBoundingClientRect().top ≈ 100 (±5)
  → getBoundingClientRect().width ≈ 1360 (±20)
  → computedStyle.transform === "none" OR scale ≈ 1

# [A2] scrollY=0: üst nav görünür (word içinde, scale=1)
- [top-nav] scrollY=0
  → [nav-social-1] getBoundingClientRect().x ≈ 96 (±10), .y ≈ 41 (±5), .w ≈ 86 (±15), .h ≈ 18 (±5)
  → [nav-social-2] getBoundingClientRect().x ≈ 206 (±10), .y ≈ 41 (±5)
  → [nav-cta-1] getBoundingClientRect().x ≈ 1002 (±15), .y ≈ 28 (±5), .h ≈ 44 (±5)
  → [nav-cta-2] getBoundingClientRect().x ≈ 1185 (±15), .y ≈ 28 (±5), .h ≈ 44 (±5)

# [B] scrollY=60 (any scroll > 0): word küçük, görünür
- [word] scrollY=60
  → getBoundingClientRect().top ≈ 13 (±5)
  → getBoundingClientRect().width < 400  (scale=0.2 applied)
  → opacity ≈ 1

# [C] scrollY=900 (hero tamamen viewport dışı): word gizli yukarıda
- [word] scrollY=900
  → getBoundingClientRect().top < -30  (viewport above)

# [D] scrollY=900, scroll UP → scrollY=200: word yeniden görünür
- [word] scrollY=200, scrolling up
  → getBoundingClientRect().top ≈ 13 (±10)
  → opacity ≈ 1

# [E] scrollY=0 (returned): word büyük hero wordmark
- [word] scrollY=0
  → getBoundingClientRect().top ≈ 100 (±5)
  → getBoundingClientRect().width ≈ 1360 (±20)

# --- MOBILE (390×844) ---

# [F] scrollY=0 mobile: word büyük
- [word] mobile, scrollY=0
  → position === "fixed"
  → top ≈ 70 (±5)

# [G] scrollY=60 mobile: word küçük
- [word] mobile, scrollY=60
  → getBoundingClientRect().top ≈ 26 (±8)
  → getBoundingClientRect().width < 200

# --- FOTOĞRAFİK İÇERİK ---

# [H] 5 fotoğraf yüklenmiş ve kesin boyutlarda
- [photo-1] → naturalWidth > 0; getBoundingClientRect() x≈1064, y≈242, w≈280, h≈420 (±15) — desktop
- [photo-2] → naturalWidth > 0; getBoundingClientRect() x≈206, y≈389, w≈136, h≈204 (±15)
- [photo-3] → naturalWidth > 0; getBoundingClientRect() x≈248, y≈530, w≈181, h≈272 (±15)
- [photo-4] → naturalWidth > 0; desktop: x≈1223, y≈537, w≈177, h≈265 (±15); mobile: display=none
- [photo-5] → naturalWidth > 0; desktop: x≈26, y≈668, w≈177, h≈221 (±15); mobile: display=none

# --- CTA BUTON OK İKONU ---

# [I] hero-button-icon varlığı ve boyutu
- [hero-button-icon] scrollY=0
  → getBoundingClientRect().w ≈ 24-31 (±5)
  → getBoundingClientRect().h ≈ 24-31 (±5)
  → tag === "svg" veya ebeveyn içinde svg var

# --- TİPOGRAFİ ---

# [J] hero title font ve satır
- [hero-title] desktop
  → computedStyle.fontSize ≈ "72px"
  → computedStyle.fontFamily içinde muadil font adı (Bricolage Grotesque veya fallback)
  → renderedLines = 2  (element.scrollHeight ≈ 144, lineHeight=72)

# [K] hero title mobile satır
- [hero-title] mobile (390)
  → computedStyle.fontSize ≈ "58px"
  → renderedLines = 4  (element.scrollHeight ≈ 232, lineHeight=58)

# --- RENKLER ---

# [L] başlık rengi
- [hero-title]
  → computedStyle.color ≈ "rgb(222, 255, 78)"

# [M] buton zıt renk
- [hero-button]
  → computedStyle.backgroundColor ≈ "rgb(222, 255, 78)"
  → computedStyle.color ≈ "rgb(39, 58, 31)"

# [N] O glyph delik topoloji — gözlemsel test
- wordmark'ta her O glyph'inin ortası (center point) tıklanınca,
  tıklanan koordinatta zemin rengi (koyu yeşil) görünmeli, değil lime yeşil.
  (Alternatif: SVG path üzerinde fill-rule="evenodd" attribute mevcut olmalı)
```

---

*Bu anlatı kör bir coder'ın yalnız bunu okuyarak component'i yüksek sadakatle üretebilmesini hedefler. Kaynak site veya marka adı gizlidir — coder'a verilmez.*
