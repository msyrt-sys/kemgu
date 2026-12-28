# Dalga 126 ilerlemesi

28 Aralık 2026, İstanbul. Dal başlangıcı e52574b8, kaynak fbe3d619.
Denemeler bu ağaçta, systemd kullanıcı kapsamında MemoryMax=2G ile.
Derleme başında MemAvailable en az 10 GiB, make en çok iki iş. QEMU ve tam takım yok.

## A · 18.14–18.29

- 13 bağımsız öneri taşındı. N126_10, ikinci bir genel alan tablosu açmadan
  mevcut gen_isaretli_mi işlevini kullanıyor. İlk birleşimde ARM64 check RSS
  111960 → 112168 KiB, LLVM 111024 → 111368 KiB oldu. N126_14 ortak tabloyu
  son kapasitesiyle ayırdı. Tek başına x86 kabuğunda 7 çiftin ortanca RSS
  değeri 90464 → 89984 KiB. Bütün adaylarda iki kuşak IR eşit.
- 35 ve 131 öğede 16 denetimin tümü geçti. Güncellemeler atlanınca iki
  deneyde de 16 işaret çıktı. Ek 88 aile karşılaştırması eşit.
- Son seride 4852 checkdump, 2903 kabul ve 1949 ret içeren 4852 LLVM
  karşılaştırması. Dönüş kodu, stdout ve stderr baytları eşit. Sıfır atlama.
- 41 çift × 2 kip × 2 mimari, 328 süreç. Ortancaların tümü düştü.
  Ayrıntılar ve birimler codex126 dizininde.
- A sonunda make test_secili TABAN=e52574b8 üç kapı seçti. Kayıt 932/94
  geçti. Seçicinin önkoşulu calistir_uretilenler tanı dizininde G42
  nedeniyle durdu (make 2, atlama 0). Diğer kapılar ayrıca çalıştırılıyor.

## B · 18.20–18.39

- 400 ithalde 80601 → 401 ayrıştırma, 80200 yükleyici girişi değişmedi.
  Üç girdi, iki kipte en yüksek RSS oranı 1,127. Kabukta CPU geriledi.
- Sekiz sentetik graf ve izlenen 368 modül, üç kipte 1128 karşılaştırma
  geçti. Bozuk dosyada ilk sayaç beş ayrıştırma gördü. Hata kaydından sonra
  üçe düştü. Ayrı LLVM yığını onarılmadan önce 400'de sinyal 11, sonra iki
  kip de geçti. MODUL.md içinde izler ve sınırlar var.
- make test_secili TABAN=e52574b8 beş hedef seçti, üretilenler G42
  nedeniyle make 2. Atlama satırı yok. QEMU önkoşuldan ileri geçmedi.

## C · 18.29–18.41

- 26 tanımlı ilk ayrışma, parametre akışı yaması, 18 tanık × 3 kip
  geçti. Büyüme işaretini atlama sabotajında gerçek sonsuz örnek kaçtı.
  256/257 varyant ve 4096/4097 keşif kayıtları ölçüldü. İç sınırların
  tamamı için en küçük kaynak tanığı yok. SINIRLAR.md ayrımı gösteriyor.
- make test_secili TABAN=e52574b8 beş hedef, G42 nedeniyle make 2,
  sıfır atlama satırı.

## B ve C ek sınamaları · 18.46–18.57

- sinir126.py 17 eşik çifti çalıştırdı. 34 kaynak örneğinde işaretler
  dışındaki üretim çıktıları tabana eşit. C126-007, C126-008 ve C126-009
  yeniden üretildi. Taban iki kez tanımsız çağrı üretti. Clang her ikisini
  de reddetti. Derleyici kaynağına dokunulmadı.
- B126_03 sonrası 16 grafın tamamında dosya başına bir ayrıştırma.
  17 yıldızlı yeniden yayımda 1955 → 19. Ayrı bir çakışma örneğinde
  nitelikli adlarla tekrar denetim 11 dosyada toplam 22 ayrıştırma yaptı.
  400 ithal iki kipte 8 MiB ile geçti. Dört girdide en yüksek RSS
  oranı 1,128. Son ölçümler MODUL.md içinde.
