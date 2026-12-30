# Dalga 211 koşum notu

30 Aralık 2026, 04.15 TRT. Taban b8a894750 (üstü c2c4ee981), ARM64 Linux.
Son paralel koşum eki geçerli. Tam, geniş ve dayanıklılık takımları,
QEMU ve uzak erişim yok. Üretilen haritalar en son yenilenecek.

## 1. Programlar

04.19 · 15 bağımsız çift, üçer boy. Clang -O3, ayrıca C -O1 UBSan
ile 45/45 çıktı eşit. İlk sanal makine sürümünde üç son yazmaç aynıydı.
Tur sonlarını topladıktan sonra üç sonuç ayrıştı. Küçük bilinen
örneklerde 8 vezir 92, fannkuch(8) sağlama 1616 ve tepe 22.
İlk `make -j2 test_secili TABAN=b8a894750` rc 2 verdi. Kayıt
henüz izlenmeyen yolları göremedi, yüzey haritası bayat bulundu.

## 2. Taban ölçümü

04.22 · CPU 19. Donanım sayacı kapalı (paranoid 4). 45 × 3 kol,
bir ısınma ve yedi örnek, 135 sayaçlı koşu ayrıca eşit. Saat ve tepe
RSS için tools/hiz/sayac.c kullanıldı. İlk bölümün ikinci seçimi
kök grafiğin alt yapımdaki .kem girdilerini görmediğini de gösterdi.
172 düzeninde tek dosyalık .kem.in girdileri doğrudan derleniyor.

## 3. Sıcak yol

04.24 · 30 profil okundu. Kayıtlı süre ve komut ayrıldı. Bölüm 2
seçimi henüz bulunmayan 211-lig.mk ve bayat yüzey haritasında rc 2.
Seçici genel .md kuralından QEMU kullanan calistir_bm_x86_belge15
hedefini de seçiyor. Bundan sonraki seçimler önce çalıştırmasız
inceleniyor, yasaklı hedefler varsa yalnız izinli kapılar çalıştırılıyor.

## 4. Üç üretim değişikliği

04.29 · Eski tohumdan ayrı geçici derleyicilerle ölçülen 15'er dönüşümlü
örnekte seçimlik 1,043× (ağaç) ve 1,549× (secim), yerel indis ve
bölüm sınırı 5,563× (yarim), maske 1,252× (nükleotit) ve 1,035×
(halka). Kazanmayan karşılıklı sayaç ve erken başlık dalları geri alındı.
Bölüm 4 seçimi yalnız test_tumu. Son ek uyarınca çalıştırılmadı.

04.36 · Tohumdan kurulan derleyici sabit noktası 346188 IR satırı,
754 tanı (624 olumsuz). Döngü 204, ASan 17/17, dizi sınırı 142/142,
742 kaynağın 4047 eşdeğeri, bozma taraması 17982 program geçti.
Altın çıktı tabanda da 79 fark gösterdi.

## 5. Hızlı sürümler

04.39 · 32 şeritli Floyd ve iki görevli Mandelbrot dahil 141 ölçüm.
Floyd 320'de C/H CPU oranı 4,281. Mandelbrot 512'de duvar oranı
1,478. Büyük boyda iki görev geçemedi. Seçim yine test_tumu.

## 6. Eşlik ve kapı

04.46 · -O0, -O2, -O3 ve ASan için 47 × 3 × 4 = 564 sonuç eşit.
204 ayrıca ASan ile 100000 eşlik ve 12 panik geçti. Üç geçici
derleyicide kurallar tek tek kapatıldı. Her seferinde beklenen tek
IR denetimi kırmızı oldu. 211 kapısı 16,28 sn, 100000 örnek, 16
panik izi, altı olumsuz biçim, beş ek döngü, 15 anlam bozması.
Vezirde sonuç aynıyken iki kez arama 7980287 komutla 4790000
tavanını geçti. Seçici yine tam takım istedi, çalıştırılmadı.

Hız 172 ve 175, ChatGPT köprüsü, kapı kapsamı, bütçesi ve taşınabilir
tarifler geçti. Bütçe takımında bir atlama bildirildi. İlk 178 koşusu
henüz izlenmeyen alt make dosyasını görmedi. Dosya eklendikten sonra
178 ve kayıt geçti. Üretilenler yalnız yüzey haritasında fark buldu.
