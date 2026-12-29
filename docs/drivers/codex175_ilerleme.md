# Dalga 175 ilerleme notu

Taban `5bcf08890`, dal `codex/dalga175`, ARM64 Linux. Başlangıç 29 Aralık 2026 18.27 (TSİ).
Her bölümde önce `python3 -B tools/kapi/kapi_secici.py --taban 5bcf08890` ile seçimi okudum.
`stdlib/` eşlenmediğinden sonuç `test_tumu`. Paralel çalışma eki gereği bu seçimi çalıştırmadım.
Aşağıdaki bölüm kapısı `make -j2 -f Makefile -f tests/drivers/mk/176-hiz.mk calistir_hiz175`.
Geri alma deneyi aynı derleme ve sayaçla `--taban 5bcf08890` üzerinden eski modülü derler.

- 18.32 · 5 ve 8 · 2 modül geçti. Eski sürümde birlestir_liste, kucukharf ve buyukharf kırmızı.
  On bir taramada bayt dizisi denemesi daha fazla iş yaptı, geri alındı. Kayıt denetimi 981 kapı ile geçti.
- 18.33 · 6 · 3 modül geçti. Eski json_yaz, ja_metin, ja_sayi kırmızı. İç içe yazmada N/4N işi
  115976/1583930 → 19562/77315. Kırpık UTF-8, taşma, sonsuz ve NaN dahil çıktı izi aynı.
- 18.34 · 7 · 6 modül geçti. kuyruk_cikar, yigin_cek, obek_cek geri alındığında kırmızı.
  Tek çıkarmada büyütme 6 → 0. Eski dizinin korunması ve boş sonuçlar ayrıca sınandı.
- 18.36 · 17 · 11 modül geçti. 17 ön ayırma ve birleştirme sıralaması geri alındığında
  18 denetim kırmızı. Sıralamada 128 öğe için indeksli yazma 1792 → 896, okuma 2816 → 1792.
- 18.37 · 18 · 11 modül geçti. mat_carp ve mat_konum ile tablo_bos_mu, tablo_bul, tablo_koy,
  tablo_sil eski sürümde kırmızı. İki sütunlu birikim, tek sütun artığı, ara toplam taşması ve
  mezartaşı sınandı. Düz tablo düzeni korundu, tablo_boyut taraması kaldı.
- 18.37 · 19 · 16 modül geçti. Altı sayma döngüsünün eski sürümü kırmızı.
  128 ve 512 öğede beş boy sorgusu 1, kesir denetimi 2 iş, her birinde 0 öğe okuması.
- 18.38 · 16 · 17 deney geçti. Yalnız eşitlik isteyen genel işlevlerin yerine sıralama
  konmadı. Ayrı tam32 önerisi aynı dizileri üretti. Genel sürüme dönüşte beş oran da kırmızı.
- 18.39 · Ek havuz 24 · 17 deney geçti. ekle_satir, oku_metin, oku_satirlar ve boyut
  geri alındığında kırmızı. Boş, olmayan, NUL ve CRLF içeren dosyalar aynı sonuçları verdi.
- 18.41 · İlk calistir_stdlib_check birleşik kaynakta test yardımcısıyla json_dizgi ad çakışmasını
  yakaladı. Özel ad json_dizgi_ekle oldu. stdlib_check ve stdlib_ithal tekrar geçti (30/30).
- 18.42 · 16 ek ölçüm · Genel API'de ardışık eşitliklerden ve tekrar aramasındaki aynı
  okumadan yararlanıldı. Gruplu girdide beş geri alma kırmızı. 17 deney ve iki stdlib kapısı geçti.
- 18.43 · Dalga 113 eski ve yeni kaçışları kaynaktan keserek karşılaştırıyor. İlk denemede
  kesitte JsonDeger yoktu, kacisla eksikti. Paylaşılan kaçış gövdesi ve özel girişle
  python3 -B tools/derleme/stdlib113.py geçti (10018 girdi, 1141428 bayt). JSON izi değişmedi.
- 18.45 · Sayaçlar ve sağlamlık · Aynı çağrı bölgesinde kalan baytı ve canlı blok tepesini ayrı
  ölçtüm. Taban 63 ölçümden 52'sinde kırmızı, aynı 17 çıktı iziyle güncel kod yeşil. Dört ek bozma
  derlendi. Eşit çiftleri ters sıralama ve mezartaşını atlama çıktı izini değiştirdi. Sağ sütunda
  solun üst sözcüğüyle toplama taşma paniği verdi. JSON sekmesini CR yapma önce sessiz kaldı.
  1–31 denetim baytlarının hepsini ekleyip taban izini yeniden aldım, aynı bozma kırmızı oldu.
  Küme önerisi, sürücü eklenerek derlenen bir .kem.in şablonu oldu. Alt make girdileri açık yazıldı.
- 18.46 · Eski kurucu 16 düzenlenmiş kaynağı --check ile kabul etti. Ayrıca sayacı katmadan
  build/kurucu --llvm ve build/kemgu --llvm --tahliye ile 17'şer programı çalıştırdım.
  İlk ham karşılaştırmada dosya izindeki CRLF farkı aracın Linux'ta da CR silmesinden
  kaynaklandı. Yalnız konak satır sonunu dönüştürdüm, metin uzunluğunu da çıktıya ekledim.
  Tekrar 34/34 çıkış 0, tabanla aynı. Toplu geri alma hâlâ 52 kırmızı.
- 18.49 · Bellek düzeltmesi · İlk sıralama denemesinde 10N sonunda çağıranın bölgesinde
  5152 bayt kalıyordu. Kaynak ve hedefi ayrı geçiş işlevine verince 0 oldu.
  `--taban cbbe22b52 sirali` aynı çıktı izi ve aynı yazma sayısıyla yalnız bellekten kırmızı.
  Tüm 17 programda eski kurucu ve tahliyeli derleme karşılaştırması tekrar 34/34.
