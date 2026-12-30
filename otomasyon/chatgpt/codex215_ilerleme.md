# Dalga 215 · Yerel çalışma kaydı

Başlangıç 30 Aralık 2026 08.55 (İstanbul). Görev tabanı 0470e4f03, ebeveyn e19e1e199.
Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.
Seçiciyi önce çalıştırmadan sorguluyorum. Tam takım seçilirse bölüm kapılarını doğrudan koşuyorum.
Elle çalıştırılan ikililer sinirli.sh kapsamında, make en çok iki işli.

- [x] 1 · 08.59 · clang -O3, ARM64 çekirdek 18. İlk 21 iş × 3 boyda C, taban ve güncel
  sonuçları eşleşti. Kesirli okumada bitleri karşılaştırdım. En yavaş iki uzun iş sekiz parçayı
  birleştirme ve küme. Seçici test_tumu döndürdü. Taban hiz180 geçti.
- [x] 2 · 09.02 · 1.000.000 tur, sekizinci üyeyi, üçüncü konumu ve canlı tablo eşleşmesini
  bozan üç değişiklik sırasıyla 9, 8, 6. turlarda kırmızı. İlk bozma önce metin kolunda
  yakalandı, tamsayı girdisine ayırt edici arama ekledim. 2 KiB küme 3,56×, eşlem 1,14×,
  zincir 2,32×. 64 B küme 0,86×. Kapasite maskesi hiz180'in bir kalan işlemi şartını
  bozdu (4–8), çıkardım. hiz180 geçti. Seçici tam takıma düştü.
  Tabanda hiz176, lig198, lig202, lig206 da rc=0, atlama yok.
- [x] 3 · 09.03 · Genel artan ve sıkı azalan yollarda 32 KiB 24,98× ve 13,46×.
  İstatistikte işaretli 256 tabanlı sıralama 6,96×. 1.000.000 eski/yeni tur geçti.
  Ters çevirmeyi ve üst baytı bozanlar kırmızı. NaN bozması önce sessizdi, iki artan
  parçanın arasına NaN koyunca 22. turda kırmızı oldu. Seçici tam takıma düştü.
  Genel sıralama metinle T003 veriyor. Bayt sırasını metin karşılaştırıcısında ele alıyorum.
- [x] 4 · 09.05 · 1.000.000 tur ve sekiz bozma geçti. Kısa yokluk araması, ilk bayt,
  I/i, bölme, liste, tekrar ve UTF-8 genişletme. 32 KiB liste 36,98×, tekrar 1,71×,
  bölme 1,47×. Uzun aramada koşulsuz yerleşik yokluk denemesi 0,25×, kaldırıldı.
  Seçici tam takıma düştü. Önceden boyutlandırılan tamponun yanında son metin
  kopyası var. Genel tek ayırma açık.
- [x] 5 · 09.07 · 1.000.000 tur, beş bozma. Basamak çifti, tam64 sınırı, tam ve kesirli
  işaretler, nokta konumu kırmızı. Sonlu değerlerde strtod ile bit eşliği de geçti.
  Büyük tamsayı yazımı 1,58×, 19 hane okuma 2,30×, kesirli yazma 1,64–2,72×.
  Seçici tam takıma düştü.
- [x] 6 · 09.09 · JSON, regex ve dosyada 1.000.000'ar tur. Yalın dilim başlangıcı,
  regex üçüncü parçası, dosyada NUL ve LF atlama kırmızı. LF'den bir önceye inmek
  sessizdi, çünkü sonraki döngü LF'yi buluyor. Bir sonrasına inmek 65533 baytta kırmızı.
  Regex ilk deneme 32 KiB 0,79×, onu kaldırıp mevcut yükleri dörde ayırdım (1,08×).
  32 KiB kısa satır 1,24×, JSON 1,17×. Seçici tam takıma düştü.
- [x] 7 · 09.10 · İlk lig215 kapısı 34,5 sn. 84 canlı kıyas, altı grupta 2048'er
  tur, 23 derlenebilen tek taraflı bozma ve üç tablo bozması. Seçici tam takıma düştü.
  Uzun eşlik koşuları bölüm notlarında, son gövdeler ayrıca tekrar edilecek.
- [x] Ek tur 2 · 09.11 · İlk turun 2 KiB C yüzdesiyle son üç iş seçildi.
  03ce71694 ile yan yana kümede 16'lı grup 0,76 / 1,04 / 1,35×. Korundu,
  1.000.000 tur ve üç bozma geçti. Tabloya iki tekil yoklama 1,01 / 1,015 / 1,056×
  ama kısa zincir 0,82×. i → İ ön değiştirmesi 0,95 / 0,89 / 0,91×.
  Bu ikisi kaldırıldı. Seçici tam takıma düştü.
