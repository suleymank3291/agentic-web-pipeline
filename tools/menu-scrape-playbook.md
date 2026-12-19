# Menu Scrape Playbook

Amac: kategori → urun adi → aciklama → fiyat → tam-cozunurluk gorsel eslesmesini
koruyarak, birden cok platform varsa urunu tek kez cikarmak. Cikti `menu_scrape/` altinda
`menu.json`, okunabilir `menu.txt`, `gorseller/` ve yeniden uretim icin `ham/` tasir.

## 1. Kaynak sirasi ve tekillestirme

1. `config.txt` icindeki platform linklerini ve restoran kimligini oku.
2. Her platformda isim + sube/semt/adres + imza urun ortusmesiyle ayni restoran oldugunu
   dogrula. Yalniz isim benzerligi yetmez.
3. Kaynak önceliği: **kullanıcı/config'in söylediği sıra**; söylenmemişse **en tam/kanonik
   kaynak** (genelde işletmenin kendi QR menüsü ya da en zengin platform kataloğu) temel
   katalog olur, diğerleri yalnız yeni ürün veya eksik alan tamamlar. (Arome'deki
   YS→Trendyol→Getir→QR sırası proje kararıydı — kaynak vaka, genel kural değil.)
4. Dedup yalniz normalize ada bakmaz. Ad + aciklama/icerik + fiyat yakinligi + gorsel ile
   kontrol edilir (`Kremali Meyveli` = `Cilekli & Muzlu` vakasi).
5. Poset/ambalaj kalemini urun sayma. Indirimli ve liste fiyatini ayri tut; kullanici aksi
   demediyse sitede hangi fiyat kullanilacagina karar verme.
6. **Deneme bütçesi:** aynı selector/API/DOM yaklaşımı yeni network/DOM kanıtı üretmeden iki
   kez başarısızsa üçüncü kör varyasyonu deneme. Ham response/HTML/screenshot ve hata notunu
   `menu_scrape/ham/` altına yaz; alternatif kaynak/strateji varsa ona geç, yoksa dar engel
   raporu ver. Yeni kanıt hipotezi değiştiriyorsa hedefli yeni yaklaşım sayılır.

## 2. Platform karar agaci

### Yemeksepeti

- Once gercek tarayicida sayfayi ac. Bot korumasi varsa durumu bildir, kullanicinin acik
  sekmede manuel gecmesini bekle, sonra ayni oturumda devam et.
- Her urun kartini `scrollIntoView` ile viewport'a sok; lazy medya tek hizli scroll ile
  yuklenmeyebilir.
- Gorseli tek selector'da arama. Sirayla kontrol et:
  1. `img[src]` / `source[srcset]`
  2. `div.lazy-loaded-dish-photo` ve computed/inline `background-image`
  3. `data-src` ve urun detay/modal medyasi
- CDN URL'sindeki `width`, `height` vb. kucultme parametrelerini at; indirilen dosyanin
  piksel boyutunu dogrula. Urun ismiyle guvenli dosya adi ver.
- "Iki gorsel var" sonucunu DOM'un tum medya desenlerini ve lazy turunu denemeden kabul
  etme. Z-Burger'da ilk `img` taramasi 2, dogru background taramasi 41 gorsel buldu.

### Trendyol Yemek

- DOM kartlari baska restoran onerileri olabilir. Once restoran/menu kimligini teyit et.
- Next.js/RSC sayfasinda menu verisi `self.__next_f.push` payload'inda bulunabilir.
  DOM kazimasi eksikse payload'dan `name`, `description`, `salePrice`, `imageUrl`, kategori
  alanlarini yapisal olarak cikar; tek dev regex'e guvenme.
- `En Sevilenler` tekrarlarini asil kategori kayitlariyla tekillestir.

### Getir

- Yalniz gorselli `/products/` kartlarini toplama; bu, gorselsiz ama gercek urunleri
  kacirir. Isim+fiyat katalogunu gorselden bagimsiz cikar, medyayi ikinci geciste bagla.
- Kategori/accordion alanlarini tek tek ac ve sayfayi tam kaydir.
- Daha yuksek oncelikli kaynakta olmayan urunleri ekle; farkli adli ayni urunu aciklamayla
  birlestir.

### QR / Simpra / menu-online

