# Dalga 196 · TCP gönderim yolu

**Sonuç** — Paket başına tüm komutlar 32 KiB'de 3,86 kat,
4 MiB'de 5,13 kat azaldı. Aktarım medyanı aynı sırayla 1,935 ms ve
229,049 ms oldu. Bunlar Linux süresinin 10,34 ve 57,02 katı.
H0 / H1.6 için iki kat süre koşulu açık.

Taban izindeki en büyük bekleme her paket sonrası eşzamanlı VirtIO
iadesiydi. Üçlü gönderim ve asenkron iade bu beklemeyi veri yolundan
kaldırdı. Kalan farkı tek başına sağlama veya TCP zamanlayıcısıyla
açıklamak mümkün değil. Uzun aktarımda hâlâ 3 072 veri kesiti
kullanıcı ağına gidiyor. Konak geri döngüsü bu yolu kullanmıyor.
KVM çıkışları, QEMU ve konak zamanlayıcısının ayrı payları bu
deneyde ölçülmedi.

## Deney

Dalın görev commit'i `b6747d83c`. ARM64 tek vCPU, QEMU virt, virtio-net
ve QEMU kullanıcı ağı. Konuk yalnız sanal geçit üzerinden 127.0.0.1'deki
geçici TCP sunucusuna bağlanır. Linux istemcisi aynı sunucu koduna
doğrudan geri döngüyle erişir. Linux konuğu kullanılmadı. Bir yanda
sanal NIC, MMIO ve kullanıcı ağı, diğer yanda konak TCP yığını var.

Önce 17 bir baytlık yankı, ardından 4 KiB yazılarla 32 KiB ve son
uygulama onayı. Uzun ölçüm aynı bağlantıda 128 kez 32 KiB ve tek son
onay kullanır. Sunucu bütün baytları denetler. İlk yankı, açılış, bağlanma
ve kapama sürenin dışında. Dalga 186'dan istemci ve Linux ölçüm kodu
alınıyor. KVM'de sayaç CNTVCT, Linux'ta CLOCK_MONOTONIC_RAW. TCG'de
zaman karşılaştırılmıyor. Araçlar yalnız build içinde geçici ürün oluşturur.

## Veri ve bellek

- Önceki yol kullanıcı tamponu, geçici dizi, halka, çerçeve ve DMA
  arasında veri taşıyordu. Olağan ARM64 ELF VirtIO yazısında tüm kullanıcı
  aralığı için izin denetiminden sonra veri doğrudan 64 KiB TX halkasına
  gider. İki ayrı hizalamada kullanılan tam sözcükler kaynak aralığında
  kalır. Halka sonu iki bitişik parçaya ayrılır.
- Ortak TCP motorunda gönderim sırası, pencere, tıkanıklık denetimi,
  seçenekler ve sayaçlar aynı karar yolundadır. Ayrık yolda TCP başlığı
  önce boş yükün sözde başlığıyla toplanır. Ona yük uzunluğunu ve
  halkadaki verinin bir kez hesaplanan toplamını ekleriz. 64 bit yükleme,
  iki 32 bit birikim ve tek konumda başlayan parça için bayt değişimi
  var. Anlaşılan aygıt özellikleri MAC ve bağlantı durumuyla sınırlıdır.
  Sağlama yardımı istenmez. Tel sonucunu bağımsız pcap okuyucusu sınar.
- ARM64'te tek üretici BSP ve çekirdeğin özdeş eşlenen yığını varsayılır.
  Kullanıcı sayfaları aygıta verilmez. Sekiz tanımlayıcıda başlık ve
  halka parçaları zincirlenir. Başlıklar eski TX alanına sığar. Önce
  zincirler, bariyerden sonra avail, ikinci bariyerden sonra tek bildirim
  yayımlanır. Sıfır pencere yoklaması, yeniden iletim ve kapanış genel
  TCP yolunda kalır. E1000, x86 aygıt sürücüsü ve kabuk yolu değişmedi.
