# Derleyici önerilerinin yeniden sınanması

Taban h0/k121, görev 4beba9545. 185–281 aralığındaki 93 bulgu dosyası ile
yama klasörleri tarandı. 190, 224, 225 ve 272 için bu adda dosya yok.
Sürücü, kılavuz, kitaplık ve koşucu kusurları derleyici kusuru sayılmadı.
Küçük tek yolda, orta birden fazla yolda, büyük ise yeni bir ispat,
temsil veya evre gerektiren işi gösterir. Boy bir süre tahmini değildir.
Aşağıdaki sonuçlar değişiklik **öncesine** aittir.

## Küçük girdiler

Numara ilgili dalganın bulgu veya yama dosyasındaki örneği gösterir.
Kod bloklarını ayrı dosyalarda, .kem.in dosyalarını doğrudan
`build/codegen --checkdump` ve `--llvm` ile sınadım. “Kabul” yalnız
ön yüzü belirtir. Hız satırları IR gözlemidir, süre kazancı iddiası yok.

| Kayıt | Taban ve sınıf | Boy ve karar |
|---|---|---|
| C185-001/002, C191-001…004, C187-002 | Dönüşüm, tablo, maske ve permütasyon kabul. Eski tam32 maske dönüşünde T020, dtam64 kabul | Kapalı, eski T002/E002 yok |
| C185-003, C216-002 | İkinci okuma L002, dondurulmuş başvuru DRF008 | Büyük, kural |
| C185-004, C216-003, C226-003 | Dönen dizi bayrağı 4, paralel işçilerde 2. En düşük bit kapalı | Büyük, kural. Bölge ve kanal ömrü |
| C185-005, C206-001 | Eski kurucuda son için G004, üründe kabul. Genel ilk adı 5:5 G004 | Orta, kural. İkinci biçim açık |
| C187-001, C215-001, C237-003 | metin_baytlardan_r ile ikinci depo, ilk örnekte aradan sonra yazma var | Büyük, kural. Kaçış ve sahiplik |
| C188-001/002 | Derleyici hâlâ tek IR, ls_ayr bileşik dönüşlü | Büyük, artımlı derleme ve LLVM maliyeti |
| C188-003 | test_ciplak IR'ı Clang -O2 freestanding altında yalnız calloc istiyor | Araç, parca188.py nitelik ekliyor. KEMGU kaynaklı hata gösterilmedi |
| C194-001, C202-001 | lig202/incele.py ile 4 cmeq, 0 ushll, 0 ushll2, 1 umaxv | Eski genişletme kapanmış |
| C195-001 | Boş main ile stdlib::paralel::* içe aktarımı, 5 dış lambda, 15.848 ek metin baytı | Küçük, bağlama |
| C198-001 | katla çağrısı katla$tek.lambda_0 oldu | Özel kopyayla kapanmış |
| C198-002/003, C202-002/003 | kes_r ve kapasite_ayarla çağrıları, parça okuma çalışma zamanında | Orta, çalışma zamanı ve ABI kapsam dışı |
| C200-001/002, C264-005 | İndis daraltması ve iki ayrı işaretçi okuması | Kural, orta. Bellek erişimlerini birleştirme |
| C204-001/002 | ic_ice iç erişimde genel yol, kısa döngüde ön denetim | Büyük, kural. Maliyet eşiği için yeni ölçüm gerekir |
| 211 takma ad ve sahiplik | kaydır ile topla kabul, sırasıyla 18.025 ve 13.752 IR baytı | Büyük, kural. Aynı tamponun bir önceki yazmasını ve büyüme sonrasını koru |
| C214-001, C220-007 | x86 bilinmeyen bozulan ve ARM x0 kabul. İkinci kısıt Clang'da geçersiz | Orta, kural |
| C217-001…011 | ornekler.kem.in on bir gövde üretir. Ayrıntı aşağıda | Hız |
| C220-001…004 | r#, açık işlev, tipsiz kapanış, dosya düzeyi ver ilk kodları L013, P071, P013, P001 | Sözlük, yeni tanı kural olur |
| C220-006, C235-013, C256-005, C280-001 | İki eksik modül dökümde 2, LLVM'de 4 T040 | Küçük, tests/belge220/tani.py iki satırı zorunlu tutuyor. Eşzamanlı sözlük geçişi gerekir |
| C222-001 | Yerleşik sunucuda 29/46 sözcük, gereksiz konum dizini | Küçük, tamamlama |
| C226-001, C237-001 | benzersiz ve genel eşitlik taraması | Büyük, yalnız eşitlikten karma işlevi çıkarılamaz |
| C226-002, C217-004 | kova ve kalan işaretli kalan üretiyor | Orta, negatif değerler mümkün |
| C227-002, C228-003, C229-001 | Adaş çağrıda bölge var, D-1704 | Kapalı |
| C230-001 ve C233-008 | 2.599 bayt girdiyle konuk ARM64 LLVM ELF yerleşim denetimi geçti | İkinci ortaklaştırma turuyla kapanmış |
| C234-001…003, C235-014, C256-001…004, C241-001, C243-003, C252-001…003 | P010 iki cümle. T020 kurucu, T009 K.sayi, L002 ikinci imhayı kaldırma önerisi | 235/256 ile kapanmış |
| C237-002/004 | biriktir çağrısı ve üç ayrı yazma | Büyük, tahsis ve panik sırası |
| C239-001 | ayrisma.py aynı içerikte kabul, tek LF eklenince T001 | Orta, kural |
| C245-001/002, C250-001 | Toplam ve iki çıplak işlev kabul. Önbellek ve ikili arama var. Her artışta ayırma deneme sürümündeydi | Kapalı |
| C255-001 | say sabitinin adı değişirken 0, 1, 2. satırlar değişiyor. 1 yerel | Orta, yerleşik sunucu |
| C265-001, C276-001 | satir içinde %40 hâlâ i+1 ≤ i. kat için denetimli en kopyası var | İlki büyük, kural. İkincisi kapalı |
| Dalga 269 son beş tanık | T012 alan, T049 yöntem ve M001 eksik kol ayrıntısı yok | Küçük, ileti |
| C275-001 | İki belgeli seçmeli aktarım tools/lsp/sunucu.py için | Orta, harici sunucu kapsam dışı |

