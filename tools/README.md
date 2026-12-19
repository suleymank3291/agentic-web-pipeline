# site-tools — Site Üretim Hattı ortak araçları

Müşteri sitesi yaparken **tekrar kullanılan, projeden bağımsız** araçlar burada durur. Soğuk başlayan bir agent bile (yeni chat) site-hatti.md'den buraya yönlendirilir; sadece çalıştırır, sıfırdan yazmaz.

## feedback-madeni.py — oturum feedback adaylari

Claude ve Codex JSONL oturumlarindaki kullanici mesajlarini artimli tarar; ret, kabul ve
tercih adaylarini kaynak isaretleriyle `calibration/feedback-madeni/` altina yazar.
Cikti otomatik kural degildir: kanonik hatta girmeden once kaynak satiri ve scope elle
dogrulanir.

```bash
python3 feedback-madeni.py
python3 feedback-madeni.py --rebuild
```

## havuz-kanit-kartlari.py — component kod kaniti

`component-havuzu/components/sections` altindaki TSX dosyalarini tarar; teknik, motion,
responsive ve mevcut kabul sinyallerini cok eksenli kartlara cevirir. Kod sinyali estetik
kabul sayilmaz; `bilinmiyor` degeri inceleme kuyrugudur.

```bash
python3 havuz-kanit-kartlari.py
```

## site-hatti-kanit-madeni.py — sabit parca/menu adaylari

Claude ve Codex oturumlarinda navbar, hero, arayazi, sosyal medya, yorumlar, menu,
hakkimizda, iletisim, footer ve menu-scrape konularini karar dili aramadan tarar. Cikti
yalniz inceleme kuyrugudur; dogrulanmis damitim
`calibration/feedback-madeni/SABIT-PARCA-KANITLARI.md` dosyasindadir.

```bash
python3 site-hatti-kanit-madeni.py --out ../calibration/feedback-madeni
```

Menu kazima isi icin yeniden kesif yapmadan once `menu-scrape-playbook.md` oku.

## menu-dogrula.py — menu scrape kabul kapisi

`menu.json`, urun gorselleri ve `ham/sayim.json` kanitini birlikte denetler. Uc canli
menu semasini otomatik tanir (`categories/prods`, kategori-listesi/`urunler`, duz urun
listesi). Isim-kategori-fiyat, duplicate, yerel gorsel eslesmesi/0-byte, kaynak-final
sayim uzlastirmasi ve kategori sirasi bulgularini raporlar; menu verisini veya gorselleri
ASLA duzeltmez.

```bash
python3 agent-merkezi/site-tools/menu-dogrula.py \
  "musteri_siteleri/<isletme>/menu_scrape"
```

Varsayilan girdiler: `menu.json`, `menu.txt`, `gorseller/`, `ham/sayim.json`. Cikti:
`dogrulama-raporu.txt`; exit `0` PASS, `1` kabul hatasi, `2` rapor yazma/CLI hatasi.
Farkli proje adlarinda `--menu`, `--images`, `--counts`, `--report` kullan. Sayim
sozlesmesi ve PASS anlami `menu-scrape-playbook.md` §4'tedir.

## normalize-media.py — İstasyon 1.5 (asset normalizasyon)

IG/AI cutout görsellerindeki **gömülü dama deseni** (checkerboard) temizliği + boyut/optimize. cv2 reçeteleri gömülü (renkli = kenar-BFS, gri-tonlu = dual-tone connected-components). z-burger kadınlar görsellerinde test edildi → temiz çıktı.

```bash
# 1) ÖNCE dry-run (yazmaz, sadece rapor + analiz)
python3 normalize-media.py "<flat_medya_klasoru>"

# 2) Önizleme + temizlenmiş dosya üret
python3 normalize-media.py "<flat_medya_klasoru>" --apply --max-dim 2400
```

**Çıktı:** `_normalize_rapor.json` (her dosya: temiz/atlandı · opak_ama_dama_yok_FLAG · temizlendi + kaldırılan oran) ve `_normalize_onizleme/*.png` (kırmızı zemine bindirilmiş önizleme).

**Kurallar:**
- Önce **ucuz gereklilik kontrolü** → sadece opak PNG + dama imzası olanı temizler. JPG/gerçekten şeffaf/düz fotoğraf → atlar (false-positive yok).
- **ASLA körlemesine replace etme** → `*_cleaned.png` + önizleme üretir, kararı insan/agent verir.
- Yeni görselde eşik tutmazsa script başındaki `SABİTLER` bloğunu (236/18/0.22 ...) o görsele göre oynat.

