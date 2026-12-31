# Dalga 282 ilerleme notu

31 Aralık 2026, ARM64 Linux. Başlangıç 03.42, h0/k121 ve görev 4beba9545.
Elle kurulan ikililer ve make çağrıları /home/msyrt/sinirli.sh altında.

- [x] 1 · 03.51 · 93 rapor, 221'in 74 örneği ve 33 yakın ret, 1667 ve 520m kabul. Taban 5.789 dosyada 3.503 kabul ve 2.286 ret, 7 üretim reddi. make -j1 test_secili TABAN=h0/k121 geçti. İki hedef, BELGE15 8 kaynak 178 komut, atlanan kapı yok.
- [x] 2a · C282-001 · Beş ithal kapanışın dış simgesini kaldırınca boş program ve paralel ithalatı 76.393 baytta eşitlendi. Önce 92.241. Taban bag.py dış simgede kırmızı, adayda iki program iki eniyileme düzeyinde geçti.
- [x] 2b · C282-002 · Tamamlamada konum tablosunu ertele. 245 sayacıyla tek isteğin ek komutları 100, 1.000 ve 10.000 yorum satırında 667545 → 459870, 4531226 → 2469578, 43168182 → 22566570. Üç ham yanıt birebir aynı. Ardından belge simgesi konumu doğru.
- [x] 2c · C282-003 · Dört yerel okuma üst düzey düzenlemeden çıktı. Tanım, başvuru, yeniden adlandırma ve yeni adı yakalama denetimleri geçti. Taban üst düzey başvuruda kırmızı. İlk denemedeki her okumada bağ yığını arama yerine yalnız imleçteki adı izledim. Eski tohumla kuruldu.
- [x] 2d–f · 03.54 · C282-004/005/006. T012 iki, T049 sekiz, M001 üç ret ve aynı sayıda onarım. 269'un beş eksik örneğinde 0 → 5 ayrıntılı not. Kod, başlık ve konum korunuyor.
- [x] 3 · 03.55 · Kural kararları ayrı sayfada. 2 ve 3 sonunda h0/k121 seçimi test_tumu olduğundan yalnız seçim sorgulandı. Paralel koşum talimatıyla bu hedef çağrılmadı.
- [x] 4 · 03.58 · Desen bağı komşu kola geçmiyor. 13 örneğin notu gerçek dil sunucusunda da görünüyor, onarıldığında siliniyor. C282-007 ve 008 birlikte geçici kaynakta kuruldu. 46 sözcük ve eksik modül başına tek T040 doğrulandı. Donuk beklentiler kapsam dışında olduğundan iki yama öneri olarak duruyor. git apply --check geçti. Seçim yine test_tumu, çalıştırılmadı.
- [x] Ek havuz · 269'da 5/6 kalan üç tanı ailesi. İkinci turda sırasız alan, Türkçe yöntem ve iç sonuç. Üçüncü turda Türkçe desen, üçüncü parametre ve üç basamaklı yol. Her turda not 0/3 → 3/3, altı onarım kabul.
- [x] 5 · 04.02 · Taban ve ürün 5.789 girdide 3.503 kabul, 2.286 ret, 0 ön yüz ve döküm farkı. 27 dosyada yalnız ek not. 3.450 aynı IR, 46 dosyada yalnız 95 ithal kapanışın iç bağlaması, 7 aynı üretim reddi. Bu 46 dosyanın her biri arm64 ve x86_64-none hedeflerinde de aynı IR. Son ikililerde boy ve komut ölçümü tekrarlandı. Seçim test_tumu, çağrılmadı. Ortak h0/k121 ilerledi, dalın tabanı ve ortak ata f577e24ab.
- [x] 6 · 04.02 · 4ec827404 sonrasında harita ve kapı denetlendi. İlk kapı 7 sn, 22 kırmızı. Taban ikilisi kullanılmayan dış simgede kaldı. Kayıt 1.089 kapı, 94 gerekçeli istisna, kapsam 631/631, 178'in dört bozması yakalandı. Seçim test_tumu, çalıştırılmadı.
- [x] İlk doğrulama · Eski tohumdan kurulum, iki kuşak 378.547 IR satırı ve 754 tanı girdisi geçti. Kusur256 4 sn, tanı269 6 sn, uygunluk239 33 sn, lig276 1 sn, derhiz277 3 sn. Altın sonuç 148 sn ve 4.092 kayıt, köprü 79 sn ve 323 test. İlk denetimde 158 envanteri, kapı yüzey haritası ve altın insan iletilerinin 20 satırı bayattı. Otomatik yenileme kapanışa bırakıldı.
- [x] Ek inceleme · 04.05 · Altın tanıları açınca C282-009 ortaya çıktı. İlk ürün dört adaş modül örneğinde iç ad döndürdü. Yeni işlevin ilk denemede geçici düzenleme betiğinden kaynağa aktarılmaması T002 verdi. Tanımı ekledim ve aynı tohumla tekrar kurdum. Dört ret ve dört onarım geçti. İç adı geri getiren bozmayla birlikte 26 kırmızı. Seçim test_tumu, çalıştırılmadı.
- [x] Ek LSP · tools/lsp/kos.py ile başlangıç ve ilk ürün 57/58. C282-010 T020 bildiriminin konumu tabanda da eski beklentide yok. C282-007 denemesinde eski sözcük listesi nedeniyle 56/58. Tanıkları, yama önerilerini ve dış beklentileri ayrı kaydettim.
- [x] Ek sınama · 04.09 · C211'in iki örneği kabul. C230-001 / C233-008 için dalga53_arm_llvm.elf_derle ve 2.599 baytlık dalga56_arm.girdi_nesnesi kullanıldı. Önbellek kapalı, konuk açılmadı. 1.824.856 baytlık iki ELF de bölüm ve izin denetiminden geçti. İlk belge ve taşınabilirlik denetimleri geçti.

