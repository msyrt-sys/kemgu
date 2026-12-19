# CODEX GÖREVİ 61 — Masaüstü hedefi 24. adım: okuyucu tarayıcı T3 (sayfa içi stil, formlar, resimler, oturum)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Okuyucu tarayıcı
(JavaScript YOK) serisi: T0 güvenli çerçeve tamponu (Dalga 58), T1 HTML/DOM/CSS ayrıştırma ve hesaplanmış stil (Dalga 59,
`belgeler/Tarayici_T1.md`), T2 kutu ağacı, yerleşim, sınırlı yüzeylere çizim ve HTTP/HTTPS sayfa getirme + masaüstü
"Okuyucu" uygulaması (Dalga 60, `belgeler/Tarayici_T2.md`).
Bu dalga T3: T2'nin "Bilinen eksikler" listesini kapatır — sayfa içi/harici stil, formlar, resim indirme ve çözme, çerez ve
oturum, parça konumu, sayfada bul. Ağdan gelen her bayt düşman kabul edilir:
yeni stil/form/resim/çerez dosyalarında `güvensiz` = 0 (envanter kapısına sıfır tavanla kayıt), her boy/derinlik/sayı sınırlı.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `runtime/mimari/x86_64/kem_acpi_uefi.kem`,
`test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem` içinde USB klavye döngüsü
(`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok) ve `kb_usb_bozuk`. Bulgu varsa yalnız `codex61_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-55 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex61_bulgular.md`'ye **C61-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 61 dakikada ilerlemezse `codex61_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-55 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex61_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga61`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Stil kaynakları (ÖNCE BU)
1. `<style>` gövdeleri (T1 bunları atlıyordu) ve `style=""` özniteliği; basamaklama sırası: okuyucu varsayılanı < harici <
   `<style>` (belge sırasıyla) < `style=""`; `!important` alt kümesi. Kâhin: hesaplanmış stil dökümü ≥80 örnek, iki derleyici;
   beklenen değerler Python'da AYNI kurallardan üretilir.
2. `<link rel=stylesheet>`: aynı köken + https→http indirme YASAK, boy/sayı sınırı (sayfa başına en çok N stil dosyası, toplam
   bayt tavanı), zaman aşımı; başarısız stil sayfayı engellemez, tanı sayacı artar. Yerel 127.0.0.1 sunucusuyla kâhin.
3. Düşman girdiler: dev `<style>`, binlerce kural, iç içe `@media`/`@import` (desteklenmiyorsa açıkça yok sayılır ve sayılır),
   yorum içinde kapanmayan blok; tohumlu bulanık kapı (5.000 sayfa) sonlu adımda biter.

## B. Formlar
4. `<form>`, `<input type=text|password|checkbox|radio|submit|hidden>`, `<textarea>`, `<select>` (tek seçim), `<button>`,
   `<label for>`. Odak sırası (Tab/Shift+Tab), metin düzenleme (imleç, Backspace, Delete, Home/End), parola alanı yıldız gösterir
   ve parola değeri hiçbir döküme/günlüğe/ekran görüntüsüne yazılmaz (negatif kâhin: döküm ve seri çıktıda düz parola YOK).
5. Gönderme: GET (sorgu dizgisi) ve POST `application/x-www-form-urlencoded`, doğru yüzde kodlama (UTF-8). https sayfadan
   http'ye form gönderimi açık uyarı ister; parola alanı olan form http üzerinden gönderilmez (açık hata). Kâhin: yerel sunucu
   gelen gövdeyi kaydeder, Python aynı kodlamayı üretip karşılaştırır.
6. Okuyucu uygulamasında form etkileşimi: tıklama ile odak, klavye girişi, gönder düğmesi, Enter ile gönderme. Ekran
   görüntüsü kâhini.

## C. Resimler
7. `<img src>` indirme: aynı köken + sınırlı boy/sayı; depodaki mevcut BMP/PNG çözücüleri kullanılır (yeni çözücü yazılmaz,
   yoksa yalnız BMP + PNG alt kümesi `güvensiz`=0 ile). Piksel boyutu tavanı (genişlik×yükseklik), `width`/`height`
   öznitelikleriyle en yakın komşu ölçekleme; çözülemeyen resim alt metin kutusuna döner.
8. Düşman resimler: dev boyut başlığı, kesik veri, bozuk sıkıştırma, sonsuz chunk; bulanık kapı (tohumlu, 2.000 dosya) —
   panik yok, bellek tavanı aşılmaz. Reftest: Python'dan üretilen beklenen piksel.

## D. Oturum ve gezinme
9. Çerezler: `Set-Cookie` alt kümesi (Path, Max-Age/Expires, Secure, HttpOnly, SameSite=Lax varsayılan), host başına ve toplam
   sınır, üçüncü taraf çerez YOK, Secure çerez http'ye gönderilmez. Kalıcı değil (yalnız oturum belleği). Kâhin: yerel sunucu
   gelen Cookie başlığını kaydeder.
10. Parça konumu (`#id` ile atlama), sayfada bul (Ctrl+F, büyük/küçük harf duyarsız Türkçe dahil: İ/ı/I/i kuralı açıkça
    belgelenir), geçmiş (geri/ileri) form durumunu korumaz — belgelenir. Ekran görüntüsü kâhini.

## E. Teslim
11. Yeni dosyalarda `güvensiz` = 0; sınır sabitleri tek yerde (`butce.kem`/`sinir.kem`). `belgeler/Tarayici_T3.md`: mimari,
    sınırlar, güvenlik kararları (parola, çerez, karma içerik), bilinen eksikler.
12. Yük taraması: değişen kapı aileleri. İki ardışık yeşil tam takım; `codex61_ilerleme.md`, `codex61_bulgular.md`; draft PR.

## Ek havuz
1. Orantılı yazı tipi YOK (indirme yok) — bunun yerine kalın/italik sentetik çizim (PSF'den türetme) + reftest.
2. Yatay kaydırma ve geniş sayfa; görünür bölge dışı satırı planda atlama (T2 "her kaydırmada tüm planı tarar" eksiği).
3. Okuyucu için yer imleri: kullanıcı dosyasına (KEMGU dosya sistemi) yazılan sınırlı liste, bozuk dosyaya dayanıklı okuma.