Reçetenin teorisi: ~/.claude bellek `site-build-gotchas` #4.

## optik-referans.py — hacimli referans metnini PNG'ye sıkıştırma (kapı bekçili)

Hacimli, **"özü yetsin"** türü metni (IG caption JSON'u, yorum dökümü, menü scrape'i) yoğun-okunaklı PNG'ye render eder; agent metin yerine PNG'yi Read eder → context'e ~%58+ daha az token girer.

```bash
python3 optik-referans.py "<girdi.json|txt>" [--out DIR]
# varsayılan font 10px; kapı: görüntü_tok ≤ 0.6 × metin_tok, geçemezse PNG üretmez
```

**Garanti mekanizması:** metin token'ı kasıtlı DÜŞÜK tahmin edilir (char/4), görüntü token'ı piksel/750 ile kesin hesaplanır; kapıyı geçemeyen girdi için hiçbir şey üretilmez → araç ya ≥%40 (pratikte ~%58+) tasarruf sağlar ya hiç devreye girmez. Asla "daha pahalı görüntü" senaryosu yok.

**Whitelist (eval'den geçen içerik tipleri):**
- ✅ IG caption/scrape JSON — 2026-07-05, z-burger `_manifest.json`: kapı 0.42, sonnet gist-eval **10/10** (semtler, ödeme yöntemleri, ürün içerikleri, telefon, platformlar, ton — hepsi doğru)

**SERT SINIR:** kod, config, birebir kopyalanacak/edit edilecek metin ASLA — Edit aracı birebir dize ister, görüntüden transkripsiyon lossy'dir. Yeni içerik tipi eklemeden önce aynı eval'i koş (ground truth text'ten + soruları YALNIZCA PNG okuyan subagent yanıtlar), geçerse buraya işle.

**Okuma tarafı notu:** yoğun PNG'de ince detay gerekince okuyan agent crop/zoom yapmak zorunda kalabilir (eval'de sonnet satır-crop'larıyla okudu). Ana context tasarrufu değişmez ama detay kazma maliyeti okuyana geçer — bu yüzden sadece gist-level kullanım.

## yerel-element-ayir.py — DENEYSEL kaba maske aracı

MobileSAM yalnız maskeyi hesaplar; çıktıdaki RGB pikselleri kaynak fotoğraftan alınır.
Canva Magic Layers veya üretken görsel editleri gibi görseli yeniden çizmez. Ancak
Epster kabul testinde bardak, parmak ve ince kenarları final component kalitesinde
kesemedi. Kaynak-piksel kimlik kontrolünün geçmesi görsel kabul anlamına gelmez.

**KARAR (2026-07-31, kullanıcı göz kontrolü): final müşteri asset'i için kullanma.**
Yalnız kaba prototip, hızlı maske adayı veya başka bir araca başlangıç maskesi üretmek
için tutulur. Final fotoğraf cutout'unda mevcut kabul standardı Canva Background
Remover'dır; Magic Layers değildir.

```bash
# Tek seferlik izole kurulum (ilk gerçek çağrıda da otomatik yapılır)
python3 agent-merkezi/site-tools/yerel-element-ayir.py --setup

# Önce koordinatları ve dosyaları doğrula
python3 agent-merkezi/site-tools/yerel-element-ayir.py elementler-manifest.json \
  --dry-run

# Toplu kesim + rapor + 3 zeminli QA sayfası
python3 agent-merkezi/site-tools/yerel-element-ayir.py elementler-manifest.json
```

Manifest şeması script'in başındadır. Koordinatlar kaynak piksel uzayındadır:

- `box`: `[sol, üst, sağ, alt]`; aynı kutuda kalan parçalar tek birleşik element olur.
- `anchor`: komşu maskelerden hangisinin tutulacağını belirler.
- `negative_points`: komşu kol/dekor bulaşan istisnada modelden çıkarılacak noktalar.
- `fill_holes`: varsayılan `true`; bardak kulpu, halka gibi gerçek deliği olan nesnede
  `false` yapılır.

**Çıktı:** her kaynak için ayrı klasörde kırpılmış RGBA PNG'ler ·
`_qa-3-zemin.jpg` (dama/beyaz/siyah) · `_element_raporu.json`. Rapor SAM skoru,
crop/kenar teması, alpha aralığı ve kaynak-piksel kimlik kontrolünü içerir. Kaynak
dosyalara yazmaz ve var olan çıktı klasörünün üzerine geçmez.

Durum (2026-07-31): Epster'da 4 kaynak / 10 hedef teknik testi kaynak RGB kimliğini
korudu; fakat kullanıcı göz kontrolünde ince kenarlar bozuk bulundu ve final kabulü
**başarısız** oldu. CPU'da model yüklendikten sonraki 4 kaynak işlem süresi yaklaşık
7.3 sn, tepe RAM yaklaşık 0.8 GB; hız yeterli olsa da kalite eşiği geçilmedi.

**Sınır:** MobileSAM neyin “tek element” olduğunu metinden çıkarmaz. Semantik
gruplamayı agent kutuyla tarif eder. Kaynakta görünmeyen/örtülmüş kısmı uydurmaz;
yalnız görünen pikselleri keser. Bu iki durumda üretken edit veya daha ağır model
ancak istisna hattıdır.

## toplu-element-ayir.py — bulut SAM 3 ile prompt tabanlı element çıkarma

Sosyal medya/afiş klasörünü **bir kez** verir; her kaynak görseli fal depolamasına bir
kez yükleyip nesne isteklerini SAM 3 üzerinde paralel çalıştırır. Her maske kaynak
fotoğraftan RGBA PNG olarak kesilir ve otomatik kırpılır. Kaynaklara dokunmaz; her
çalışmayı ayrı, zaman damgalı klasöre yazar.

Bağımlılıklar sistem Python'ına kurulmaz. İlk `uv run` çağrısı izole ortamı otomatik
hazırlar ve sonraki çalışmalarda önbelleği kullanır.

```bash
# Önce ücretsiz plan kontrolü: kaç görsel / kaç API isteği?
uv run agent-merkezi/site-tools/toplu-element-ayir.py "<medya_klasoru>" \
  --prompt "hamburger" --prompt "french fries" --dry-run

# Gerçek toplu çalışma
uv run agent-merkezi/site-tools/toplu-element-ayir.py "<medya_klasoru>" \
  --prompt "hamburger" --prompt "french fries"
```

Dosyaya özel nesneler için `--manifest elementler.json`; alt klasörler için
`--recursive`; ayrı hedef için `--out <klasör>` kullan. Manifest şeması script'in
başındaki örnektedir. Metin prompt'unda kısa, somut nesne adı tercih et (`hamburger`,
`drink`, `person`); görünmeyen/örtüşmüş parçayı modelin uydurması beklenmez.

**Tek seferlik anahtar köprüsü:** fal.ai anahtarını sohbete veya repoya yapıştırma.
Araç önce `FAL_KEY` ortam değişkenine, sonra yalnız kullanıcı tarafından okunabilen
`~/.config/ccode/fal-key` dosyasına bakar.

```bash
install -d -m 700 "$HOME/.config/ccode"
read -rsp "FAL key: " FAL_BRIDGE_KEY
printf '%s' "$FAL_BRIDGE_KEY" > "$HOME/.config/ccode/fal-key"
chmod 600 "$HOME/.config/ccode/fal-key"
unset FAL_BRIDGE_KEY
printf '\n'
```

**Çıktı:** kırpılmış `*.png` elementler · `_onizleme.jpg` kontakt sayfası ·
`_element_raporu.json` (kaynak, prompt, skor, kutu, alpha oranı, hata/inceleme
nedeni). Rapor `tamam` olmayanları istisna kuyruğu sayar. Önizlemeyi koyu ve açık
zeminde gözle doğrulamadan siteye taşıma.

Durum (2026-07-31): CLI/manifest/mask→alpha/kırpma/dry-run ve mevcut site-tools
regresyonları yerelde **11/11 geçti**. Canlı SAM 3 uçtan uca kabul testi için yerel
FAL anahtarı bekleniyor.

**Seçim kuralı:** görsel sadakat kritikse Canva Background Remover; Magic Layers
değil. Mevcut Canva MCP Background Remover efektini çağırmadığından bu adım Canva
editör arayüzü veya doğrulanmış başka bir background-removal servisi gerektirir.
`yerel-element-ayir.py` yalnız kaba taslak; FAL/SAM 3 ise anahtar geldikten sonra ayrı
bir kalite benchmark'ına girmeden final hattına alınmaz.

## Tekil zor cutout kurtarma — Image Generator + chroma-key reçetesi

Toplu SAM 3 çıktısında örtüşme, saç/parmak arası veya görünmeyen parça yüzünden kötü
çıkan **az sayıdaki istisnada** manuel kontur maskesi (Python/OpenCV) KULLANILMAZ;
tercih edilen kurtarma akışı (25 Haziran 2026'da z-burger
`kadinlar_transparent.png` + `hamburger_el_transparent.png` ile doğrulandı):

1. Kaynak görseli Image Generator'a **edit hedefi** olarak ver; nesneye dokunmadan yalnız arka planı (nesneler arası TÜM boşluklar dahil) düz chroma-key rengiyle değiştirt: gri/siyah-beyaz nesne → `#00FF00`, yeşil içerebilecek renkli nesne → `#FF00FF`.
2. Prompt'ta kilitle: yüz/el/yemek/logo/yazı/kıyafet/saç/ışık/renk/oran/kadraj değişmeyecek; beyaz kıyafet ve açık parçalar korunacak; insan araları, parmak araları, nesne içi boşluklar ve dış çevre chroma-key olacak; arka plan TEK düz renk — gölge/gradyan/doku/dama/renk saçılması yok.
3. Generator "alpha ürettim" dese bile dosyayı teknik kontrol et; RGB/dama çıkarsa teslim etme.
4. Chroma-key → alpha çevirisini **ImageMagick** ile yap.
5. Son kontroller: PNG 8-bit RGBA (`srgba`) · alpha 0–255 tam aralık · koyu test zemininde boşluklar gerçekten transparan · beyaz kıyafet/bayrak/logo/yazı/ince detay korunmuş. Çıktı kullanıcının belirttiği klasöre.

(Şeffaf PNG'yi gözle doğrula — koyu-zemin flood-fill sık patlar; bkz. Fable belleği `reskin-layout-koru`.)

## Teslim öncesi iki tarayıcı (2026-09-07, Ada template'inde doğrulandı)

Derleyicinin göremediği kusurlar için. **Tarayıcı otomasyonu kullanmıyorlar** (ev
kuralı: Playwright yok) — curl + HTML çözümleme.

### `site-a11y-tara.py` — erişilebilirlik

```bash
python3 site-a11y-tara.py http://localhost:3030 --sitemap        # sitemap'teki her rota
python3 site-a11y-tara.py http://localhost:3030 / /iletisim      # seçili rotalar
```

Render edilmiş HTML'e bakar (kaynağa değil): tekil `<h1>`, başlık atlaması, `alt`,
adsız `<a>`/`<button>`, etiketsiz form girdisi, `lang`, `<main>`, yinelenen DOM id,
`target=_blank` + `rel`. Bulgu varsa çıkış kodu 1 → CI kapısı olarak kullanılabilir.

⚠️ **Bu araç "temiz" derse site erişilebilir demek DEĞİLDİR.** Kontrast, klavye
sırası, odak görünürlüğü ve ekran okuyucu akışı elle bakılır.

⚠️ Üç yanlış-pozitif tuzağı araçta çözülü, elle yazarken tekrar düşme:
**sarmalayan `<label>`** (örtük etiketleme geçerlidir, `for=` aramak yetmez) ·
**`aria-hidden` ATA** (bal küpü alanı kendi üstünde değil, sarmalayıcısında gizlidir) ·
**sitemap üretim adresi yazar**, taranan sunucu localhost'tur — URL'den yalnız YOL alınır.

### `unsplash-hasat.py` — anahtarsız görsel arama/indirme

```bash
python3 unsplash-hasat.py "rabbit portrait" "cat resting"   # aday listesi
```

`ara(sorgu, adet, sayfa, yon)` ve `indir(id, hedef, genislik)` olarak da import edilir.

- Arama `https://unsplash.com/napi/search/photos` → 200, **yalnız curl +
  `Accept: application/json`** ile; python `urllib` Mozilla UA'sıyla **401** alıyor.
  O yüzden araç içeriden curl'e shell out ediyor — kendi HTTP'sini kurma.
- **Sorgu URL-kodlanmalı.** Boşluklu sorgu kodlanmazsa sessizce boş sonuç döner
  (hata vermez, sıfır sonuç verir — en can sıkıcı hata tipi).
- `premium` / `plus` / Getty sonuçları filtreleniyor.
- İndirme `.../download?force=true&w=<N>` → 200. Site medyası için 1800px iyi çalıştı.

⚠️ **İNDİRDİĞİN HER KAREYİ AÇIP BAK.** Ne dosya adı ne de Unsplash'in kendi `alt`
metni içeriğin kanıtıdır — Ada'da "köpeğin dişleri fırçalanıyor" diye gelen kare
tüy tarama çıktı, "taşıma çantası" karesi ise ürün metniyle çelişen (önden açılan)
bir çanta gösteriyordu. İkisi de gözle bakılınca elendi.

**Yanlış fotoğraf, tasarlanmış yer tutucudan daha kötüdür.** Slot boş kalabilir;
uydurma eşleşme kalamaz.
