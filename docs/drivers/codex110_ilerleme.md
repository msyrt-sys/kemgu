# Dalga 110 ilerlemesi

Çalışma dalı `codex/dalga110`, ilk görev commit'i `daeeb651`, devamın başlangıcı `869b452c`.
Konak Linux aarch64. Saatler İstanbul. Devam notu gereği B yok, QEMU ve tam takım yok.
Kök Makefile sürücü parçalarını tek tek içeriyor. Yeni kapılar için
`make -j2 -f Makefile -f tests/drivers/Makefile.drivers HEDEF` kullanıldı.
Her bölümde seçicinin kararı önce `python3 tools/kapi/kapi_secici.py --taban daeeb651` ile okundu.
Seçici iç yapımda sabit `-j10` kullanıyor. Tam takım kararı çıktığında paralel koşum talimatına göre yalnız bölümün kapıları çalıştırıldı.

## C · 27 Aralık 18.27–18.39

- [x] 417/417 dış işlev çalıştı. 8 × 2.000 rastgele örnek ve 39 sınır örneği, ek Python eşleri, yerel soket ve standart kripto çıktıları geçti.
- [x] `calistir_std110`, `calistir_stdlib_check`, `calistir_kapi_kayit` geçti. Uzun kapının dört Python aracı ayrıca çalıştı. Seçim `test_tumu`.
- [x] Modun eşitlik önceliği bozuldu. İlk örnek sessiz kaldı, yeni örnek 1 yerine beklenen 2 ile farkı yakaladı. Ölçümün sınırları bulgularda.

### C takibi · 18.52

- [x] D'nin küçük örneklerinde görülen satır dilimleme maliyeti ve JSON'daki artık maliyet giderildi. 200 bin satırlık Python karşılaştırması, sekiz rastgele küme, ek eşler ve `calistir_stdlib_check` geçti.

## D · 18.39–18.54

- [x] Altı dosya programı (300–315 satır), C ve Python eşleri. Boş, kısa ve büyük girdilerde stdout ve üretilen dosyalar aynı. Kısa kapı, CPU/RSS, altı çekirdek ve kayıt kapısı geçti. Seçim `test_tumu`.
- [x] Altı geçici bozma da çıktı farkında kırmızı. Çarpma yerine toplama, liste imi, aralık toplamı, RR2 dilimi, paket boyu ve HTML kaçışı. Geçici derleme dizinleri silindi.
- [x] C110-001 zamanlayıcıdan yedi satıra indirildi. Sayısal sonuçlar bulgularda.

### D takibi · 18.54

DT-SOZ-003 okumalarında renk örneğinin tırnak öncesi ters bölüyü yanlış yorumladığı görüldü. Üç eş güncellendi, girişe iç tırnak eklendi. Altı kısa karşılaştırma geçti.

## E · 18.54–18.57

- [x] İlk kitapta 96 koşum, 30 ret, 0 parça. Üç yeni koşum ve bir ret sonrası `tools/belge/ornek_denetle.py` ve bağımsız -O2 denetimi 99 çıktı ile 31 tanıyı doğruladı. Derslerdeki ek tanı ve program kapıları geçti. Kural dizini 39/39. Seçim `test_tumu`.
- [x] Ham metnin beklenen çıktısına X eklenince karşılaştırma 20. baytta kırmızı oldu. Yeni P051 açıklaması örneksizken düzyazı kapısı da kırmızı oldu. Örneği ekledikten sonra geçti.

## A · 18.57–19.01

- [x] Devam notuna göre yalnız iyi biçimli örneklerde derleme ve çıktı denetimi. `--uzun --denetle` ve `--uzun` ile 781/781 geçti. -O0 ve -O2 toplam 1.562 doğru çıktı, iki işçiyle 90,81 sn.
- [x] `calistir_dilsinama110` 3,73 sn, 27/27. Üç geçerli bozma da yanlış çıktıda yakalandı. C110-001 için ayrı açık örnek doğrulandı. Kayıt geçti, seçici `test_tumu` önerdi.
- [x] Üretecin ilk halinde tek kullanımlık bilet bir kolda tüketilmiyordu (L001). Kuruluşu tüketildiği kola alındı. Bu bir derleyici bulgusu değil.

### C takibi · 19.07–19.11

- [x] Birleşmeden gelen dosya testi geçici dizinde kendi kaynağını bulamadı. Aynı dizin düzeninde kaynak kopyasıyla açık ve kapalı tutamaç denetimi geçti.
- [x] Ölçek deneyi 11 işe çıktı. 100 bin baytlık aramada eski kod bir saniyeyi aştı. Önek tablosuyla 23,35 ms ölçüldü. 16.000 rastgele ve 43 sınır örneği, ek eşler, `calistir_stdlib_check` ve kısa kapılar yeşil. Seçim `test_tumu`.

## F · 19.01–19.13

- [x] `git fetch origin`, ardından `git merge origin/main` (cd7db113 zaten içeride) ve `git merge origin/entegre/111` (6a66301d). `stdlib/dosya.kem` içinde yeni geçerlilik kontrolü ve bayt dizisinden okuma birlikte korundu. Yeni derleyiciyle kapılar tekrar çalıştı.
- [x] Kısa dört kapı birlikte 6,81 sn. `calistir_std110_uzun` 45,95 sn, kalan üç uzun kapı birlikte 88,68 sn. 417 işlev, altı dosya programı, 40 kural, 100 çıktı, 31 tanı ve 781 matris örneği geçti. Açık C110-001 aynı Clang hatasını veriyor.
- [x] `make -j2 calistir_kapi_kayit calistir_uretilenler calistir_kitap` geçti. Kayıt 903 kapı, üretilen 65 dosya güncel. Kitap kapısı README ile 101 çıktı ve 31 tanı doğruladı. Programlar kapısı ayrıca 16 kitaplık kaynağını ve 8 program ya da modülü denetledi.
- [x] `make -j2 calistir_chatgpt_kopru` kart ve 322 test geçti. Alt yapım dosyasıyla `lint calistir_belge_baglari` geçti. İki ana başlık bekleyen sürüm denetimi için tutamaç geçişi alt başlığa taşındı. Yeni Python araçlarında Ruff ve `git diff --check` temiz.
- [x] `tests/drivers/mk/110-dil.mk` kısa kapıları konak grubundaki `calistir_mmio_mock_test`, uzunları `calistir_surucu84_uzun` altındaki `dalga41-bosta` aracılığıyla bağlar. Seçici kök hedefleri gördüğü için haritada `calistir_surucu_konak` kullanıldı. Kök Makefile değiştirilmedi. `tools/kosucu/bellek.tsv` yalnız QEMU sınıflarını kabul ediyor ve görev kapsamı dışında. Satır eklenmedi, `python3 -B tools/kosucu/bellek.py` 224 kapı geçti.
- [x] Son seçim yine `test_tumu`. Kullanıcının paralel koşum eki gereği `make test_secili`, tam takım, geniş sürücü takımı, dayanıklılık takımı ve QEMU çalıştırılmadı. Yalnız yukarıda sayılan konak kapıları koşuldu.
- [x] `origin/entegre/111` üzerine 68 yol kapsam içinde. Biri dalın başındaki görev dosyası, 869b452c sonrasında içeriği değişmedi. `origin/main` karşısında 423 yolun 355'i yalnız entegrasyondan. Derleyici kaynaklarında dalga 110 düzenlemesi yok. Üç üretilen harita ile son ölçüm tablosu ayrı commit'te.