- Network/API-first ilerle: tarayici oturumunun imzali request'ini yakala, kategori ve urun
  endpointlerini ayni session/header baglamiyla yeniden kullan.
- API yoksa DOM + lazy medya fallback'i uygula. Goruntu URL'sindeki boyut parametresini
  kaldirip gercek boyutu dogrula.

## 3. Eksik alan tamamlama

- Bir urunun gorseli hicbir platformda yoksa IG scrape caption'inda urun adini ara.
  Eslesen kayit foto ise gozle uygunlugunu kontrol edip kullan; video ise otomatik poster
  uydurma. Eslesme yoksa `gorsel: null` birak ve raporla.
- Platformlar arasi aciklama farkinda daha ayrintili olani koru ama kaynagini yaz.
- Urun adi/aciklama/fiyat/gorsel eslesmesini indeksle; dosya sayisi ile JSON'daki gorselli
  urun sayisi ayni olmadan tamamlandi deme.

## 4. Kabul kapisi

Kabul maddelerini elle "PASS" yazmadan once read-only dogrulayiciyi kos:

```bash
python3 agent-merkezi/site-tools/menu-dogrula.py \
  "musteri_siteleri/<isletme>/menu_scrape"
```

Arac `menu.json`, `menu.txt`, `gorseller/` ve `ham/sayim.json` dosyalarini birlikte
okur; hicbir menu/gorsel verisini duzeltmez. `dogrulama-raporu.txt` icinde aciklanmamis
fark veya yapisal hata varsa exit 1 verir ve is `tamamlandi` sayilmaz.

`ham/sayim.json` sozlesmesi:

```json
{
  "sources": [
    {
      "name": "YS",
      "method": "API total / kategori sayaclari / tam lazy-scroll",
      "observed_count": 43,
      "raw_count": 41,
      "differences": [
        {"count": 2, "reason": "servis/ambalaj kalemi", "items": ["Poset", "Catal-bicak"]}
      ]
    }
  ],
  "reconciliation": {
    "input_count": 45,
    "final_count": 41,
    "differences": [
      {"count": 4, "reason": "kaynaklar arasi dedup", "items": ["Urun A", "Urun B", "Urun C", "Urun D"]}
    ]
  },
  "category_order": ["Burgerler", "Yan Urunler"]
}
```

Her aritmetik farkta `count`, kisa `reason` ve tam o sayida urun/kalem adi zorunludur.
`reconciliation.input_count`, kaynaklar birlestirilip final dedup/eleme yapilmadan onceki
aday havuzudur; `final_count` gercek `menu.json` urun sayisiyla ayni olmalidir. Final
JSON'daki urun gorselleri uzak URL degil, indirilen yerel dosyaya isaret etmelidir;
`gorseller/` yalniz urun gorsellerini tasir, acikta dosya kalmaz.

- Restoran/sube teyitli.
- Kategoriler ve kategori sirasi korunmus.
- Her kaynak için gözlenen ürün sayısını yöntemle birlikte kaydet (API toplamı / kategori
  sayaçları / tam lazy-scroll sonrası görünür kart). Ham çıkarım sayısı ve final tekil JSON
  sayısıyla karşılaştır; farkı dedup, ambalaj/servis kalemi, eksik yakalama veya kaynak
  birleştirme olarak kalem kalem açıkla. Açıklanmayan fark varken `tamamlandı` deme.
- Her urun tekil; alias/dedup kararlari kayitli.
- Liste ve indirimli fiyat birbirine karismamis.
- Gorsel URL'leri tam cozunurlukte; dosya boyutlari teknik olarak kontrol edilmis.
- `menu.json` yapisal, `menu.txt` okunabilir, `ham/` yeniden uretilebilir.
- Eksik gorsel/karar listesi acik; agent varsayimla urun veya fiyat uydurmamis.

## Teknik ek

Platform-özel selector/payload/URL reçeteleri (YS ikili görsel deseni, Trendyol RSC escape,
Getir ₺-fiyat tanıma + upscale, Simpra imzalı-istek protokolü, FineDine flat-list, menu-online
API): `site-tools/scrape-receteleri.md`.

## Kaynak vakalar

- Kalici bellek ozeti: `~/.codex/memories/claude-desktop-memory/yemeksepeti-menu-scrape.md`
