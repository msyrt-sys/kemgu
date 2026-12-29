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
