# Zanaat — Tasarım İlkeleri (agent-ortak)

> **TETİK** — Herhangi bir tasarım/brief işinde bir kaynak component "incele/referans al" diye işaret edildiğinde, brief'e tek satır yazmadan önce buradaki karantina kuralı uygulanır.
> **KANONİK** — Bu dosya (kaynak ders: aromeankara FlexAnimasyon klon fiyaskosu, 2026-07-08). Component tasarım süreci: `hatlar/component-design-hatti.md`.

## Referans = prensip, KOPYA değil

**Sürtünme kanıtı:** Kullanıcı "şu component'leri incele/referans al" dedi; brief'e "o component'in MOTORUNU tekrar kullan" yazıldı; coder haklı olarak birebir klonladı; kullanıcı reddetti ("kopyala demedim, mantığını anla dedim"). Alt satırdaki "varyasyon şart" notu ana talimatı ezmedi — coder ana fiili uygular.

**Kurallar:**
1. **Teknikler serbest, kompozisyon özgün.** Kayma / mask reveal / scrub / flip / scatter / marquee gibi primitifleri KULLANMAK serbest; ama bunlar çaprazlanıp mevcut hiçbir dosyaya benzemeyen YENİ bir kompozisyon kurulur. Primitifi SEÇ + ÇAPRAZLA — İCAT etme ama KLONLAMA da etme.
2. **Brief'te "şu component'in motorunu al" YAZMA.** Mekaniği (pin-progress matematiği, dalga formülü, reveal sırası) kendi kelimelerinle sıfırdan tarif et. Referansın iç parçalarını (fonksiyon adları, faz haritası) tek tek listelemek de kopyayı davet eder.
3. **Referans geçeceksen tek cümleyle kilitle:** "SADECE prensibi anlamak için incele — yapı/isimlendirme/kompozisyon/kod KOPYALAMA; kopyalanmış kod = ret."
4. **Konsept kimlikten doğsun.** En sağlam özgünlük kaynağı markanın kendi malzemesi (caption/görsel/ürün) ve kullanıcının onayladığı yön — içerik→mekanik yönü kopyayı imkânsızlaştırır.
5. **Coder'a net sınır:** "başka dosyadan kopyalanmış iskelet = ret" + amatör-önleyici YAPMA listesi.

**Genelleme:** Yalnız animasyon değil — her "X'i referans al" briefinde geçerli. Referans ANLAMAK içindir, çoğaltmak için değil.

## Ev imza dili — tipografi & dilbilgisi (projeler boyu tutarlı, koşulsuz)

1. **İtalic-renk-vurgulu cümle formülü:** `"X _Y_"` — düz metin + italic + accent renkli vurgu kelimesi. Örn: "Misafirlerimizin _Deneyimleri_", "Taze Et, _Doğru Kesim_", "Misafirlerimiz _ne diyor?_".
2. **Spaced-caps mikro üst etiket + dev başlık ikilisi YASAK:** `text-[10-12px] tracking-[0.2-0.5em] uppercase` eyebrow, özellikle nokta ayraçlarıyla kullanıldığında jenerik AI/ajans şablonu olarak okunuyor. Marka gerçekten bu tipografiyi basılı kimliğinde kullanmıyorsa başlığın üstüne dekoratif etiket ekleme. (Codex, 2026-07-31; Epster afiş benchmark kullanıcı reddi.)
3. **Review başlık formülü:** `Misafirler... + italic-vurgu kelime` — cümle varyasyon, dilbilgisi sabit.
4. **Footer `→` ok karakteri:** yönlendirme dili (statik veya hover-slide).
5. **Yemek/restoran briefi ek imzası:** `doğal. + Y + lezzetli.` üç-kelime merkez kompozisyonu — Y brief'e göre (taze/geleneksel/katkısız/mayalı); cafe tipinde ton farklılaşır.
6. **Copy kalitesi:** jenerik ajans dili yasak ("eşsiz lezzet yolculuğu" sınıfı); metin caption analizindeki marka tonundan üretilir.
7. **Dekoratif scroll kromu YASAK:** `05 · BİRLİKTE` benzeri numaralı faz sayaçları ve altta ilerlemeyi gösteren ince çizgiler, gerçek navigasyon/görev taşımıyorsa tasarıma eklenmez. Scroll'un kendisi yeterli kanıttır; sahneyi uygulama arayüzü gibi etiketlemek AI belirtisidir. (Codex, 2026-07-31; Epster afiş benchmark kullanıcı reddi.)

