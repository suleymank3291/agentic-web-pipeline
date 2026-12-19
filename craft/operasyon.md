# Zanaat — Operasyon Disiplini (çok-agent + doğrulama, agent-ortak)

> **TETİK** — Aynı repoda birden fazla agent çalışırken ve her doğrulama kararı verilirken geçerli.
> **KANONİK** — Bu dosya. Hat-özel doğrulama akışı `hatlar/site-hatti.md` §0'da tetiklenir.

## Dev server + çok-agent
1. **Çalışan dev server'ı ÖLDÜRME.** Next 16 aynı dizinde ikinci dev server'ı reddeder; başka agent'ın/kullanıcının server'ı çalışıyorsa ONUN portunu kullan (`ps`/çıktıdan tespit); process kill'e gitme.
2. **Edit'ten hemen önce dosyayı tekrar oku.** İki agent aynı repodayken bayat-okuma çakışması normaldir; geniş rewrite yerine dar patch.
3. **Ders çıkınca ANINDA doğrudan ilgili kanonik dosyaya işle** (zanaat/hat/araç reçetesi — ayrı ders dosyası açılmaz; yalnız gerçekten evsiz çapraz ders `ortak-bellek/`e düşer). Proje devir dosyası yalnız o projeyi görene ulaşır — genel ders oraya hapsolursa öbür agent aynı hatayı tekrar yaşar (kanıt: text-stroke 2×).
4. **Dev açıkken aynı dizinde `next build` / `next start` ÇALIŞTIRMA.** Build `.next`'e yazar, `next start` `.next/cache`'e yazmaya devam eder; dev sunucusu durmadan "Compiled" basıp sayfayı ~0,5 sn'de bir yeniler (hata da vermez, sayfa hiç hidrate olmaz — "JS çalışmıyor" sanılır). Üretim ölçümü gerekiyorsa projeyi scratchpad'e kopyala (`node_modules` dahil, hardlink değil) ve orada derle/başlat; döngüye girildiyse 3. sunucuyu kapat + dev'i yeniden başlat. (Claude, 2026-10-19, buyrun-web)
5. **Codex sandbox pürüzü:** `bwrap: loopback: Failed RTM_NEWADDR` bazı helper'ları aralıklı düşürür — aynı tool'u kör tekrar etme, tanımlı fallback'e geç (detay: Codex belleği `codex-sandbox-loopback`).

## Doğrulama ekonomisi — feedback'i kullanıcı verir
Her değişikliği Playwright/screenshot ile DOĞRULAMA; kullanıcı canlı izliyor, doğrulama yükü onda.
- Yeni component'in İLK kuruluşunda tek tur hızlı kontrol KABUL.
- Sonraki iterasyon/feedback düzeltmelerinde SIFIR — yap, kısaca bildir, geç. Tek-property stil/renk değişikliğinde tarayıcı doğrulaması SIFIR.
- İstisna: kullanıcı isterse · piksel-hassas kompozit iş (tercih: `useTune` paneli) · zor/aralıklı bug kök-sebep avı.
- Spec'lerdeki Acceptance Manifest CODER'ın teslim kapısıdır — teslim sonrası her rötuşta yeniden koşulmaz.
- Ölçülmüş israf: tek satırlık "arkaplanı yeşil yap" işi 34 araç çağrısı/11 playwright; bir seansta 224 playwright.

## Yasak-desen taraması: kaynak metin YETMEZ, bileşim çıktısını tara
Bir teslimi "şu sınıf/desen yok" diye onaylarken **dosyanın kaynak metnini grep'lemek yanıltır**: yasak sınıf çoğu zaman o dosyada değil, dosyanın içe aktardığı ortak bileşende durur.

- Denetim listesi bileşim davranışını görmez. `grep backdrop-blur Laboratuvar.tsx` = 0 iken canlı DOM'da blur olabilir — çünkü sınıfı içe aktarılan `SabitEylem` taşıyor.
- **Kural:** paketin içe aktardığı ortak bileşenleri de tara (import listesini takip et), ya da canlı DOM'a bak. Grep sonucu "0" tek başına kanıt değildir.
- Bulgu ortak bileşendeyse düzeltme **kökte** yapılır, teslimde değil. Laboratuvarda temiz bir kopya çizmek, ortak bileşen kusurluyken teslimi "temiz" gösterir ve kusur bütün ekranlarda kalır.
- Vaka (2026-08-09, restoran-yazilimi): kaynak taraması 4 başlıkta temiz dedi; canlı DOM'a bakan bağımsız review, `SabitEylem`in altı üretim ekranında taşıdığı `backdrop-blur-sm`'i buldu. Şerit `position: sticky` olduğu için %10 saydamlık asıl eylemin arkasında hayalet metin bırakıyordu — üslup değil okunurluk hatası.

