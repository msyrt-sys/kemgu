# Dalga 250 · H0

Taban `973a9b0c1`, görev `761011c63`. Çalışma dalı `codex/dalga250`.
Doğrudan koşum talimatı `src/` ve `selfhost/` değişikliğini yasaklıyor.
Bu nedenle KEMGU kaynak yamalarını `docs/drivers/codex250_yamalar/` altında
tutuyorum. Yalnızca `build/` altındaki kopyaya uygulanıyorlar. Ürün değişmedi.
Ölçümler 8 GiB sınırında. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. **Sayı ağaçları.** Eski tohum ile derlendi. 256 terimde 45 419 097 → 9 638 196
   LLVM komutu. İlk sürümde kapasiteyi yinelemek derleyici girdisinde bölge
   isteklerini 607 488 640 bayta çıkardı. İlk ayırmayla sınırlayınca 163 717 856
   bayt. Dört girdide bayt eşliği geçti. İç sınama çıkış 0, arşiv geçersiz
   kılmasını kaldırınca 19, sürümü ilerletmeyince 14. İlk seçici önizlemesi
   eşlenmemiş yama için tam takım seçti. Çalıştırma harita kaydına ertelendi.
2. **Çıplak işlevler.** Boş liste, ilk, orta, son, aradaki ve iki uçtaki
   eksik değerler geçti. Eşleşmede 0 döndüren aday çıkış 32 verdi.
   64/128/256/512 işlevde arama 64 255 / 148 888 / 341 041 / 771 594
   komut. Sonuncunun tabanı 13 874 129. Dört IR ve tanı aynı.
3. **Metin.** `tam64_str` için 455 515 → 0 birleştirme. Kapsam denetimini
   öne almak masaüstünde 212 006 birleştirmeyi değiştirmedi, elendi. Seçili
   ad çiftlerinin noktalı yazımını saklamak bu sayıyı 100 126'ya indirdi.
   Dört girdi geçti. Yıldız açılımında sıfırlamayı atlama çıkış 46.
   Sayıya 1 ekleyen bozma 41 verdi.
4. **Çocuklar.** Üç sabit biçim doğrudan düğüm kuruyor. Blok ve çağrılar
   ayrıştırıcı başına bir geçici tamponu bölüşüyor. 7 çocuklu iç çağrının
   dış dilimi korunuyor. İmleci 0'a döndüren bozma 51 verdi. Dört karşılaştırma
   geçti. Büyütme toplamı derleyicide 522 903 → 338 742, masaüstünde
   283 994 → 207 471. Seçili koşum belge15 üzerinde devam ediyor.
5. **Eşlik.** Eski tohumun kurduğu -O0 aday, depo derleyicisi ve ikinci
   kuşak aynı yamalı girdide 372 773 satır IR üretti. İkinci kuşağın yığın
   sınırı 900 KiB. 19 işlevdeki doğrudan ve dolaylı yazım sayıları kontrol
   edildi. 21 sürüm ve 4 ad sıfırlaması ayrı ayrı çıkarılınca her seferinde
   yapısal denetim kırmızı. Tam tarama ve ölçümler aşağıda.
6. **Kısa kapı.** İlk yardımcı betik mutlak geçici yol verdiği için
   `git apply` reddetti. Depoya göreli yol kullanıldı. İkinci denemede
   ana işlevin yorumdaki örneği de sayıldı. Tanım satırına sabitledim.
   Python kapısı 31,27 saniyede geçti. Beş ölçümde eski gözleme dönmek
   kırmızı. Üç hedefte başarılı ve hatalı örnekler iki kuşakta da aynı.
7. **Ek havuz.** Üç tur ve son bileşim aynı tohumla tekrarlandı. Ağaç ve
   çocuk denemeleri büyük iki girdide birlikte %3'ü aşmadı. Tek hanede
   işaretsiz sınama, derleyicide sayı yardımcılarını 10 648 439 → 6 774 264
   komuta indirdi. Yalnız sıfırı özel tutan deneme daha fazla bellek istedi.
   Kapı kopyasında sürümü artırmayan derlenebilir yama rc 1 ile durdu,
   iç sınama 0 yerine 14 verdi. İlk LTO ikilisi henüz bağlanırken elle
   başlatılan ek denetim çalıştırma izni bulamadı. Bağlamanın başarı kaydı
   geldikten sonra yeniden çalıştı. Yedi bozma 14/19/21/32/41/46/51 verdi.

## Son aday ve kapanış

İlk ve son bileşimin her birinde 5 750 kaynak × 3 hedef, 17 250 çift
geçti. Son sürüm 372 768 IR satırında sabit nokta, 754 tanıda eşlik
(624 hatalı örnek), yedi derlenebilir bozma ve iki altın tabloyu geçti.
[Ölçümler, yama sırası, yazıcılar ve bellek sınırı](../../docs/drivers/codex250_bulgular.md).
Son sürümde en kısa süreler derleyicide %3,16, masaüstünde %6,12 azaldı.
Derleyicinin tepe belleği 3 424 KiB arttı. Deney kopyalarının günlükleri
yerelde `build/d250.aR6mP8/` altında. Başlangıç 30 Aralık 2026 19.18 TSİ.

