# Dalga 162 çalışma günlüğü

Taban `c81b64986`, dal `codex/dalga162`. Başlangıç 29 Aralık 2026 09.53 (+03).
Makine ARM64. Derleyici ve clang yerel. Kitap 01, 02, 03, 05–07, 09–11, 16 ile
dil tanımının ilgili kuralları ve yerleşik imzaları kullanıldı.

## 1–4 · Program, ilk deneme, kâhin ve iyileştirme

Bu dört ölçüm aynı program üzerinde yapıldı. Her grup için önce kaynak ve
beklenen değerler yazıldı. İlk tip ve LLVM günlükleri `build/g162/*.first`
altında saklandı. Deneme aracı yalnız tamamlanan grubu ölçtü. 40 program
zorunluluğu olan son kapı tüm grupları baştan derler.

- 09.58 · İlk 10 program ve bunların tek dosyalı eşleri, 42 girdi, 168 koşum geçti.
  İlk denemede ret yok. Hesap defteri, takvim, matris, çizge, öncelik kuyruğu,
  ifade, sanal makine, iki sıralama, kesir ve gişe benzetimi.
- 10.00 · İkinci 10 program, 40 girdi, 80 koşum geçti. İki farklı tipin aynı kapta
  ayrı örneklenmesi, iki tarifeye aynı özellik sınırı, yakalamalı kapanışlar, görev,
  kanal, tek kullanım, Türkçe sözcükler, sarma, büyük sayı, sıkıştırma ve CSV dönüşümü.
  37 milyar değeriyle daralma, 12 tekrar ile çok haneli uzunluk denetlendi. İlk ret yok.
- 10.02 · Üçüncü 10 program, 47 girdi, 94 koşum geçti. Dosya, anahtarlı depo,
  üçtaş, ayraç çözümü, para paylaşımı, turnike, düzenleme uzaklığı, genel arama,
  çokgen alanı ve zaman aralıkları. Turnikede üç fazladan noktalı virgül P352
  verdi. İlk kopyayla fark yalnız bu üç karakter. Düzeltilen grupta ret yok.
- 10.04 · Son 10 program, 46 girdi, 92 koşum geçti. Para üstü, ses süzgeci,
  bit maskesi, denge, su hacmi, üç ulaşım tipi, özyineli ağaç, genel halka,
  asansör ve ızgara. İlk ret yok. Toplam 175 farklı program-girdi çifti,
  10 ayrı model dosyası. Ortak yardımcı hariç program başına 100–119 satır.

- 10.05 · `make -j2 calistir_gercek162 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi`
  geçti. 434 koşum 32,60 sn, 969 kapı ve 631 çağrı. Bütçe alt takımında 58
  sınamadan biri atlandı. Seçici QEMU gerektiren `calistir_bm_x86_belge15`
  hedefini de seçiyor. Bu dalgada QEMU yasak. Yerel çağrıda yalnız o hedef
  yerine ortak `calistir_uretilenler` önkoşulu çalıştırıldı. Depodaki seçici değişmedi.
- 1–4 için ortak `make -j1 test_secili TABAN=c81b64986` 14 sn, rc=2.
  Belge 9/9 geçti. Tek bayat çıktı KAPI_YUZEY_HARITASI.md, yenileme kapanışta.

## 5–6 · Kusur ve belge ayrımı

- İlk denemede reddedilen üç satırın tümü TSV'de. Geçerli ret ve yanlış
  sonuç saptanmadı. C162 kaydı yok. Üç kitap sayfası için öneri yazıldı.
- 5–6 için aynı seçili komut 1 sn, rc=2. Tabanda bulunan Kabul_Kaydi.md
  belge envanterinde yoktu. İzinli codex162_belgeler.tsv dosyasına bir satır
  eklenince `make -j2 calistir_belge_baglari` geçti. 150 belge doğrulandı.
- Envanter onarımı sonrası 5–6 seçimi 11 sn, rc=2, yalnız bekleyen yüzey haritası.

