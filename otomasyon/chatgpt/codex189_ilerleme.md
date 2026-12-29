# Dalga 189 ilerleme

Taban 8d3e20d66 (görev commit'i, ebeveyn 703dedc51). Başlangıç 29.12.2026 22.26 +03. Yerel aarch64 konak, x86_64 TCG, QEMU 8.2.2. Paylaşımlı koşum eki uyarınca tam, geniş ve dayanıklılık takımları başlatılmadı.

## 1. Beş kapı

- 22.38 · Fare. İlk TCG yeşil. Aynı kaynakla `-icount shift=0` altında son −1 USB raporuna rağmen x=237, çıkış 3. Geçici numaralı dönüş 54 → masaustu.kem satır 9928. Arka yüzeyi olmayan sabit terminalde çoklu tıklama hasarını tam çizime bıraktım. Normal TCG ve icount ile dört tam 237→236 dönüşü geçti. Son çiftin ilk ve son hareket kayıtları arasında sırasıyla 23 ve 9 tik vardı. Kapı ayrıca iki tıklamanın bütününü 40 tikle sınadı. VT testi CHATGPT_DOGRULA OK. Seçici ön denetimi eşlenmeyen dosyalar nedeniyle tam takım istedi, tam takım çalıştırılmadı.

- 22.43–22.44 · Eski masaüstünü `DALGA36_TERMINAL_KAYNAK` ile geri verince normal TCG ve icount 0 kırmızı oldu. Birinde son metin gelmedi, diğerinde x=237 kaldı. İkisinde de masaüstü çıkışı 3.
- 22.44–22.47 · Ses. Kayıt kuyruğunu boşaltmadan alınan dosyalarda son parça HDA 47.510, AC97 47.784 karede kesildi. Ayrı sessiz akıştan sonra TCG ve icount 0 iki aygıtta da 48.000 + 48.000 kareyi birebir süreyle taşıdı.
- 22.51 · Görev. icount 0 hem tabanda hem düzenlemeden sonra yükün ilk satırında 15 etkin saniyeyi aştı. icount 3 ile 6.110 tik, 109,61 konak saniyesi ve seçim, iptal, sonlandırma geçti. G6'daki seçimin nedenini bu deney tek başına kanıtlamıyor.
- 22.51 · Öz derleme. İlk süreç 143 ile kesildi. İlk girdi 309,12 vCPU saniyesiydi. Aynı kapıyı bağımsız günlükle yeniden başlattım.
- 22.54 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers dalga43-gorev dalga43-kilit calistir_dalga36_fare dalga45-muzik` sıralı, 182,08 sn, dört kapı yeşil. Görev 6.139 tik, kilit 3.128 tik. Fare dört kez 237−1=236. HDA [32,49,50], AC97 [30,50,50]. Tam çalınan dört akışın her birinde 48.000 kare.

- 23.02 · Öz ret yolunun ayrı icount 0 deneyi 29,39 sn. 23.532 ofseti, 10/0/0 ms, üç kez 1.307.312 bayt. İlk uzun kaynak 289,95 vCPU sn, bu aşamada ikinci girdi sürüyordu.

- 23.09 · `-icount shift=0` ile kilit de geçti. 3.132 tik, tüm kapı 59,13 konak saniyesi.

- 23.16 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers dalga56-oz` 24 dk 58,243 sn, rc=0. İkinci girdi 1.093,34 vCPU saniyesi sürdü. TCG tekrarları 30/20/30 ms, üç kez 1.307.312 bayt. IR reddi, 42 çıkışı, tahsis reddi, 64 KiB ve 131.073 bayt sınamaları geçti. Beş ana kapının tümü yeşil.

## 2. Saatler ve tarama

- `calistir_senaryo167` geçti. 374 betik, 228 senaryo. `python3 -B tests/qemu/bekle111.py` yapay saatler ve -S ile durmuş QEMU dahil geçti. Gerçek durmayı 15,01 sn içinde gördü.
- `calistir_chatgpt_kopru lint calistir_tarif_tasinabilir` 83,06 sn, dil kartı ve 322 test, 157 tarif dosyası geçti. `calistir_kapi_kayit` 994 farklı kapı gördü, `calistir_kapi178` 10 sınama ve bozma örnekleriyle geçti.

- Ek geçişler. `calistir_dalga31_x86 DALGA31_X86=parola` ve `calistir_bm_x86_girdi15` geçti. `calistir_arm_bosta106` GICv2 ilk karede kırmızı. Eski ve yeni masaüstünde aynı çekirdek tahsis paniği. PC 0x4013a12c, `kem_dizi_buyut`. İlk kare beklemesi artık UART paniğini öne çıkarıyor. Çekirdeğe müdahale edilmedi. Tabanın kâhinleri ve ürünüyle 60 sn sonunda `İlk kare`, yeni kodla hemen `İlk kare öncesi panik` gözlendi.
- 23.07 · `calistir_dalga31_x86 DALGA31_X86=zaman`, `calistir_dalga33_x86 DALGA33_X86=takvim`, `calistir_bm_x86_smp_tik` geçti. 59/300/757 tik ve dört çekirdekte 151'er tik. 69,17 sn. Takvimde aynı yardımcının kullanıldığını senaryo denetimi yakaladı. Çağrıyı taşıdıktan sonra denetim de geçti.
- 23.08 · `tests/qemu/ag109.py aarch64 --adet 2` yerel ARM KVM ile 19,76 sn. İki aygıtta iki tur, e1000e ve virtio-net-device dosyaları 61.440 bayt birebir. Bu kısaltılmış bir provaydı.

## 3. Bozmalar

- `make -j1 calistir_genis189` 11 sınama geçti. İlk sekizine ARM ilk kare, SMP ve zamanlanmış iş denemeleri eklendi. İki yapay hızda saati durdurdum, son tiki, göreli hareketi, E0 sonrasını veya satır seçimini düşürdüm. Öz ölçümünde zaman ve bellek sınırlarını, seste kesik ve içi bozuk veriyi ayrıca sınadım.

## 4. Son yeşil

- `python3 -B tests/qemu/genis189.py` 441 kapı buldu. Boş yerel geçmişte her kapıya uyarı verdi. Eski, yeni, başarısız, çalışmamış ve gelecek tarihli örnekler geçici dizinde sınandı. Takım koşmuş gibi kayıt üretilmedi.
- 23.06 · Gerçek kısmi rapor. Dört kapı `ZAMAN_KAYDI` ile tekrar geçti. Fare 13,916 sn, kilit 47,923 sn, görev 90,465 sn, ses 24,446 sn. `tools/kosucu/surucu_raporu.py` çıktısını `python3 -B tests/qemu/genis189.py --rapor build/189/dort.tsv` ile aldım. 2026-12-29 20.06.38 UTC, spark-3be1. Dört güncel, 437 kayıtsız.

- 23.16 · Öz kapısı için `build/189/oz2.log` içindeki gerçek `time` ölçümünü ve `oz2.rc` çıkışını doğruladım. Bunları çıkış dosyasının tarihini koruyarak `build/189/oz.tsv` biçimine dönüştürdüm. İçeri alındıktan sonra `build/189/bes.tsv` içinde beş güncel, 436 kayıtsız. Bu yerel kayıtlar `build/` altında.

## Kapanış

- `calistir_belge_baglari` ve `make -j1 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154` geçti. Envanter denetimi yalnız kökte ve `belgeler/` altında yer alan Markdown dosyalarını kabul ediyor. O iki konuma belge eklenmediği için 189 TSV'si yalnız zorunlu başlığı içeriyor.
- Paralel koşum ekinin kapı listesi kullanıldı. `test_secili` çalıştırılmadı. `python3 -B tools/kapi/kapi_secici.py --taban 8d3e20d66` ile eşlemeleri denetledim. İlk denetimlerdeki eksik eşlemeler ve çift desen giderildi. Son önizleme 34 hedef seçti. Uzun takım, geniş takım ve tam takım çalıştırılmadı.
- Derleyici kusuru saptanmadı. G6 ve x86 KVM doğrulaması bu koşumun dışında. Derleyici, çalışma zamanı ve görev metni değişmedi.

- 23.12 · Son kodla `dalga43-gorev` icount 3 tekrarı 168,72 sn, geçmiş 6.110 tik / 114,03 sn. Seçim, iptal, sonlandırma ve çerçeve iadesi geçti.
- `python3 -B tools/sabotaj/denetle.py --yaz` ile envanteri ve `make -j1 uretilenler_yenile` ile iki haritayı bir kez yeniledim. Haritaların sürücü tablosundaki değişiklik 24 satıra yalnız yeni kapının eklenmesi. Üç dosya son ayrı commit'te.
- Son `make -j1 -k calistir_genis189 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir calistir_senaryo167 lint calistir_chatgpt_kopru` 115,39 sn, rc=0. Kısa kapı 11 sınamayı 1,83 sn içinde geçti. 65 üretilen dosya güncel. 916 canlı eşleme, 994 kapı. Dil kartı ve 322 test geçti.
- `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapi178` 1,95 sn ve `make -j1 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154` 6,19 sn, ikisi de rc=0.
- Uyarılar. Sabotaj158 envanterinde 845 kayıt ve 121 çözülemeyen kayıt, 0 hata. Tam geniş koşum kaydı olmadığı için yerleşim ve yaş doğrulanamadı. Bütçe kapısındaki 58 koşucu sınamasından biri `shellcheck` kurulu olmadığı için atlandı.
