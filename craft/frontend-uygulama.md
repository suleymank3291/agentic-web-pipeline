# Zanaat — Frontend Uygulama Tuzakları (Next.js + GSAP, agent-ortak)

> **TETİK** — Site inşasının her kodlama adımında ve her CODER BRIEF yazımında bu liste ev standardıdır; brief bu dosyayı işaret eder, maddeleri kopyalamaz.
> **KANONİK** — Bu dosya (8+ projede tekrarlanan hatalardan damıtıldı).

1. **Pin/sticky wrapper'da `overflow: hidden` YASAK** — yeni scroll container oluşturur, `position: sticky` ölür. Görsel kırpma gerekiyorsa `overflow: clip`.
2. **`"use client"`** — `onMouseEnter/onClick/useState/useEffect/useRef` kullanan her component'in İLK satırı. Eksikse build değil RUNTIME'da patlar: "Event handlers cannot be passed to Client Component props."
3. **`as const` literal-tip tuzağı** — `CONFIG = { count: 12 } as const` → `useState(CONFIG.count)` tipi `12` olur, `number` atanamaz → Vercel build patlar. Çözüm: `useState<number>(CONFIG.count)`.
4. **Tailwind clamp-arbitrary üretmiyor** — `text-[clamp(...)]` JIT'te güvenilir üretilmeyebilir; sabit responsive class (`text-4xl md:text-6xl`) ya da component-içi `<style>` bloğu.
5. **Mobil fix'te desktop bozma** — inline `style={{display:...}}` Tailwind responsive class'larını (`hidden md:flex`) ezer; yalnız `sm:`/`md:` prefix'li class ekle/değiştir.
6. **GSAP/ScrollTrigger + HMR bayat state** — davranış tuhafsa önce FULL reload ile test; geç yüklenen görseller trigger ölçülerini kaydırır → load sonrası `ScrollTrigger.refresh()` + görsele explicit boyut. Aralıklı görsel bug'da spekülatif refactor değil GÖZLEM: aynı bug'a ikinci tahminli düzeltme de tutmadıysa state'i logla, kök nedene in.
7. **Turbopack dev cache panikleri** kaynak kod hatası değildir — şüphede `npm run build` + `npm run start` ile doğrula.
8. **Türkçe font:** `subsets: ["latin-ext"]` ŞART — yoksa ç/ğ/ş/ı düşer.
9. **Topoloji/reflow/grid-hücre değişimi varsa** sonlu state tablosu KODDAN ÖNCE kağıtta; runtime yerleşim sezgisi yasak (bento dersi). Ayrıca dt clamp · svh · StrictMode-safe cleanup ev standardıdır.
10. **Reduced-motion:** loader ve ağır scrub'da `prefers-reduced-motion` opt-out zorunlu.
11. **Parçalı afiş/hero tek uniform artboard'da yaşar** — bağımsız PNG'lerde
    `width:%W`, `top:%H` karıştırmak aspect ratio değişince kompozisyonu
    shear'ler; ekran büyüdükçe parçalar şişer, çakışır ve kesik kenarlar açılır.
    Referans tuval tune'un onaylandığı çerçevedir (bitmap doğal ölçüsü olmak
    zorunda değil): `s=min(stageW/refW, stageH/refH)`. X/Y/boyut aynı contain
    canvas'tan çıkar; dekoratif zemin `cover` ile fazla alanı absorbe edebilir.
    Kesik PNG için motion yönü ile layout kilidini ayrı metadata tut ve kilitli
    ekseni gerçek stage kenarına bağla; spare alanda eleman yalnız dışarı
    açılmalı. Portre tune'un referans oranını her ara oranda doğrudan boyut
    tavanı yapmak kareye yaklaşan telefon/tablette kompozisyonu gereksiz
    küçültür: konum düzlemi referans oranında kalırken boyut tabanı
    `min(stageW, stageH * sceneCollisionRatio)` ile sahne bazında sınırlandırılır;
    oran golden mobilde sonucu değiştirmemeli, geniş portrede çakışmadan boşluğu
    doldurmalıdır. (Codex, 2026-07-27; New York Choppers V2.1)
    CSS `container-type:size` + `cqw/cqh` tercih edilir. GSAP yalnız
    iç motion child'ı sahiplenir, wrapper layout'u; `refreshInit` gizli
    offsetleri resting wrapper rect'inden yeniden ölçer. Kabul screenshot
    sezgisiyle değil `renderW/canvasW`, merkez ve edge farkı (≤1px) DOM
    invariant matrisiyle yapılır. (Codex + Fable, 2026-07-26; New York Choppers)