## Teslim koşumu

Son kaynak 19371b641. Kurulum 04.05.17–04.09.32, make -j1 build/kemgu.
Kapılar make -j1 -f Makefile -f tests/drivers/Makefile.drivers ile
tek tek çağrıldı. Süreler saniye çözünürlüklü, hız kıyası için kullanılmadı.
QEMU çağrıları tekilleştirildi. Altın sonuç aracında bir işçi,
altın çıktı aracında iki işçi kullanıldı.

| Kapı | Süre (sn) | Sonuç |
|---|---:|---|
| calistir_kusur282 | 10 | 60 sn sınırında geçti. 26 kırmızı, 19 çift ve 4 adaş modül çifti. DIZIN282 satırları geçici sayacın çıktısı |
| calistir_codegen_bootstrap | 16 | 378.599 IR satırı ve 754 dosya aynı, 624 hatalı |
| calistir_kusur256 | 5 | 11 bozma, 10/10 ipucu, 20 bozuk örnek ve onarımları geçti |
| calistir_tani269 | 8 | 264 ret, 40 onarım, 39 bozma geçti |
| calistir_uygunluk239 | 32 | 500 madde, 316 yürütme, 18 beklenen panik geçti. C239-001 sürüyor |
| calistir_lig276 | 2 | 2 × 12.000 girdi, 2 × 40 panik ve arama bozması geçti |
| calistir_derhiz277 | 3 | Altı tavan, iki IR ve bir tanı geçti |
| calistir_altin_sonuc | 135 | 4.092 kayıt, 16 çekirdek birimi geçti. Beş üyelik/kaynak ve yedi sonuç bozması yakalandı |
| calistir_altin_cikti | 9 | 4.634 kayıtta 0 fark |
| calistir_sabotaj158 | 3 | 23 sınama, 1.262 kayıt, 533 çözülemeyen, 0 hata. Geniş koşum kaydı yok uyarısı |
| calistir_kapi_kayit | 6 | 1.448 canlı satır, 1.089 kapı ve 94 gerekçeli istisna geçti |
| calistir_kapi178 | 3 | 10 sınama ve dört bozma geçti |
| calistir_kapi_kapsam | 2 | 631 çağrı kalıbı ve giriş geçti |
| calistir_uretilenler | 5 | 65 dosya güncel, 0 yenileme |
| calistir_belge_baglari | 2 | 164 belge, 58 tarihsel veya dış ad, 40 kısa ad geçti |
| calistir_tarif_tasinabilir | 0 | 252 dosya geçti, bir saniyeden kısa |
| lint | 10 | Uyarısız geçti |
| calistir_chatgpt_kopru | 77 | Dil kartı ve 323 test geçti |

Son eşlik taraması ilk ölçümle aynı. İki çıplak hedef dâhil 46 dosya
listesi yeniden üretildi. Üç boyutta istek ve yanıtlar, komut sayıları
ve iki programın text ölçümleri tekrarlandı. Ek dil sunucusu koşumu
57/58. Tabanla sonuç satırları aynı, RSS aralığı farklı. C282-010 açık.

Son üç tablo yalnız araçlarıyla üretildi. tools/altin/cikti.py --yenile
ile 20 insan iletisi, tools/sabotaj/denetle.py --yaz ile yalnız bu dalganın
16 dolaylı aday satırı, make -j1 uretilenler_yenile ile kapı yüzeyinde
510 → 511. İlk ek karşılaştırma ret özetinin stdout üzerinde olmadığını
varsaydığı için durdu. İki sürümün stdout eşitliğini ve stderr içinde
yalnız yeni notları denetleyerek 20/20 doğruladım. İç ek kalmadı.
158'in statik taraması dolaylı adayları çözemiyor. Kapı değiştirme
yerlerinin sayısını denetliyor ve derlenen bozmaları çalıştırıyor.
Geniş koşumun yerleşim, yaş ve kaynak kıyası doğrulanmadı.

Paralel çalışma talimatı uyarınca tam, geniş ve dayanıklılık takımları
çalıştırılmadı. Kayıt raporundaki takım adları harita sayımlarıdır.
Seçici ilk bölümden sonra her seferinde tam takımı seçti.
Ortak h0/k121 ilerlediği için kapsam görev ebeveyni f577e24ab ve
h0/k121...HEAD ile denetlendi. Görev metni 4beba9545 ile aynı.

Kapanış 04.14. Yaklaşık 32 dakika. İstenen 18 hedef geçti, atlanan hedef yok.
