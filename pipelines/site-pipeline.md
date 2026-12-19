# Site Üretim Hattı (v2)

> **TETİK** — Kullanıcı "site yapacağız" / yeni müşteri sitesi dediğinde, ekstra yönerge beklemeden bu dosyayı oku ve hattı **Aşama 1**'den başlat. Kullanıcı işletme karakterini söylemez — agent Aşama 6 sentezinde belirler.
> **KAPSAM** — Müşteri restoran/cafe/fırın sitesi üretimi, açılıştan yayına. Agent-bağımsız tek nüsha (hangi vendor/model olursa olsun tüm agent'lar aynı hattı koşar).
> **KANONİK** — Bu dosya. Zanaat kuralları `agent-merkezi/zanaat/`, component tasarımı `agent-merkezi/hatlar/component-design-hatti.md`, scrape reçeteleri `agent-merkezi/site-tools/scrape-receteleri.md`.
> **KÖK** — Bu dosyadaki çapraz yollar `~/Desktop/ccode projects/` kökündendir (`agent-merkezi/...`, `müşteri_siteleri/...`, `template site/...`, `component-havuzu/...`); `~/.claude/...` kullanıcı-kök skill yoludur. Proje-içi yollar (`medya/`, `agent-dosyalari/`, `menu_scrape/` ...) aktif projenin `müşteri_siteleri/<işletme>/` klasörü altındadır — cwd `web-projesi/` içinde olsa bile oraya göre çözülür; dosya bulunamıyorsa yolu tahminle değiştirme, kökten yeniden çöz.

**İşaretler:** 👁️ = kullanıcı (göz/el/karar) · 🤖 = agent. Pazarlık edilemez olan **kalite/ruh**: site generic AI-slop kalıplarına değil, özel-tasarım lüks marka ruhuna benzemeli.

---

## 0. Hat geneli kurallar (her aşamada geçerli)

1. **Hazırlık radarı.** Kullanıcı girdileri (medya, config.txt, afiş, IG json, menü kaynağı) farklı zamanlarda gelir. Her aşama başında "hangi girdiler mevcut?" kontrolü yap; eksiği VARSAYIMLA DOLDURMA — mevcutla ilerlenebiliyorsa ilerle, kritik eksikte tek dar soruyla iste.
2. **devir.md — en baştan, her prompttan sonra.** `agent-dosyalari/devir.md` Aşama 1'de doğar; HER prompt/iş sonunda güncellenir. Ölçüt: "bir sonraki mesajda limit bitecek ve projeye habersiz (ama genel MD'lere sahip) yeni bir agent gelecek" — o agent bu dosyadan tek bakışta devralabilmeli. Sabit başlıklar: **proje durumu** (ne bitti/ne bekliyor) · **son kararlar** (kilitli palet/font/kural) · **sıradaki adım** · **açık riskler/sorunlar**. Kısa ama EKSİKSİZ; tarihçe değil anlık fotoğraf. En üstte tek satırlık DURUM SATIRI zorunlu: `aşama: <aktif aşama/paket> · son kapı: <geçilen son kabul + kanıt yolu>` — aşama atlanmışsa burada görünür. İyi örnek (kalıp; içerik projeye göre):
   ```
   aşama: S4 (Sosyal+Yorumlar) · son kapı: S3 hero kullanıcı-kabul ("bu güzel oldu", slider 4sn)
   durum: S1-S3 bitti; S4 top-reels verisi hazır, thumbnail'ler medya/reels/ altında
   son kararlar: palet kilitli (kimlik.md §2) · hero'da metin gölgesi YOK (kullanıcı reddi)
   sıradaki adım: SosyalMedya grid'ini temiz yorum setiyle doldur
   açık risk: 3 reel'in thumbnail'i düşük çözünürlük — kullanıcıya soruldu, cevap bekliyor
   ```
