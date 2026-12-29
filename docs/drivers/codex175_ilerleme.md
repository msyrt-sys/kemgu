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
- 18.49 · Belge kapsamı · İlk bağlantı denetiminde iki çalışma notu envanter fazlası çıktı.
  `tools/kapi/belge_baglari.py` yalnız kök ve `belgeler/` Markdown dosyalarını sayıyor.
  Bu kümede yeni belge yok, dolayısıyla codex175_belgeler.tsv yalnız zorunlu başlığı içerir.
  Dalga belgeleri [bulgular](codex175_bulgular.md) ve bu ilerleme notudur.

## Kapanış

29 Aralık 2026, 18.50 TSİ, yaklaşık 23 dakika. Tüm komutlar yerelde, make en çok -j2.
Ölçüm sonuçları [işlev tablosunda](codex175_bulgular.md). Aşağıdaki son koşumların çıkış kodu 0.

| Kapı | Son gözlem |
|---|---|
| `calistir_hiz175` | 2–3 saniye, 17 program × 31 girdi grubu, 63 ayrı ölçüm. Taban 52 performans reddi, 0 çıktı farkı. |
| `calistir_stdlib_check`, `calistir_stdlib_ithal` | Birleşik kaynak, çalıştırılabilir testler ve 30/30 modül, 0 muaf. |
| `calistir_modul_cifti` | 1226 program, 5812 ölçüm, 6 bilinen fark, 0 hata. Kendi sınıflandırmasında 209 ayrıştırılamayan ya da başka dosya isteyen girdi atlandı, 53 bölünmez. |
| `calistir_codegen_bootstrap` | Sabit nokta 364174 IR satırı, 737 dosyada aynı tanılar. |
| `calistir_chatgpt_kopru` | Dil kartı ve 322 test geçti. |
| `calistir_sabotaj158` | 23 birim testi, 820 kayıt, 96 çözülemedi, 0 hata. Geniş koşum kaydı bulunmadığı için yaş ve yerleşim doğrulanmadı. |
| `calistir_kapi_kayit`, `calistir_kapi_kapsam` | 981 farklı kapı, 94 gerekçeli istisna, 631/631 çağrı kalıbı. |
| `calistir_kapi_butcesi` | 58 koşucu testinde 1 atlama. Sistemde shellcheck yok. |
| `calistir_uretilenler` | 65 dosya güncel. |
| `calistir_belge_baglari`, `calistir_belge154` | 150 belge, 58 tarihsel/dış ad, 40 açıklanmış kısa ad. İkinci kapı için ek yapım dosyası tests/drivers/mk/154-belge.mk. |
| `calistir_tarif_tasinabilir`, `lint` | 144 dosya, lint uyarısız. Lint için Makefile ve tests/drivers/Makefile.drivers birlikte yüklendi. |
| `dosya119` | 62 örnek × iki sürüm. |

Üretilenleri ilk denetimde kök kaynak grafiği alt yapımdaki küme örneğini tanımıyordu.
Sürücü eklenen deney şablonunun bağımlılığı açık yazıldı. Kapı sayısı 403 → 404 olduğu için
yüzey haritası `python3 -B tools/kapi/yuzey_haritasi.py --yaz` ile yenilendi.
Sabotaj envanterine şablon doldurma ve konak satır sonunu dönüştürme iki dolaylı aday
olarak girdi. Bunlar deney hazırlığıdır. Envanter yalnız `python3 -B tools/sabotaj/denetle.py --yaz`
ile yenilendi. İki türev ayrı bir son commit'te.

Tam, geniş ve dayanıklılık takımları çalıştırılmadı. QEMU, uzak koşucu, ağdan indirme, push,
PR ve birleştirme yok. Taban farkında kapsam dışı yol yok. Derleyici kaynağı değişmedi.
