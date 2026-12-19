# Anlatım Şeması — "Tasarımcı Dili" Reçetesi (yaşayan belge)

Amaç: Bir component'i SADECE sözle (kod yok) öyle betimlemek ki, kör bir agent (orijinali
görmeden) onu yüksek sadakatle yeniden kurabilsin. Bu dosya, kalibrasyon turlarından çıkan
kuralların damıtıldığı yerdir. Her yeni component testi sonrası güncellenir.

> Nihai hedef: Bu reçete yeterince olgunlaşınca → 32 component'i bu dille betimle + bir
> "UI/UX tasarımcı" skill prompt'u yaz → agent havuza bakıp YENİ component betimleyebilsin.

---

## ★ ANA YASA (Round 1–2, ImperialeCards'ta kanıtlandı)

> **Kesin sayı + yapı = sadakat. Muğlak kelime = varyans.**

- **Her ölçülebilir değeri YAZ:** süre (ms), easing (cubic-bezier x1,y1,x2,y2), renk (hex),
  yüzde, derece, vw/vh, offset. Bunları kesin verince agent BİREBİR getiriyor.
- **Her mekanizmayı KELİMEYLE değil YAPIYLA tarif et.** Tek bir muğlak kelime nereye girerse,
  sapma oradan giriyor. Mekanizmayı "ne yaptığı" değil "nasıl kurulduğu" düzeyinde anlat.
- **Yanlış yorumu ÖNCEDEN kes:** "şunu yapma çünkü şu hataya düşersin" cümlesi, agent'ın en olası
  yanlış yorumunu baştan engelliyor (örn. "tek track'e indirme, parallax kaybolur").
- **Düz kopyası hedef runtime'da BOZULAN değeri, ham sayı değil DOĞRU MEKANİK olarak yaz.** Bir değer
  JS/GSAP/React'e olduğu gibi taşınınca farklı/bozuk bir mekanik üretiyorsa, üretmesi gereken davranışı
  yaz. Kanonik örnek — **scrub:** koddaki değeri al AMA mekaniği doğrula: animasyon scroll-pozisyonuna
  BAĞLI mı (scrubbed) yoksa enter'da bir kez mi oynuyor (toggle)? "Anında, smoothing'siz scrubbed" için
  `scrub: true` yaz; **`scrub: 0` YAZMA** — JS'te `0` falsy olduğu için GSAP scrub'ı tamamen kapatır,
  animasyon scrub yerine toggle olur (gözlenenden farklı mekanik). Yazdığın değer gözlenen mekaniği
  üretmeli. (Bu coder'ın "değeri çevir" yükü DEĞİL — coder aynen kopyalar; doğru değeri yazmak describer'ın işi.)
- **Index/sıra geçen her formülde TABANI tanımla.** "i. elemanın değeri = f(i)" yazarken i'nin **0'dan mı
  1'den mi** başladığını ve ilk elemanın somut değerini açıkça belirt; formülü en az iki örnekle doğrula
  (i=1→X, i=2→Y). Yoksa coder lokal `index` (0-tabanlı) ile senin niyetini karıştırır, matematik bir
  basamak kayar, yön/rotasyon tersine döner.