- Aygıtın son iadesine kadar kayda yazma ve kaydı serbest bırakma
  engellenir. Erken ACK halka belleğini yeniden yazma yetkisi vermez.
  Kullanıcı çağrısı engellenirse mevcut kesme ve mutlak vade yoluna gider.
  Kapanan kayıt son iade görüldükten sonra temizlenir. Aygıt hiç iade
  etmezse o kayıt aygıta ayrılmış kalır. Yeniden kullanım veri bozabilir.
  Otuz iki kaydın RX/TX sınırı 4 MiB ve yığın payı 2 MiB korunur.
- Kısa son kesit için önceki kısa yazının bitiş sırası izlenir.
  Tam kesitlerin onayı beklenmez. İkinci kısa yazı kısmi ACK'de bekler.
  Delik kapanışı ve bekleyen acil onay sonraki veriyle ertelenmez.
  ARM kısa yazılarda zaten gecikmeli ACK kullanmıyordu.

## Doğruluk ve kapı

`make -j1 -f Makefile -f tests/drivers/mk/196-ag.mk calistir_ag196`
ana imajı üretir. ARM alt yapımında hazır imaj da kullanılabilir.
Kapı duvar saati oranını dayatmaz. TCG eklentisi aynı imajın ELF
simgelerini okur. Son tek baytlık yankı gönderilmeden hemen önceki
sayaçtan sunucunun son veri baytını aldığı ana kadar fark alır.
Uzun sayımda ilk uygulama yanıtından önce yeniden başlar. Böylece
son uygulama yanıtı sürekli bekletilerek sayım şişmez. Ölçüye önceki
yanıtın alınması ve kısa işte kullanıcı tamponunun doldurulması da
girer. Bunlar saf aktarım süresinin sınırlarıyla birebir örtüşmez.

- Sunucu dizi içeriğini, bağımsız pcap ayrıştırıcısı IPv4 ve TCP
  sağlamalarını, ölçücü de sıra sürekliliğini, 17 yankıyı ve toplam
  boyu doğrular. Kapıda 23–25 veri paketi ve paket başına en çok
  30 000 ağ komutu gerekir. 32 KiB için 1460 baytlık en az 23 kesit,
  4096 baytlık sekiz ayrı yazıda olağan sayı 24'tür.
- 32 soket üç süreçte aynı anda açık tutulur. 33. soketin hata vermesi,
  kapatılanların geri alınması ve tüm deneyin aynı çekirdekte yinelenmesi
  gerekir. Yavaş alıcı testi 64 KiB'yi doldurur, sıfır pencerede
  7 680 ek yazının veri eklemediğini, yeniden açılış ve kayıp sonrası
  yalnız onaylanan aralığın serbest kaldığını denetler.
- Gerçek gönderim işlevleriyle 320 hizalama ve boy birleşimi, iki
  farklı bayt konumu, halka ve 16 bit indeks sarması, tel başlıkları,
  küçük çerçeve dolgusu ve zincir adresleri denetlenir. 181'in
  soket modelinde aygıt iadesinden önce fd yazılabilir olamaz.
  Kapanışın süresi dolsa bile son iade görülmeden iki halka bırakılamaz.
- Bozmalar geçici dizindedir. Derleme hatası veya farklı bir çıkış
  başarı sayılmaz. Altı DMA, üç sahiplik ve yedi TCP bozmasının beklenen
  çıkışları sırasıyla 32, 33, 43, 43, 49, 37 / 46, 52, 53 /
  2, 3, 7, 16, 20, 24, 9. TCP sınaması ayrıca dış modül olarak derlenir.

## Komut sayısı

Aynı TCP işi için imaj başına bir TCG sayımı. Ağ alt toplamı
`av_ag_`, `av_tcp_`, `av_tx_`, `kv_abi_ag`, `av_elf_tcp`, `arm_ag_`,
`vnet_`, `ag_`, `tcp_`, `ip4_`, `eth_` önekli simgelerin toplamı.
Tüm komutlar sütununda simgesiz işler, kullanıcı kodu ve zamanlayıcı
dahil. Ağ alt toplamından bağımsız olan bu ikinci ölçüde de her iki
boyda üç kat eşiği geçildi.

| İş | İmaj | Veri paketi | Tüm komutlar | Tümü/paket | Ağ/paket |
|---|---|---:|---:|---:|---:|
| 32 KiB | Önce | 24 | 2 488 515 | 103 688 | 91 696 |
| 32 KiB | Sonra | 24 | 644 990 | 26 875 | 14 922 |
| 4 MiB | Önce | 3 072 | 285 363 021 | 92 892 | 89 029 |
| 4 MiB | Sonra | 3 072 | 55 597 786 | 18 098 | 13 571 |

