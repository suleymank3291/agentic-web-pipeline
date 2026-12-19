# Zanaat — Frontend Tipografi (agent-ortak)

> **TETİK** — Harflere kontur/çerçeve/derinlik efekti istenen her işte, koda başlamadan bu kural uygulanır.
> **KANONİK** — Bu dosya (hata 2× yaşandı: bake&joy hero'da Codex çözdü, ders paylaşılmayınca DTL'de Claude tekrarladı).

## Harfe dış çerçeve: `WebkitTextStroke` DEĞİL, 8-yönlü text-shadow

**Belirti:** Konturu `WebkitTextStroke` ile verirsen — özellikle italic serif (Cormorant vb.) fontlarda — stroke glifin İÇ parçalarının da konturunu çizer: harfler birden fazla parçadan oluşuyormuş gibi görünür.

**Çözüm — sadece dış çerçeve:**
```css
/* c = çerçeve rengi */
text-shadow:
  1px 0 0 c, -1px 0 0 c, 0 1px 0 c, 0 -1px 0 c,
  0.7px 0.7px 0 c, -0.7px 0.7px 0 c, 0.7px -0.7px 0 c, -0.7px -0.7px 0 c;
```
Altına derinlik/glow shadow eklenebilir (bake&joy DTL: `0 3px 0` + soft glow). Kalın çerçeve gerekiyorsa yön sayısını artır — stroke'a dönme.

## Tam genişlik SVG yazı bandı: yüksekliği width oranına bırakma

**Belirti:** `width="100%"` + `preserveAspectRatio="meet"` ile kurulan SVG text banner, geniş desktop'ta intrinsic viewBox oranıyla dikeyde de büyür; bant aşırı kalınlaşır veya sayfa ritmini bozar.

**Çözüm:** Yazıyı `textLength` ile ene oturt ama SVG/section yüksekliğini ayrı bir `height: clamp(...)` ile sabitle. Gerekirse `preserveAspectRatio="none"` kullan; böylece genişlik dolarken üst-alt çerçeve boşluğu kontrollü kalır. (Codex, 2026-07-15, drool AraYazi dersi.)

## Esnetilmiş marka yazısı (`scaleX`) — transform KUTUYA değil, en iç METNE

**Belirti:** Marka imzası `transform: scaleX(1.22) scaleY(0.86)` bir yardımcı sınıfla veriliyor
(`.marka-yazi`). Bu sınıf butona / kart kutusuna / etiket sarmalayıcısına konunca:
komşu elemanlar birbirine biner, `gap` ne kadar açılırsa açılsın çakışma geçmez.

**Kök sebep:** `transform` **layout genişliğini değiştirmez** — eleman yerleşimde eski enini
işgal eder ama %22 daha geniş ÇİZİLİR. `<a>` gibi bir kutuya konursa kutunun kendisi
(zemin, çerçeve, hap kenarı dahil) esner ve taşan yarım genişlik komşunun üstüne düşer.

**Kural:** Ölçek sınıfı **daima en iç metin `<span>`'ine** verilir, kutuya asla:
```tsx
<a className="rounded-full px-8 py-3.5 ..."><span className="marka-yazi-orta">WhatsApp</span></a>
```
Böylece esneme padding'in içinde kalır. Ortalanmış metinde `transform-origin: center`
varyantı kullanılır (`left` origin ortalanmış yazıyı sağa kaydırır).

**Yan belirtiler (aynı kök):** eyebrow'un iki yanındaki kılcal çizgilerin üstüne binmesi ·
karusel yan etiketlerinin çakışması · ikon + etiket satırında yazının ikonun üstüne gelmesi.
Bunlar `gap` büyüterek değil, transformu metne indirerek çözülür.

(epster.co, 2026-07-28 — aynı kök 4 farklı yerde tekrarlandı: BolumBasligi, SosyalMedya
etiketleri, Yorumlar Google satırı, İletişim hap butonları.)

### `.marka-yazi` ile `flex` aynı elemanda olmaz

Sınıf `display: inline-block` tanımlıyor. Aynı elemana Tailwind'in `flex`'i verilince
hangisinin kazandığı CSS sırasına kalıyor; sınıf kazanınca `gap` sessizce ölür ve
kelimeler bitişik çıkar ("PROTEİNLİEKSTRALAR"). Sarmalayıcı ayrı olmalı:
`<div class="marka-yazi-orta"><div class="flex gap-…">…</div></div>`.

Aynı ailenin diğer yüzü: scaleX'i **kelime kelime** vermek de yanlış. Transform layout
genişliğini büyütmediği için her kelime kendi kutusundan taşar, ayraç aralıkları kelime
uzunluğuna göre asimetrik olur. Bir dizide scaleX **satırın tamamına bir kez** verilir —
aralıklar da onunla birlikte ölçeklenir.