- İki ek koşuda da make test_secili TABAN=e52574b8 yedi hedef seçti,
  G42 nedeniyle make 2. İkisinde de atlama satırı yok.

## D · Kapılar ve teslim

- calistir_std113 geçti. 62 dosya örneği ve 10100 sayı. Bu tabanda
  önceki C tanımları sorunu giderilmiş.
- calistir_buyume124 ilk koşu 3,52 saniye, alt make ile 3,34 saniye,
  seçili takım üzerinden 3,05 saniye. İki bekleyen kaydın gerekliliği
  ve onarımdan sonra kaldırılması ayrı ayrı sınandı. N üstünde boş
  listeyle 2,47 saniye. KAPILAR.md sayaçları içeriyor.
- calistir_kapi_kayit 933 kapı ve 94 gerekçeli istisna,
  calistir_kapi_kapsam 631/631, calistir_belge_baglari 136 belge,
  58 tarihsel veya dış ad ve 40 kısa ad ile geçti.
- Haritalar kapanışta üretildi. Sürücü tablosunun baytları aynı.
  Yalnız belgeler/KAPI_YUZEY_HARITASI.md değişti. Doğrudan
  python3 -B tools/kapi/yuzey_haritasi.py 4852/4852 geçti.
  calistir_kapi_yuzey ortak önkoşulda G42 ile make 2.
- İlk D koşusu make test_secili TABAN=e52574b8 yedi hedef, make 2,
  atlama satırı yok. Kısa konak ve büyüme sınamaları çalıştı.
  Önkoşulda duran hedeflere geçti sonucu verilmedi.
- Son NBC kopyasında iki kuşak IR aynı. İzlenen 4852 kaynağın her
  birinde checkdump ve LLVM dönüş kodu, stdout ve stderr tabanla eşit.
  LLVM 2903 kabul, 1949 ret. 16 sentetik graf ve 368 izlenen modül
  üç kipte 1152 karşılaştırma, 18 çeşit örneği üç kipte 54 sınama.
  Atlama yok. tek.tsv içinde 14 × 7 çift ve son.tsv içinde 4 × 41
  çiftin işlem sırası ve ortancaları ham kayıtlardan tekrar doğrulandı.
- Kapanışta calistir_chatgpt_kopru kart ve 322 sınamayla geçti.
  calistir_uretilenler ve lint asıl ağaçta make 2. C126-005 için
  tools/belge/tani_dizini.py tek satır önerisi ve tanı kitabının
  G42 satırı yalnız izlenmeyen kopyaya uygulandı. Aynı yüzey
  haritasıyla burada lint geçti, üretilen 65 dosya güncel.
- Teslim belgeleriyle seçili koşuda yedi hedef ve sıfır atlama satırı. Büyüme kapısı
  8,37 saniye, make 2 nedeni yine tanı dizini. QEMU hedefinin
  önkoşulu tamamlanmadı. Tam takım ve QEMU çalıştırılmadı.
- Son iki sınır tanığıyla sinir126.py 19 çift ve 38 örneğe çıktı.
  8/9 kardeş blokta kanal ucu, 256/257 deyimde alıcı önbelleği
  ölçüldü. İki koşul da yalnız üst boyda işaret verdi. İç yol seçimi
  ve sayı gösterimi eşiklerinin tümü için en küçük kaynak doğrulanmadı.
- Son iki tanıktan sonra make test_secili TABAN=e52574b8 aynı yedi
  hedefi seçti. Büyüme 3,56 saniyede geçti. G42 nedeniyle make 2,
  sıfır atlama satırı. Önerili kopyada lint tekrar geçti.
- 19.03 kapanışı. e52574b8 tabanına göre 39 dosya, tümü görev
  kapsamında. git diff --check temiz. Yerel dal codex/dalga126.
  Üretilen yüzey haritası tek başına son commit'e ayrıldı.