Paket başına toplam komut azalması 3,86 ve 5,13 kat. Yalnız ağ
simgelerinde 6,14 ve 6,56 kat. İki imajda da kısa iş 16 × 1460 ve
8 × 1176 bayt, uzun iş 2048 × 1460 ve 1024 × 1176 bayt. Her iki
yöndeki boş ACK'ler paydada yok.

| 32 KiB işinde simge grubu | Birim | Önce | Sonra |
|---|---|---:|---:|
| Sağlama ve 16 bit alan okuma | paket | 28 920 | 4 189 |
| Halkaya ve çerçeveye kopya yardımcıları | paket | 10 992 | 2 094 |
| Aygıta gönderim ve kuyruk | paket | 28 647 | 854 |
| Soket ABI ve av_elf_tcp | 4 KiB yazı | 47 152 | 2 553 |

Bunlar derleme sonrası simge grupları. Örneğin eski kullanıcı kopyası
ABI içinde, eski DMA kopyası gönderim içinde. `ag_be16` başlıklarda da
çalışır. ABI grubunu sekiz başarılı yazıya böldüm. Yeniden girişler ve
alım çağrıları da payda başına maliyete dahildir. Tek tek kaynak
satırlarına süre veya komut atanmıyor.

## Süre

CPU 12'de sırayla önce/sonra, sonraki çiftte sonra/önce. Her çiftte
Linux istemcisi de aynı CPU'da bir kez koştu. 11 çiftin medyanları
milisaniye cinsinden. Oranlar ayrı medyanlardan hesaplandı.

| İş | Önce | Sonra | Linux | Önce / sonra | Sonra / Linux |
|---|---:|---:|---:|---:|---:|
| Tek baytlık yankı | 0,799 | 0,515 | 0,873 | 1,55 | 0,59 |
| 32 KiB | 3,683 | 1,935 | 0,187 | 1,90 | 10,34 |
| 4 MiB | 627,870 | 229,049 | 4,017 | 2,74 | 57,02 |

İki aktarımda da Linux süresinin iki katına inilemedi. Bu makinede
yük geniş bir aralıkta değişti. Örneğin 32 KiB için yeni imajda
0,507–14,238 ms, Linux'ta 0,074–1,940 ms görüldü. 4 MiB'de yeni
imajın en kısa süresi 97,591 ms, Linux'un en uzunu 9,122 ms idi.
Daha fazla örnekle 4 MiB farkının ortadan kalkacağı varsayılamaz.

Özgün `tests/hizos186/olc.py` ayrıca beş çiftte, aynı işlemcide ve
diğer 186 işleriyle birlikte koşturuldu. Bu ayrı deneyin 32 KiB
medyanları 5,920 / 5,213 / 0,082 ms, tek baytlık yankısı
0,554 / 0,263 / 0,020 ms. Özgün araçta da aktarım süresi hedefi
geçilmedi. Özellikle yankının Linux'a oranı yön değiştirdi.
Bu nedenle yankı üstünlüğü veya sabit bir hızlanma vaat edilemez.
186'nın kendi işinde 4 MiB olmadığı için uzun ölçüm yukarıdaki ek
deneyden gelir.

## Tekrarlama

Taban imajıyla birlikte aynı derlemenin ELF, birleşik kaynak ve
`drivers/ag/tcp.kem` kopyası `build/ilk196/` altında saklanır.
Birleşik kaynak TCP modülüne dosya adıyla başvurduğundan eski iz
derlemesinde bu bağımlılık da deney dizinindeki kopyaya yönlendirilir. Bunlar yerel derleme ürünleridir.
Kısa ve uzun komut sayımı her iki imajda da çalıştırılır. CPU numarası
izin verilen kümeden seçilir. Bütün komutlar depo kökünde çalışır.

