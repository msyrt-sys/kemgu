# Dalga 201 ilerleme kaydı

30 Aralık 2026, 01.59 +03. Dal `codex/dalga201`, taban `98d247269`, görev `f6143f74e`.
Paralel koşum kuralı uyarınca yalnız konak, en çok iki make işi.
`test_secili` önizlemesi görev dosyası için bile QEMU kullanan
`calistir_bm_x86_belge15` seçti. Tam takım ve QEMU çağrılmadı.

## 1. Döngülerin tabanı

02.01 · `python3 -B tests/kapanis201/olc.py build/d201/eski` ile
Lig 198'deki 14 kapanışın üç boyu, üç koşum. C eşliği geçti.
-O3 sonrasında 11 sarmalayıcı çağrıyı korudu. Üç dizi döndüren
sarmalayıcıda açılmış döngü de her turda yığın geri alıyordu.

## 2. Çağrı deneyi

Aynı IR'da tek çağrıya özel iç kopya ve `alwaysinline` ayrı ayrı
denendi. İkisinin de .text dahil size ilk sütunu 131034 → 133594 bayt.
8 KiB indirgeme 1420 → 1173 / 1165 ns (aç / özel). Tek başına yeterli
değil. Yalnız doğrudan, yakalamasız kapanışın kanıtını taşıyabilen iç
kopyayla devam edildi.

## 3. Kapılı döngü

02.10 · Eski tohumun ürettiği IR'ı -O0 ile bağlayıp 14 işlevi çalıştırdım.
İlk denemede başka işlevdeki yerel `say` değişkeni ikinci çağrı sanıldı.
Yalnız çağrıların başı sayılınca 14/14 özel kopya çıktı. 8 KiB'de
`indirgeme` 49174 → 3099, `harita` 67603 → 3638 dinamik IR komutu.
Koşullu eklemede tüm girdi kadar yer istemek boş çıktı için işe yaramadı.
Yalnız büyürken ve döngü sonunda başlığa boyu yazmak kapasiteyi korudu.
`test_secili` önizlemesi tam takımı seçiyor.

## 4. Sıra ve panik

02.10 · Taban ikilisi ve son kaynaktan tohumu kullanarak kurulan deneme
ikilisine ayrı ayrı 100000 girdi verildi. İlk iki panikte sıfıra bölme,
üçüncüde ikinci okumada `i=1, boyut=1` sınır iletisi ve SIGABRT.
Yazdıran kapanışın izi tam `820`. ASan ve UBSan birlikte geçti.
Kısaltma ve veri adresini değiştirme örnekleri ABI'den, büyütme ve sıradaki
öğeyi değiştirme KEMGU'dan. Altı yanlış değer ve bir yanlış kapı yakalandı.

## 5. Kısa kapı ve bozma

02.18 · `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapanis201`
11,04 sn. 14 komut tavanı, yedi SIMD okuması, on çağrı biçimi, iki
çıplak hedef, 100000 girdi, 1/2 baytlık göze, üç panik ve yedi bozma geçti.
`boz201.py` ayrıca dokuz geçici derleyiciyle seçim değişimini gösterdi.
Bağımsız C karşılaştırmasının kaynağı şablona taşındı. Kök grafiğin
doğrudan okuduğu yeni cg örneği tabanda ve yeni derleyicide 42 verdi.
`test_secili` yine tam takımı seçti.

## 6. Özderleme ve kapsam

02.22 · Tohumla kurulum ve sabit nokta geçti. 342910 satır aynı,
754 tanı eşleşti. 20 çiftte ortanca derleyici CPU süresi 396,612 →
397,664 ms (+%0,265). İkili 3203976 → 3204376 bayt (+%0,0125).
5710 izlenen KEMGU dosyasının tümünde kabul, tanılar ve `--checkdump`
aynı. Yalnız yeni korpus girdisinde konak IR farkı görüldü. ARM64
ve x86_64 çıplak hedeflerinde hiç fark yok.

8 KiB ölçümünde 13/14, 1 MiB'de 14/14 eşiği geçti. 64 baytta beş
işlev ve 8 KiB'de harita açık. C201-001 tekrar seçimi ve C201-002
yabancı yürütme satırı sayısı bulgular dosyasında. Lig aracı değişmedi.
Görev dosyasında ek havuz belirtilmemiş.

## Konak kapıları

`calistir_` önekiyle lig198, hiz195, hiz187, hiz180, hiz175, vektor194
(vektor191 dahil), codegen_bootstrap, asan_matris (17/17), tahliye_dongu,
gorev_rho, dil_tanimi, chatgpt_kopru, kabul155, kapi_kayit, kapi178,
kapi_kapsam, kapi_butcesi (58 testten biri atlandı), belge_baglari,
belge154 ve tarif_tasinabilir geçti. gorev_rho ilk denemede 4 GiB sanal
adres sınırına takıldı. ASan gölge belleğine yer bırakıp 2 GiB ASan RSS
sınırıyla yeniden koşunca geçti. Yeni örnekler ayrıca ASan ve UBSan ile
100000 girdide geçti.

`calistir_altin_sonuc` ARM64'te QEMU çağırdığı için çalıştırılmadı.
Araçtaki konak ve yapı üreticileriyle iki derleyicide 4055 ölçüm ve
16 çekirdek birimi karşılaştırıldı. Beş yabancı yürütme satırının kaynak
karması denetlendi, sonuçları yeniden koşulmadan korundu. Eski ve yeni
sonuç tabloları birebir aynı. Tabanın eksik 6 sonuç ve 26 AST/token
satırı ile yeni örneğin 3 sonuç ve 2 AST/token satırı ayrı sayıldı.

## Kapanış

30 Aralık 2026, 02.25 +03 · Yaklaşık 26 dakika. Altı bölüm işlendi.
Görevdeki 26 hedeften 25'i geçti. Kalan altın sonuç kapısının yalnız
konak bölümü yukarıdaki yöntemle denetlendi. Köprü ayrıca kart ve
323 testi geçirdi. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.
Son `--taban 98d247269` önizlemesi de `test_tumu` seçtiğinden
`make test_secili` yerine görev kapıları kullanıldı.

- [x] 02.24 · Kapanış kapısı son koşum 7,52 sn. 14 komut sınırı,
  7 vektör yükü, 10 çağrı biçimi, 2 hedef, 100000 rastgele girdi,
  3 panik. 7 IR bozması ile 9 geçici derleyici bozmasının 16'sı da yakalandı.
- [x] 02.24 · Araçla yenilenen altın çıktıda 4573 satır, sıfır fark.
  Altın tablolarda hiçbir eski satır değişmedi. Sabotaj158 envanteri
  897 kayıt, otomatik çözülemeyen 172 kayıt, sıfır hata.
- [x] 02.24 · `calistir_altin_cikti`, `calistir_sabotaj158`,
  `calistir_uretilenler` (65 dosya), `lint`, iki belge ve iki kapı
  kayıt denetimi yenileme sonrasında geçti. Üretilen dört dosya
  ayrı son commit'e ayrıldı. Görev dosyası değişmedi.