12. **Kenara kilitli tek parça için de aynı kural: tek referans, tek birim.**
    Tam artboard kurmaya değmeyen köşe/kenar öğesinde (kesit, sarkan motif,
    yarısı dışarıda duran ürün) bozulmanın kaynağı neredeyse hep birim
    karışımıdır: kutu `min(30vw,32rem)`, taşma `vw`, üst mesafe `rem`, ince
    ayar `vh` — dört birim, oran değişince dördü farklı hızda değişir ve
    yerleşim dağılır. Öğenin BÜTÜN geometrisi tek referanstan türemeli:
    referans öğenin kendi genişliği, genişlik de tek bir sahne biriminden
    (`--u: min(1vw, R·svh)`, R = tune'un onaylandığı pencerenin oranı).
    Taşma `left/right` ile değil `translateX(%)` ile verilir — yüzde orada
    elementin kendi kutusuna göre okunur, `left`'te kapsayıcıya göre okunur ve
    öğe büyürken taşma sabit kalır. Üst mesafe de `calc(genişlik * k)`.
    Böylece min() sınırına girildiğinde bile kompozisyon bozulmaz, bütün
    olarak küçülür. Kırılma noktasında yalnız referans genişlik değiştirilir,
    oranların hiçbirine dokunulmaz. (Fable, 2026-07-31; epster.co Vagnum)

13. **Canva/AI katmanı kompozisyondan önce piksel yoğunluğu kapısından geçer.**
    Önce transparan boşluk alpha-trim ile atılır; sonra en büyük responsive
    CSS render ölçüsü `DPR=2` (yoğun ekran hedefleniyorsa `3`) ile çarpılır.
    Kaynak bu piksel hedefinin altındaysa yerleştirmeden önce kimliği/kenar alpha'sını
    koruyan upscale yapılır ve açık+koyu zeminde kaynakla karşılaştırılır.
    Yeterli kaynağı körlemesine yeniden örneklemek ayrıntı üretmez; yumuşatabilir.
    Kabul ölçütü "upscale komutu çalıştı" değil, `naturalWidth >= renderWidth×DPR`
    ve görsel kimlik/kenar sadakatidir. (Codex, 2026-07-31; Epster afiş benchmark.)

## Dev sunucu bir kanıt kaynağı DEĞİL

14. **Hidrasyon şüphesinde dev sunucusuna değil production build'e bak.**
    Turbopack dev'de `useSearchParams` içeren bir sayfanın `<Suspense>` sınırı
    kalıcı olarak fallback'te takılabiliyor: sunucu gerçek içeriği basıyor ama
    tarayıcıda o ağaç `div[hidden]` içinde kalıyor, fallback görünür duruyor ve
    o alt ağacın istemci modülü hiç yüklenmiyor — yani effect'ler hiç koşmuyor.
    Konsolda hata yok, ağ isteklerinin hepsi 200, derleme temiz. Aynı sayfa
    `next build && next start` ile kusursuz çalışıyor.
    **Kural:** "hidratlanmıyor / effect koşmuyor / takvim boş geliyor" belirtisinde
    ilk iş dev'i suçlamak değil, production build'de tekrar denemek. Dev'de
    üretilen "bozuk" gözlemi rapora yazma, önce bu kapıdan geçir.
    (Fable, 2026-09-06; veteriner template /randevu.)

15. **React'te tıklamanın sonucunu aynı tick'te ölçme.**
    `btn.click()` sonrası hemen okunan DOM eski değeri veriyor — state güncellemesi
    henüz flush edilmedi. "Hidratlanmamış" sanılan üç sayfanın üçü de aslında
    çalışıyordu; ölçüm yanlıştı. Tıklamadan sonra en az bir makro-görev bekle
    (`await new Promise(r => setTimeout(r, 300))`), sonra oku.
    (Fable, 2026-09-06; aynı seans.)

## Kütüphane seçimi (animasyon karakterine göre — "her şeyi GSAP'la yap" değil)

**Tasarım belgesindeki renk adı CSS değişkeni olmayabilir.** Yeni stillerden önce gerçek
`:root` tanımlarını kontrol et; belgede `okra` denen renk kodda `--primary` olabilir.
Tanımsız `var()` build'i bozmaz, bildirimi sessizce geçersiz yapar. Renkli zemin üstü
açık metinde bu, okunmayan bir yüzey oluşturabilir. Var referanslarını tanımlarla
karşılaştır ve etkilenen yüzeyin computed rengini tarayıcıda doğrula.
(Codex, 2026-09-06; Pusula frontend turu.)

| Kütüphane | Ne zaman |
|---|---|
| **gsap** (+`@gsap/react` `useGSAP`) | her projede çekirdek — timeline + ScrollTrigger; useGSAP cleanup'ı sadeleştirir |
| **framer-motion** | state-driven `AnimatePresence` içerik geçişleri gerekiyorsa |
| **lenis** | brief "atmosferik akış" istiyorsa (atlanabilir) |
| **swiper** | drag-physics carousel istiyorsa |
| **lucide-react** | hafif icon ihtiyacında |

## Template çatallandığında: miras sabit taraması (tsc + build YETMEZ)

Bir template başka bir template'in teknik omurgası devralınarak kurulunca, önceki kimliğin
**sabitleri** kodun içinde sessizce hayatta kalıyor. Derleyici hiçbirini yakalamıyor: hepsi
geçerli TypeScript, hepsi geçerli CSS. Yeni kimlik yazıldıktan sonra ayrı bir **grep turu** şart.

Gerçekte çıkanlar (Ada template'i, 2026-09-07 — hepsi tsc ve build temizken duruyordu):

- **`fontWeight` sabitleri.** Önceki template'in display'i serifti ve 400 doğruydu; yeni display
  Manrope 500/600/700 yüklü. `fontWeight: 400` yüklü olmayan bir ağırlık istiyor → tarayıcı en
  yakına (500) düşürüyor. Sonuç: anasayfa başlıkları 600, iç sayfa başlıkları 500 — hiçbir hata,
  sadece bozuk hiyerarşi. **33 yerde.**
- **Sert kodlanmış renkler token zincirinin DIŞINDA kalan dosyalarda.** `error.tsx` kök hata sınırı
  olduğu için token'lara güvenemez ve renkleri sabit yazar — yani token yeniden adlandırıldığında
  onunla birlikte değişmez. Önceki paletin mürekkebi (`rgba(36,31,26,…)`) ve marka rengi orada kaldı.
- **Palet dışı "semantik" renkler.** Stok/açık göstergesindeki `#7FA86B` başarı yeşili hiçbir
  token'a bağlı değildi; tek-vurgu (Restrained) paleti sessizce üç renkli bir sisteme çeviriyordu.
- **Hareket dili.** `group-hover:scale-[1.04]` fotoğraf ölçeği önceki template'in imzasıydı;
  yeni kimlik "fotoğraf durur" diyordu ama beş dosyada yaşamaya devam ediyordu.
- **Ölü config anahtarları.** Kabuk yeniden yazılınca kullanan component'i kalmayan bloklar
  (bir geri-arama formu, 22 satır) config'te duruyor ve devralan kişiye "bu özellik var" diyor.

**Kural:** yeni kimlik yazıldıktan sonra, teslimden önce şu beş taramayı çalıştır —
(1) `fontWeight`/`letterSpacing` gibi tipografi sabitleri, (2) `#rrggbb` ve `rgba(` literalleri
token dosyası dışında, (3) `hover:scale` / `translate` gibi hareket kalıpları, (4) üst seviye
config anahtarlarının hangileri hiç okunmuyor, (5) iç bağlantıların rotalara ve dinamik slug
havuzlarına karşı çözülüp çözülmediği. Beşi de birkaç dakikalık script; beşi de derleyicinin
göremediği gerçek kusurlar buluyor.

**Aynı ders içerik tarafında:** düz metin liste hâlindeki iç sayfalar (hizmet dizini, fiyat listesi)
çatallanmada olduğu gibi kalıyor ve yeni kimliğin ekseninden habersiz oluyor — "herhangi bir
işletmenin sayfası" hâline geliyor. İç sayfaların da template'in örgütleyici eksenine oturması
gerekiyor, yoksa eksen yalnız anasayfada kalan bir süs oluyor.
(Fable, 2026-09-07; veteriner üçüncü template.)

### Altıncı tarama: `null` yapılan config anahtarı — `tel:+null` tuzağı

Yeni niş önceki nişin bir özelliğini TAŞIMIYORSA (güzellik salonunun acil hattı yok, veterinerin
vardı) refleks o anahtarı `null` yapmak. **Bu tsc'yi geçer ve sessizce kırık sayfa üretir:**
şablon literali `null`'ı yutup metne çevirir.

```tsx
CONFIG.acilHatHam = null
href={`tel:+${CONFIG.acilHatHam}`}   // → "tel:+null"  · tsc TEMİZ
{CONFIG.acilHat}                      // → hiçbir şey basmaz, etiketi ("Acil hat ·") ORTADA BIRAKIR
```

Güzellik template'inde beş sayfada birden oldu. Derleme yeşil, rotalar 200, link tıklanabilir —
ve telefon uygulamasında `+null` açılıyor.

**Kural:** bir config anahtarını `null`'a çekmek YETMEZ, üç şıktan biri seçilir:
1. **Anahtarı sil** ve okuyan kodu da sil (özellik gerçekten yoksa doğrusu bu),
2. **Dürüst adla yeniden amaçlandır** (`acilHat` → `telefon`; etiketi de değiştir — "Acil hat"
   yazısı kalırsa veri düzelir, anlam yanlış kalır),
3. Anahtar gerçekten opsiyonelse **okuyan yeri koşullu yaz** (`{X && <a …>}`).

**Tarama:** `grep -rn 'tel:+${\|mailto:${\|https://wa.me/${'` ile şablon literaline gömülü config
alanlarını çıkar, her birinin config'teki değerinin `null` olup olmadığına bak. Aynı tuzak
`mailto:` ve WhatsApp linklerinde de var.
(Fable, 2026-09-08; güzellik salonu template'i.)

### Yedinci tarama: koyu zemin → açık zemin göçünde METİN RENGİ kalıyor

Yeni kimlik önceki template'in **zemin kutupsallığını** tersine çevirdiyse (Sekoya koyu bloklu,
Ayna tamamen açık pastel) token adları göç eder ama **metin renkleri göç etmez**. Sonuç: pastel
zeminin üstünde krem yazı — ölçülen kontrast ~1.1:1, yani görünmez metin. tsc temiz, build yeşil,
a11y taraması da yakalamıyor (araç inline stildeki hesaplanmış kontrastı görmüyor).

Güzellik template'inde **altı yerde birden** çıktı: Footer'ın tamamı, Header'ın üst bandı ve mobil
paneli, iletişim bilgi kartı, SaatSecici'nin seçili gün butonu, ve her sayfanın kapanışı olan
RandevuBandı. Sonuncusu en pahalısıydı: tek bir component, on bir sayfada birden bozuk.

Üç ayrı kalıp arıyor:

```
rgba(253,251,247,           ← önceki template'in krem metni, sabit yazılmış
color: "var(--zemin)"       ← "zemin rengi metin" = koyu blok varsayımı
ton="koyu" / ton prop'u     ← component'in koyu-zemin varyantı, artık zemini yok
```

**Kural:** kutupsallık değiştiyse, önceki paletin *açık* rengini metin olarak kullanan her yeri
çıkar. Ve varyant prop'unu (`ton`, `variant`, `koyu`) **sil** — duran ölü bir "koyu" seçeneği,
sonraki düzenlemede aynı hatayı yeniden üretecek tuzaktır. Pastel palette tek cümlelik kural:
**pastel yalnız ZEMİN olur; yazı mürekkep ya da pastelin ölçülmüş koyu kardeşidir.**

**Sekizinci, aynı turda:** `sitemap.ts` elle yazılmış sabit listesi. Kabuk yeniden yazılınca silinen
rotalar (`/acil`, `/asi-takvimi`) sitemap'te kalıyor — 404 URL'yi arama motoruna bildiriyorsun.
Tarama: sitemap'teki her sabit yolu `app/` altındaki klasörlerle karşılaştır.
(Fable, 2026-09-09; güzellik salonu template'i.)

## Tam-ekran scroll sahnesi: `sticky` + `clip-path`, `pin` + `scale` DEĞİL
Anlatı hero'su (tek kare açılıp forma dönüşüyor) kurarken iki tercih baştan doğru
yapılmalı; ikisi de bir kez kırılıp öyle öğrenildi.

**1. Sahne yüksekliği CSS'te yazılıyorsa GSAP `pin` KULLANMA.** `height: 260vh`
verilmiş bir section'a `pin` eklemek `pinSpacing` ile çakışıyor ve ekranı bomboş
bırakıyor. Doğrusu: dış section yüksekliği taşır, içteki sarmalayıcı
`position: sticky; top: 0; height: 100svh` olur, GSAP yalnız **scrub** yapar
(`trigger: sahne, start: "top top", end: "bottom bottom"`). Böylece sahne
yüksekliği tek yerde (CSS) yaşıyor ve iki mekanizma birbirini ezmiyor.

**2. Kadraj daraltmak için `clip-path: inset()`.** `scale` fotoğrafı da küçültür —
"çerçevelenme" değil "uzaklaşma" hissi verir. `width/height` her karede layout
tetikler ve yapışık sahnede titrer. `inset()` compositor'da kalır, ölçeği bozmadan
çerçeveyi daraltır.

⚠️ **Ve sahneyi saran kapsayıcıda `overflow` tek eksende olmalı.** Bu satır iki kez
kırıldı: `hidden` yeni kaydırma bağlamı yaratıp içerideki `sticky`i öldürüyor;
**iki eksenli `overflow: clip` de aynı şeyi yapıyor** (ölçüm: yapışık sarmalayıcı
`top: -488px` ile sayfayla birlikte kayıyordu). Yatay taşmayı kesmek isteyen
anasayfa kabuğunun tek doğru yazımı:
```css
.kabuk { overflow-x: clip; overflow-y: visible; }
```
Dikey eksen **visible** kalmak zorunda — `sticky` yaşayabilsin diye.
(Fable, 2026-09-09; güzellik salonu template'i.)

⚠️ **Kaydırma payını `padding-bottom` ile verme.** Yapışkan öğe ebeveyninin İÇERİK
kutusunda yaşar, padding'e giremez: `section { padding-bottom: 120vh }` ile sahne hiç
yapışmadan kayıp gidiyor (ölçüm: `position: sticky` doğru, `top: -671px`). Pay içerikte
olmalı: ayrı boşluk öğesi ya da `section::after { content:""; display:block; height:120vh }`.
(Claude, 2026-12-12; Foton iş hattı.)

## Tailwind utility'si özel sınıfı ezebiliyor — aynı özelliği iki yerden yazma

Belirti: `globals.css`'te yazdığın kural derlenmiş pakette DURUYOR, tarayıcı
onu görüyor, ama uygulanmıyor. Doğru sınıf, doğru medya sorgusu, hiçbir
yazım hatası yok — yine de hiçbir şey olmuyor.

Sebep sıra. Bu kurulumda (Next 16 + Tailwind 3) derlenmiş CSS'te utility'ler
`globals.css` içeriğinden **sonra** yazılıyor:

```
.ayna-hero-cta{...}      → 28945. bayt
.md\:justify-end{...}    → 34588. bayt
```

İkisi de tek sınıf, yani **aynı özgüllükte**; eşitlikte sonda yazılan
kazanıyor ve utility özel sınıfı sessizce eziyor. `@tailwind utilities`
dosyanın başında yazsa bile derleme sonucu böyle çıkıyor — kaynak sırasına
güvenme, **derlenmiş pakete bak**:

```bash
f=$(find .next -name "*.css" -not -path "*/cache/*" | head -1)
python3 -c "import re,sys; s=open('$f').read();
print([ (p, (re.search(p,s) or [None]) and re.search(p,s).start()) for p in [r'\.senin-sinifin\{', r'\.md\\\\:ilgili-utility\{'] ])"
```

**Kural:** bir özelliği (ör. `justify-content`) HEM utility ile HEM özel
sınıfla yazma. Birini seç. Karmaşık/hesaplanmış değer gerekiyorsa (yüzdeli
`margin-left`, sahne geometrisinden türeyen sayı) o özelliğin TAMAMINI özel
sınıfa taşı ve JSX'ten ilgili utility'yi SİL.

`!important` çözüm değil: bir sonraki geliştirici aynı tuzağa başka bir
özellikte düşer ve dosya `!important` ormanına döner.

### Aynı tuzağın en sinsi hâli: `display` + `gap`

Açılır/kapanır bir bölümü utility ile yönetmek refleks:

```jsx
<aside className={`kenar ${acik ? "" : "hidden"} lg:block`}>
```

`hidden` (`display:none`) doğru çalışıyor, sorun `lg:block`. Sınıfın CSS'i
`display:flex; flex-direction:column; gap:12px` ise geniş ekranda utility
`display:block` kazanıyor — eleman **görünüyor**, yani gözle bakınca "oldu"
diyorsun, ama `gap` sessizce ölüyor ve çocuklar birbirine yapışıyor. Kırık
değil, sadece biraz kötü duruyor; bu yüzden geç fark ediliyor.

Çözüm utility'yi bırakmak, görünürlüğü veriyle sürmek:

```jsx
<aside className="kenar" data-acik={acik || undefined}>
```
```css
.kenar { display: none; flex-direction: column; gap: 12px; }
.kenar[data-acik] { display: flex; }
@media (min-width: 1024px) { .kenar { display: flex; } }
```

Genel kural: **`display` bir sınıfın CSS'inde yazılıyorsa o elemana
`hidden` / `block` / `flex` utility'si BASILMAZ.** Görünürlük ya tamamen
utility'nin ya tamamen sınıfın işidir.

## Süzgeç yazarken iki sayı hatası

Uzun bir listeyi süzen her ekranda (mağaza rafı, hizmet menüsü) aynı iki
şey yanlış yapılıyor.

**1. Süzgeç sayıları kendi eksenini de sayarsa hepsi sıfırlanır.**
Seçeneklerin yanına "kaç ürün" yazmak listeyi okunur yapıyor, ama sayıyı
"şu an görünen liste"den hesaplarsan seçili olmayan her seçenek `0` olur —
ziyaretçi "hepsi bitmiş" sanır ve süzgeci açmaz. Doğrusu *faceted* sayım:
her eksen **kendi ekseni hariç** diğer süzgeçler uygulanmış hâlde sayar.

```ts
function uyar(u, s, atla) {
  if (atla !== "kategori" && s.kategoriler.length && !s.kategoriler.includes(u.kategori)) return false;
  if (atla !== "fiyat"    && s.kovalar.length    && !s.kovalar.includes(kova(u)))         return false;
  …
}
// kategori sayısı:
URUNLER.filter(u => u.kategori === k.slug && uyar(u, s, "kategori")).length
```

**2. Aralık kovaları elle yazılmaz, veriden türetilir.**
"500 ₺ altı / 500–1000 / 1000 üstü" yuvarlak görünüyor ama veriye oturmuyor:
22 ürünlük bir rafta bu bölme 16/6/1 verebiliyor, yani üçüncü düğme tek
ürün gösteren ölü bir düğme oluyor. Sınırları sıralı verinin 1/3 ve 2/3
noktasından al, sonra okunur bir adıma (50 ₺) yuvarla — aynı veride 7/8/7
çıkıyor ve raf büyüdükçe kendini düzeltiyor.

```ts
const sirali = URUNLER.map(u => u.fiyatKurus).sort((a, b) => a - b);
const yuvarla = k => Math.round(k / 5000) * 5000;
const alt = yuvarla(sirali[Math.floor(sirali.length / 3)]);
const ust = yuvarla(sirali[Math.floor(sirali.length * 2 / 3)]);
```

Sınır anlamı da yazılsın: **alt dahil, üst hariç** — yoksa sınırdaki ürün
iki kovada birden sayılır ve toplamlar tutmaz.

---

## "Kaydettim ama sitede görünmüyor" — iki ayrı tuzak, ikisi de sessiz

Panelden yazılan içerik veritabanına düşüyor ama site eski hâli sunmaya
devam ediyorsa, sırayla şu ikisine bak. İkisi de hata vermez, yalnız bayat
veri verir — yani tsc, build ve testler yeşil kalır.

**1. `revalidateTag` etiketli `fetch` girdisini düşürmeyebilir.**
Next 16'da imza `revalidateTag(tag, profile)` — ikinci argüman zorunlu, tek
argümanlı biçim typecheck'ten geçmez; `updateTag` ise route handler içinde
doğrudan fırlatır. Ama `{ expire: 0 }` ile çağırınca bile `cache:
'force-cache'` + `next.tags` ile dolmuş girdinin düştüğü **ölçülerek
doğrulanmalı**. Düşmüyorsa çerçeveyle güreşme: okumaların önbelleğini kendi
modülüne al (sözlük + elle düşürme + bir TTL tavanı). Panel paketi başka
sitelere kopyalanıyorsa bu zaten doğru karar — davranış çerçeve sürümüne
bağlı kalmaz.

**2. Modül düzeyindeki durum sayfa ile route handler arasında paylaşılmaz.**
Next ikisini ayrı paketlere derliyor; aynı dosya iki kez yükleniyor ve
`const kutular = new Map()` iki ayrı nesne oluyor. `/api/yenile` kendi
kopyasını temizler, sayfanın gördüğü kopya bayat kalır — belirti kurnazdır:
kayıt yalnız TTL dolunca görünür, yani "bazen çalışıyor" gibi durur.
Süreç ömrü boyunca paylaşılması gereken durumu `globalThis` üzerinde tut.

**Doğrulama biçimi:** tek bir yazma denemesi yeterli DEĞİL. Benzersiz bir
imle üst üste üç tur yaz-oku çevir; ikinci ve üçüncü tur TTL penceresinin
içinde kaldığı için asıl tuzağı orası yakalıyor.

**Bir de yarış:** tazeleme webhook'u ateşle-unut çağrılıyorsa (`void
yenile().catch(...)`), tarayıcı kaydın ardından sayfayı önbellek düşmeden
yeniliyor ve kullanıcı eski metni görüyor. Yazma ucu yanıt vermeden önce
`await` et; yerel bir HTTP çağrısı birkaç milisaniye.

### Kontrolsüz contentEditable + `dangerouslySetInnerHTML` (Claude, 2026-10-05)

React 19 bu prop'u nesne KİMLİĞİYLE karşılaştırır: her çizimde yeni
`{ __html }` nesnesi verilirse innerHTML yeniden basılır ve kullanıcının
yazdığı silinir (ayna-entegre yazı editörü: kelime sayacı 400 ms sonra
çizim tetikledi, gövde boşaldı). `memo` korumaz — inline callback prop'ları
onu zaten kırar. Nesneyi bir kez üret ve sabit tut:
`const [ilk] = useState(() => ({ __html: baslangicHtml }))`.

## Sunucuda S3'e yazarken imzalı `Request`'i doğrudan `fetch`'e verme (Claude, 2026-10-12)

**Belirti:** Aynı yükleme kodu betikte/testte çalışıyor, Next sunucusunun
içinden (route, cron) S3 uyumlu depoya (R2, Neon, AWS) yazarken
`501 NotImplemented — A header you provided implies functionality that is not implemented`.

**Kök sebep:** Next sunucuda global `fetch`'i sarıyor. `aws4fetch`'in
`istemci.fetch()`'i imzalı bir `Request` nesnesi üretip onu fetch'e veriyor;
sarmalayıcıdan geçen `Request` gövdesi akışa dönüşüp **uzunluksuz (chunked)**
gidiyor. S3 ailesi PUT'ta `Content-Length` ister.

**Kural:** Yalnız başlıkları imzadan al, gövdeyi dizi olarak ver:
`const r = await istemci.sign(url, { method: 'PUT', body, headers })` →
`fetch(r.url, { method: 'PUT', headers: r.headers, body })`.

**Neden kaçtı:** Testler ve betikler Next dışında koşar; provadaki sahte S3
her şeyi kabul ediyordu. Depoya yazan bir özellik yayına çıkmadan önce
**canlı ortamda bir kez gerçek kovaya** yazdırılmalı (görsel yükle, yedek al).

## Yapışkan kart destesi: kart başına sticky DEĞİL, tek sticky sahne
Her kartı ayrı `position: sticky` + negatif `margin-bottom` ile üst üste bindirmek,
deste bitince kartların FARKLI anlarda bırakılmasına yol açar (negatif margin sticky
sınırını uzatır) → önceki kartlar alttan sarkar; `overflow: clip` ile kırpmak sert bir
kesik çizgi bırakır. Doğrusu: bant + kartlar tek `sticky; height:100svh` sahnede
`absolute`, kart i `translate: 0 calc(max(0, i - d) * adim)`; kaydırma payı sahnenin
altında ayrı boşluk öğesi. Deste tek blok çıkar, üstüne binen bölüm de sorunsuz çalışır.
(Claude, 2026-10-15, Buyrun dert destesi)

## Kendiliğinden oynayan animasyon + imleç tepkisi: "üstündeyse dur" YAZMA (Claude, 2026-10-18)

Kullanıcı "imleç tepkisi kalsın ama yokken de otomatik oynasın" der. Kök hata: döngüyü bölümün/geniş
alanın `pointerenter`'ında durdurup `pointerleave`'de sürdürmek. Sayfaya bakarken imleç zaten o geniş
alanın üstünde durur (kaydırınca da tarayıcı hover'ı günceller) → döngü fiilen hiç oynamaz, kullanıcı
"otomatik çalışmıyor" der. Doğrusu:
- Duraklatma ölçütü **son imleç HAREKETİ** (`pointermove` zamanı, ör. son 2,5 sn) — durağan imleç döngüyü durdurmaz.
- Üstüne gelmenin hiçbir etkisi olmayan öğelerde (yalnız tıklanan anahtar vb.) hover duraklatması hiç kurma; yalnız elle tıklamadan sonra birkaç sn bekle.
- Döngüyü ekranda-mı (IntersectionObserver, giriş/çıkışta açıp kapanan) ile sınırla; tek seferlik `useGorundu` değil.

### CSS değişken adı çakışması sessizce köşe/ölçü siler (Claude, 2026-10-18, işletme paneli)
Aynı kural bloğunda bir değişken iki farklı anlamda tanımlanırsa (`--yay: 12px` köşe ve
`--yay: cubic-bezier(...)` hareket eğrisi), sonra gelen kazanır. `border-radius: var(--yay)`
geçersiz değer olur, tarayıcı da hata vermeden 0 kullanır. Kullanıcı "kutular köşeli" diyene kadar
fark edilmedi. Önlem: token adlarını türle ayır (`--kose*` ölçü, `--h*` süre, `--egri`/`--yay`
eğri). Tema değiştirdikten sonra hızlı bir tarama yap: tarayıcıda çerçeveli/zeminli öğelerden
`border-radius` değeri 0 hesaplananları listele.

### Yeniden sıralanan listede CSS giriş animasyonu baştan oynar (Claude, 2026-10-18)
React bir listeyi yeniden sıralarken düğümü DOM'da taşır; taşınan öğede (ve içindekilerde)
CSS `animation` baştan başlar. `fill-mode: both` + `opacity:0` başlangıçlı giriş animasyonu
varsa öğe bir an kaybolur ("sürüklerken kutular kayboluyor"). Ayrıca `both` bitince son
kareyi tutar ve satır içi `style.transform`'u ezer (sürüklenen öğe imleci izlemez).
**Kural:** sürükle-sırala ızgarada DOM sırasını sabit tut (ör. anahtara göre), görünen sırayı
CSS `order` ile ver; giriş animasyonlarını `backwards` yaz.

### `fill-mode: both` giriş animasyonu `position:fixed` pencereleri hapseder (Claude, 2026-10-18)
`transform` içeren bir giriş animasyonu (`from{transform:translateY(12px)}`) `both` ile bitince son
kareyi (`transform:none` değil, hesaplanmış bir transform) öğede tutar; transform taşıyan ata,
içindeki `position:fixed` öğeler için kapsayıcı blok olur. Sonuç: modal karartması ekranı değil
yalnız içerik alanını kaplar, kenarlarda "gereksiz boşluk" kalır. **Kural:** yalnız `from` kareli
giriş animasyonlarını `backwards` yaz; modal/çekmece karartmasını mümkünse transform'suz bir
ataya koy. Teşhis: perdenin `getBoundingClientRect()`'i pencere boyutuna eşit mi?
**Tekrar (Claude, 2026-10-23, Buyrun Planım):** sayfa kabuğunun içerik giriş animasyonu `both` yazıldı,
içteki telefon alt çubuğu (`position:fixed`) ekrana değil sayfaya bağlandı. `translate` özelliği de aynı
etkiyi yapar (`transform` şart değil). Kabuk/sayfa giriş animasyonu yazarken BAŞTAN `backwards`.

## Programla kare kare kaydırma + `scroll-behavior: smooth` (Claude, 2026-10-18)
Sayfada `html{scroll-behavior:smooth}` varken rAF döngüsünde `scrollTo(0, y)` çağırmak her kareyi ayrı bir yumuşak kaydırmaya çevirir: konum birikmez, sayfa saniyelerce yerinde sayıp döngü bitince bir anda yetişir ("az kaydırıyor, bekliyor, birden kayıyor"). Belirti süre ölçümünde görünür (1.5 sn planlanan kaydırma son 0.5 sn'de olur). Çözüm: döngüden önce `documentElement.style.setProperty("scroll-behavior","auto","important")` ya da `scrollTo({top, behavior:"instant"})`.

## `position:fixed` katman, bulanık cam şeridin içinde yaşamaz (Claude, 2026-10-19)

`backdrop-filter`, `filter`, `transform`, `perspective`, `contain: paint` ya da `will-change: transform`
taşıyan bir ata, içindeki `position:fixed` öğenin konum kutusu olur: öğe ekrana değil o ataya göre
yerleşir ve onunla birlikte kırpılır. Belirti: üst şeritteki (sticky + bulanık cam) bir düğmenin açtığı
alt çekmece/pencere ekranın dibinde değil, şeridin içinde ya da sayfanın tepesinde sıkışmış görünür.
Dar pencerede ancak kullanıcının gerçek tarayıcısında fark edildi; dar emülasyonda başka bileşenden açıldığı
için gözden kaçtı.

- Çekmece, pencere, tam sayfa gibi ekran katmanlarını **portal** ile uygulamanın köküne çiz
  (`createPortal(…, kökEleman)`); kök, tema değişkenlerinin tanımlı olduğu kabuk olsun, yoksa `body`.
- Katmanı hangi bileşen açarsa açsın portal kuralı katmanın kendisinde olsun — çağıranın nerede
  durduğuna güvenme.
- Doğrularken katmanı **tepe şeritteki** tetikleyiciden de aç ve kutusunun `top/bottom` değerini ekran
  yüksekliğiyle karşılaştır.

## Telefonda geri tuşuyla katman kapatma (Next.js app router)
Katman (tam ekran sayfa, sohbet) açılınca `history.pushState` ile kayıt ekleyip `popstate`'te kapatmak
doğru yol; ama **kapanma kararını `history.state` içindeki işarete bağlama**: Next.js geri gelişte kendi
`replaceState`'ini yazarken önceki kaydın alanlarını kopyalıyor → işaret "hâlâ açığız" der, ilk açılışta
geri tuşu çalışmaz (ikincide çalışır, bu yüzden gözden kaçar). Doğrusu: açık katmanları modül düzeyinde
bir yığında tut, her `popstate` en üsttekini kapatsın; katman düğmeyle kapanınca eklediğin kaydı
`history.back()` ile geri al ve bu kendi geri adımını bir sayaçla yok say. Örnek: ayna-entegre
`istemci/panel/TamSayfa.tsx` → `useGeriKaydi`. (Claude, 2026-10-19)
**Ek (2026-10-19):** `popstate` dinleyicisi katman başına değil, **modül düzeyinde tek ve kalıcı** olsun.
Katman kapanırken kendi dinleyicisini söküp sonra `history.back()` çağırırsa o geri olayını sayacak kimse
kalmaz → sayaç asılı kalır, sonraki katmanda geri tuşuna ilk basış yutulur; iç içe katmanlarda da her
dinleyici ayrı sayıp sayacı fazla düşürür. Bir katman kapanıp hemen yenisi açılacaksa (komut paleti →
"Yeni randevu") yenisini kendi geri adımı bitene kadar beklet (`gecmisSakin()`), yoksa geri adım yeni
katmanın kaydını yer.

**Ek 2 (Fable, 2026-10-19, genel tarama):** *Her* açılır katman bu kancaya bağlanmalı — tam sayfa kadar
**alttan çekmece ve onay/soru penceresi** de. Atlanan katmanda geri tuşu katmanı kapatmaz, bir önceki
sayfaya çıkar (panelde: "Ürünleri süz" açıkken geri → panelden siteye düştü). Denetim:
`grep -l 'role="dialog"'` dosyalarından kancayı çağırmayanları listele. Gecikmeyi kancanın içine al:
bekleyen bir geri adımı varken (`yoksay>0`) yeni katmanın `pushState`'ini o adım işlenene kadar ertele ve
yalnız gerçekten itilen kaydı kapanışta geri al — böylece "kapat + hemen yenisini aç" her çağıranda
`gecmisSakin()` hatırlamaya gerek kalmadan doğru çalışır.

## Alttan çıkan çekmece + yaylı (overshoot) eğri = altta boşluk (Fable, 2026-10-19)
Alt kenara yapışık çekmece `cubic-bezier(.34,1.56,.64,1)` gibi taşan bir eğriyle girince (ya da sürükleyip bırakınca yerine yaylanınca) bir an hedefin ~50px üstüne çıkar; ekranın dibinde arka plan görünür. Eğriyi öldürmek yerine çekmecenin zeminini aşağı uzat: `.cekmece{position:relative}.cekmece::after{content:'';position:absolute;left:0;right:0;top:calc(100% - 1px);height:160px;background:inherit;pointer-events:none}` (kapsayıcıda `overflow:hidden` olmamalı). Doğrulama: animasyonu `el.getAnimations()[0].pause(); currentTime=<tepe ms>` ile tepe anında dondurup bak — gizli/arka plandaki sekmede animasyon akmaz.

## Dokunmatikte `:hover` takılır — her hover kuralı `@media (hover:hover)` içinde (Fable, 2026-10-19)
Telefonda dokunulan öğe parmak kalkınca da `:hover` durumunda kalır. Genel bir `button:hover{background:…}` kuralı, alt sekme çubuğunda kayan seçili-hapın arkasında solgun bir kutu bıraktı. Kural: hover efektleri (renk, kalkma, büyüme) yalnız `@media (hover:hover){…}` içinde; hover ile beliren öğelere (`opacity:0` → hover'da 1) `@media (hover:none)` için kalıcı görünürlük ya da dokunuşla açılan yol ver. Dokunma geri bildirimi `:active` ile. Mobil emülasyonda `matchMedia('(hover:none)')` true olduğunu kontrol ederek doğrula.

## Telefonda sığmayan sekme/çip sırası = yana kaydırma DEĞİL (Fable, 2026-10-19)
Kullanıcı yana kayan sekme/çip şeridini telefonda istemiyor. Kural ortak bileşende: sekme rayı sığıyorsa
eşit bölmeli tam genişlik; sığmıyorsa (ölçü: `scrollWidth > clientWidth`, ray görünmez halde yerinde
kalıp ölçmeye devam eder) "Etiket / seçili ▾" düğmesi + alttan liste (diğer sekmelerdeki rozet toplamı
düğmede). Süzgeç çipleri ≤5 ise 6 kolonluk ızgarada eşit bölünür (4→2x2, 5→3+2, son satır tam genişlik —
3+2'nin kısa satırı boş kalmasın); >5 ise aynı düğme+liste kalıbı. Masaüstüne dokunulmaz (`useDar`).


## Form kartında girdi kutusu ızgarayı sağa taşırır — her `grid`/`flex` sütununa `minmax(0,1fr)` / `min-width:0` (Claude, 2026-10-23)
`<input>`'un varsayılan genişliği (~150–300px) "en küçük içerik" sayılır. `grid-template-columns: 1fr`
(ya da sütun tanımı olmayan `display:grid`, ya da `flex-direction:column` kart) bu genişliğin altına
inmez; dar telefonda kart sağdan taşar, sayfa yana kayar. Buyrun Hesabım'da aynı hata iki katmanda iki kez
çıktı (önce dış ızgara, 320px turunda iç şifre sütunu). Kural: form içeren her ızgara sütunu
`minmax(0,1fr)`, her flex kart `min-width:0`. Doğrulama 375 YETMEZ — 320 genişlikte
`document.documentElement.scrollWidth === innerWidth` bak.

## Next app router'da sayfa geneli hareket katmanı: `layout` + `usePathname` DEĞİL, `template.tsx` (Claude, 2026-12-12)
DOM'u kancalardan bulup GSAP bağlayan tek bir istemci bileşeni (Foton `components/Sahne.tsx`)
layout'a konup `useGSAP(..., { dependencies: [pathname], revertOnUpdate: true })` ile her
geçişte yeniden kurulursa, yol değişimi yeni sayfanın DOM'undan ÖNCE gelebiliyor; kurulum
eski sayfaya yapılıyor, yeni sayfada hiçbir hareket yok (ölçüm: anasayfaya dönünce
`--hero-yapis` boş, `data-hareket` yok). Doğrusu bileşeni `app/(grup)/template.tsx` içinde
`{children}`ın yanına koymak: şablon her geçişte yeniden bağlanır, bileşen yeni sayfanın
DOM'u yerleştikten sonra kurulur, eskisiyle birlikte sökülür.
Aynı katmanda iki ek: (1) sunucudan gelen ve ilk ekranda görünen öğeyi JS ile gizleyip
yeniden açma (görünür→gizli→görünür titrer); ilk ekranın açılışını CSS keyframe yapar,
JS yalnız ekran altındakileri kurar (`getBoundingClientRect().top < innerHeight` → atla).
(2) Pin yerine CSS `sticky` kullan: GSAP `pin` DOM'u `pin-spacer` ile sarar, React sayfayı
sökerken bu düğümü bulamayıp hata verebilir.

### GSAP `filter` aradeğeri `none`dan başlamaz (Claude, 2026-12-12)
`gsap.to(el, { filter: "brightness(0.97)", scrub })` başlangıçta `filter: none` olan öğede
parlaklığı 0'dan hesaplıyor: kart yarı yolda `brightness(0.57)` ile kararıyordu. Filtre
tween'ini `fromTo` ile yaz, başlangıcı açıkça ver: `{ filter: "brightness(1)" }`.


### Hover ile açılan menü: görünmez isabet alanı iki yönde de bozar (Claude, 2026-12-12)
Foton mega menüsü iki turda düzeldi. (1) Çubuk ile kutu arasındaki 8px boşluk: `mouseleave` kapatma
sayacını başlatıyor, kutuya girmek sayacı iptal etmiyordu → kutuya inerken kapanıyordu. Çözüm: boşluğa
görünmez köprü (`::before`) + kaba yeniden girişte sayacı iptal. (2) Kap sayfa genişliğinde
(`left/right: var(--sayfa-pay)`), görünen kart `max-width: 1400px`: geniş ekranda kartın yanındaki
görünmez şeritler "kutunun içi" sayıldı, imleç dışarı çıksa da kapanmadı. Çözüm: kap
`pointer-events: none`, yalnız kart ve köprü `auto`. Ders: hover alanını görünen kutuya eşitle ve
açılma/inme/çıkma üçlüsünü kartın kaptan DAR olduğu genişlikte de dene (1280'de kap = kart olduğu için
ikinci hata görünmüyordu; 1920'de çıktı).

## Yatay kart rafı: kap kenarında değil, ekran kenarında kesilsin

Kaydırılan kart rafı ortalanmış kap içinde kalırsa yarım kart sayfanın ortasında, boşluğun önünde dikey bir çizgiyle kesilir; kullanıcı bunu hata olarak görür (Foton öne çıkanlar, 2026-12-13). Raf iki yana ekran kenarına taşar, kartlar yine kap hizasında başlar:
bölüme `container-type: inline-size` + `overflow-x: clip`; rafta `--ic: calc(min(KAP_MAX, 100cqw) - 2 * KAP_PAY)`, `--tasma: calc((100cqw - var(--ic)) / 2)`, `margin-inline: calc(-1 * var(--tasma))`, `padding-inline` ve `scroll-padding-inline: var(--tasma)`, kart eni `--ic`'den. `100vw` kullanma: kaydırma çubuğunu da sayar, hizayı yarım çubuk kaydırır. İleri/geri düğmesi göreli `scrollBy` değil hedef kart konumuna `scrollTo` yapsın (art arda tıklamada ve yaslama sürerken atlıyordu). — Fable, 2026-12-13

## Giriş reveal'ı: her öğe türü kendi dilinde, metin görünen satırdan
*(Fable, 2026-12-14, Foton: kullanıcı "tüm resimler ve yazılar aynı reveal'ı kullanıyor" dedi)*
- **Metin satır maskesi GÖRÜNEN satır üzerinden kurulur**, elle kırılan (`\n`) satırdan değil. Tarayıcının 3 satıra
  kırdığı başlık tek blok halinde kalkıyorsa satır reveal'ı yok demektir. Çözüm GSAP `SplitText` (3.13+ ücretsiz):
  `type: "lines", mask: "lines", autoSplit: true`, animasyonu `onSplit` içinde DÖNDÜR (genişlik/font değişince yeniden
  böler, oynamış animasyonu bitmiş halde kurar). Maske sınıfı `<linesClass>-mask`; sıkı satır aralıklı başlıkta ona
  `padding-bottom: .14em; margin-bottom: -.14em` ver, yoksa ğ/ş/y kuyrukları kesilir.
- **Sabit çerçevenin içindeki fotoğrafa yönlü silme (alttan clip-path) uygulama.** Çerçeve zaten görünürken içinde
  yukarı doğru silinen görüntü garip okunur ve metnin "yükselme" diliyle aynılaşır. Çerçeve durur, fotoğraf içinde
  belirip büyükten oturur (autoAlpha 0→1, scale ~1.14→1, ~1.6s ease-out). Çerçevesiyle birlikte gelen karo gibi
  bütün öğelerde diyafram (ortadan dışa `inset()`) gibi farklı bir açılış seç: yön kelimesi metne kalsın.