```bash
git show b6747d83c:drivers/ag/tcp.kem >build/ilk196/tcp.kem
function ag196_olc {
    python3 -Bu -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu \
        tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex \
        tests/hizos186 -- tests/ag196/olcum.py "$@"
}
ag196_olc --taban build/ilk196/kem_os.img --cpu 12 --tekrar 11
for imaj in build/ilk196/kem_os.img build/kem_os.img
do
    ag196_olc --say --imaj "$imaj"
    ag196_olc --say --uzun --imaj "$imaj"
done
ag196_olc --cpu 12 --iz --imaj build/ilk196/kem_os.img >build/once196.log
ag196_olc --cpu 12 --iz >build/sonra196.log
python3 -B tests/ag196/cizelge.py build/once196.log build/sonra196.log
ag196_olc --cpu 12 --iz --geciktir
```

## Paket zamanları ve bekleme

[48 veri kesitinin çizelgesi](codex196_zaman.tsv) her imajdan bir
ayrı izdir. CNTVCT iki izde de 1 GHz. Zamanlar ilk 4096 baytlık
yazının çekirdeğe girişinden itibaren ns cinsindendir. Damgalar
yalnız deney imajında tutulur, bitince QMP ile okunur.

| Gözlem | Önce | Sonra |
|---|---:|---:|
| İlk yazıdan son uygulama yanıtının okunmasına | 7 568 128 | 642 576 |
| Eşzamanlı TX bildiriminden iade gözlemine | 6 546 864 | 8 512 |
| Asenkron TX bildiriminden iade gözlemine | 0 | 453 216 |
| WFI içinde | 0 | 57 248 |
| RX tanımlayıcısından TCP işlemi sonuna, tüm alımlar | 522 944 | 64 368 |
| Eşzamanlı TX ve WFI dışı | 1 021 264 | 576 816 |

Tabanda 24 gönderim ve son boş ACK için 25 kez aygıt bekleniyor.
Bu aralıklar toplamın %86,5'i. Her yazıda iki tam kesitten sonra
uçuşta 2920 bayt kalıyor. Üçüncü, 1176 baytlık kesit ilk ikisinin
birikimli ACK'sini bekliyor. Bu sekiz duraktan o ACK'nin işlenmesine
kadar toplam 373 728 ns geçti. Buna RX işlemesi dahil. İlan edilen
pencere 65 535 bayt kaldı. Pencere dolması, 25 ms gecikmeli ACK
vadesi ya da periyodik tık bekleme izi yok.

Yeni yolda sekiz kez üçlü grup, sonra bir boş ACK var. İlk 24
paketin bildirimleri eşzamanlı iade beklemez. Gönderimden iade
gözlemine geçen süre RX, diğer işler ve uykuyla örtüşebilir.
Sekiz yazı için 11, son okuma için üç giriş görüldü. Aygıt doluysa
çağrı bekleyenler yoluna döner. Yeni yolda WFI payı %8,9.
547 744'te uyudu, 604 992'de vade dolmadan uyandı. WFI ve eşzamanlı
TX dışında kalan süre çekirdek işlemi, konuk geçişleri, QEMU
ve konak zamanlamasını içerir. Konuk sayacı yalnız CPU'da geçirilen
süreyi ayıramaz. Sabit aralıklı yeni bir yoklama yok.

Çizelgede hazır sütunu TCP sıra seçimi, bildir sütunu MMIO yazısının
hemen öncesi, iade sütunu kuyruğun dönüşünün ilk gözlemidir.
RX, işle ve ACK ilk kapsayıcı onayın tanımlayıcı, TCP giriş ve
çıkış zamanlarıdır. Kesme ve uyan sütunları bildirimden ACK'ye kadar
ilk gözlenen VirtIO kesme durumu ve WFI dönüşünü verir. Çizgi o
aralıkta gözlem olmadığını gösterir. Paylaşılan seviye kesmesinde
her pakete ayrı bir fiziksel kenar atanamaz. Son veri ACK'sinden
sonraki 522 384 kesme gözlemi ve yukarıdaki WFI son uygulama
yanıtının beklenmesine aittir. Bunlar veri satırına yazılmaz.

Olumlu ölçüm kontrolünde son uygulama yanıtı 40 ms tutuldu.
12 WFI toplam 51 445 024 ns sürdü. Altı dönüşte programlanan sınır
geçilmişti. Bu, zamanlayıcının tek uyanma nedeni olduğunu göstermez.
Bu koşum karşılaştırmalara girmedi.