- [x] Ek tur 3 · 09.12 · 2eb8d30af ile yan yana kısa kümede 1,845×. Kısa yolda ilk
  öğeyi tekrarlama 2. turda kırmızı. 1.000.000 tur ve dört bozma geçti.
  Aritmetik işaret maskesi 1,002 / 0,997 / 0,98×. i sayıp genişleten tampon
  0,959 / 0,419 / 0,417×. İki deneme kaldırıldı. Seçici tam takıma düştü.

## Son gövdeler ve kapılar

- [x] 09.13–09.16 · `calistir_lig206` ilk koşuda iki kez görünen metin arama
  koşulunu tek noktada bozamayıp durdu. Yeni kısa metin yolunun koşulunu eşdeğer
  biçimde yazdım. Eski kapıya dokunmadım. Tekrarı 25,6 saniyede geçti.
  `calistir_hiz180`, QEMU'da `calistir_hiz176` ve `calistir_altin_sonuc` geçti.
  Altın sonuçta 4.080 satır, 775 çalıştırma ve yakalanan 12 bozma var.
- [x] 09.17–09.18 · Altı grupta ayrı ayrı 1.000.000 tur fark vermedi.
  Tablo büyütme ve metin karşılaştırıcısıyla sıralama eklendi. `calistir_lig215`
  32,5 saniyede 90 ölçümü, grup başına 2.048 kısa eşlik turunu, 24 gövde ve
  üç TSV bozmasını doğruladı. `calistir_lig198` ve `calistir_lig202` yeniden geçti.
  Toplam 90 satırın 63'ü hızlandı, 19'u eşik içinde, sekizi geriledi.
  C'yi en az %3 geçenlerin sayısı 31'den 47'ye çıktı.
- [x] 09.19 · Üreteçlerle kitaplık başvurusu, sabotaj envanteri, kapı yüzeyi
  ve altın çıktı yenilendi. `calistir_altin_cikti` 4.585 satırda 0 fark verdi.
  Tabanla fark dokuz dosya × dört kip. Kaynak özeti dışında dokuz AST,
  dokuz token ve bir JSON iç çağrı özeti değişti. Dokuz modülde 169 genel
  bildirim, tanılar ve çıkış kodları değişmedi.
- [x] 09.20 · Harita satırları commit edildikten sonra `calistir_kapi178`,
  `calistir_kapi_kayit` (1.024 kapı), `calistir_kapi_kapsam` (631 giriş),
  `calistir_tarif_tasinabilir` (187 dosya), `calistir_uretilenler` (65 güncel),
  `calistir_belge_baglari`, `calistir_belge154` ve `calistir_sabotaj158` geçti.
  Sabotaj tarayıcısı 974 kaydın 247'sinde hedefi statik olarak çözemedi.
  Dalga 215'in 11 dolaylı çağrı adayı da bu sayıya dahil. Canlı bozma sayısı
  doğrudan lig215 koşumundan alındı.
- [x] 09.21 · `calistir_chatgpt_kopru` dil kartı ve 323 testle geçti. `lint`
  uyarısız, `calistir_stdlib_check` ve `calistir_stdlib_ithal` (30/30) yeşil.
  Kapanışta eksik veya atlanan kapı yok. `test_secili TABAN=0470e4f03`
  ön sorgusu yine `test_tumu` seçti. Paralel koşum eki gereği çalıştırılmadı.
  28 dosya izinli kapsamda. Üretilen tablolar son ayrı commit'te.

## Açık kalanlar

- `tekrarla` ve `birlestir_liste` genel durumda son metin için ayrı yer ayırıyor.
  C215-001 örneği ve yama önerisi `docs/drivers/codex215_yamalar/README.md` içinde.
- Sabit tablo düzeni ve çakışma davranışı korundu. Büyütme maliyeti çağıranın
  yeniden yerleştirmesiyle ölçüldü. Genel sıralamanın metne uygulanamadığı
  durumda üç kol da glibc qsort_r ile aynı girdiyi sıraladı.
- 43 ölçümde C'yi %3 geçme hedefine ulaşılamadı. Bellek tükenmesi ve 2 GiB
  sınırı koşulmadı. Ölçümler ve geri alınan denemeler yalnız bu konak için.