## Şablondan İSKELET alınır, COPY alınmaz

**Belirti:** Bir sayfa "şablondaki gibi klasik olsun" diye şablondan port edilirken, şablonun
yerleşimiyle birlikte **placeholder metni** de taşınır. En sık kurban başlık:
"İletişim — adres, saat, telefon ve harita." · "Menü — kahvaltı, tatlı, içecek." Yani sayfanın
İÇİNDEKİLERİNİ sayan başlık. Bu bir marka sesi değil, şablon yazarının yer tutucusudur;
kullanıcı bunu her projede reddediyor ve agent her yeni sayfada aynı yere düşüyor.

**Kök sebep:** "Şablondan al" komutu tek bir şey sanılıyor. Oysa şablon iki katman taşır:
**yapı** (grid, sıra, bileşen anatomisi — ALINIR) ve **içerik** (başlık, alt metin, etiket
adları — ALINMAZ). İçerik kimlikten gelir.

**Kural:** Şablondan port edilen her sayfada, koda geçmeden önce metin alanları tek tek
işaretlenir ve kimliğin metin dilinden yeniden yazılır. Bir başlık şu testi geçemiyorsa
placeholder'dır: *"marka adını sildiğimde bu cümle hâlâ bu işletmeyi mi anlatıyor, yoksa
herhangi bir iletişim sayfasını mı?"*

**Yan kural:** Şablonun **yasaklı teknikleri** de aynı şekilde ayıklanır (glassmorphism/
`backdrop-filter` hapları, gradient text, ikonlu feature kartları) — yapıyı alırken
görsel yasak listesi askıya alınmaz.