3. **Seans hijyeni.** Section/aşama sınırında taze sohbet: devir.md'yi güncelle, sohbeti kapat, yenisi devir.md + kimlik.md okuyarak başlar. Limitin bitmesini BEKLEME — sınırda kesmek bedava, limitte kesmek rework. Geçici görseller (screenshot, deneme render) proje köküne GİRMEZ → scratchpad.
4. **Tekte yapmaya çalışma.** Kanıtlı gerçek: hepsini tek promptta yapmaya çalışınca en iyi agent bile bozuyor. Sabit parçalar pakete, componentler teke bölünür (aşağıda).
5. **Doğrulama ekonomisi.** Her değişikliği Playwright/screenshot ile DOĞRULAMA — kullanıcı canlı izliyor, feedback'i kendisi verir. Yeni component'in İLK kuruluşunda tek tur hızlı kontrol kabul; sonraki iterasyonlarda SIFIR (yap, bildir, geç); tek-property stil değişikliğinde tarayıcı doğrulaması SIFIR. İstisna: kullanıcı isterse · piksel-hassas kompozit iş (orada tercih `useTune` paneli) · zor/aralıklı bug kök-sebep avı. (Ölçülmüş israf: tek satırlık iş 34 araç çağrısı/11 playwright.)
6. **Çok-agent disiplini.** Çalışan dev server'ı öldürme (portu tespit et, onu kullan) · Edit'ten hemen önce dosyayı tekrar oku · çözülen GENEL ders anında kanonik yerine işlenir (zanaat/hat/araç README), proje-özel durum devir.md'ye. Detay: `agent-merkezi/zanaat/operasyon.md`.
7. **Soru sorarken** numaralı düz metin kullan (AskUserQuestion bu terminalde donuyor).
8. **Deneme bütçesi.** Aynı yaklaşım yeni log/network/DOM kanıtı üretmeden iki kez başarısız olduysa üçüncü varyasyonu körlemesine deneme: DUR, son sağlam ara-çıktıyı diske yaz, denenen yaklaşım + gözlenen hata + eksik kanıtı devir.md'ye kaydet ve kullanıcıya/critic'e dar rapor ver. Yeni kanıt hipotezi gerçekten değiştiriyorsa hedefli yeni deneme ayrı yaklaşımdır.

---

## Aşama 1 — Proje açılışı 🤖

Kullanıcı "siteye başlıyoruz" deyince tek harekette:

