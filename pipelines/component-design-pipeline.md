# Component Design Hattı (v1)

> **TETİK** — Kullanıcı "şu component/section için tasarım yap" dediğinde (ya da site inşasında bir slota özgün tasarım gerektiğinde), koda/konsepte başlamadan ÖNCE bu dosyayı oku ve hattı Faz 0'dan uygula.
> **KAPSAM** — Müşteri sitesi section/component tasarımı. Menü SAYFASI hariç (o site-hattı'nın menü istasyonuna bağlı sabit yapıdır). Agent-bağımsızdır: tek agent de, tasarımcı+coder ayrımı da aynı fazları koşar.
> **KANONİK** — Bu dosya. Yardımcı kanonikler §1 tablosunda.
> **KÖK** — Çapraz yollar `~/Desktop/ccode projects/` kökündendir (`agent-merkezi/...`, `component-havuzu/...`); `~/.claude/...` kullanıcı-kök skill yoludur. Dosya bulunamıyorsa yolu tahminle değiştirme, kökten yeniden çöz.

---

## 0. Ruh ve sınırlar

1. **Hat sınır çizer, içini serbest bırakır.** Sınırlar YALNIZ kullanıcının fiili retlerinden/tekrarlanan feedback'lerinden çizilir; tahminle daraltılmaz. Kullanıcı ilkesi: *"Reddettiklerim dışında görmediğim ama görsem beğeneceğim çok şey olabilir."* Parametre dayatma (easing değeri, süre, px) spec fazının işidir, konsept fazının değil.
2. **Referans ≠ kopya (karantina kuralı).** Kaynak component incelenecekse yalnız SOYUT PRENSİP çıkarılır; kaynağın DOM iskeleti, iç isimleri, faz haritası, copy ve kompozisyonu spec/koda taşınmaz. Kaynak component asla "motor" diye adlandırılmaz; brief'e "şunun motorunu al" YAZILMAZ (Arome klon fiyaskosunun kökü). Kanıtlanmış bir mekanik primitive kullanılacaksa adı ve gerekçesi kayda girer.
3. **Motion-tepki kuralı (kalıcı):** görsel/state değişimi kullanıcı tepkisiyle sürülür (scroll/hover/imleç/tap). Riskli olan YAVAŞ + OTONOM + ANLAM DEĞİŞTİREN timer'dır; uyumlu medya loop'u veya ~0.3sn kısa flick bağlama göre geçerlidir. Detay: `~/.claude/skills/animation/SKILLS.md` A.0.
4. **Üç ayrı kapı, biri diğerinin kanıtı değil:** (a) kullanıcının statik komp seçimi = zevk/kompozisyon onayı · (b) spec boşluk avcısı = karar tamlığı · (c) build+acceptance = uygulama sadakati.
5. **Marka zorunluluk testi:** her konsept tek cümlede "bu fikir neden TAM BU marka/içerik olmadan var olamaz?" sorusunu cevaplar. Marka adı/renk/copy silinince fikir herhangi bir işletmeye takılabiliyorsa → generic alarmı, konsept elenir veya köklenir.

## 1. Yardımcı kanonikler — ne zaman oku

| Kaynak | Ne zaman |
|---|---|
| `~/.claude/skills/component-designer/` (SKILL + dil/primitifler/ilham) | Skill mevcutsa SKILL + references yüklenir; yoksa A→H düşünme çekirdeği bu hattın fazlarıdır, spec dili `~/.claude/skills/component-designer/references/dil.md` erişilebilirse oradan alınır |
| `agent-merkezi/calibration/designer-malzeme-katalogu.md` | Faz 2 (konsept üretimi) başlamadan — malzeme/eksen hammaddesi |
| `~/.claude/skills/animation/SKILLS.md` | Hareket kararı verilen her fazda — easing aileleri, A/B/C havuz, tekrar-önleme |
| Proje devir dosyası — site projesinde HER ZAMAN `müşteri_siteleri/<işletme>/agent-dosyalari/devir.md`; site-dışı işte projede MEVCUT devir dosyası (ikinci bir devir dosyası AÇILMAZ) | Faz 1 — projenin kabul edilmiş kararları ve reddedilen yolları |
| `agent-merkezi/calibration/kanit-kartlari/RAPOR.md` | Critic fazında (F2 sonrası) — bir referans component değerlendirilirken kanıt kartına bakılır |
| `agent-merkezi/calibration/feedback-madeni/DOGRULANMIS-KANITLAR.md` | HAT BAKIMINDA — koşum sırasında okunmaz; §3/§4 güncellenirken kanıt kaynağı (ham 401 olay hiç okunmaz) |

## 2. Omurga — fazlar

### Faz 0 — Tip tespiti
Kullanıcı tip adını verdiyse doğrudan o protokol (§3). Vermediyse hedef slotun İÇERİK GÖREVİYLE sınıflandır (dosya/component adı yalnız sinyaldir) ve tek satır kayda yaz: "slot X, görevi Y → tip Z". Dört tipe uymuyorsa serbest tasarım — omurga yine geçerli, tip bölümü atlanır.

### Faz 1 — Envanter & kimlik (koddan önce, ucuz)
- Proje kaynak haritası: config, konsept/ruh notu, caption/yorum analizi, mevcut iskelet, görsel varlıklar.
- Slotun sayfadaki görevi + komşu section'lar (tekrar-önleme: aynı damardan iki komşu section olmaz).
- Marka malzemesi çıkarımı KANITLI olmalı: caption/yorum/görselden gelen motif kullanılır; kanıtsız "marka imzası" İCAT EDİLMEZ (Arome dama-vitrin dersi).
- Reddedilen yol: bu projede/bu slotta daha önce ne reddedildi, neye benzememeli.
- Mobil kaderi baştan düşünülür (masaüstü fikri dar ekrana ezilmez; gerekirse yeniden sahneleme).
- Temsili medya sözleşmesi: adlar/roller sabit, içerik sonra değişir; yanlış ürün fotoğrafı uydurulmaz.

### Faz 2 — Konseptler (IRAKSA)
- Farklı nedensel damarları gösterecek kadar **az ve güçlü** alternatif üretilir; güçlü ortogonal konseptler sayı doldurmak için çoğaltılmaz. **Ortogonallik zorunlu:** konseptler yalnız renk/motif kostümüyle değil, şu eksenlerin en az birinde birbirinden ayrışır: bilgi topolojisi · odak yapısı · medya rolü · etkileşim sürücüsü · sahne grameri. Pratik karşılığı: **konseptler tipin FARKLI DAMARLARINDAN gelir** (§3 damar listeleri) — kullanıcı kuralı: "hepsi aynı türde değil, farklı temellerle kurulmuş öneriler".
- Her konsept: isim + metafor · görünen sahne/katmanlar · sürücü (neyi neden değiştirir; durunca/geri gidince kaderi) · bir sürpriz an · marka zorunluluk cümlesi (§0.5) · risk.
- **Kör perde (bootstrap kuralı — soğuk oturum için tek cümle):** ÜRETİCİ konsept fazında marka/içerik/asset + tip bölümünü görür ama örnek component kodlarını ve ret galerisini GÖRMEZ; kanıt kartı okuma ve ret/klon karşılaştırması, konseptler çıktıktan SONRA ayrı CRITIC gözünde çalışır (eşleşmede "yasak" demez, bu kez riski neyin giderdiğini sorar).

### Faz 3 — Tarayıcı kapısı (ucuz statik komp)
- Tek hafif HTML/route; mevcut veya temsili asset; production GSAP/React YOK — yalnız kompozisyon ve gerekli kareler. Token ekonomisi = preview'i ucuz tutmak, kanıtı atlamak değil.
- **Tipe göre preview sözleşmesi:** kategoriler/lezzetler → ana kompozisyon + hover/seçili ikinci kare · DTL → kelime-medya-boşluk ilişkisini gösteren ana kare (+ mobil kader ayrıysa mobil kare) · flex → TEK POSTER YETMEZ: hareketin YAŞAM SİSTEMİNİ gösteren kareler — anlatılı damarda başlangıç/zirve/final şeridi, loop/şerit/motif damarında sürücü + tipik iki an (yoksa kullanıcı hareketi değil bir karesini seçmiş olur).
- Riskli konseptte **stres karesi**: en aykırı oranlı gerçek asset veya uzun copy ile tek karşı-olgusal kare — placeholder'a özel güzellik erken ölsün.
- **Kullanıcı GÖRÜNTÜDEN seçer. Seçim olmadan spec/koda geçilmez.** Bu kapı yalnız kullanıcı açıkça atlatırsa geçilir ve istisna kayda girer (prose onayı görsel onay sayılmaz).

### Faz 4 — Seçim & revizyon
Kullanıcının seçimi + revizyon istekleri ÖNCE seçilen komp/spec'e işlenir; kod seçim kaydından doğrudan doğmaz.

### Faz 5 — Boşluksuz anlatı-spec (her durumda yazılır — tek agent olsa bile devir sözleşmesidir)
Yapı (north-star: bake&joy anlatıları; dil kanunu: `~/.claude/skills/component-designer/references/dil.md`):
`0 KİLİT LİSTESİ → 1 kimlik & ruh → 2 renk & tipografi → 3 statik iskelet → 4 tetik & sürücü → 5 geçişin karakteri → 6 eleman bazında davranış → 7 içerik → 8 YAPMA (önleyici notlar) → 9 ACCEPTANCE MANIFEST (read-only)`.
**Spec ölçeklenir:** basit kategori/lezzet işinde kompakt spec (ilgisiz bölümler tek satır "yok" olabilir); topoloji/motion riski yüksek işte tam spec. Ölçek ne olursa olsun UYGULAMA-KRİTİK kararlar eksiksizdir; boşluk avcısı yalnız uygulamayı durduracak veya tasarımı yoruma açacak soruları kapatır.

### Faz 6 — Çıkış (iki mod, aynı spec)
- **Aynı agent kodlar:** spec kendi uygulama sözleşmesidir.
- **Farklı coder:** spec + kısa **CODER BRIEF zarfı** (hedef dosya, çalıştırma sırası, dokunulmayacaklar) — zarf spec'in kararlarını KOPYALAMAZ, sadece işaret eder.
- Teknik zorunluluklar: `"use client"` gerektiğinde; pin/sticky wrapper'da `overflow: clip`; topoloji/grid-hücre değişimi varsa sonlu state tablosu KODDAN ÖNCE kağıtta (runtime yerleşim sezgisi yasak — bento dersi); reduced-motion (loader/ağır scrub'da zorunlu).

