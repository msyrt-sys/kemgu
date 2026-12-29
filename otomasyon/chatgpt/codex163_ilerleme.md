# Dalga 163 çalışma günlüğü

29 Aralık 2026, TSİ 10.29, ARM64, dal `codex/dalga163`. Taban `304d2e1be`
(görev metni). Yerel derleyici, ağ ve QEMU yok. Tam, geniş ve dayanıklılık
takımlarını çalıştırmadan yalnız konak kapılarını ölçüyorum.

## 1–2 · Eksenler ve DT kararları

10.32 · `python3 -B tools/matris163/model.py` ile 19 × 16 × 18 = 5472
birleşim. İlk sınıflama 3088 geçerli, 1960 geçersiz, 424 belirsiz.
Kural adları tanımın başlıklarından doğrulandı. T001 kontrol örneğinde
`--check` rc=1, `--checkdump` rc=0 ve T001 (1,26). 2 GiB, 10 sn.
Ortak `make -j1 test_secili TABAN=304d2e1be` 12,7 sn, rc=0.
Kayıt ve seçici geçti. 65 türev güncel. Seçim bağlantısı bölüm 8'de
çalıştırılabilir matris kapısına taşınacak.

## 3 · Üretim ve yerel ikiz

10.35 · 16 programda 3088 çiftin tip denetimi geçti. Altı tipte ilk
-O0 denemesinde iki geçici dizi yanlış alarmı çıktı. İki ayrı çağrı iki
farklı dizi kuruyordu. DT-BEL-001 uyarınca artık başlığı işleve verip
dönen diziye ekliyor, boyu ve içeriği çağıranda gözlüyorum. Dizi 150/150.
Altı metin farkı için küçük örnek incelemesi bölüm 5'te.
Seçili takım rc=2 (23,6 sn). Tabanın codex161_belgeler.tsv ve
codex162_belgeler.tsv dosyalarının 2. satırları aynı Kabul_Kaydi.md yolunu
içeriyor. calistir_belge_baglari bu tekrarı reddetti. İkisi de kapsam dışı.
Bu ve sonraki seçimlerde build/m163/konak yalnız QEMU gerektiren
calistir_bm_x86_belge15 yerine ortak calistir_uretilenler önkoşulunu
çalıştırıyor. Alt make -k ile kalan kapılar da ölçülüyor. Belge 9/9,
kayıt, seçici ve 65 türev geçti.

## 4 · Denetim, LLVM ve konak

10.37 · İlk tam ölçüm 55,88 sn. İki kipte 6164 doğru, 12 yanlış çift,
1960 ayrı ret. Başka sınıfa düşen yok. Altı satırlık grupta yalnız
yerel/tam32/ata için T001 bozuk kaynağı verdim. Bölme iki kipte yalnız
o satırı ayırdı, öteki on ölçüm doğru. Grup bölününce yok olan derleme
hatası da kapıyı düşürür. Bölüm 4 seçimi 26,3 sn, rc=2, yalnız aynı
belge envanteri. İkili ve IR geçici dizinleri koşumla silindi.

## 5 · Kümeleme

10.38 · C163-001, 6 birleşim. Sekiz satırlık örnek ve yerel kontrol
iki kipte de 1 / 0 verdi. Beklenen 1 / 1. Sağ işleneni ve iki işleneni
açınca da aynı fark oluştu. Aynı nesneyi okumak farkı göstermiyor.
Seçim 15,4 sn, rc=2, yine yalnız yinelenen belge kaydı.

## 6 · Ret tablosu

10.39 · Ayrı ret kaynağı başına --check rc ve bütün hata kodları
denetlendi. Tam ölçümde E011 126, E002 137, T001 264, T003 290, T004 526,
T007 263, T022 138, T053 216. Haksız kabul yok. Küresel metnin ilk
değerini yalın literal yaptım, böylece tür kuralını tek başına sınadım.
Kısa rapor 944 geçerli kip satırı, 281 ret ve 424 belirsiz satırı içerdi.
T053 yerine T001 istenince “farklı tanı”, eşitlik yerine okuma üretilince
“haksız kabul” ölçüldü. Seçim 13,2 sn, rc=2, aynı envanter tekrarı.

## 7 · Açık kayıtları