1. `ccode projects/müşteri_siteleri/<işletme>/` altında klasör iskeleti:
```
<işletme>/
├── web-projesi/        ← template-site kopyası (aşağıda)
├── medya/              ← 👁️ kullanıcının indirdiği medyalar; grup klasörleri: logo/ hero/ karsilama/ kategori/ dogaltazelezzetli/ ...
│                          (klasör adı = hedef parça/component; eşlemeyi kullanıcı klasörlerken yapar)
├── config/             ← 👁️ config.txt · ham yorum verisi · 🤖 temizlenmiş yorum verisi · ig-scrape json
├── menu_scrape/        ← menü verileri: kategori-ürün-açıklama-fiyat + görseller
└── agent-dosyalari/    ← devir.md · kimlik.md · caption-analiz · anlatılar/spec'ler · diğer MD'ler
```
2. **Template kopyala:** `template site/template-web/` → `web-projesi/` (`node_modules`, `.next`, `.git` HARİÇ — sonra `npm install`). Template'e yazma YOK; template bakımı ayrı, kullanıcının açacağı bir session'ın işidir (agent kendi kafasına template'i güncellemez — kullanıcı kararı 2026-07-13).
3. **devir.md'yi doğur** (4 sabit başlıkla) ve ilk satırları yaz.

**Çıktı:** iskelet + boş defterler; kullanıcı malzeme hazırlamaya başlar.

---

## Aşama 2-6 — Malzeme dönemi (👁️ hazırlar, 🤖 üç işi yapar)

Kullanıcının hazırlıkları (sıra esnek, radar kuralı geçerli):

| Aşama | Kullanıcı hazırlar | Nereye | Kapı etkisi |
|---|---|---|---|
| 2 | logo + hero + hakkımızda medyaları | `medya/logo` `medya/hero` `medya/hakkimizda` | Logo S2'yi, hero S3'ü, hakkımızda medyası S6'yı bloklar. Kimlik için bunlardan veya Aşama 3'ten en az bir doğrulanmış görsel kaynak gerekir. |
| 3 | işletmenin afiş/canva paylaşımı (varsa; yoksa başka kaynak) | `medya/afis` | Tek başına opsiyonel; yoksa logo/marka görseli gibi başka doğrulanmış görsel kaynak kullanılır. |
| 4 | ig-scrape JSON (Apify) | `config/` | Kimlik için bloklayıcı; işletmenin IG'si yoksa kullanıcıdan eşdeğer marka metni/caption kaynağı istenir. |
| 5 | config.txt: adres · iletişim · sipariş linkleri (YS/Getir...) · Google Maps (embed/yorum) · menü linki (QR) | `config/` | Kimlik sentezini değil, S1/S4/S6 ve yayın öncesi veri tamamlığını bloklar; eksik alan uydurulmaz. |
| 6 | menü kaynağı işareti (QR linki / platform adı) | `menu_scrape/` girdisi | Ürün dünyası kanıtı ve S5 için bloklayıcı; kaynak açılamıyorsa playbook bütçesiyle raporlanır. |

**Kimlik Sentezi minimum-ready kapısı:** kilitli `kimlik.md` için (1) caption/marka metni, (2) en az bir doğrulanmış görsel kimlik kaynağı ve (3) ürün dünyasını gösteren menü/katalog birlikte bulunur. Bunlardan biri yoksa sentez TASLAK bile kilitlenmez; eksik kullanıcıya tek dar soruyla istenir. `config.txt`, yorumlar veya parça-özel medya eksikliği kimliği bloklamaz, yalnız bağlı S-paketini `bekliyor` yapar.

**Agent'ın bu dönemdeki üç işi:**

- **🤖 İş A — IG analizi** (aşama 4 girdisi gelince): (1) **caption analizi** → sitenin ruh/konsept/tema hammaddesi + metin üretim datası + component tasarımına girdi; (2) **top reels**: en çok izlenen ~10-15 video (viewCount sıralı, caption bağlantılı; sayı kota değil — veri/yerleşime göre esner) → açıklamaları + thumbnail'leriyle çekilir (SosyalMedya section'ının doğrudan verisi). Medya indirme kuralları: caption-isimli flat klasör, taze iken indir, özel karakter kullanım anında dönüştürülür (bellek `instagram-apify-icerik-akisi`). Hacimli caption/yorum setinde optik-referans aracı düşün (`agent-merkezi/site-tools/optik-referans.py`).
- **🤖 İş B — menü scrape** (aşama 6): QR menü ve/veya platformlardan (YS/Getir/Trendyol Go/Simpra/FineDine...) kategori-ürün-açıklama-fiyat-görsel eşleşmeleri KORUNARAK, tam çözünürlükte. İlk seferde genelde tutmaz ama her projede başarıldı — **önce `agent-merkezi/site-tools/menu-scrape-playbook.md` oku** (kaynak sırası + platform karar ağacı + dedup + kabul kapısı); platform teknik reçeteleri: `agent-merkezi/site-tools/scrape-receteleri.md`. Ara-çıktı HAM olarak diske (`menu_scrape/ham/`) — limit ortasında ölüm olursa temiz devir. Bot korumasını kullanıcı geçer. Ayrıca **yorum verisi temizliği**: `config/`teki ham yorumlardan seçilmiş/temiz set — ham veri KORUNUR, ayrı temiz set üretilir; isim/puan/yorum anlamı uydurulmaz.
- **🤖 İş C — asset normalizasyonu** (medya geldikçe): build'e girmeden transparanlık/checkerboard + boyut kontrolü. HAZIR ARAÇ: `agent-merkezi/site-tools/normalize-media.py` — önce dry-run + önizlemeyi GÖZLE doğrula, sonra `--apply`. Kör normalize yok; "build-ready" = teknik temiz, estetik-final değil.

---

## Aşama 6-sonu — KİMLİK SENTEZİ 🤖 (hattın kalbi)