### Faz 7 — Doğrulama
`tsc --noEmit` + `npm run build` (teknik kapı) + ACCEPTANCE MANIFEST maddeleri (davranış sadakati — dev server üzerinde evaluate/screenshot). Ağır görsel QA her işte değil; piksel-hassas/zor-bug işinde (doğrulama ekonomisi dersi).

### Faz 8 — Kapanış & telemetri (hafif — kayıt yeri: proje `devir.md` + gerekiyorsa `agent-merkezi/calibration/canli-gelisim-gunlugu.md`; YENİ telemetri MD'si açılmaz)
- Seçim kaydı: sunulan konseptler + seçilen; kullanıcı seçmediklerine sebep verdiyse kaydet — VERMEDİYSE UYDURMA, kritikse tek dar soru sor.
- **Ret hangi kapıda geldi** notu (konsept öncesi / preview / spec / build sonrası / canlıda) — amaç reddi sıfırlamak değil, yanlışı en ucuz kapıda yakalamak.
- Beğenilen tasarım → ilham kartı + katalog beslemesi (`agent-merkezi/calibration/KAPANIS-VE-CANLI-GELISIM.md` O1-O4); genel ders → doğrudan ilgili kanoniğe (`agent-merkezi/zanaat/*`, `agent-merkezi/hatlar/*` veya `agent-merkezi/site-tools/*`); proje devir dosyası güncellenir.

