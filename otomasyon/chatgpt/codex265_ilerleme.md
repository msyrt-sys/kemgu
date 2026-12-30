# Dalga 265 · Yerel koşum

Taban 7bfbc5f1c (görev), ürün 520de9d51. ARM64, Clang 18.
Saatler 30 Aralık 2026, İstanbul. Komutları depo kökünden, üretilen
ikili çalıştıranları /home/msyrt/sinirli.sh altında koştum.
Seçiciyi her aşamada önce çalıştırmadan sorguladım. Eşlenmeyen
dosyalarda ve selfhost değiştiğinde test_tumu seçildiği için
paralel koşum eki gereği bu seçimi yürütmedim.

- 22.31–22.34 · Bölüm 1. lig217/olc.py --tur 41 ile 34 × 3 × 4 sonuç
  ve sayaçlı ikizler eşit. profil.py ile ARM64 komutları karşılıklı.
  Büyük boyda C karşısında 9 önde, 3 yakın, 22 geride.
- 22.34 · Bölüm 2. Taban calistir_lig217 12,00 sn, 34 olumsuz
  çıktı bozması ve tavan denetimleri geçti. Aday tablosu 71 tekrarlı.
  H ve F tek boş yardımcıya inlinehint ve alwaysinline, T yalnız
  kanıtlı iç sayaç artışına nsw, M lig217/deney.py kırpma deneyi.
  H çağrıyı kaldırmadı. F'nin büyük öncelik kuyruğu süresinde
  kazancı yok. Sabitleri taşıyan çağrı yerini ayrı sınayacağım.
- 22.35–22.41 · Bölüm 3. Eski tohumla ilk derleme ve 81 tekrar.
  Koşullu yazan LCS küçük/orta boyda 1328 → 1472 ve 21360 → 23121 ns
  verdi. Üst döngü gövdesinde dizi ataması arayarak eledim. Kırpma
  içseli için bildirim listesi daha önce yazılmıştı. Aynı makine
  kodunu veren karşılaştırma ve seçimi kullandım. Son kaynakla
  tohum IR'ından -O0 kurulan derleyici, lig265 kısa kapı 0,85 sn.
  102 satırın tamamında T/K/C eşit. Yalnız üç işte komut değişti.
- 22.42 · Bölüm 4. Altı olumsuz ikiz, sarma, takma ad, kapanış,
  değişen sınır, çift atama, iki tip niteleyicisi. İki kolda
  100000'er eşlik ve 34'er panik ile önceki yazmalar geçti.
  boz.py ilk kırpma denemesinde çağrıdan sonra yanlış eklediği
  için IR zaten yazılmıştı. Kısa devreyi öne aldım. Üç tohum
  bozması yalnız kendi izini düşürdü. Çıktı bozması 42 → 3.
  İki çıplak hedef ve niteleyicilerde taban IR'ı birebir.
- 22.42 · Bölüm 5. 15 eski programın ARM64 ve x86_64 Linux -O3
  nesneleri 30/30 bayt bayt eşit. ARM64 için ayrıca 45/45 çıktı
  doğrulandı. x86_64 için yerli hız veya yürütme ölçümü yok.
- 22.42 · Bölüm 6. lig265 kısa kapı 0,90 sn. Dalga 217 gibi
  sürücü konak şemsiyesi ve derleyici sınıfı üzerinden bağlandı.
- 22.43–22.46 · Ek havuz. Üç işten oluşan ilk ve son kümelerin
  birleşiminde iki tur, ardından 12 işte dönüşümlü tekrar.
  Bütün geri kenarları dörtlü açan ilk denemede sayaçlı ARM64
  kopyasında tbnz menzili aşıldı. Yalnız içteki 116 kenarı
  işaretleyerek ikinci turu yeniden koştum. Eski 15 işin tümünde
  de iki açma isteğini ölçtüm. LLVM kimi döngüyü açamadığını
  bildirdi. Floyd'da iki istek de komutları dört kattan fazla
  artırdı. Üründe ek değişiklik yok. C265-001 taban ve son IR aynı.
- 22.45–22.46 · -O2 ve LTO ile kurulan ürünün 34 işte IR'ı
  ölçülen kopyayla aynı. İki kuşakta 374334 satır aynı, 754
  tanı eşit. 748 kaynakta 4101 eşdeğer varyant, 20609 yer, 0 hata.
- 22.48–22.49 · Taban ikilisi lig265 kapısını üç eksik izle kırdı.
  Kayıtlı 204 ölçüm ve profili, 24 ek satırı doğruladım. Sıfır süre
  bozması kırmızı. 15 eski iş, 34 işin birleşik kaynağı, yeni korpus,
  cg_kuresel, cg_kapanis201_dongu, cg_metin_bayt_sayac ve cg_metin_birikim
  için 21/21 --checkdump ve 63/63 çapraz IR (arm64, x86_64-none, x86_64)
  tabanla aynı. Konak farkları yalnız birleşik kaynak ve yeni korpusta.
  Altın araç önizlemesinde C265-002 doğrulandı.
