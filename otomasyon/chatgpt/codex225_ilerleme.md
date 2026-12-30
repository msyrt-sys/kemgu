# Dalga 225 · H0

Dal codex/dalga225, taban h0/k119-onar (a208d3a1d), görev b2913cd9b.
30.12, ARM64, Clang 18.1.3. Komutlar kökten /home/msyrt/sinirli.sh
altında. En çok -j2. Tam, geniş ve dayanıklılık takımı yok.

## 1 · 09.58–10.05

- Taban ikilisi build/d225/taban. tests/lig217/olc.py --tur 31
  ile 34 × 3 × 4 sonuç eşit. Büyükte C11 karşısında 11 önde,
  5 yakın, 18 geride. bagac, lz4, lu ve satranc bu turda %3 içinde
  veya önde. sozcuk sınırda geride. Tam sayılar codex225_once.tsv.
- tests/lig217/deney.py --boy 2 --tur 41 --kollar D R RG STB U S G W F M STYB T B
  ile 34 × 14 karşılaştırma, codex225_tavan.tsv. Deneyler yalnız
  bilinen verinin tavanı. Özel varsayımlar ürüne taşınmadı.
- make -j1 test_secili TABAN=h0/k119-onar geçti. Belge 9/9, BELGE15
  8 kaynak ve 178 komut, atlama yok. selfhost/* seçimi test_tumu
  olduğundan sonraki seçimlerde yalnız önizleme ve doğrudan kapılar.
- Taban calistir_lig217 rc=2. Eşlik, 12 × 4 olumsuz, tablo bozması,
  34 LLVM tavanı geçti. ARM64 tavanında ilk duruş lz4 11689 > 6901.
  34 satırı ayrı karşılaştırınca bulanik ve sobel de tavan dışında.

## 2 · 10.05–10.09

- C217-001 için yalnız sayaca göre koşulsuz yazan satırda son artış
  nsw. LCS'de artışın tek başına yararı yoktu, koşullu yazma dışarıda.
- C217-002 için dolaylı dizinin ve uçların ön taraması, yazılan bütün
  tamponlarla iki yönde uzaklık. C217-003 için iki ara indis, ara
  taşma denetimi ve 64 bit adres hesabı. İlk sürümde FFT 1,26 kat,
  geniş adresle 1,40 kat. codex225_uc.tsv 41 tekrarlı karşılaştırma.
- build/d225/b2 ile lig680 geçti. 27 işlev, 29 değer ve 12 aile.
  Seçici test_tumu gösterdi, çalıştırılmadı. Bozmalar bölüm 4'te.

## 3 · 10.09–10.14

- Kalan zinciri, özyinelemede göze genişliği, ardışık yazma, küçük
  yaprak çağrısı, kırpma ve azalan indis geçti. 61 tekrarda büyük
  kazançlar sırasıyla 1,46 / 1,16 ve 1,18 / 1,07 / 1,08 / 1,14 /
  1,24 kat. 34 × 2 sonuç ve sayaç codex225_ara.tsv.
- Huffman iç döngüsünde her uç için en büyük artışı öne alma
  521402 → 581496 komut ve 17873 → 18961 ns. Geri alındı.
  tests/lig217/cikis.py büyük satranç 243243 → 237483 ns,
  B-ağacı geriledi. %5 tavanını geçmeyen doğrudan çıkış yazılmadı.
- build/d225/b3 ile lig680 geçti. Seçici yine test_tumu.

## 4 · 10.15–10.21

- Yeni kapı 9 olumlu ve 63 olumsuz IR izi, 11 bağımsız değer ve
  çıkış 42. Kapalı -O1, açık -O3 ve araçlanmış ASan'da 9 × 154
  koşum, her birinde 240 panik. İletiler ve son 576 bayt karşılaştırıldı.
- tests/lig680/boz.py --225 build/d225/taban. İlk 51 bozmanın 49'u
  kırmızı. 31'de yer değiştiren iki dizi ikinci kullanıma, 43'te son
  deyim başka bir hedefe takıldı. Yanlış parametreyi iki kez geçirip
  son atamayı yerinde bırakan ikizlerle 31 ve 43 de kırmızı.
- Eski tohumla make -j2 build/kemgu, ardından lig211 ve lig680 geçti.
  lig198 eşlik ve 19 bozma ardından gruplu.grup_olustur kaydında,
  lig217 yeni LLVM tavanında durdu. Önceki tavanlarla fark ayrıca ölçüldü.
- Harita commit'inden sonra calistir_lig225 ve calistir_kapi_kayit
  geçti (1098 canlı satır, 1031 kapı). İki çıplak hedefte 17'şer
  girdinin IR metni tabanla bayt bayt eşit.

## 5 · 10.21–10.24

- 15 programlık uygulama kümesi tests/lig211 içinde. tests/lig198
  ayrıca çalıştırıldı. tests/lig225/eski.py build/d225/taban build/kemgu
  ile 45/45 komut sayısı aynı (codex225_eski.tsv).
- codex225_ara.tsv büyük boyunda 18/34 iş C'nin %3 içinde veya
  önünde. 28 hedefine 10 iş kaldı. Seçici tam takımı seçti, çalıştırılmadı.

## 6 ve ek havuz · 10.22–10.29

- 16 geride kalan iş, boy 2, 61 tur. R W S T STB STYB U G kolları
  codex225_tur2.tsv içinde. En gerideki üç işte 81 tur daha, bu
  kez okuma yerleri ayrı (tests/lig225/ayir.py, codex225_tur3.tsv).
  Karar ağacında iki p okuması, BFS'de z[v], Huffman'da iki ayrı
  kuyruk. Kapalı veri varsayımları yalnız tavan deneyi.
- Dış döngü ofseti ve türü çıkarılan maskeli indis 81 turda 1,29
  ve 1,05 kat (codex225_ek.tsv, T bu kez bölüm 3). LCS'de koşullu
  komşu 465739 → 460186 ns. %3 altında, alınmadı.
- Son kaynakla kısa kapı 11 olumlu, 82 olumsuz, 13 değer, üç kipte
  11 × 154 koşum ve 281 panik. Yeni 11 bozma kırmızı.
  Önizleme test_tumu seçti, yalnız doğrudan kapılar çalıştırıldı.

## Tavanların karşılaştırılması · 10.30

- Kısa boyda taşınabilir LLVM ve ARM64 tavanları ayrı, pay %10.
  Adler 23637 → 33891 ve FFT 205135 → 311462 LLVM komutu, aynı
  girdilerde 17443 → 12035 ve 64241 → 42304 ARM64 komutu.
  Dolaylı erişimlerin ön taraması ve geniş adres hesabı bu farkta.
- ARM64 için önceki daha dar tavan korundu. İstisnalar yalnız tabanda
  zaten taşan LZ4, bulanıklaştırma ve Sobel. Bunlar için dalga başı
  sayılarına aynı pay uygulandı. Kök neden deneyi C225-002 içinde.
- C225-001 tabanın iki izlenen gruplu dosyası. Kitaplık değişmedi.
  Belge envanteri araç gereği yalnız kök ve belgeler/ altını sayıyor.
  Bu dalgada bu iki konuma belge eklenmedi.

## Ek olumsuz biçimler · 10.31–10.35

- 24 yeni olumsuz örnek, toplam 106 oldu. Güvensiz blok, küresel
  okuma, kaydırma genişliği, koşullu yazma, kuyruk kimliği, ikinci
  azaltma ve başka alt sınır hedefi dahil.
- 21 ek bozmada 74 numaralı ikinci dal ilk turda kaçtı. Son dalın
  ataması da sınırla uyuşmadığı için ikinci bir ret nedeni vardı.
  İki dalın değerleri yer değiştirince yalnız dal sayısı ayırt etti.
  Tekrarında 74 kırmızı. Tümünü birlikte yeniden çalıştırıyorum.

## Teslim derlemesi ve ölçüm · 10.27–10.35

- make -j2 build/kemgu eski tohumla geçti. calistir_codegen_bootstrap
  377591 IR satırı ve 754 tanı girdisi (624 hatalı) eşit. calistir_esdeger
  748 kaynak, 4101 varyant, 20659 yer ve sıfır hata.
- tests/lig225/karsilastir.py build/d225/taban build/d225/ek2 --tur 81
  --boy 0 1 2. 102/102 karma ile ilk T sayacı eşit. Üretici çıktısı
  teslim ikilisiyle cmp eşit. 11 önde, 11 yakın, 12 geride. Hedef
  tutmadı. tests/lig225/eski.py teslim ikilisiyle tekrar 45/45 aynı.
  arm64 ve x86_64-none hedeflerinde 17'şer dosya yeniden cmp eşit.
- calistir_lig202, calistir_lig206, calistir_lig211, calistir_lig217,
  calistir_lig225, calistir_lig680 geçti. İki tavanın crc bozması da
  kırmızı, LLVM 47255 > 32782 ve ARM64 14394 > 10180.
- calistir_lig198 rc=2, C225-001. 4096 girdi, üç desen sınırı,
  varyans taşması, 29 LLVM tavanı ve 19 bozma başarılı. Kayıt adımı
  gruplu.grup_olustur çakışmasında durdu.
- calistir_dizi_sinir_test (142/142 ve konuk 28), calistir_asan_matris
  (17/17), calistir_bayt_gorunum, calistir_vektor205 (ARM64 ve PC),
  calistir_perf_bellek, calistir_tahliye_dongu geçti.
- calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam
  (631/631), calistir_tarif_tasinabilir (193 dosya) geçti.
- calistir_uretilenler ön denetimi tek eski harita gösterdi.
  Altın önizleme 3 yeni sonuç, metin tablosu 42 fark. C225-003
  için ayrı geçici kopyalarda önceki ve yeni araç çıktıları aynı.

## Son kontroller · 10.35 sonrası

- python3 -B tests/lig680/boz.py --225 build/d225/taban son koşumda
  0–82 arası 83/83 kırmızı, rc=0. Son eklerden sonra calistir_lig225
  ve calistir_lig680 tekrar geçti. 11 olumlu, 106 olumsuz şekil,
  13 değer ve üç kipin her birinde 1694 çağrı, 281 panik.
- Ayrı olarak aynı üretilen kaynağın --checkdump sonuçları iki
  ikilide OK. opt -passes=verify geçti. İki açık -O3 koşumda 992166
  bayt çıktı ve 12121 bayt hata akışı cmp eşit.
- tools/altin/sonuc.py --yenile --onay, tools/altin/cikti.py --yenile,
  tools/sabotaj/denetle.py --yaz ve make -j2 uretilenler_yenile.
  Dört dosya değişti. 65 türevin yalnız kapı yüzey haritası yenilendi.
  Yeni örneğe üç sonuç satırı, metin tablosuna toplam 42 fark, sabotaj
  envanterine 12 aday geldi. Altın testlerde QEMU çağrıları tek kilitle
  sıraya alındı.
- calistir_altin_cikti 4601 satır, sıfır fark. calistir_altin_sonuc
  4089 satır, 5 üyelik ve 7 sonuç bozması geçti. calistir_sabotaj158
  1020 kayıt, 293 çözülemeyen aday, 0 hata. Geniş takım koşulmadığından
  yerleşim ve yaş doğrulanmadı. calistir_uretilenler 65/65 güncel.
  calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam,
  calistir_tarif_tasinabilir ve calistir_belge_baglari tekrar geçti.
- lint rc=2, C225-004. make -k -j2 -f tests/drivers/Makefile.drivers
  lint aynı tek hatayı verdi. Önkoşul yüzünden çalışmayan lint ana
  tarifinin dokuz komutu ayrıca geçti. Eski Sol/Sağ denetimi ve
  resim_tus tabanla aynı, değişiklik yapılmadı.
- 10.39 calistir_chatgpt_kopru kart + 323 test geçti. Kapanışın
  24 kapısı ile ek iki kapının toplamında 24/26 geçti. Geçmeyenler
  calistir_lig198 ve lint. Adı eksik hedef yok.
- h0/k119-onar üzerinden 34 yol kapsam içinde. Biri başlangıçtaki
  görev dosyası, b2913cd9b sonrasında 33 yol değişti. Yerel origin/main
  ile taban arasında başlangıçta 2203 yol farklıydı. git diff --check
  temiz. Dal değişmedi. Tam, geniş ve dayanıklılık takımı koşulmadı.