10.40 · Kısa koşum 13,42 sn, 1225 ölçüm. 12 kip kaydının birleşimi,
kipi, sınıfı, beklentisi ve çıktısı eşleşti. Tek bir metin grubunda
kaydı silmek ve geleni değiştirmek “yeni sapma”, yerel ikizi açık
göstermek “bayat açık satırı” verdi. Seçim 17,2 sn, rc=2, aynı envanter.

## 8 · Kapı ve bozma

10.44 · `make -j1 matris163_bozma` 34,4 sn, 4/4. Bağımsız kapıların
her biri rc=1 verdi. “eksik eksen”, “sıfır birleşim”, “yeni sapma”
(yerel/tam8/oku için -92 -92 beklenirken -93 -93) ve “bayat açık satırı”
(yerel/tam8/oku -O0) iletileri doğrulandı. Kopyalar silindi.
Seçim 189,6 sn, rc=2. Matris 12,92 sn, 1225 ölçüm. Kayıt 970 kapı,
köprü kart ve 322 test geçti. Aynı envanter tekrarı ve yenilenmesi
sona bırakılan KAPI_YUZEY_HARITASI.md kırmızı. Seçici bu önkoşul
yüzünden çalışmadı. Kısa kapı test_tumu ve derleyici sınıfına bağlı.

## Ek havuz

10.46 · Görevde ayrı ek liste yok. Her geçerli birleşim için ikinci
girdi ekledim. Sonuçları tersine dönen mantıksal işlemler, farklı
uzun sayılar ve tüm baytları okunan eş uzunlukta metinler kullanıldı.
Kopyadan sonra dizi paylaşımı ve yapı alanı bağımsızlığı ölçüldü.
İlk ek deneyde iki dizi öğesinin yerel ikizi alan değiştirirken asıl
örnek bütünü değiştiriyordu. İşlem seçimi artık iki tarafa birlikte
taşınıyor. 15 kopya çifti iki kipte geçti. `make -j1 matris163_tam`
82,43 sn, rc=0. 14312 ölçümde 12340 doğru çift, C163-001'e ait
12 yanlış çift, 1960 beklenen ret. 6176 ek çiftte yeni sapma yok.
`make -j1 matris163_bozma` 40,44 sn, rc=0, 4/4. Son seçili koşum
bölüm 9 ile ortak.

## 9 · Kapanış

- `make -j1 uretilenler_yenile` 11,52 sn. 65 türevden yalnız
  belgeler/KAPI_YUZEY_HARITASI.md güncellendi. Son commit yalnız bu harita.
- `make -j1 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_kapi_yuzey calistir_matris163`
  64,59 sn, rc=0. 970 kayıt, 631/631 çağrı, 65 güncel türev. Kısa kapı
  19,34 sn. Bütçe alt takımında 58 testin 57'si geçti. ShellCheck
  kurulu olmadığından test_shellcheck atlandı. Ağdan araç indirilmedi.
- `make -j1 -f tests/drivers/Makefile.drivers lint` 31,50 sn, rc=0,
  uyarı yok. Süre sınırı denemesi 10,03 sn'de, 2 GiB ek eşleme
  denemesi bellek sınırında kesildi. Geçici LLVM çıktısında tek
  birleşimin IR'si bozulunca bölme iki kipte de yalnız onu buldu.
- `make -j1 calistir_belge_baglari` rc=2. Tabanın 161 ve 162 belge
  listelerinde aynı kayıt var. İzin dışındaki bu iki liste değiştirilmedi.
  Yerel bağlantı denetleyicisiyle belgeler/README.md içindeki 110 bağ ve
  bulgu belgesindeki 6 bağ ayrıca geçti.
- Son `make -j1 test_secili TABAN=304d2e1be` 198,91 sn, rc=2. Yalnız
  calistir_belge_baglari başarısız. QEMU hedefi yerine 3. bölümdeki
  ortak önkoşul çalıştı. Belge 9/9, kart ve 322 sürücü testi, seçici,
  kayıt ve matris (14,10 sn) geçti. Tam matrisin üç TSV dosyası bu
  ağaçta `build/sonuc163-wgvfj3gz/` altında.
- 10.50 TSİ · Yaklaşık 21 dakika. `git diff --check 304d2e1be`
  temiz. 16 izinli yol, iki ortak dosyada birer satır. Yalnız yerel
  commit. Görev dosyası ve derleyici değişmedi. QEMU, tam takım,
  geniş takım, dayanıklılık, push, PR ve birleştirme yok.