217 için birikimli satır, dolaylı okuma, çift indis, kuyruk başı,
ardışık yazma ve azalan indis (001–003, 005, 007, 010) aralık veya
ayrıklık ispatı gerektirir. 008 özyinelemede başlık taşıma 276'da,
006 sabit argümanlı çağrı ve 009 kırpma 265'te ele alındı. Bu
küçültmelerde 006 yalnız tanım, çağıran yok. 011'de son koşuldaki
3*p sarabilir. Doğrudan çıkış eşdeğer değil. 004 için tabloda kova
ile aynı sınıf kullanıldı.

## 221 ve tekrarları

[221 örnekleri](../../../tests/yama221/ornekler.py) ve
[koşucu](../../../tests/yama221/kapi.py) ile ETKI'nin 52, SABIT'in
22 girdisi ve 33 yakın ret taban beklentisinde. 417d ve 421b yakın retleri T001. 520m ayrıca kabul.
235-001…012 ve 256 incelemesi aynı adayları yineliyor.

| C221 | Tanık ve taban | Boy ve karar |
|---|---|---|
| 001, 007–009, 011 | 398, 417d, 418, 419, 421 iç bağlam T013/T014 | Büyük, kural |
| 002 | 400 ve 400o dönüş 42 | Kapalı |
| 003 | 411 T001, 411h dönüş 42 | Orta, kural |
| 004 | 412/d/s/p ön yüz kabul, Clang reddi. 412r G006 | Orta, kural. Kapanışın dönüş tipini yeniden bağlıyor |
| 005 | Üretici 1667 ihlali kabul | Araç kapsam dışı |
| 006 | 415 E003, 415v dönüş 42 | Orta, kural |
| 010, 019 | 420 T013, 420i/n/c/g T043 | Orta, kural |
| 012 | 422/v Clang reddi, 422b T014 | Orta, kural. Alan tipi çıkarımı |
| 013 | 423 ve sonuç sıraları T014 | Büyük, kural |
| 014 | 424 G006, 424a dönüş 42 | Büyük, kural |
| 015 | 427 dönüş 42, 427a M001, 427t T001, 427p P010 | Yeni ret kural, ileti kapanmış |
| 016 | 520/s üretimde gösterilen tip bilinmiyor, 520m kabul | Orta, kural |
| 017 | 523 altı T014, 523c T020 | Orta, kural |
| 018 | 524 T001, 524l L001 | Büyük, kural |

## Kapsam ayrımları

- C195-002/003, C220-005 ve C221-020…022 sayaç, komut kümesi ve
  ölçüm aracı kayıtları. Bunlar için derleyiciye özel desen eklenmedi.
- C230-001 için [C233-008 tekrarı](../codex233_yamalar/C233-008.md)
  önbelleksiz ve QEMU açmadan çalıştı. Dalga tabanı ve son kaynağın
  eski tohumla kurulan sürümünde ELF 1.824.856 bayt, son yük bölümü
  0x54114000 adresinde 96 bayt. İzin ve havuz denetimi geçti.
- C234-004 kitaplık üzerinden U+0000, C263-001 çapraz Linux
  bağlama ortamı, C275-001 harici sunucu. Bu bileşenler değiştirilmedi.
- C256-005 çift T040 ile C256-006 doğrusal desen yukarıda aynı
  tanıkla birleştirildi. C269'un mevcut tanı çiftleri kendi kapısında
  sınandı. Açık beş örneği ayrıca [282 tanıkları](taniklar.md) kapsıyor.