(epster.co iletişim sayfası, 2026-07-28 — kullanıcı: "neden hep aynı şekilde koyuyorsun
ısrarla, her seferinde düzelttirmeme rağmen". İlgili: `referans-kopya-degil` dersi.)

### Nokta ayraçlı kelime dizisi = şablonun sesi

`SICAK · SOĞUK · PROTEİNLİ · EKSTRALAR` gibi küçük-büyük-harf, geniş-tracking, nokta
ayraçlı etiket şeridi her sitede aynı göründüğü için "yapay zekâ çıktısı" olarak okunuyor
(kullanıcı bu kelimelerle işaretledi). Aynı bilgiyi markanın **kendi** tipografik imzasıyla
söyle: epster.co'da logonun geniş-basık harfi (`scaleX 1.22 / scaleY 0.86`) ekranı aşan,
alt kenardan kesilen, scroll'la yatay kayan bir banda dönüştü — kesiklik kimliğin kolaj
dilini tipografiye taşıyor, bilgi ise kaydırdıkça açılıyor.

Test: **bu şeridi başka bir markanın sitesine yapıştırsam fark eder miydi?** Ediyorsa
şablonun sesidir, markanın değil.

### "Hakkımızda" sayfasında şablonun dört refleksi

Kurumu anlatan sayfa yazarken el kendiliğinden şu dördüne gidiyor; dördü de şablonun
sesi, kurumun değil:

- **Üst üste binen avatar yığını** (`-space-x-*`) — SaaS açılış sayfası klişesi. Ekipten
  bahsetmenin yolu yüzleri üst üste bindirmek değil; kim ne yapıyor yazmak.
- **Sayı bandı** (yıl · kişi · şube · dakika). Rakamlar değerli, kendi başlarına
  dizildikleri an değersiz. Her rakamı **cevapladığı sorunun yanına** koy.
- **Numaralı ilke listesi** (01/02/03). Numara sıra bildirmesi gereken yerde anlamlı;
  ilkelerde yalnızca dolgu.
- **"Nasıl başladı?" nostalji paragrafları.** Ziyaretçi hangi yıl açıldığını merak
  ettiği için değil, **karar vermek için** o sayfada.

Yerine geçen çerçeve: sayfayı hikâye değil **karar** olarak kur — kriter koy, karşılığını
göster, itirazı karşıla, çağır. İkna edicilik iddiadan değil doğrulanabilirlikten gelir;
regülasyonlu nişte zaten iddia yasak, ve "kaç kişi, hangi cihaz, kaç dakika, kim sorumlu,
belge nerede" cevapları "en iyisiyiz"den daha inandırıcı. En güçlü blok genellikle
**ne YAPMADIĞINI** söyleyen bloktur: rakip onu kopyalayamaz.

(dişçi template'i hakkımızda, 2026-08-26 — kullanıcı: "bariz yapay zeka izi
elementleri-motifleri kaldır, hikayemiz tarzı romantik değil". Aynı uyarının ikinci
gelişi; ilki ana sayfa tasarım turundaydı.)

**Görsel yerleşiminde bölüm bütünlüğü:** görseli metnin arasına sokmak (satır içine, cevabın
altına, gruplanmış alt bloklara) her seferinde aynı sonucu veriyor — satırın bir yarısı boş
kalıyor ya da bölüm parçalanmış görünüyor. Kural: **bir bölümün tamamı bir yanda, görseli
karşı yanda.** Taraf bölümden bölüme dönüşür; araya giren tam genişlik bölüm ritmi keser ve
zigzag'in tekdüzeleşmesini engeller. Metin uzunsa görsel `sticky`, kısaysa taban yükseklik —
iki blok her koşulda hizalı kalır.

## Yoğunluk, elemanları büyütmek değildir

**Sürtünme kanıtı:** Dişçi rehber sayfası daha "dolu" istendiğinde featured kart, başlık ve
satır görselleri büyütüldü; sayfa blog dizini olmaktan çıkıp az içerikli bir vitrine döndü.
Kullanıcı bunu "çok büyükler" ve "düzgün bir rehber bloglar sayfası" diye reddetti.

**Kural:** Dolu görünüm; viewport başına daha fazla **anlamlı içerik**, dengeli fotoğraf/metin
oranı ve düzenli tekrar demektir. Aynı az içeriği `text-6xl`, 500px görsel ve geniş boşlukla
yaymak yoğunluk değil ölçek şişirmesidir.

Blog/dizin sayfasının güvenli anatomisi:

- kısa sayfa girişi + gerçek konu bağlantıları;
- bir adet orta ölçekli öne çıkan yazı (`~240–300px` görsel yüksekliği);
- arşiv yeterince kalabalıksa geniş masaüstünde üç sütun, tablette iki, mobilde tek sütun;
  kart sayısı tam satır oluşturur (ör. featured + 9 kart = 3×3), sonda yalnız kart bırakılmaz;
- üç sütunlu arşiv kartında başlık yaklaşık `20–24px`, gövde metni `14–16px`;
  meta içerikten bir kademe geride kalır ama okunabilirliğini kaybetmez;
- CTA sayfanın ana içeriğinden büyük olmaz; liste sayfasında yasal not için ayrı boş şerit açılmaz.

Varyantlar bu anatomiyi bozarak değil yüzey, tipografi, köşe, ayraç ve hareket diliyle
ayrışır. Klinik varyant kart/pill kullanabilir; editoryal varyant serif başlık ve ince ayraç
kullanabilir. Fotoğraf yoğunluğu ikisinde de korunur. Stitch veya başka bir üretim aracı ekranı
onaylandıysa ekran **ölçü kaynağıdır**: kodlamada section sırası, grid oranı, başlık ölçeği,
görsel yüksekliği ve boşluk ritmi önce ona yaklaştırılır; entegrasyon değişikliği küçük tutulur.
Derleme başarısı bu görsel kabulün yerine geçmez. (Codex, 2026-10-05; dişçi V2/V3 rehber.)

## Kontrast tablosu metinle BİTMİYOR — iki kör nokta

Palet kurarken her token için "metin/zemin kaç:1" ölçmek doğal refleks ve yetersiz.
Tablonun her satırı metin/zemin çiftiyse **iki tür ihlal tablonun kör noktasında kalır**
ve `tsc`, `build`, otomatik a11y taraması hiçbiri görmez:

**1 · Fotoğrafın üstündeki metin.** Marka rengi koyu zemine karşı ölçülür, sonra
fotoğrafın üstüne konur — ama fotoğrafın altındaki piksel bilinmez. Karenin açık bir
bölgesine denk gelen küçük punto sessizce eşiğin altına düşer (Ada'da ölçülen: 3.01:1,
AA eşiği 4.5). **Kural: fotoğraf üstündeki metnin kontrast tabanı PERDEYLE kurulur,
renkle değil.** Perde metnin oturduğu bantta yeterince kalın olmalı; metin de renkli
değil beyaz. Renkle işaretleme fotoğraf üstünde zaten zayıf sinyaldir — seçim/durum
başka yerden de okunmalı (örtü, alt çizgi, `aria-selected`).

**2 · Kontrol kenarları (WCAG 1.4.11).** Bu madde METİN değil **arayüz bileşeni sınırı**
için 3:1 ister ve tipografi tablosuna hiç girmez. Tipik hata: bölücü hairline token'ı
(ör. 0.16 alfa, ~1.4:1) form girdisine, seçilebilir kutuya, ikincil düğmeye kenarlık
olarak verilir. Görsel olarak zarif, işlevsel olarak alanın nerede başladığı az gören
biri için görünmüyor.

**Bu yüzden çizgi tek token olamaz — ikiye ayrılır:**
```
--line             bölücü: metni ayırır, bilgi taşımaz, kontrast kuralına tabi DEĞİL
--cizgi-etkilesim  arayüz sınırı: girdi/seçilebilir kutu/ikincil düğme kenarı, ≥3:1
```
Ayırt etme kuralı: kenar **tıklanabilir/yazılabilir bir şeyi çevreliyorsa** etkileşim
token'ı, **bilgi kutusu veya statik etiketse** bölücü. İstisna `aria-disabled` kontrol —
WCAG devre dışı bileşeni muaf tutar ve soluk kenar orada "bu tıklanmaz" bilgisini taşır;
oraya kod yorumu düşülür yoksa sonraki tur "eksik" sanıp düzeltir.

**Doğrulama:** alfa değeri göz kararı seçilemez, iki zemine karşı da ölçülür (Ada'da
0.52 → zemin 3.34, zemin-2 3.24). `<select>` oku gibi ikonlar da kontroldür:
`stroke-opacity` 0.45 = 2.94:1, kalır.

## Bölüm başlığının karşı köşesindeki "küçük not" — yapma

Bölüm başlığını sola, küçük bir açıklama paragrafını sağ köşeye koyan
`başlık | not` ızgarası tek başına masum. **Sayfadaki her bölümde
tekrarlandığında yapay zekâ imzası oluyor.**

Neden ele veriyor:

- Aynı yerde, aynı puntoda, aynı uzunlukta tekrar eden bir blok metin değil
  **şablon** diye okunuyor. Ziyaretçi cümleyi değil kalıbı görüyor.
- Bu notlar hep aynı retorikte yazılıyor: *"bu arada şunu da söyleyelim,
  biz dürüstüz / burada yazılı / onu da yazdık."* Savunma cümlesi, ikna
  cümlesi değil. İşletmenin kendine güvendiğini değil, sorgulanmayı
  beklediğini anlatıyor.

**Kural:** söylenmesi gereken şey bölümün kendi içeriğinde söylenir —
başlıkta, listenin ayağında, kartın üstünde. Köşeye iliştirilmez.
Sayfa girişindeki paragraf (`SayfaBasi`) bu kuralın dışında: o köşe notu
değil, sayfanın açılış cümlesi ve sayfada bir kez geçiyor.

Aynı ilkenin ikizi: **"Kolay ve Hızlı · Size Özel Hizmet · Güvenli ve
Esnek"** üçlüsü. İçi boş övgü, her sektörde aynı, hiçbir şey vaat etmiyor
ve mevzuat açısından ispat istenen alana giriyor. Yerine doğrulanabilir
üç olgu yazılır: bir süre, bir seçim hakkı, bir ücret. (Ayna güzellik
template'i, 2026-09-09 kullanıcı geri bildirimi.)

## "Basit html-css gibi duruyor" — kusur veride değil, KOMPOZİSYONDA

Kullanıcı bir bölüm için "amatör / basit html-css gibi" dediğinde ilk
refleks içeriği ya da renkleri değiştirmek olmasın: bu şikâyet neredeyse
her zaman **bölümün iki bloktan ibaret olmasına** çıkıyor — başlık,
altında bir kutu/ızgara, ikisi de aynı sol hizada, aralarında hiçbir
gerilim yok. Veri doğru, tipografi doğru, yine de "dizilmiş" duruyor
çünkü **tasarlanmış bir yerleşim yok**.

Ölçü şu: bölümün **en az üç çapası** olsun ve hepsi aynı hizada durmasın.
Çalışan takım (Ayna süre şeridi, 2026-09-09):

1. sol üstte kısa **kural çizgisi + etiket**, altında başlık, altında
   iki cümlelik destek metni — sol kenar hizasını çizgi kuruyor;
2. sağ üstte, başlığın **karşısında**, farklı registerda kısa bir satır
   (italik display) + küçük kaps alt etiket;
3. sol/sağ kenar boşluğunda **dikey işaret** (`writing-mode: vertical-rl`)
   — yalnız container'ın kenarında gerçekten yer kalan genişlikte açılır;
4. ana yüzey **çerçeveyle değil gölgeyle** ayrılır: pastel bir zeminde
   1px çerçeve paneli taşımıyor, panel "kutu" değil "kâğıt" durmalı.

⚠️ İki tuzak: (a) sağ üstteki kısa satır **site sloganı olmaz** — slogan
zaten anasayfada tekrarlanıyor, bir kez daha yazmak doğrudan yapay-zekâ
belirtisi olur; oraya **o bölümün kendi savı** yazılır. (b) Kenar işareti
süs cümlesi değil, **veriden hesaplanan** bir olgu olsun (listenin gerçek
süre aralığı gibi) — yoksa içerik değişince sessizce yalan söyler.

`vertical-rl` notu: tek başına glifleri saat yönünde çevirir ve metin
yukarıdan aşağı okunur. Üstüne `rotate(180deg)` EKLENMEZ, o kombinasyon
metni ters çevirir.

## Bir yüzey TEK ARAÇLA ayrılır: dolgu **ya da** çerçeve **ya da** gölge

Panel/kart/kutu ayırmanın üç aracı var ve **ikisi birden kullanılmaz**:

| Zemin | Doğru araç | Neden |
|---|---|---|
| Pastel / renkli | dolgu (krem) **+ gölge**, çerçeve YOK | Pastelde 1px çizgi panelin ağırlığını taşımıyor; panel "kutu" değil "kâğıt" durmalı |
| Ana (kırık beyaz) | `--zemin-2` dolgu, çerçeve YOK | Dolgu farkı ayırmaya zaten yetiyor |
| Dolgusuz kutu | yalnız 1px çerçeve | Dolgulu bir panelle yan yana duran ikinci kutu için |

Dolgu + çerçeve birlikte kullanılınca sayfa "kutu içinde kutu" hissi
veriyor ve **arayüz değil form** gibi duruyor. Bu, tek tek bakınca fark
edilmeyen ama sayfanın tamamına yayılınca "amatör" dedirten kusurların
başında geliyor — Ayna template'inde dokuz dosyada aynı anda vardı.

**Vurgu/dikkat bloğu ayrı bir kayıt.** Çok düşük alfalı bir marka dolgusu
(0.10) + koyu ince bir çerçeve kombinasyonu okuyucuya **form alanı** gibi
görünüyor: dolgu görünmüyor, çizgi input kenarı gibi duruyor. Doğrusu tek
araç — **marka pastelinin kendisini zemin yap**, çerçeveyi at. Palette
zaten pastel = zemin, koyu kardeş = yazı.

⚠️ Ve bu blok **kırmızı uyarı bandı değildir**. Sağlık nişlerinden gelen
"acil" bandını başka bir nişe taşımak yapay aciliyet üretir ve template'i
inandırıcılıktan düşürür; bandın işlevi neyse rengi de o olmalı.

## Reskin / niş değişiminde metin taraması `hasta` ile bitmez

Bir template başka bir sektöre uyarlanırken eski nişin dili **`tsc`,
`build` ve a11y taramasının üçünün de göremeyeceği** yerlerde kalıyor.
Ayna'da iki sızıntı üretimden sonra bulundu: bir sayfa başlığında
"hastalarımıza", uzun bir yasal metnin ortasında "muayene sırasında".

Kural: tarama listesi en az `hasta · hekim · muayene · klinik · merkez ·
tedavi · poliklinik` (+ eski nişin kendi terimleri) olsun ve **yalnız
sayfa dosyalarında değil**, `lib/` altındaki uzun metin dosyalarında
(yasal metinler, rehber yazıları, detay içerikleri) da koşulsun. Eşleşen
her satır tek tek okunur: bir kısmı meşru olabilir (mevzuat gereği
"bir hekime danışın" demek zorunda olan cümleler gibi).

## İki sayfa aynı işi yapıyorsa BİRLEŞTİR — "üst küme" testi

Site hattında sayfa listesi çoğu zaman sektör alışkanlığından geliyor
("hizmetler" ve "fiyatlar" ayrı olur) ve kimse ikisini yan yana koyup
bakmıyor. Ayna'da kullanıcı sordu, ölçünce çıktı: fiyat sayfası hizmet
sayfasının **üst kümesiydi** — aynı başlıklar, birebir aynı özet
cümleleri, aynı bağlantılar, üstüne bir tablo.

**Test (bir dakikalık):** iki sayfanın render edilmiş metnini yan yana
dök. Biri diğerinin taşıdığı her bilgiyi taşıyorsa, o diğerinin ayrı bir
işi yoktur — **birleştir**. Ayrı tutmanın tek geçerli gerekçesi her
sayfanın *tek ve farklı* bir işi olması; "SEO için ayrı sayfa" gerekçesi
near-duplicate iki sayfa üretiyorsa tersine çalışır, ikisi birbiriyle
yarışır.

Birleştirirken üç şey unutuluyor ve üçü de sessizce kırılıyor:
1. **Eski rota silinmez, 301/308'lenir.** İndekslenmiş sayfa ve dışarıdaki
   bağlantılar 404'e düşer.
2. **Navigasyon, sitemap ve config'teki iç bağlantılar** aynı turda
   güncellenir — menüde iki sekmenin aynı sayfaya bakması ziyaretçiyi
   "hangisi neydi" sorusuna düşürür.
3. **Yapısal veri nerede yaşıyor?** Kurum şemasında (site geneli) ise
   taşınmaz; sayfaya gömülüyse taşınır.

⚠️ Ve tekrarı agent'ın kendisi büyütebiliyor: Ayna'da dizin sayfasına
"…'den başlayan fiyat" eklenince iki sayfa arasındaki son fark eridi. Bir
sayfaya bilgi eklerken **kardeş sayfada zaten var mı** diye bak.

## Otomatik a11y taraması `opacity`'yi GÖRMÜYOR

Rule engine'ler kontrastı bildirilen `color` ile `background-color`
üzerinden hesaplıyor; öğeye ya da atasına verilmiş `opacity` karışımını
çözmüyor. Yani **tarama TEMİZ derken metin okunmuyor olabilir.**

Ayna'da renkli bir hapın içindeki küçük sayıya `opacity: .7` verilmişti;
hap zaten grubun pasteliyle dolu ve yazı o pastelin koyu kardeşiydi.
Karışım dört grup renginde de **2.71–2.96** veriyordu (AA 4.5 ister) ve
`site-a11y-tara.py` 0 sorun raporladı.

**Kural:** metin taşıyan bir öğede `opacity` ile "soluklaştırma" yapma.
Soluk isteniyorsa **rengin kendisi** seçilir (`--muted` gibi ölçülmüş bir
token). `opacity` yalnız dekoratif katmanlarda — çizgi, gölge, süs — ve
orada da ölçüm gerekmez çünkü bilgi taşımaz.

**Tarama listesine ekle:** `grep -n "opacity" ` çıktısındaki her satır için
"bu öğe metin taşıyor mu?" sorusu. Taşıyorsa karışmış rengi elle hesapla
(fg × a + bg × (1−a)) ve WCAG oranını öyle kontrol et.

## Rozet bir OTORİTE işaretidir — arkasında veri yoksa basılmaz

Hazır tasarımlardan (Stitch, dribbble, tema pazarları) en kolay sızan şey
rozet: kartın köşesinde "Bestseller", "Dermatolog Favorisi", "4.9 ★",
altbilgide "256-Bit SSL · 3D Secure · Express Private Courier". Görsel
olarak bedava duruyorlar — bir hap, altı kelime — ve sayfayı anında
"kurumsal" gösteriyorlar. Alınmalarının sebebi de bu.

Sorun şu: **rozet, cümleyle söylenen şeyi kanıtlanmış gibi gösteren bir
biçimdir.** "Ödeme 3D Secure altyapısını kullanan güvenli sayfada alınır"
bir bilgidir; aynı şey rozete dönünce sertifika iddiasına benziyor. Yıldız
puanı ve "en çok satan" ise doğrudan uydurma: arkasında ne sipariş verisi
ne yorum verisi var.

**Kural:** rozet yalnız `CONFIG`te GERÇEK bir alanın karşılığıysa basılır.
Ayna rafında bunlar `stok` (→ "Tükendi") ve `oneCikan` (→ "Öne çıkan") —
ikisi de veri, ikisi de değişince rozet değişiyor. Geri kalanı ya cümleye
döner ya silinir.

Yan fayda: rozet sayısı düşünce kalanı gerçekten görülüyor. Altı rozetin
içinde "Tükendi" kayboluyordu.

## Süzgecin FORMU listenin biçiminden gelir — aynı formu iki sayfada tekrarlama

Ayna'da iki uzun sayfa var ve ikisi de süzülüyor: `/hizmetler` (34 işlem)
ve `/magaza` (22 ürün). Refleks, ilkinde çalışan yapışkan şeridi ikincisine
de koymak. Yanlış olurdu — ikisi de birbirinin kopyası gibi görünür,
üstelik hiçbiri kendi içeriğine oturmaz:

| İçerik biçimi | Süzgecin doğru yeri | Neden |
|---|---|---|
| Uzun **liste** (satırlar tam genişlikte) | Üstte tam genişlikte yapışkan şerit | Yanda boş sütun yok; şerit satırların hizasını bozmadan üstte durur |
| **Izgara** (kartlar) | Solda dikey sütun (yapışkan) | Izgara zaten dar sütunlara bölünmüş; bir sütununu süzgece vermek yerleşimi bozmaz, üstelik çok eksenli süzgeç yatayda sığmaz |

Kural cümlesi: **liste yatay şerit ister, ızgara dikey sütun.** Ve iki
sayfa aynı evin dilini konuşurken bile aynı ARACI kullanmak zorunda değil —
ortak olan hap biçimi, tipografi, renk; farklı olan formun kendisi.

Bunun ikinci faydası satışta: aynı iskeletten ikinci bir template
çıkarılacaksa, birinci template'in iki sayfası zaten iki ayrı form
gösteriyorsa ikincisi de tekrar hissi vermeden farklılaşabiliyor.

## Logonun oyuncak parçası sistem öğesine dönmez — B2B'de "çocukça" testi

*(Claude, 2026-12-10, Foton Kimya: ilk konsept kullanıcı tarafından "çok çocukça" bulunup atıldı.)*

Foton'un logosunda bir trafik levhası ve küçük bir araba var. İlk konsept
"marka zorunluluğu" gerekçesiyle levhayı her yere taşıdı: ürün kodları 45°
kırmızı elmas rozetlerde, düğmeler elmas oklu ve kırmızı, köşeler kesik,
başlıklar Archivo'nun en geniş/kalın kesiminde (wdth 118–125), rakamlar
ayrı bir "teknik" mono ailede (Martian Mono). Tek tek savunulabilir
kararlardı; yan yana gelince ekran oyun arayüzüne döndü. Kullanıcı
ekran görüntülerine bakıp konsepti reddetti.

**Kök sebep:** logodaki motif *işaret* olarak tasarlanmıştır (bir kez,
küçük, uzaktan okunur). Onu rozet, düğme, madde imi, köşe kesimi olarak
çoğaltınca motif işaret olmaktan çıkıp süse döner; doygun marka ikilisi
(kırmızı + mor) ve kostüm gibi giydirilmiş ikinci font eklenince sayfa
alıcıya değil kendine bakar. Endüstriyel alıcı (satın almacı, işletme
sahibi, usta) güveni sakinlikten okur.

**Kural (kurumsal / endüstriyel B2B: üretici, kimya, makine, lojistik):**
- Logo motifi **logoda kalır**. Sistem öğelerine (rozet, düğme, madde imi,
  bölüm ayracı, yükleme animasyonu) türetilmez.
- Birincil düğme mürekkep/nötr; marka rengi tek ve az (vurgu kelimesi,
  odak halkası). Kırmızı yalnız sinyal (hata, stok yok).
- Tipografi **tek aile, normal genişlik**; hiyerarşi boy + ağırlıkla.
  Rakam hizası için ayrı mono aile değil, aynı ailenin `tabular-nums`'ı.
- Renk yükünü **fotoğraf** taşır (tesis, ürün, kullanım yeri).
- Karar testi, "marka zorunluluk testi"nden ÖNCE: *"Bu öğe ciddi bir
  alıcıya oyuncak gibi görünür mü?"* Evet ya da emin değilsen, öğe çıkar.

**Erken yakalama:** konsept kararı verildikten sonra ilk iki bölüm
yazılınca ekran görüntüsü alıp yalnız şu soruya bak: "Bunu bir satın alma
müdürü kurumsal tedarikçi sitesi olarak mı okur, kampanya/oyun sayfası
olarak mı?" Foton'da ret, ilkeller + kabuk + açılış bölümü yazıldıktan
sonra kullanıcıdan geldi; bu soru ilk ekran görüntüsünde agent tarafından
sorulsaydı o tur hiç yazılmazdı.

## "Profesyonel" düz demek değil — sakinlik ile sterillik ayrı şeyler

*(Claude, 2026-12-11, Foton Kimya: "çocukça" turundan sonra kurulan sakin
konsept bu kez "referans verdiğim Buyrun sitesi nereye, bu nereye" diye
geri döndü.)*

"Çocukça" eleştirisinden sonra yön, süsü atmak yerine **derinliği de**
attı: 4px köşe, sıfır gölge, düz gri zemin, 500 ağırlıkta başlıklar,
tam genişlik düz bantlar. Her bölüm kendi içinde düzgündü; sayfa yine de
"şablon" okundu. Agent'ın kendi Buyrun karşılaştırması ilk ekranı ve
tipografiyi "denk" diye işaretlemişti: hisle yapılan kıyas kendini
kayırdı.

**Kural:** Sakinliği *renk ve motif* azaltarak kur, *yüzeyi* düzleştirerek
değil. B2B ciddiyeti şunlarla bozulmaz, tersine "pahalı" okunur:
- **Köşe ölçeği** (küçük öğe ~12px, kart ~20px, bölüm levhası ~32–40px,
  düğme hap). Tek 4px köşe her şeyi form kutusuna çevirir.
- **Gölge ölçeği** (2–3 kademe, mürekkep tonlu, uzun ve yumuşak) ve
  çerçeve yerine gölge. Yüzeyler üst üste binebilsin: kart fotoğrafın
  kenarına, etiket fotoğrafın üstüne.
- **Zemin dokusu**: düz renk yerine markanın fikrinden gelen çok soluk bir
  desen (Foton: "doğru oran" → ölçü kâğıdı ızgarası). Levhalar onun
  üstünde kâğıt gibi durur.
- **Kararlı başlık**: değişken ailede 650–700 ağırlık, sıkı aralık. İnce
  başlık sakin değil, cansız okunur.
- **Nesne sahnede**: ürün görseli düz gri kutuda değil stüdyo zemininde
  (üstten ışık, altta gölge). Ölçek anlatılacaksa aynı nesne farklı
  boyda/adette dizilir (1 kg / bidon / palet).

**Referans kıyası hisle değil ölçüyle yapılır.** İki siteyi yan yana koyup
şu sayılara bak: köşe kademe sayısı, gölgeli yüzey sayısı, başlık
ağırlığı, zemin dokusu var/yok, ekranda üst üste binen katman sayısı.
Referans bunların çoğunda öndeyse "denk" yazılmaz; fark kapatılmadan
"bitti" denmez.

**Ve ölçü yalnız durağan yüzey değildir: HAREKET ENVANTERİ de çıkarılır.**
Foton'da iki tur boyunca köşe, gölge ve bölüm sayısı Buyrun'a eşitlendi.
Kullanıcı yine "düz görünüm değil, animasyonlar, efektler" dedi: asıl fark
hareketteydi ve hiç sayılmamıştı. Referansın her bölümü için tepki türünü
yaz: kaydırmaya bağlı (scrub), yapışkan sahne, üstüne binen geçiş, imleç
(eğilme, fener, paralaks), hover sahnesi, kaydırma hızına bağlı şerit,
açılış koreografisi. Bunları kodundan ya da canlı sitede kaydırarak çıkar.
Sonra kendi sayfanda her bölümün karşısına bir tepki koy. Hiçbir şeye
tepki vermeyen bölüm sayısı, referanstakini geçmesin.
(Claude, 2026-12-12; Foton hareket katmanı.)

**Ölçülen düzeydir, imza değil.** "Şu site kadar güzel olsun" kalite
düzeyini (derinlik, hareket yoğunluğu, cila) ister; referansın tanınır
görsel imzasını istemez. Foton'a Buyrun'un kareli sayfa zemini taşınmıştı,
kullanıcı kaldırttı: "tam aynısı olmayacak, estetik açıdan muadili dedim".
Kıyas tablosunda her satırı "düzey" ya da "imza" diye işaretle; imza
satırının karşılığını projenin kendi kimliğinden üret.
(Claude, 2026-12-12; Foton zemin ızgarası.)

