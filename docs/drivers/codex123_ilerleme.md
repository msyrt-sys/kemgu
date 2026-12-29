# Dalga 123 · H2, H3 ve H8

Başlangıç 28.12.2026 17.00 TRT. Taban `h3/oneri118` (8d7ac1c1), görev d407e260.
Derleyici deneyleri yalnız `build/oneri` altında, seri ve 2 GiB kapsamda.
Önce 4.809 dosya (2.875 kabul) tarandı. P318b geçerli, T022 stderr de yazıyor.
Karşılaştırma her iki akışı saklıyor. `--checkdump` sıfır döner, ret için `--check` ayrıca ölçülür.
Kabuğun tek kaynak dosyası bağımsız program değil. UEFI betiğindeki RT sırası,
tahliye, x86_heap_bagla ve `--check --mimari x86_64-none --tahliye` ile birleşik giriş kabul edildi.

- 17.07 · A1 · İç içe kayıp, bozuk ve giriş çevrimi dahil altı örnek. IR ve 4.809 döküm eşit.
  İlk denemede -O2 -flto bağlama 4 dakikayı aştı. Ayrı öneriler için aynı bayraklı
  -O1 kontrol ikilisiyle eşleştirilmiş CPU ve tepe RSS karşılaştırması yapılacak.
- 17.14 · A2 · 12 karışık örnekte T040 kaldı. 03 ve 04'te yanlış yazdırma yardımcısının
  ürettiği fazladan T001 giderildi. Her iki önerinin insan çıktısı kapısı da 49 örnekte
  geçti. Yamayı dışarıda bırakan tek taraflı kontrol A1'de döngüde, A2'de 01'de rc=1.
  A2 sabit nokta ve 4.815 döküm eşit. Seçici QEMU isteyen belge15 ve içte -j10
  seçtiğinden paralel ek uyarınca yalnız izinli kapılar doğrudan çalıştırılıyor.
- 17.21 · B3 ve B3b · Her ikisinde iki kuşak IR ve 4.831 döküm eşit. 55 örnekte
  kararlar doğrulandı. Yamasız denetim sırasıyla alan ve ardışık UTF-8 örneklerinde kırmızı.
  Tabanın dört L013 dosyasından yalnız m2_03_karisik sayısı değişti. A sonrası kayıt,
  kapsam (631/631), belge ve bağ kapıları geçti.
- 17.24 · B4 · 4.846 döküm ve iki IR eşit. 292 bozma, 231 doğru öneri, yanlış yok.
  Uzak ad kontrolünde ayrılmış sözcük P046 üretti. Sıradan ada geçildi ve T002 şartı
  eklendi. 55 örnek geçti, yamasız karşı deneme degistir örneğinde rc=1.
- 17.28 · B5 · İki kuşak ve 4.874 döküm eşit. 749 T001'in 583'ünde tip çifti var.
  Soru işareti yok. 55 örnek geçti, yamasız alan kontrolü rc=1.
- 17.31 · C6 · İlk TSV'nin 39 satırı kaynak ve koduyla yeniden üretildi. Aynı satırdaki
  yinelenen kod bir kez sayıldı. 23 doğrudan açıklama, iki grupta 16 ikincil satır.
  P220 ayrı örnekte. Tabanın 394 inceleme dosyasını mevcut harita bulamıyordu.
  Köprüde insan/makine kararını ve ilk tanıyı eşleştirdim. Kart ve 322 test geçti.
  Eklenen son 1:1 çakışma örneği C123-001'i gösterdi. Altı tekil ikilinin eksik kalan
  yeni dosyalarını da karşılaştırdım, her biri için 4.875/4.875 aynı.
- 17.32 · C7 · Kitap mevcut iletileri anlatıyor. İlk düzyazı denetiminde derste
  sınanmayan üç kod adı reddedildi. Yükleme durumunu bugünkü iletiyle açıkladım.
  15 olumlu, 15 ret, 141 açıklamalı standart kütüphane örneği geçti.
- 17.42 · C7 ek denetim · Kitabın 13 birim testinden test_tani_sikligi tabandaki
  LR002 başlığını reddetti. LR002 örneklerini 05-tekkez dersine taşıdım ve ilk
  yirmideki T007 için sayıdan alan okuma örneği ekledim. İki kitap tarifini
  doğrudan çalıştırdım. ornek_test.py 13/13, ornek_denetle.py 107 koşum,
  32 ret, sıfır parça ve 141 açıklamalı örnek geçti.

## D8 · Birleşik deneme ve kapanış

- 17.28–17.36 · Altı bağımsız `git apply --check` geçti. Aynı kopyaya
  1, 2, 3, 3b, 4, 5 sırasıyla uygulandı. İki kuşak LLVM çıktısı `cmp` ile
  eşit. İkisinin de SHA-256 değeri
  `703e78f63ed90615fafbace5a81d1b97cc4de393f6a0f9b31a6eb6518742a4c9`.
  `--checkdump` 4.875/4.875 aynı (2.882 kabul, 1.993 ret).
  56 örnek geçti. Önce/sonra tablosu 39 satırda birebir aynı kaldı.
  Birleşik kopyada da 292 bozma, 231 öneri, sıfır yanlış ve T001 tip
  çiftleri tüm tabanda 583/749, check_korpus içinde 466/596.
- 17.35–17.44 · [Ölçüm ve uygulama sırası](codex123/SIRA.md) beş diziyi de
  gösteriyor. İlk beş çiftte CPU −%1,09, 21 çiftte +%1,89. İkinci dizide
  geçen süre +%2,03. İki çekirdekte 41'er çiftte CPU +%0,58 ve +%0,48,
  geçen süre −%0,03 ve +%1,53. 100 çiftlik dengeli karşılaştırmada geçen
  süre +%0,65, CPU +%0,17, tepe RSS +%0,12. Son dizi %1 bütçesi içinde.
  Önceki iki aşım saklanmadı. Geçen süre de artık araçta sınanıyor.
- 17.44 · `make -j1` ile `calistir_kapi_kayit` (925 kapı),
  `calistir_kapi_kapsam` (631/631), `calistir_belge_baglari`,
  `calistir_belge_kapisi` ve `lint` geçti. `calistir_chatgpt_kopru` kart ve
  322 testi geçti. 394 inceleme dosyasında karar ve ilk tanı insan ve
  makine çıktısında eşleşti. `tools/kapi/yuzey_haritasi.py` 4.875 dosya
  ve güncel haritayı doğruladı.
- `calistir_uretilenler` iki denemede de [C123-002](codex123_bulgular.md)
  nedeniyle kırmızı. Üretici tabandaki G42 kodunu okuyamıyor. Sıradaki beş
  türev ayrıca üretildi ve eşleşti. `calistir_kitap` ve `calistir_kapi_secici`
  bu önkoşulda kaldı. Kitabın iki tarifi ve `tools/kapi/secici_ornekleri.py`
  doğrudan geçti. Tanı dizini, G42'yi de okuyan geçici kopyayla yenilendi.
- `python3 -B tools/kapi/kapi_secici.py --taban h3/oneri118` ortak
  `dogrula.sh` için tam takımı seçti. `test_secili` ayrıca içte -j10 kullanıyor.
  Paralel koşum eki ve görevin sınırları uyarınca tam takım, QEMU ve bu
  seçim çalıştırılmadı. Kapılar seri çalıştırıldı. Ek havuz belirtilmemiş.