## 3. Tip protokolleri

> Her tipte: **görev tanımı** (semantik iş) · **çekirdek** (değişmezler — az) · **damarlar** (gözlemlenmiş kuruluş mantıkları — liste AÇIK uçlu, yeni damar üretmek serbest ve makbul) · **yapma**. Sayı aralıkları GÖZLENEN ARALIKTIR, değişmez çekirdek değil (istisna: açıkça "kullanıcı formülü" denenler). Örnek işaretleri AYRI sinyallerdir, birbirinin kanıtı değil: ✅ kullanıcı-kabul kanıtı var · ◉ canlı-kalıcı kod (kabul kaydı bilinmiyor) · ◻ bilinmiyor/inceleme adayı. Ayrıntı: `agent-merkezi/calibration/kanit-kartlari/RAPOR.md`.

### 3.1 Öne Çıkan Kategoriler
- **Görev:** taksonomi + yön bulma — "hangi ürün ailesine gideceğim?" sorusunu hızla çözer.
- **Çekirdek:** kategori adı + temsil medyası + hedef bağlantı (`/menu#slug` sözleşmesi — menü sayfası anchor'larıyla teyitli) üçlüsü her kategoride var; 3-6 kategori (gözlenen aralık); aktif/hover durumu görsel olarak canlanır.
- **Damarlar:** film-rulosu penceresi (✅ bake&joy `FlexA` — spec'li) · hover-canlanan grid (◻ nadas 3-2 grid, ◻ bala interval-canlı) · sekmeli sahne + alt-kategori (◻ doğadankasap) · masaya saçılmış foto yelpazesi (◻ pazarbakery) · dev tipografik liste (◉ kelleci) · video-kart grid (◉ finestra).
- **Yapma:** ürün detayı/fiyat listelemek (o Lezzetler'in işi) · linksiz kategori · tüm kategorileri aynı anda eşit ağırlıkta bağırtmak.

### 3.2 Öne Çıkan Lezzetler
- **Görev:** somut ürün kanıtı + iştah — belirli ürünlerin adı, görseli, gerekirse detay/CTA kaderi.
- **Çekirdek:** GERÇEK ürün adları (uydurma yok); 3-8 ürün (gözlenen aralık); fiyat gösterilecekse kaderi net (₺0.00 asla); her ürün görseliyle temsil edilir.
- **Damarlar:** sabit-slot hover büyüme — reflow'suz (◉ lepain `FeaturedHighlights`) · hover-açılan bilgi kartı (◻ bala) · sonsuz medya karuseli (◻ doğadankasap video-loop) · liste + hover görsel-reveal (◻ union) · drag-physics karusel (◉ nevamanti Swiper) · katalog/sunum sahnesi (◉ kelleci).
- **Yapma:** kategori navigasyonuna dönüşmek · grid hizası bozukluğu (kullanıcı hassasiyeti: eşit-bant satırlar, line-clamp, sabit sütun) · menü sayfasını kopyalamak.

### 3.3 DoğalTazeLezzetli (üç-kelime marka imzası)
- **Görev:** marka vaadi / kimlik nefesi — katalog DEĞİL. Sayfanın nefes aldığı yer.
- **Çekirdek (kullanıcı formülü):** 3-5 anahtar kelime + 3-6 görsel + **bilinçli negatif alan**. Üç-kelime dil imzası: `doğal. + Y + lezzetli.` (Y brief'e göre: taze/geleneksel/katkısız/mayalı — restoran/gıda briefi; cafe tipinde farklı ton, bkz. lepain `NaturalFreshJoy`). Az eleman + bol boşluk bu tipin SEMANTİĞİdir, süs değil.
- **Damarlar:** z-sandviç katman kompozisyonu (✅ bake&joy — spec'li, çift-katman kopya deseni + scroll-pin) · scatter medya + kelime stagger reveal (✅ z-burger) · pinli kelime-tutma sahnesi (◻ saglik-kasabi WORD_HOLD) · foto-dolgu kelime / background-clip:text (✅ arome — kabul edilmiş set içinde) · sade kelime döngüsü (◻ union).
- **Yapma:** kullanıcı formülünün üstüne çıkarak kalabalıklaştırmak (7+ görsel, uzun paragraf) · boşluğu "boş kalmış" sanıp doldurmak · üç-kelime imzasını cafe dışı jenerik sloganla değiştirmek.

### 3.4 Flex Animasyon (atmosferik anlatı — en geniş dallanan tip)
- **Görev:** kullanıcı tepkisiyle ilerleyen sahne/duygu dönüşümü; tek ürün listesi değil. "Flex" adı layout tekniği EMRETMEZ — slot adıdır.
- **Çekirdek:** tutarlı sürücü/yaşam sistemi (scroll-pin progress / hover / imleç / tap / uyumlu loop) + okunur kimlik + marka kanıtından doğan motif. `başlangıç→zirve→final` faz grameri yalnız ANLATILI damarın çekirdeğidir; loop/şerit/3D-tipografi/motif damarlarında çekirdek, sürücünün ve sahnenin tutarlılığıdır.
- **Damarlar** (kullanıcının saydıkları + kod taraması): pinli sahne anlatısı — master timeline, duraklar, gezgin eleman (✅ bake&joy sabah ritüeli — spec'li · ✅ z-burger kafatası · ◉ nevamanti fork · ◉ finestra clip-path yazı-resim kesişimi) · kayan yan-medya + merkez reveal metin (◻ doğadankasap) · şerit/marquee bantları (◻ pazarbakery çift-yön · ✅ bake&joy `SeritAyrac` ailesi) · 3D-jest kartları (◉ lepain yirtik rotateY ailesi · ◉ kelleci fan-out scrub) · jest-tepkili yüzey (◻ bake&joy buğulu cam — rafta backup spec, SEÇİLMEMİŞ) · uyumlu medya loop kolajı · motif/süsleme dokusu · 3D dev tipografi.
- **Preview sözleşmesi (zorunlu):** anlatılı damarda başlangıç/zirve/final; loop/şerit/motif damarında sürücüyü ve iki karakteristik anı göster. Hareketli fikir için tek poster asla yeterli değildir.
- **Yapma:** yavaş + otonom + anlam değiştiren timer'ı ana sürücü yapmak · kanıtsız motif icadı · topoloji değişimini runtime'a bırakmak (state tablosu önce) · komşu section'la aynı damar.

## 4. Hat geneli YAPMA listesi (fiili retlerden — canlı, telemetriyle beslenir)
- Brief'e "şu componentin motorunu al" yazmak → klon çıkar (Arome, kullanıcı reddetti).
- Kanıtsız marka imzası icat edip görsel seçimden önce kilitlemek (Arome dama-vitrin reddi).
- Görsel kapıyı atlayıp doğrudan koda gitmek (yanlış fikir en pahalı kapıda ölür). Toplu "hareket katmanı / görsel yükseltme" turunun İÇİNDE yeni bir sahne kuruluyorsa da kapı geçerlidir: tur onayı sahne onayı değildir (Foton iş hattı boru+bidon sahnesi koddan sonra "çocukça" reddedildi; 3 konsept statik kareyle gösterilince ilk turda seçim geldi — Fable, 2026-12-12).
- Yavaş + otonom + anlam değiştiren timer'ı ana sürücü yapmak (motion-tepki reddi); uyumlu ambient loop ve kısa flick bu yasağa girmez.
- Aynı fikrin 4 kostümü — tek damardan konsept portföyü.
- *(Harici kalite baseline'ı — fiili ret değil, impeccable ban listesi + kullanıcı copy kuralları):* glassmorphism, gradient text, iconlu feature kartları, jenerik ajans copy'si ("eşsiz lezzet yolculuğu").
- Placeholder'a özel güzellik (gerçek içerikte dağılan kompozisyon).

---
*SON ANLAMLI GÜNCELLEME: 2026-07-12 — Fable taslağı + Sol feedback madenciliği/kanıt kartı denetimi; v1 kapandı.*