## Aşama geçişinde MEDYA ön-koşulunu doğrula
Bir sonraki sabit-parça/component aşamasına "geçelim/geçebilirim" demeden ÖNCE, o aşamanın gerektirdiği medyanın `medya/<ilgili-klasör>/` altında GERÇEKTEN hazır olduğunu kontrol et (`ls`). Klasör yok/boşsa → malzeme hazır değildir: kullanıcıya bildir ve iste, körlemesine geçme. Placeholder'lı bir sayfayı "sıradaki adım" ilan etmek, kullanıcının medyayı henüz koymadığı durumda boşa geçiş olur (kanıt: d-dose S7 Hakkımızda — medya klasörü kontrol edilmeden geçiş önerildi, kullanıcı uyardı).

## Uzun-koşulu işlerde ara-çıktı
Scrape gibi uzun işlerde ara-çıktı HAM olarak diske yazılır (`scrape-cikti/*.json`) — limit ortasında ölüm olursa başka agent temiz devralır (bake&joy menüsünde kanıtlandı).

## Süreç kapatmak: ASLA geniş desenle

Kullanıcının makinesinde aynı anda **onlarca dev sunucusu** açık olabiliyor — farklı müşteri projeleri, önizleme kopyaları, backend merkez. Bunların hangi porta hangi projenin bağlı olduğu çoğu zaman **hiçbir yerde yazılı değil**, yani kapattığın bir süreci geri getiremeyebilirsin.

**Kural:** kendi başlattığın süreci kapatırken deseni O SÜRECE ÖZEL yaz.

```bash
kill <pid>                        # DOĞRU — pid'i `ss -ltnp | grep ':3030'` ile gör
pkill -f "next start -p 3030"     # KAÇIN — harness'ta kendi kabuk komutunu da eşler, 144 ile düşer (Claude 2026-10-09, yine yaşandı)
pkill -f "next-server"            # YANLIŞ — makinedeki BÜTÜN Next sunucuları
pkill -f "node"                   # felaket
```

Daha da iyisi: süreci başlatırken PID'i sakla (`echo $! > .sunucu.pid`) ve kapatırken onu kullan. Desen eşleştirmesi son çare.

**Yeniden başlatma yerine port değiştir.** Yeni bir build'i göstermek için çalışan sunucuyu öldürmek zorunda değilsin: boş bir porta ikinci bir `next start` aç, linki ver. Kapatma ihtiyacı çoğu zaman sahte bir ihtiyaç.

**Kapatmadan önce kimin ayakta olduğuna bak** (`ss -ltnp | grep 30`), ve kapattıktan sonra tekrar bak — beklediğinden fazlası düştüyse kullanıcıya HEMEN söyle, sessizce geri getirmeye çalışma: hangi portun hangi proje olduğunu bilmiyorsan tahminle açmak yanlış projeyi yanlış porta koyar.

**Kaybettiysen: oturum kayıtlarından geri kazan.** Panik yapıp tahminle sunucu açma.
Claude oturum kayıtları (`~/.claude/projects/<proje>/*.jsonl`) çalıştırılmış her Bash
komutunu saklıyor; port→proje haritası oradan tam olarak çıkarılabilir:

```bash
python3 - <<'EOF'
import pathlib, re
for f in pathlib.Path("~/.claude/projects/<proje>").expanduser().glob("*.jsonl"):
    for s in f.read_text(errors="ignore").split("\n"):
        if "-p 30" not in s: continue
        for m in re.finditer(r'"command"\s*:\s*"((?:[^"\\]|\\.){0,400}?-p\s*30\d\d(?:[^"\\]|\\.){0,200})"', s):
            print(m.group(1)[:240])
EOF
```

⚠️ Kaba bağlam penceresi (`±400 karakter`) ALDATIR: yakındaki başka bir yolu yakalayıp
altı portun altısına da aynı projeyi yazabilir. `"command"` alanının kendisini çek,
çevresini değil. (Bu tam olarak oldu: pencere yöntemi "hepsi veteriner-web" dedi ve
ŞANS ESERİ doğruydu; komut alanı çekilene kadar bunun kanıt olmadığını bilmek gerekir.)

**Yan ders — port haritası yazılı olmalı.** Bir proje için sunucu açtığında portu `agent-dosyalari/devir.md`'ye yaz. Bu olay (2026-09-07, Ada teslimi) sekiz sunucuyu düşürdü. Sonradan oturum kayıtlarından
çıkarıldı ki 3008–3013'ün altısı da **aynı projenin** (Sekoya `veteriner/veteriner-web`)
bayat kopyalarıydı — daha önceki yeniden başlatma denemelerinden kalmış, hiçbiri
kullanılmıyordu. Yani kayıp yoktu; ama bunu ANCAK kazıdıktan sonra bilebildim, ve
kazımadan önce kullanıcıya "geri getiremiyorum" demek zorunda kaldım.

İki katmanlı ders: (1) geniş desenle öldürme, (2) öldürdüysen tahmin etme — kaz.
Ayrıca aynı oturumda **altı bayat sunucu birikmiş** olması, kendi başına bir koku:
yeni build göstermek için sunucu öldürüp yeniden açma alışkanlığı bunu üretiyor.
Boş porta ikinci sunucu aç, eskisini PID ile kapat.

`/tmp` altına kurulan önizleme kopyaları da aynı sebeple yasak: uçucu, yeniden üretilemez.
(Fable, 2026-09-07.)