Paralel koşum eki nedeniyle her bölümde kendi ölçümlerini çalıştırdım.
Seçili koşumu bir kez başlattım, bölüm başına tekrarlamadım. İlk harita
altı kapı seçti. Sonraki mk kaydıyla eklenen köprü ve senaryo167 ayrıca
geçti. Yeni kısa kapı tek başına da çalıştırıldı. Tam, geniş ve dayanıklılık
takımları çalıştırılmadı. Altın sonuç kapısında QEMU süreçlerini yerel
`flock` ile sıraya aldım. Derleyici kurulumları eski tohumla yapıldı.
Dal değişmedi, push, PR, birleştirme ve rebase yapılmadı.

İlk `calistir_sabotaj158` envanterin bayat olduğunu bildirdi (rc 2).
Yüzey haritasının yazmasız kontrolünde tek değişiklik 479 → 480 kapıydı.
Dalga 250 envanteri yalnız başlık içerir. Belge aracı yalnız kökteki ve
`belgeler/` altındaki Markdown dosyalarını sayıyor, bu kümeye yeni belge
eklenmedi.

`make -j1 test_secili TABAN=973a9b0c1` rc 2. Belge bağlantıları, belge
kapısı, QEMU belge15 (8 kaynak ve 178 komut), kayıt ve seçici geçti.
Konak şemsiyesindeki Dalga 241 beklentisinde `utf8_ic` eksik.
[C250-002](../../docs/drivers/codex250_yamalar/C250-002.md) aynı taban
dosyalarıyla yeniden üretildi. Geçici öneride Dalga 241 hız sınamaları 5/5.
İzin dışı dosyalar korunarak kalan Dalga 250 kapıları ayrı çalıştırıldı.

## Ayrı kapıların son koşumu

Kök hedefler için `make -j1 <hedef>`, sürücü hedefleri için
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers <hedef>`.
Süreler tam saniyeye yuvarlanmış kabuk ölçümleridir.

| Hedef | Çıkış | Saniye |
|---|---:|---:|
| `calistir_chatgpt_kopru` | 0 | 69 |
| `calistir_derhiz250` | 0 | 23 |
| `calistir_derhiz245` | 0 | 11 |
| `calistir_codegen_bootstrap` | 0 | 11 |
| `calistir_altin_cikti` | 0 | 3 |
| `calistir_derleme_olcum` | 0 | 39 |
| `calistir_perf_bellek` | 0 | 1 |
| `calistir_olcum112` | 0 | 14 |
| `calistir_kusur235` | 0 | 3 |
| `calistir_kapi_kayit` | 0 | 4 |
| `calistir_kapi178` | 0 | 3 |
| `calistir_kapi_kapsam` | 0 | 1 |
| `calistir_tarif_tasinabilir` | 0 | 0 |
| `calistir_altin_sonuc` | 0 | 66 |
| `calistir_sabotaj158` | 0 | 2 |
| `calistir_senaryo167` | 0 | 6 |
| `calistir_uretilenler` | 0 | 6 |
| `calistir_belge_baglari` | 0 | 1 |
| `calistir_kapi_secici` | 0 | 11 |
| `lint` | 0 | 9 |

Köprüde kart ve 323 test geçti. Depo sabit noktası 372 213 satır,
altın çıktı 4 632 satır ve sıfır fark, altın sonuç 4 089 satır ve
12 bozma. Kayıt denetimi 1 277 canlı satır ve 1 058 ayrı kapı buldu.
65 üretilen dosya güncel. Kapanış kapılarında atlama yok, lint uyarısız.

Yüzey haritasını `python3 -B tools/kapi/yuzey_haritasi.py --yaz`,
envanteri `python3 -B tools/sabotaj/denetle.py --yaz` yeniledi.
Envanter denetimi yenilemeden önce iki defa rc 2 verdi. Sonuç 1 148
kayıt, 419 çözülemeyen satır, sıfır hata. Bu satırların dokuzu yeni
betiklerdeki dolaylı metin düzenlemeleri. Hedef ve adet statik araçla
çözülemedi, betikler her değişiklik için bir eşleşme arıyor. Geniş
koşum kaydı olmadığı için yerleşim, yaş ve kaynak farkı doğrulanmadı.
Üretilen iki dosya ayrı kapanış commit'inde. Kapsam kontrolü görev
commit'inden itibaren 19 yol. Çalışma 30 Aralık 2026 19.42 TSİ
civarında tamamlandı, yaklaşık 24 dakika.
