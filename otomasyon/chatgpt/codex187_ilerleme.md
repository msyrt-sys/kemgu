# Dalga 187 ilerlemesi

ARM64, 29 Aralık 2026 TSİ. İlk görev commit'i `29288a01d`, üstü `54c98b2f8`.
Paralel koşum eki geçerli. Seçicinin ön izlemesi `test_tumu` verdiğinde
`test_secili` çalıştırılmadı, bölüm kapıları doğrudan koşuldu. En çok -j2.

- 21.46–21.55 · 1 · JSON. 16 baytlık dizin, kaçışsız aralık, tek tampon,
  hizalı bloklarda tamsayı ve 15 rakama kadar üssüz ondalık.
  İlk denemede hiz175 çıktı özeti aynıyken ja_sayi sayacı sıfırdı.
  Kısa kuyruk kesin yola ayrıldı. `python3 -B tests/hiz175/kapi.py json`
  ve `calistir_hiz187` geçti. 4096 bayt metinde 512 vektör yükü,
  okuma ve yazma toplam iki metin. Üç geçici bozma kırmızı oldu.
  Ondalık kısa yolunu kapatınca 50 → 306 dönüşüm, tamsayıyı kapatınca
  50 → 258, dizin denetimini bozunca kapanış hatası. Seçici tam takım.
- 21.56–21.58 · 2 · `arama` içine metin için ayrı girişler, 16 aday,
  64 örnekten seyrek çift ve KMP bütçesi. Regex için 1 KiB Shift-And
  ve zorunlu ilk ASCII kümesi. `regex-kahin` 6000/6000, `calistir_hiz187`
  geçti. Çift seçimini kaldırınca 510 yük yerine 58 ve KMP, tabloyu
  kaldırınca 7 Pike çağrısı, atlamayı kaldırınca 6 → 4102. KMP'yi geç
  başlatma önce sessizdi. Yük sayısını da sınayınca 4 → 6 kırmızı.
  Seçici tam takım.
- 21.58–22.02 · 3 · İkili32/64 için açık ve kapalı orta nokta
  sınırlarıyla en kısa yazım. JSON içinde kısa ondalığı doğrudan tampona
  yazma. `sayi.py` 115100, kapı 32228, hiz175 JSON yeşil.
  Yuvarlamayı bozunca 2.3509886e-38 yerine 2.3509885e-38, dar sınırı
  kaldırınca 2^-103, çiftlik kuralını tersleyince 18014398509481988
  kırmızı oldu. Belge kapısı ilk ayrılan yardımcının adından dolayı
  kaçışları göremedi. ja_metin_kacisli adıyla 9/9 geçti. Seçici tam takım.
- 22.02–22.03 · 4 · `python3 -B tests/hiz187/eslik.py` ile 150280 JSON,
  30002 arama ve 20000 regex girdisinde tabanla bayt eşliği. Aramayı
  ayrıca Python ile doğruladım. Yalnız yeni sürümün tam64 hata iletisini
  değiştirince satır 17'de kırmızı. `calistir_hiz187` geçti. Seçici tam takım.
- 22.03–22.08 · 5 · İlk ölçümde geniş üs ve tek bayt sayma geriledi.
  Beş gözede üst basamaklar ve dört vektörde tek yatay toplama ile
  yeniden ölçtüm. Çekirdek 19, yedi turun en iyisi, sekiz işte de
  tabandan hızlı. `boz.py` 13/13 kırmızı, tam çarpıma dönüşte
  14724 → 96108 çağrı, saymada 64 → 256 toplam. Eşlik tekrarı geçti.
  `calistir_hiz172` 22 iş × 3 ikili geçti. Seçici tam takım.

## Son bağlantılar ve ek ölçümler

- 22.09–22.15 · Belge üreticisi arama için yeni genel girişin zorunlu
  test ve sözleşme kaydını bulamadı. Sözleşmelerin 429 genel bildirimi
  aynı bırakıldı. İç yardımcılar tüketicilerine taşındı. `regex.ara` düz
  ASCII aramasını, `tum_bul` ve `degistir` tek bayt sayımını kullanıyor.
  `json.yaz` aralık yöntemini taban biçimiyle kullanıyor. `arama.kem`
  ve `kesir.kem` tabanla aynı. Ayrıntılar ve C187-001/002 örnekleri
  [bulgularda](../../docs/drivers/codex187_bulgular.md).
- Son ölçümde çekirdek 19, yük 29,10 → 30,20. 200282 girdinin eşliği
  yeniden doğrulandı. Her sonlu üs için 200 rastgele anlamlı ve beş
  sınır seçimiyle iki işarette 943820 sayı geçti. En kısa gösterime ek
  olarak JSON'un eski biçimi de çalışma zamanı çıktısıyla birebir.
- Genel sayı yoluna bağlanınca kısa yazmayı kaldırma önce sessiz kaldı.
  `json_kesirli` çağrı sayısıyla yakalandı. Düz regex ve geniş üs yollarını
  kapatma da eklendi. Son `boz.py` 15/15 kırmızı, ardından
  `calistir_hiz187` 3 sn, atlama yok.