## Önizleme sunucusu: `nohup … &` DEĞİL, harness'ın arkaplanı

`nohup npx next start -p 30xx &` bir Bash çağrısının içinde başlatılırsa süreç
**çağrının kabuğuyla birlikte ölür.** Aldatıcı olan şu: aynı tur içinde `curl` 200
döner, `ss -ltnp` süreci gösterir — yani "ayakta" diye doğrularsın. Sonraki turda
hiçbiri yoktur. 2026-09-08'de üç sunucu (dişçi, Sekoya, Ada) böyle kayboldu ve
kullanıcıya verilmiş canlı link ölü çıktı.

Doğrusu: **Bash aracını `run_in_background: true` ile çağır.** Süreç turlar arasında
yaşar, çıktısı bir dosyaya akar, harness bittiğinde haber verir. `&`, `nohup`,
`disown` gerekmez — komut doğrudan `npx next start -p <port>` olur.

Kontrol refleksi: bir sunucunun ayakta olduğunu **aynı turda** doğrulamak yetmez.
Kullanıcıya link vermeden önce sor: bu süreci nasıl başlattım? `&` ile başlattıysam
link bir sonraki mesajda ölüdür.

⚠️ Durdurma tarafı değişmedi: **PID ile öldür**, geniş desenle değil
(`ss -ltnp | grep ':<port>'` → `kill <pid>`). `pkill -f next-server` makinedeki
BÜTÜN Next sunucularını götürür.

## Gizli tarayıcı paneli ÖLÇÜM YAPMAZ — donmuş ara değer döndürür
Tarayıcı paneli gizliyken sayfanın **animasyon saati duruyor**: `requestAnimationFrame`
hiç ateşlenmiyor ve **CSS geçişleri de ilerlemiyor**. `getComputedStyle` o anki
DONMUŞ ARA DEĞERİ döndürüyor — GSAP tween'i `opacity: 0.39`da, `transition`lı bir
başlık çubuğu başlangıç renginde kalıyor.

Sonuç: sağlam kod "bozuk" ölçülüyor ve olmayan bir bug'ın peşine düşülüyor.
Ölçülmüş vaka: hero başlığı `opacity 0.395 / 0.052`de donmuş, 1.2 sn sonra aynı;
teşhis "GSAP ticker kırıldı" sanıldı — panel görünür değildi, hepsi bu.

**Kural:**
- Panel gizliyken **hiçbir hareket/geçiş ölçümü yapma.** Statik DOM (metin, rota,
  `naturalWidth`, layout kutusu) güvenli; zamana bağlı her şey değil.
- rAF'ın ateşlenip ateşlenmediğini bir saniyelik sayaçla test etme — o `await`
  hiç dönmez, aracı 45 sn timeout'a sokar.
- Zaten `## Doğrulama ekonomisi`: hareket yargısı kullanıcının. Kod kapıları
  (tsc · build · a11y · palet-kontrast) hareketten bağımsız ve yeterli.

**Ekran görüntüsü de eski kare verebilir.** Gizli panelde `screenshot` son boyanmış kareyi
döndürür: seçili kutu önceki seçenekte, yüklenmiş foto gri blok, bitmiş giriş animasyonu
yarı saydam görünür. Görüntüde tutarsızlık görünce (fiyat 23 kg ama çerçeve 5 kg'da gibi)
önce DOM'u oku (`input.checked`, `img.complete`, hesaplanmış stil); bug sanma. Kaydırmaya
bağlı (scroll-timeline) etkiyi `window.scrollTo` ile değil gerçek kaydırma girdisiyle
(`computer scroll`) sına; programatik kaydırmada kare üretilmez, değer değişmez görünür.
(Claude, 2026-12-10; Foton.)

Yan ders: chunk 500'leri / `ChunkLoadError` görünce önce **sunucu tazeliğini**
kontrol et. `next start` çalışırken `.next` yeniden derlenirse sunucu eski build
kimliğini servis eder. Çözüm: sunucuyu PID'le öldür → `rm -rf .next` → `next build`
→ yeniden başlat. Konsol kayıtları gezinmeden sonra da duruyor; hatanın
GÜNCEL olduğunu ağ listesinden doğrula.
(Fable, 2026-09-09; güzellik salonu template'i.)

## Dev sunucu öldürürken porta göre süz, listenin ilk satırına göre değil

`ss -ltnp | grep -oP 'pid=\K[0-9]+' | head -1 | xargs kill` yanlış görünmüyor
ama **porta bakmıyor**: `head -1` sadece listenin ilk pid'li satırını alıyor.
Bu makinede aynı anda 4-5 farklı projenin next-server'ı ayakta olduğu için
komut, kapatmak istediğin sunucu yerine başka bir projenin sunucusunu
öldürebiliyor — ve bunu sessizce yapıyor, hata dönmüyor.

Doğrusu:

```bash
ss -ltnp | grep ':3478'      # önce hangi pid olduğunu GÖR
kill <pid>                   # sonra onu öldür
```

`pkill -f "next start -p 3478"` da kullanılmıyor: harness'ın arkaplan
görevini de yakalayıp 144 ile düşürüyor (daha önce yaşandı).
