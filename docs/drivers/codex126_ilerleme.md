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