### Kanıt (ImperialeCards)
- Kesin verdiklerim (600ms, bezier 0.25/0.1/0.25/1, #131313, #e6ddaa, -6°, "dikey", "crossfade
  yok") → ilk turda %100 geldi.
- Muğlak bıraktıklarım → ilk turda saptı, yapı düzeyine çekince ikinci turda düzeldi:
  1. "ekran kilitlenir" → agent wheel-hijack kurdu. Düzeltme: "NATİF scroll + sticky; wheel/touch
     YAKALAMA, preventDefault ETME; hedef index = floor(scrollProgress·N); görsel geçiş ayrı tween."
  2. "yarısı kadar süzülür" → tek track, parallax iptal. Düzeltme: "İKİ KATMAN: slide %100 kayar,
     içindeki görsel ters yönde %50; tek track'e indirme, parallax kaybolur."
  3. "solda ve sağda" → kenara dayadı. Düzeltme: "kenara değil, içeride ~13vw, merkez kutuyu
     çerçeveler."

### Genelleme kanıtı (DriscollsDial, Round 1)
Disiplin component tipleri ARASINDA taşınıyor. ImperialeCards (transform/slider) disiplini
ÖĞRENMEK 2 tur sürdü; aynı disiplinle yazılan DriscollsDial (geometri/SVG-sector/pin-scrub,
bambaşka tip) **tek turda ~%95** geldi — revizyonsuz. En zor parça (boundary-ray orantılı yeniden
dağıtım) bile birebir geldi çünkü: (a) açıları derece cinsinden kesin verdim, (b) yeniden dağıtımı
"ara sınır = dış sınır ile merkez kenarının orta noktası" diye YAPI olarak yazdım, (c) "her dilimi
kendi içinde küçültme, boşluk açılır" diye yanlış yorumu önceden kestim. → Şema skill'e hazır
olgunlaşıyor; daha çok farklı TİP test edip sağlamlaştır.

---

## ★ ÖLÇÜM ≠ KURAL (canlı-fluid kaynak dersi — Bucks Sauce, 2026-06-08)

11 türlük kalibrasyon BİZİM ev-kodumuzu (zaten sabit-px, izole) anlattığı için bu hata sınıfı
görünmezdi. İlk gerçek describer→coder→canlı testinde kırıldı. Describer mekaniği (GSAP timeline
çekirdeği) doğru buldu; kırılma **canlı-fluid yapıyı tek-viewport px'e indirgemesiydi.**

- **Tek viewport'taki computed px bir KURAL değil, bir ÖRNEKtir.** 1440px'te ölçülen 460px aslında
  `calc(33.333vw - 20px)` idi. Örneği kural sanıp sabitlersen tüm farklı ekranlarda yanlış olur.
  Layout değeri için anlatı şu üçlüyü verir:
  **kaynak kural (calc/clamp/grid/aspect-ratio) → breakpoint → örnek runtime ölçüm.**
- Doğrula: en az **mobil + desktop**; fluid desktop varsa **ikinci geniş viewport**ta (örn. 1920px)
  teyit et. Tek viewport ölçümüyle "sabit px" yazma.
- **aspect-ratio ile türeyen yükseklik** sabit `height` diye, **çocuk + padding ile oluşan** section
  yüksekliği sabit `section height` diye yazılmaz — formülü ver.
- Timeline'da hedefle birlikte **tween pozisyonu** da parametredir (`<+50%`, `-=`, overlap) —
  başlangıç zamanı hareket karakterinin parçası.

> Bu kaynak-kural sözleşmesi token tasarrufu için atlanamaz: describer'ın designer'a verdiği "yapı"
> sinyalinin kendisi budur. (Coder'ın ardından 768 breakpoint seçmesi / asset yolu uydurması büyük
> ölçüde bu üst eksiğin TÜREVİdir — üstü düzeltince alt hatanın çoğu kendiliğinden gider.)

---

## ★ HEDEF ÇALIŞMA ZAMANI SÖZLEŞMESİ + SINIR GEÇİŞİ DENETİMİ (duyvenvoorde dersi, 2026-06-12)

### Sözleşme: anlatı yalnız şu primitiflere derlenir
**DOM + CSS (Tailwind dahil) + GSAP core + ScrollTrigger + React state/ref + IntersectionObserver + rAF.**
Bu kümenin DIŞINDAKİ her araç — paralı GSAP eklentileri (SplitText, MorphSVG, ScrollSmoother...),
harici kütüphaneler (Lenis, Swiper...) — anlatıda **ADIYLA mekanik tarif edemez.** Kaynakta aracı
tespit etmek serbesttir (not düş: "kaynak SplitText kullanıyor"), ama mekanik tarifi aracın ürettiği
**gözlemlenebilir davranış** olarak primitiflerle yazılır. Örn. SplitText satır-reveal →
"her satır kendi `overflow:clip` sarmalayıcısında; `translateY: 100%→0`; stagger 0.05s; power3.out;
bir kez (once:true)". Bu, eklenti başına tek tek kural yazmayı da gereksiz kılar — kural sözleşmenin
kendisidir.
> **Ders (duyvenvoorde):** anlatı metin-reveal'i "SplitText type:lines" diye yazdı; hedef projede
> eklenti yok → kör coder doğru davranıp İKAME ETMEDİ, metin statik kaldı. Araç adı tarif değildir.

**Reveal-clip ile parallax/transform hareketini AYRI katman olarak tarif et.** Bir öğe hem bir
`overflow:clip` reveal sarmalayıcısı içinde olup hem de scroll-parallax/transform ile hareket ediyorsa,
bu İKİ AYRI katmandır: (1) reveal-clip (giriş animasyonu için kırpan kutu), (2) parallax hedefi (scroll
boyunca yer değiştiren element). İkisini tek elemana yığma. Özellikle parallax hedefi yanlışlıkla
reveal-clip'in İÇİNE konursa, hareket sırasında öğe clip sınırını aşar ve **bir kenarı kırpılır**
(üstü/altı kesilir). Parallax hedefini ve clip sınırını ayrı ver; hangi elemanın kırpan, hangisinin
hareket eden olduğunu açıkça yaz.

### Sınır geçişi denetimi: değer ev değiştirirken anlam değiştirir
Tarihsel desen net: kalıcı hataların neredeyse tamamı (scrub:0, index tabanı, overflow/sticky,
navbar offset, SplitText) bir değerin **kaynak ortamdan hedef ortama geçerken davranış değiştirmesi.**
Geometri/sayı tarifi zaten güçlü; düşen her vaka sınır geçişi. Anlatıya geçen her değer için sor:
**"bu, hedef ortamda da AYNI davranışı üretir mi?"** Beş sınır kategorisi tara:
1. **Runtime semantiği** — JS falsy/truthy, GSAP özel değerleri → ham sayı değil doğru mekanik
   (bkz. ANA YASA scrub kuralı).
2. **Konvansiyon tabanı** — 0/1-index, derece/radyan, koordinat orijini, dönüş yönü → tabanı
   tanımla + ≥2 örnekle doğrula (bkz. ANA YASA index kuralı).
3. **Scroll/layout container** — overflow, sticky bağlamı, scroll parent → mekaniğin hangi
   container varsayımına dayandığını açıkça yaz.
4. **Sayfa bağlamı** — navbar offset, komşu margin, çevre zemin → "yeniden türet" işaretle
   (bkz. İNDİRGENEMEZ SINIR 3).
5. **Bağımlılık** — eklenti/kütüphane mevcudiyeti → yukarıdaki sözleşme primitiflerine derle.

---

## ★ ANLATIM İSKELETİ (her component için bu sırayla)

1. **Kimlik & ruh:** ne tür section, hangi his, sayfadaki rolü (kendi navbar'ı yok vb.).
2. **Renk & tipografi:** zemin/metin HEX, font karakteri (sans/serif/mono), ağırlık, harf aralığı.
   **Ticari/erişilemez font (kaynak özel bir font kullanıyorsa):** sadece adını yazma — hedef projede
   yüklü değil, coder rastgele bir proje alias'ına (`font-display`/`font-sans`) bağlanır ve tipografik
   karakter kaybolur. Şunu ver: (a) gerçek font adı + **karakteri** (geniş/dar, display/grotesk, x-height),
   (b) **web-safe muadil** önerisi — ama "en yakın" demek YETMEZ; muadili kaynağın görsel ÖLÇÜLERİYLE
   doğrula (cap-height oranı, glyph/painted genişliği, geniş↔dar ekseni). Yanlış muadil sessizce farklı
   bir tipografi üretir (ör. geniş/dolgun bir display fontu yerine condensed bir font seçmek). Mümkünse
   muadili somut adıyla ver (deterministik yüklenebilir), (c) korunması gereken **renderedLines + box +
   painted genişlik** (ör. "başlık desktop'ta 2 satıra kırılır, satır yüksekliği X, çizilen genişlik ~Y")
   — coder muadili bu ölçülere göre uygular ve doğrular.
3. **Statik iskelet:** her elemanın KONUMU (kesin: %, vw/vh, inset mesafesi), BOYUTU, transform
   (derece), z-sıra. "Ortada/solda" yetmez → "yatay ortada, dikeyde %53, kenardan 13vw".
   Canlı-fluid kaynakta ölçülen px'i sabit sanma → kaynak kuralını (calc/clamp/grid/aspect-ratio)
   + breakpoint ile ver (bkz. ÖLÇÜM ≠ KURAL).
4. **Tetik & scroll modeli:** native scroll mu / pin mi / hover mu? Pin ise: sarmalayıcı kaç vh,
   sticky nasıl, scroll→ilerleme nasıl orana çevriliyor (formül). Event-hijack VAR MI, YOK MU
   açıkça söyle.
5. **Geçişin karakteri:** scroll'a yapışık mı, yoksa sabit-süreli tween mi? Süre + easing kesin.
   "Yapışık değil" diyorsan, neyin native neyin decoupled olduğunu ayır.
6. **Eleman bazında davranış + KATMAN yapısı:** her eleman geçişte ne yapıyor; parallax/çok-katman
   varsa katmanları ve hız oranlarını yapı olarak ver.
7. **İçerik:** gerçek metinler, görsel teması, durak/slide sayısı.
8. **Önleyici notlar:** en olası yanlış yorumları "bunu yapma" diye kes.
9. **ACCEPTANCE MANIFEST (anlatının SONUNA — zorunlu):** Anlatıyı, coder'ın kendi çıktısında ÇALIŞTIRIP
   doğrulayabileceği ölçülebilir kabul testlerine bağla (AI-TDD sözleşmesi). Aşağıya bak.

---

## ★ ACCEPTANCE MANIFEST — anlatının çalıştırılabilir kabul kapısı (oturum-2 kararı, 2026-06-13)

Her anlatı, sonunda bir **Acceptance Manifest** içerir: coder bunu KENDİ kodunda (dev server +
python-playwright) çalıştırmadan teslim EDEMEZ; ana yargıç AYNI manifesti bağımsız tekrar koşar. Amaç:
"model kodu çalıştırmadan teslim edip gözle göremediği hatayı (width:0, fixed sentinel...) kaçırıyor"
sorununu kökten kesmek. Kurallar:

- **DAVRANIŞ test edilir, iç DOM DAYATILMAZ.** Her test edilebilir elemana anlatıda stabil bir
  `data-calibration-role="..."` hook'u ata (ör. `logo`, `hero-title`, `photo-slot`, `floating-nav`).
  Manifest bu role'leri seçer; coder'ın hangi tag/class kullandığına karışmaz. (Coder bu hook'ları
  koymakla yükümlü — 3-coder.md.)
- **Her test:** `durak/viewport (scrollY veya px) → selector(role) → beklenen ölçülebilir sonuç`.
  Ölçülebilir = computed transform scale/translate, top, `getBoundingClientRect`, `naturalWidth>0`
  (foto gerçekten yüklendi mi), computed color/font-family, eleman sayısı, var/yok (mount/unmount).
- **Kapsanması gereken minimum:** yaşam döngüsünün her durağı (başlangıç + her tetik + geri dönüş),
  mobil + desktop kritik değerler, foto rollerinin gerçek görsel olduğu, kilit tipografi (computed
  family + renderedLines), "anlatıda olmayan stil yok" denetlenebilen yerlerde.
- **Görsel-kritik geometri manifest'e GİRER.** Bir component'in görünür kompozisyonunu taşıyan
  öğeler (ana kartlar, başlık stack'i, CTA, wordmark, komşu-section perdesi) için sadece "var/renk/font"
  yetmez; kritik scroll duraklarında `getBoundingClientRect()` hedeflerini (x/y/w/h, tolerans) yaz.
  Özellikle cross-section/perde/pin gibi sayfa fazına bağlı mekaniklerde komşu fixture'ın yüksekliği,
  z-sırası, margin ilişkisi ve `scrollY` durağı net tanımlanır. Exact rect anlatıda var ama manifest'te
  yoksa coder yaklaşık layout kurup zayıf self-audit'i geçebilir.
- **Manifest başarı yargıcı değil, smoke/öz-denetim kapısıdır.** Sayısal PASS nihai kalite demek
  değildir; final grade canlı referansla yan-yana görsel kıyasla verilir. Manifest'in görevi, coder'ın
  kendi görebileceği bariz geometri/faz kaçaklarını teslimden önce yakalamaktır.
- **READ-ONLY:** Manifest beklenen değerleri ve testleri TANIMLAR; coder bunları DEĞİŞTİREMEZ/esnetemez.
- Manifest, anlatının geri kalanıyla çelişmemeli — beklenen değerler yukarıdaki kesin sayıların aynısı.

Örnek (kısalt; gerçekte tüm duraklar yazılır):
```
## ACCEPTANCE MANIFEST
- [logo]      scrollY=0    → computed scale≈1.0, top≈100px, görünür (rect.w>0)
- [logo]      scrollY=60   → scale≈0.2, top≈-56px  (state tetiği; scrub değil)
- [logo]      scrollY=hero-altı + aşağı yön → translateY≈-100% (ekran dışı)
- [logo]      sayfa-sonu footer görünür → DOM'dan kalkar (yok)
- [logo]      geri scrollY=0 → tekrar scale≈1.0 (remount)
- [photo-slot] adet=5, her birinde naturalWidth>0 (gerçek foto, gradient/div değil)
- [hero-title] computed font-family anlatıdaki muadil; renderedLines=2 (desktop)
- [logo] mobil(390) scrollY=0→scale≈1/top≈70 ; scrollY=60→scale≈0.35/top≈10
```

---

## ★ ÜÇ İNDİRGENEMEZ SINIR (11 tür + Bucks canlı testinden)
1. **Asset-seviyesi veri sözle taşınamaz.** Glyph vektörü (handwriting path d'leri), tam PNG/foto,
   font dosyası, karmaşık tam path d → bunları "betimleme", VERİ olarak geç (path string'i ver) ya
   da "bu asset-seviyesi, yaklaşık üret, ölçülen mekanik şu" de. (T6'da glyph'i veri-dışı bıraktık,
   sadece çizim mekaniğini ölçtük → mekanik birebir geldi, glyph kasıtlı yaklaşık.) Describer→designer
   yolunda asset'i ROL + DAVRANIŞ düzeyinde tarif et — katman (fg/bg + z), opacity/blur, parallax
   yön + hız oranı, **idle-float (süre/ease/genlik), imleç-tepkisi**, kırpılma biçimi; estetik
   kompozisyon verisidir, "bulanık domates" yetmez. **İÇERİK ≠ KONUM:** asset'in İÇERİĞİ yaklaşık
   olabilir (placeholder ile üretilir) AMA KONUM/boyut/katman kompozisyon-kritiktir → evidence'taki
   gerçek rect'i (x/y veya %, px) KESİN ver; "sağ üst / sol orta" gibi yaklaşık söze DÜŞÜRME (ölçtüğün
   exact koordinatı kaybetmek kompozisyonu bozar). Gerçek URL/indirilebilirlik/CORS gereksiz; kodlarken
   kendi placeholder'ımız. **DEKORATİF/ARKA KATMANI STATİK VARSAYMA** — kendi
   animasyon sistemi olabilir (Bucks: describer kart mekaniğine kilitlenip yemek katmanının float +
   scroll-parallax + imleç-takip sistemini tamamen kaçırdı). Her hareketli katmanı ayrıca ara.
2. **Anlatımda adı geçmeyen her görsel nitelik TAHMİN edilir.** Her ayırt edici elemanın rengini,
   boyutunu, ölçüsünü açıkça yaz — "ortadaki dev şerit" deyip rengini yazmazsan ajan kendi seçer
   (T11: dev şeridi turuncu demedim → navy yaptı). "Belli zaten" deme; yaz.
3. **Bağlam-bağımlı değerler component'in karakteri DEĞİLDİR.** Orijinalin sayfa-bağlamına ait
   değerler — komşu section'a `margin-top`, navbar yüksekliği kadar üst offset, çevre zemin rengi —
   "ev sayfasına göre yeniden türetilecek" diye İŞARETLENİR, ölçülen sabit değer taşıtılmaz. (Bucks:
   `margin-top:160px` + navbar-altı pin başlangıcı körlemesine taşınınca beyaz boşluk + ortalanmama
   oldu; bu entegrasyon katmanı — describer/coder hatası değil, kodlama-anı hijyeni.)

## ★ TEKRAR EDEN PRIMITIFLER (havuzdan; betimlerken bu dili kullan)
- **Pin + scroll-progress:** uzun wrapper (N·100vh) + `sticky top:0 height:100vh overflow:clip`;
  `prog = clamp(-rect.top / (rect.height - vh), 0, 1)`. (Event-hijack DEĞİL.)
- **Eşit-dilim eşlemesi:** `idx = clamp(floor(prog·N), 0, N-1)` → son durak tam pay alır.
- **Sabit-süreli decoupled tween:** hedef index anlık; gösterilen pozisyon ayrı rAF tween'le
  (sabit ms + cubic-bezier) hedefe oturur. Scroll hızından bağımsız "snap".
- **İki-katman dikey parallax:** dış slide %100 kayar (kendi clip'i), iç görsel ters %50.
- **Vektör büyüme:** başlık büyürken `transform: scale` DEĞİL `font-size` (pikselleşmez).
- **Boundary-ray geometri (dial/wedge):** dilimleri bağımsız sektör değil PAYLAŞILAN sınır
  ışınlarıyla tanımla → her zaman bitişik, yeniden dağıtımda boşluk kalmaz.

---

## ★ DENEY PROTOKOLÜ (her component için)
1. Orijinal component'i oku → ground-truth (tüm parametreler).
2. `desc_v1.md` yaz (bu şemaya göre).
3. TAZE, kör Opus 4.8 agent (web kapalı, sadece desc + ev stili) → component üret.
   - Her tur YENİ agent; önceki turu HATIRLAMAZ. Tek değişken = anlatım.
4. Çıktıyı iki eksende diff'le: **layout sadakati** + **motion/karakter sadakati**.
5. Sapan her şeyi `desc_v2.md`'ye yapı düzeyinde çek. Tekrarla (genelde 2–3 tur yeter).
6. Bulguları `../arsiv/devir-notlari/LOG.md`ye, genel kuralı bu dosyaya işle.

---

## ★ ANLATI TESLİM CHECKLIST (describer; bunlar dolmadan anlatıyı kapatma)
- [ ] Her layout değeri: sabit mi / türetilmiş mi belli mi? Fluid ise kaynak kuralı + breakpoint verildi mi?
- [ ] Mobil + desktop (fluid ise 2. geniş desktop) ölçümü alındı mı?
- [ ] Timeline tween pozisyonları (`<+50%`, overlap, `-=`) verildi mi?
- [ ] Asset'ler ROL düzeyinde tarif edildi mi (gerçek URL şart değil)?
- [ ] Bağlam-bağımlı değerler (margin/navbar-offset/çevre zemin) "yeniden türet" diye işaretlendi mi?
- [ ] Adı geçen her ayırt edici elemanın renk + ölçüsü yazıldı mı?
- [ ] Renk/değer hedef elemanın **COMPUTED style'ından** mı (class adından/tanımından değil)? Ölçülen
  eleman + durum (normal/hover/scroll) + computed değer kayıtlı mı? (Kural A — happly: `.white` footer'ındı)
- [ ] Görünür taşıyıcıların **beklenen görünür durumdaki** rendered box'ı doğrulandı mı? `0×0` ise
  kasıtlı olduğuna kanıt var mı? + **boyut TEMELİ** (width/flex-basis/grid/aspect/intrinsic) belirtildi mi?
  **`max-width` temel DEĞİL.** (Kural B — happly: 6/8 kart çöktü)
- [ ] Düz kopyası hedef runtime'da bozulan değer doğru mekanikle mi yazıldı? (instant scrub → `scrub: true`,
  **`scrub: 0` değil**; scrubbed vs toggle doğrulandı mı?)
- [ ] Index/sıra geçen formüllerde taban (0/1) tanımlı ve ≥2 örnekle doğrulanmış mı?
- [ ] Sözleşme DIŞI araç (SplitText, Lenis, Swiper, ScrollSmoother...) adıyla mekanik tarif edilmiş mi?
  Edilmişse gözlemlenebilir davranışa (primitiflere) derlendi mi?
- [ ] 5 sınır kategorisi tarandı mı (runtime-semantik / konvansiyon tabanı / container / sayfa-bağlamı /
  bağımlılık)? Sınır geçen her değer ya doğru mekanikle yazıldı ya "yeniden türet" işaretlendi mi?

---

## ★ DESCRIBER YETERLİLİK RUBRİĞİ (klonlatma YOK — anlatıyı bununla yargıla)
Çıkan anlatıyı canlıya piksel kıyaslama; **designer'a yetip yetmeyeceğini** sor:
- [ ] Designer **yapıyı** (kompozisyon + görsel hiyerarşi) anlayabilir mi?
- [ ] **Motion karakterini** yeniden kullanabilir mi (sürücü + timing + overlap + yön/oran)?
- [ ] **Fluid davranış** açık mı (kaynak kural + breakpoint)?
- [ ] **Katman + kompozisyon** ilişkileri açık mı (fg/bg, parallax oranları, asset davranışı)?
- [ ] **Belirsizlikler** dürüstçe işaretlenmiş mi (çözülemeyen → "çözülemedi" der)?

**Yeterlilik eşiği:** birbirinden FARKLI iki yeni component bu rubriği temiz geçerse describer
"yeterli" sayılır → anlatılar designer korpusuna alınır, özgün üretime geçilir. Asset indirme ve
birebir klon testlerine DEVAM EDİLMEZ.