## 7 · Kapı ve bozma

- `python3 -B tests/gercek162/bozma.py` dört geçici kopyada 4/4 geçti.
  Her kopyada gerçek kapı rc=1 verdi. Hatalı beklenti 3 -3 7 yerine 3 -3 2
  üretti ve “çıktı uyuşmazlığı” çıktı. Oyun kaynağı silinince “eksik program
  veya fazladan kayıt: 39/40”, tüm kaynaklar silinince “sıfır program” çıktı.
  Defter döngüsünde ilerleme durdurulunca 10 saniyede “zaman aşımı” geldi.
  Geçici ikililer ve dosyalar koşum sonunda silindi. Kâhin ayrıca dosya
  örneğinin diskteki gerçek UTF-8 baytlarını ve hatada dosya oluşmadığını denetler.
- `make -j2 calistir_gercek162` 27,48 sn, 434/434 geçti. Bölüm 7 seçimi
  14 sn, rc=2, yalnız bekleyen yüzey haritası.

## 8 · Okur kılavuzu

- 40 satır, 52 geçerli yerel bağ. Kaynak kümesi ile kılavuzun bağladığı 51
  KEMGU dosyası birebir eşit. Belgeler dizinine tek bağlantı eklendi.
  Bölüm 8 seçimi 13 sn, rc=2, yalnız kapanışta üretilecek yüzey haritası.
  Belge envanteri 150, kaçış kolu 9/9.

## Ek havuz

Görevde ayrı ek liste yok. Her program için bir yeni girdi ve bir derlenen
kural bozması ekledim. `make -j2 calistir_gercek162` 29,61 sn, 534/534.
175 sabit girdi (78 olağan, 40 sınır, 57 bozuk) + 40 ek girdi = 215.
10 modelin 52 girdisi tek dosyada da sınandı. 267 × 2 = 534.
`python3 -B tests/gercek162/bozma.py` dört kapı bozmasını ve 40/40 kural
bozmasını yakaladı. Hiçbir kural bozması derleme hatasına veya paniğe dayanmadı.

## 9 · Son doğrulama

- `make -j2 uretilenler_yenile` 65 türevden yalnız
  `belgeler/KAPI_YUZEY_HARITASI.md` dosyasını yeniledi. Bu dosya ayrı son commit'te.
- `make -j2 test_secili TABAN=c81b64986` konak seçimi 175 sn, rc=0.
  Tam seçimin yedi hedefinden altısı çalıştı. Yerel MAKE sarmalayıcısı
  (`build/g162/konak`) yalnız QEMU gerektiren `calistir_bm_x86_belge15`
  yerine onun `calistir_uretilenler` önkoşulunu çalıştırdı. QEMU sonucu yok.
  `calistir_gercek162` 43,37 sn, 534/534. `calistir_chatgpt_kopru` kart ve
  322 test geçti. Seçici, kayıt, belge bağlantıları ve belge kapısı geçti.
- `make -j2 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_kapi_yuzey calistir_belge_baglari`
  21 sn, rc=0. 969 kapı, 631/631 çağrı, 150 belge, 65 güncel türev.
  Bütçede 58 koşucu testinden 57 geçti. ShellCheck kurulu olmadığından
  `test_shellcheck` atlandı. Ağdan araç indirilmedi.
- `make -j2 -f tests/drivers/Makefile.drivers lint` 17 sn, rc=0. Uyarı yok.
- Taban farkında 66 izinli dosya. İki ortak dosyada birer satır eklendi.
  Kılavuzda ek havuzla birlikte 54 bağ, bulgularda 9 bağ denetlendi.
  İlk derleme tablosu yerel günlüklerle karşılaştırıldı. `git diff --check c81b64986`
  temiz. Görev metni değişmedi. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.
  10.16 TSİ, toplam yaklaşık 23 dakika. Yalnız yerel commit.
