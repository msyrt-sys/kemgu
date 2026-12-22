# Dalga 78 • H5 kabulü

## Bulgular

- **C78-001** • Temiz ağaçta tek başına `make calistir_bm_x86_boru`
  çalışırken Dalga 55 karşılaştırması için `build/kdl_runtime.o`
  oluşmamıştı. Mevcut nesne hedefi doğrudan önkoşul oldu. İki
  derleyicide de dosya, içerik ve derleme denetimleri geçti.
- **C78-002** • Seri açılış medyanına ve KVM hızlanmasına tek başına
  güvenilemiyor. Aynı yük sınıfında eşik altı ve üstü sonuçlar
  çıktı. [Ölçüler ve sayaç yolu](codex78_sure.md). İşlev hatası
  her koşuda kırmızı. Aynı ölçümün beş takımdır eksik olması da
  kırmızı.
- **C78-003** • E1000e kopmasında açık TCP hata veriyor, bekleyen
  gönderim bırakılıyor, DHCP yeni işlemle başlıyor. İki derleyicide
  50'şer kopma, eşit bellek ve tampon sayıları. Fiziksel I219
  ölçülmedi. Derleyici farkı veya çekirdek hatası üretemedim.
- **VARSAYIM** • Saat satırı, DNS isteği boyunca ilerleyen `ag saat`
  milisaniye sayacını ölçer. UTC doğruluğunu, NTP'yi, fiziksel
  klavyeyi veya ayrılmış bir veri bölümünü onaylamaz. Klavye
  deneyi seri komutla gerçek TR-Q tablosuna altı basma ve bırakma
  olayı verir. İç ve USB yazma sayıları açılıştan beri blok
  katmanında kabul edilen isteklerdir. Yarım aktarım da yazma
  sayılır. Prova ayrıca konak blok istatistiklerini ve iki
  imajın özetini karşılaştırır.

## Claude için G6 komut sırası

Yalnız devir talimatı. G6, AMT ve fiziksel PXE bu dalda kullanılmadı.
Kısa koşu ve 24 saatlik koşu ayrı açılış ve ayrı durum dosyası ister.
Konsolun tek okuyucusu kabul betiği olmalıdır. GOP 1024×768 ve
ağdan yazılabilir RAM diski gerekir. Masaüstünü betik açar. Otomatik
açan `MASA.CFG` dosyasını koymayın.

1. Güncel derleyiciyle aynı üretimden çekirdek, masaüstü ve imzalı
   PXE üçlüsünü hazırlayın. Mevcut imzalama düzenini kullanın.

```bash
set -eu
hedef=$(mktemp -d build/h5.XXXXXXXX)
mkdir -p "$hedef/rd/KEMGU"
UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$hedef/cekirdek" \
  UEFI_DERLEYICI=build/kemgu UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
  bash test/bm_x86_uefi_harness.sh
python3 -B tests/qemu/surec_elf.py "$hedef/rd/KEMGU/MASAUSTU.ELF" \
  --kaynak test/kullanici/masaustu.kem --derleyici build/kemgu
python3 -B tools/g6/imaj.py "$hedef/cekirdek/k.elf" "$hedef/pxe" \
  --anahtar "${ANAHTAR:?}" --surum "${SURUM:?}" --sunucu "${SUNUCU:?}" \
  --ramdisk "$hedef/rd"
```

2. Mevcut donanım prosedüründe KEMGU.EFI, KEMGU.KGU ve KEMGU.RD
   birlikte kullanılmalı. Yankı hedefi konukta 9001'e ulaşmalı.
   Konuğun DNS istemcisi TCP 53 kullanır. Bağlantı yolu tty veya
   `unix:/...` olabilir. Komutu başlattıktan sonra 150 saniye içinde
   imzalı PXE açılışını tamamlayın.

```bash
kabul78() {
  python3 -B tools/g6/kabul.py --baglanti "${SERI_YOL:?}" \
    --adres "${YANKI_ADRES:?}" --port "${YANKI_PORT:?}" \
    --dns "${DNS_ADRES:?}" --dns-port 53 --ad "${DNS_AD:?}" \
    --yanit "${DNS_YANIT:?}" "$@"
}
kabul78 --durum "$hedef/kisa.json"
```

3. Bağlantı koparsa aynı açılışta, aynı parametrelerle sürdürün.
   Örneğin kısa koşu için aşağıdaki komutu kullanın. Tamamlanan
   satırlar korunur. Kesilen satır baştan yürütülür. Yeni açılışta
   eski durumun kullanılması reddedilir.

```bash
kabul78 --durum "$hedef/kisa.json" --surdur
```

4. Kısa koşu geçince yeni açılıştan hemen önce uzun koşuyu başlatın.
   Her 32 örnekten sonra on adımlı masaüstü turu ve her saat tepe
   ve eğim özeti beklenir. Saat, sürmekte olan tur bitince kapanır.
   Kesilirse aynı komuta `--surdur` eklenir. Kesintisiz 24 saat
   kanıtı için dayanım satırı baştan ölçülür.

```bash
kabul78 --uzun 24 --durum "$hedef/uzun.json" >"$hedef/uzun.log"
```

Çıkış kodları 0 tam kabul, 1 en az bir hata, 2 eksik ölçüm,
3 kesinti veya durum hatası. QEMU provasında dört donanım satırı
eksik kalır. Kapı yalnız beklenen dört satır eksikse ve diğer on
satır geçtiyse başarılıdır.

## 1.0 sonrası

Donanımda farklı GOP boyutları için ayrı ekran referansları
ve uzun koşuların geçmiş eğimlerini görselleştirme.

## Önerilen LOOP metni

H5 tek komutlu seri kabulü iki x86 derleyicide imzalı QEMU PXE
ile provadan geçti. Dört donanım satırı ve fiziksel 24 saatlik
ölçüm Claude'a devredildi. E1000e yolunda 50 kesintide kaynak
kaybı görülmedi. Süre kapıları yük altındaki ölçümleri ayrıca
bildiriyor ve art arda beş eksik takımı reddediyor.

## Ek seçicide gözlenen ölçüm hataları

- **C78-004** • `make calistir_x86_e1000e_kopma` içinde seri istem
  geldiği anda tek QMP örneği almak, komutun henüz serbest bırakmadığı
  bölgeyi sızıntı sayabiliyor. codegen konuğunda 9. ve 14. turda
  1403280 bayt ilk örnekten sonra kabuk turu bir arttı ve ölçüm
  1337664 bayta döndü. Aynı kabuk turunda ayrı konuk tiklerinden
  iki eşit örnek alınıyor. İlk ve son değerlerin tam eşitliği
  korunuyor. Kalıcı 65616 bayt ekleme hâlâ kırmızı.
- **C78-005** • `make calistir_g6_kabul_prova` iki iş parçacığında
  seri kesintiyi aynı anda canlandırınca süreç genelinde stdout
  değiştirmek biten tabloların görünmesini engelleyebiliyordu.
  JSON ve satır denetimleri geçmişti, günlükte yalnız ara tablo
  vardı. Her prova ara tabloyu kendi belleğine yazıyor. İki son
  tablo da standart çıktıda ayrı ayrı doğrulandı.