Minimum-ready kapısı geçince agent siteyi taşıyacak kimliği SENTEZLER ve tek kanonik dosyaya yazar: **`agent-dosyalari/kimlik.md`**. Sonraki HER inşa promptu önce bunu okur — ayrı promptlarda koşan işlerin tutarlılık taşıyıcısı budur. Kapı dışındaki eksik girdiler ilgili S-paketinde `bekliyor` kalır; kimlikte varsayımla tamamlanmaz.

**Sentez sırası (girdiden karara):**
1. **Karakter:** caption tonu + afiş dili + ürün dünyasından işletme karakteri (sade/atmosferik/oyunbaz/lüks...) — kullanıcı söylemez, agent kararlaştırır. Estetik yön çekirdeği: sade/sakin/lüks → **Calm** (bol boşluk, yumuşak kontrast) · atmosferik/oyunbaz/dramatik → **Default** (premium, stile saplanmadan) · app/dashboard → **Editorial** (kısıtlı renk, sıkı grid). Taste skill'i olan agent bu kararla skill'i ateşler; olmayan agent'ta bu satır çekirdek karardır — skill icat etme/arama, devam et.
2. **Renk paleti — eşleştirme kuralı olarak:** afişten/logodan çıkan palet sadece hex değil ROL/ÇİFT olarak kilitlenir (örn. "kırmızı zemin→sarı yazı, sarı zemin→kırmızı yazı") → `globals.css` token'ları (`--primary/--accent/--light/--ink/--muted`) + gerekiyorsa `.pair-*` utility çifti. Section'lar DOĞRU renkle doğar; sonradan recolor turu yasak. (Varsa impeccable colorize burada; yoksa çekirdek: WCAG kontrast + eşleştirme kuralına sadakat yeterli.)
3. **Tipografi:** display + sans seçimi, `latin-ext` ŞART → `layout.tsx` 2 satır + token. (Varsa impeccable typeset burada; yoksa çekirdek: boyut hiyerarşisi + 65-75ch satır uzunluğu + `agent-merkezi/zanaat/frontend-tipografi.md`.)
4. **Metin dili:** caption'lardan markanın konuşma tonu; italic-vurgu formülü ve `doğal. + Y + lezzetli.` imzasının Y'si buradan.
5. **Animasyon/efekt karakteri:** yoğunluk (0-max), easing ailesi, imza motif adayları — `~/.claude/skills/animation/SKILLS.md` birincil (erişilemiyorsa çekirdek: ease-out-quart/quint/expo ailesi; içerik/reveal varsayılanında linear/bounce yok — sürekli dekoratif loop/marquee linear olabilir, kimlik destekliyorsa kısa mikro-vurguda kontrollü overshoot serbest; yavaş+otonom+anlam değiştiren timer yasak; komşu section'la aynı animasyon tekrarlanmaz); motif KANITLI olmalı (caption/görsel/afişten), icat edilmez.
6. **Reddedilenler:** kullanıcının bu projede şimdiden reddettikleri + karaktere aykırı düşecek yönler.

**Çıktı — `kimlik.md` şablonu (başlıklar sabit; her karar satırı ETİKETLİ, etiketsiz karar geçersizdir):**

```md
# Kimlik — <işletme>          durum: TASLAK → KİLİTLİ (kullanıcı özeti onaylayınca)
## 1 Karakter    <karar> — [KANIT: hangi caption/afiş]
## 2 Palet       token'lar + eşleştirme kuralları ("<zemin>→<yazı>") — her satır [KANIT: ...] veya [ÇIKARIM: ...]
## 3 Tipografi   display=<font> · sans=<font> (latin-ext) — [ÇIKARIM: neden]
## 4 Metin dili  ton tarifi + 1-2 örnek cümle — [KANIT: caption alıntısı]
## 5 Animasyon   yoğunluk · easing ailesi · motif adayları — karar başına [KANIT: ...] veya [ÇIKARIM: ...]
## 6 Reddedilenler  <madde listesi> — [KULLANICI-KİLİDİ]
```

Etiketler: **[KANIT]** = girdide gösterilebilir (caption/afiş/menü işaret edilir) · **[ÇIKARIM]** = agent yorumu, itiraza açık · **[KULLANICI-KİLİDİ]** = kullanıcının fiilen söylediği/reddettiği. Kullanıcıya sunulan kısa özette [ÇIKARIM]'lar ayrıca işaretlenir — itiraz burada düzelir, inşada değil. [ÇIKARIM] sonraki promptlarda [KANIT] gibi aktarılmaz.

---

## Aşama 6+ — Sabit parçaların inşası 🤖 (karaktere büründürme)

Template zaten tam iskelet (10 sabit parça + sayfalar + config.ts + CSS token'ları — anatomi: `agent-merkezi/docs/sabit-parcalar-analiz.md`). Bu iş **sıfırdan yazım DEĞİL, karaktere büründürme**: token'lar + config doldurma + kimlik.md'ye göre ölçülü reskin. İskelet/kompozisyon/component seti KORUNUR — "uyarla" = mevcudu OKU, minimal değiştir (Arome dersi: template açılmadan mimari uydurma = fiyasko; önce `lib/config.ts` şeması + `app/page.tsx` kompozisyonu + `grep "CONFIG\."` ile kim-neyi-okuyor haritası).

**Paketlere böl — tekte değil (her paket ayrı prompt/iş sınırı, sonunda devir.md güncellenir):**

| Paket | İçerik | Not |
|---|---|---|
| S1 | globals.css token'ları + layout font + config.ts TAM doldurma | kimlik.md + config.txt + temiz yorumlar + top-reels verisiyle; `as const` literal-tip tuzağına dikkat |
| S2 | Navbar + Footer + AraYazi | üçü de config-ağırlıklı. Navbar: GERÇEK logo asset'i kullan, logoyu fontla yeniden YAZMA; şeffaf/opak durumların kontrast kaderi belirlenir (büyük-logo→yuva küçülmesi bir damardır, zorunluluk değil). AraYazi kalıbı SABİT: kısa bant + caption analizinden TEK marka cümlesi — paragraf/rehber section'una dönüşmez. Footer: template anatomisi + config, yeni genel kural icat etme |
| S3 | Hero | YALNIZ `medya/hero`'ya atanmış gerçek görsellerden — agent havuz dışından asset üretmez/çekmez; giriş timeline'ı kimlik yoğunluğuna göre; 4sn slider yerleşik istisna (uyumlu döngü) |
| S4 | SosyalMedya + MusteriYorumlari | top-reels videoları/thumbnail'leri (viewCount sıralı, caption bağlantılı) + temiz yorum seti (uydurma yok); başlık formülleri korunur ("Bizi _takip edin_", "Misafirlerimizin _Deneyimleri_") |
| S5 | Menü sayfası | aşağıdaki SABİT kural + nüans alanları |
| S6 | Hakkımızda + İletişim sayfaları | medya/hakkimizda + config harita/iletişim. İletişim template'teki AYRI route'tur (anasayfa section'una çevrilmesi reddedildi); bilgiler config'ten, eksikse VARSAYILMAZ. Hakkımızda: template anatomisi + kimlik reskin'i, yeni genel formül icat etme |

*(Karşılama S-paketi DEĞİL — 8+ component sırasındadır; kullanıcı ayrımı 2026-07-13.)*

**Menü sayfası — SABİT kural (kullanıcı, kalıcı):**
1. **Tek görünür kategori** — sekme = içerik anahtarı; kategoriler yığılmaz; URL hash→sekme eşlemesi (`/menu#tatlilar` doğru sekmeyi açar).
2. **Panel-kart:** ürün alanı, arkaplandan FARKLI renkte büyük kutu-kart içinde, köşeler yumuşak.
3. **Sekmeler yatayda ortalı** (sticky olabilir).
4. **Kategori geçişi yön-hassas TAM kayma** (indeks büyükse sola çıkar/sağdan girer; fade değil).

**Serbest nüans alanları** (projeden projeye farklılaşır): renk · köşe/doku · sekme stili · kart iç düzeni. Referans uygulamalar: bake&joy `MenuIcerik.tsx` · z-burger · ızgara-sefası. Veri: `menu_scrape/` (eşleşmeler bozulmadan).

**Kanıtlı genel kurallar** (kaynak: `agent-merkezi/calibration/feedback-madeni/SABIT-PARCA-KANITLARI.md` — hat bakımında oradan güncellenir):
- Sabit iskeletin answer-key'i **template + başarılı bitmiş siteler**dir; deneysel component havuzu değil.
- Template iskeletinden başka site icat etmek fiilen reddedildi (örn. iletişimi ayrı sayfadan anasayfa section'una çevirme) — anatomi korunur, karaktere büründürülür.
- Uygulama parça-parça prompt sınırlarında ilerler, her parça sonunda dar kontrol — tek toplu yeniden yazım kaliteyi düşürür (kullanıcı kanıtlı).

---

## Aşama 7 — Component medyaları 👁️

Kullanıcı kalan componentler için medyaları toplar ve `medya/` altında grup klasörlerine koyar (klasör adı = hedef component). Agent'lık iş yok; radar kuralı: medya gelmeden component adımı açılacaksa **temsili görsel** kullanılır (boş placeholder'dan iyi; adlar/roller sabit, içerik sonra değişir — yanlış ürün fotoğrafı uydurulmaz).

---

## Aşama 8+ — Componentler: tek tek, sağlam 🤖👁️

Kalan componentler **her biri ayrı adım/prompt** olarak yapılır. Sıra (* kesin · ? brief'e göre):

`karşılama*` → `öne çıkan kategoriler*` → `öne çıkan lezzetler?` → `şerit?` → `film rulosu?` → `doğaltazelezzetli*` → `flex animasyon*`

**Her component için dört yol — seçim kullanıcıda, agent kendi kafasına havuzdan/webden çekmez:**
1. **Klasik tasarlatmak** — kalıplaşmış yapı uygulanır (net klasikler: karşılama iki-sütun formülü · DTL asimetrik 3 görsel+3 kelime; klasik adayları: şerit=SeritAyrac ailesi, film rulosu=FlexA penceresi; **kategoriler/lezzetler için KLASİK YOK** — bu iki tipte klasik seçilemez, kalan üç yoldan gidilir — `agent-merkezi/docs/sabit-parcalar-analiz.md` §2).
2. **Kullanıcı betimlemesiyle** — kullanıcının tarifi spec'e çevrilir, tasarım kararları tarife sadık.
3. **Component havuzundan** — kullanıcı hangi component'i söylerse (`component-havuzu/`).
4. **Component-design-hattı** — özgün tasarım: `agent-merkezi/hatlar/component-design-hatti.md` Faz 0'dan (tip protokolleri, damar çeşitliliği, tarayıcı kapısı, spec).

**Her adımda geçerli:**
- Önce `kimlik.md` + devir.md oku; komşu section'la aynı damar/aynı animasyon kombinasyonu olmaz (tekrar-önleme: `~/.claude/skills/animation/SKILLS.md`).
- **Referans = prensip, kopya değil:** hangi yol seçilirse seçilsin "şu component'in motorunu al" brief'i YAZILMAZ; teknik anlaşılır, kompozisyon sıfırdan (detay: `agent-merkezi/zanaat/tasarim.md`).
- **Konumlama/kompozit işte tuning paneli** (`component-havuzu/components/dev/useTune.tsx`): kullanıcı konum/boyut düzeltmesi istediğinde YA DA 2. ardışık "bi tık" nudge'ında paneli SORMADAN kur, `?tune` linkini ver; değerler CSS var fallback'lerine gömülür, mobil literal kalır.
- **Tasarım↔kodlama iş bölümü** (bake&joy kalıbı, 4/4): **designer-agent** tasarlar → anlatı-spec + CODER BRIEF → **coder-agent** kodlar (roller vendor'a bağlı değil; hangi agent hangi rolde, kullanıcı/oturum belirler). Designer "coder uğraşmasın" diye ameleliği kendisi YAPMAZ. CODER BRIEF'e ev standardı gömülür (`agent-merkezi/zanaat/frontend-uygulama.md` işaret edilir). Tek-agent modda spec yine yazılır (component-design-hatti F5 — devir sözleşmesi).
- Uzun-koşulu iş (scrape vb.) ara-çıktısını DOSYAYA yazar.
- Section bitti → devir.md satırı + (kullanılmadıysa) yedek konseptler HAVUZA-EKLE paketiyle ayrılır.

---

## Aşama 9 — Bütünsel entegrasyon 🤖

Parçalar tek tek değil BÜTÜN olarak: section geçişleri/spacing/ritim/tema sayfa boyunca tutarlı mı · responsive bütün olarak sağlam mı · link taraması (tüm `href`/`Link`/`router.push`; placeholder `#`, eski `/menu#slug` anchor'ları — menü sekme hash'leriyle teyit) · teknik tarama (`"use client"` eksikleri, pin/sticky'de `overflow:clip`, reduced-motion) · `tsc --noEmit` + `npm run build`.

**İşlem akışı olan sitede (mağaza/teklif/form) durum ekranları GERÇEK veriyle görülmeden aşama kapanmaz.** "Tip denetiminden geçti" bir ekranın çalıştığının kanıtı değildir. Yerel merkezde test verisi üret (temsili IBAN ile havale aç → test siparişi; varyant stoğunu geçici 0'la → sonra geri al) ve şunları ekranda gör: sipariş sonrası takip sayfası · sepetin boşalması · stoksuz varyant + "haber ver" (boş gönderim hatası + başarı) · boş sepet / 404 / hata. Ayrıca ilk ekranı **667px boylu telefonda** ölç: başlık katlamanın üstünde mi (375×812'ye bakıp geçme). *(Kanıt — Foton, 2026-12-10: "frontend bitti" denmişti; gerçek akışta havale/kapıda ödemede sepetin hiç boşalmadığı, takip geçmişinde ham olay kodu (`havale_bekleniyor`) çıktığı ve telefonda hero başlığının 667px'te katlamanın altında kaldığı bulundu. Üçü de tip denetiminden ve 812px ekran görüntüsünden geçmişti. — Claude)*

---

## Aşama 10 — Son QA 👁️ + kapanış

Kullanıcı gözüyle: **squint testi** (bulanıkken hiyerarşi okunuyor mu) · **ruh testi** (işletmenin karakteri mi, generic mi) · **premium testi** (banlar: glassmorphism, gradient text, side-stripe border, AI-slop kalıpları — varsa impeccable audit ile, yoksa bu liste çekirdektir). Düzeltme çıkarsa ilgili aşamaya dön (sınırlı tur; takılırsa dur, sade raporla).

**Kapanış (🤖):** devir.md final durumu · çözülen genel dersler DOĞRUDAN ilgili kanonik dosyaya (zanaat/hat/araç reçetesi — ayrı ders dosyası açılmaz; gerçekten evsiz çapraz ders istisna) · proje-üstü kalıcı karar → bellek · kullanılmayan iyi konseptler → havuz aktarım paketi. *(Template'e geri işleme YOK — o ayrı, kullanıcının açacağı bakım session'ının işi.)*

---

## Aşama 11 — Yayınla (GitHub + Vercel) 🤖

Tek akış, doğaçlama yok:
1. **Ayıkla:** repoya yalnız kullanılan dosyalar — `node_modules`, kullanılmayan medya, agent MD'leri dışarıda; `.gitignore` (`node_modules/`, `.next/`, `.env*`).
2. **Build provası:** push'tan ÖNCE lokal `npm run build` geçmeli (klasikler: `as const` literal-tip, eksik `"use client"`, TS strict).
3. **Repo + push:** `git init` → commit → `gh repo create <isim> --source . --push` (public/private kullanıcıya sor). `gh auth status` yoksa önce kullanıcıya `gh auth login` yaptır; token'la elle repo kurma YOK.
4. **Vercel:** import + deploy; build logu + ilk deploy gözle.

**GÜVENLİK — pazarlıksız:** Token/PAT asla sohbete/komuta/dosyaya düz metin girmez. Sohbete yapıştırılmış token YANMIŞTIR → kullanıcıya revoke ettir, `gh auth login`'e yönlendir.

**Çıktı:** GitHub repo + canlı Vercel linki.
