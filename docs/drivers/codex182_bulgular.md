# Dalga 182 · takım ölçümü

`python3 -B tools/kapi/takim182.py ~/kemgu_benim/takim/ham.txt` ile okunan tarihsel döküm 1.518 satır. İlk başlangıçtan son bitişe 3.681,60 saniye, satırların toplamı 14.597,00 saniye. HTTP111 ile oturum104 rc=1. Süreleri hesaba dahil ettim. Alt make de satır yazabildiğinden bu toplamda iç içe geçen süreler var.

## Ölçüm yöntemi

Sıralama tek tarifin duvar süresine göre. Örneğin sürüm143 iki satırda 28,33 ve 175,02 saniye sürüyor. Her kapıyı bir kez seçmek için sıralamada 175,02 kullanılıyor. Yerelde ARM64 üzerinde GNU time ile duvar, kullanıcı, sistem ve en yüksek RSS ölçülüyor. Çok satırlı tarifte süreler toplanıyor ve en büyük RSS alınıyor. RSS tek bir sürecin gördüğü en yüksek değeri gösteriyor. Konuk bellek bütçesi ayrıca hesaplanıyor.

## İlk 40 kapı

Ölçümler 29 Aralık 2026'da paylaşımlı ARM64 konakta yapıldı. ARM konukları kapının belirlediği KVM veya TCG kipinde, x86 konukları TCG'de koştu. Bu dalga aynı anda en çok iki konuk çalıştırdı. Uzun tarifler iki ayrı tek işlik sırada yürüdü. Her tarife ait süre ve bellek ayrı ölçüldü. Konak yükü ve önbellekler değişti. Döküm ile yerel süre arasındaki farkı hızlanma olarak kullanmıyorum. Kullanıcı ve sistem süreleri ilk örneğe ait.

Tek başına bir kapıyı yeniden ölçmek için aşağıdaki komutta hedef adını değiştirin. Sürücü alt hedeflerine ayrıca `-f Makefile -f tests/drivers/Makefile.drivers` verin.

```bash
/usr/bin/time -q -f '%e %U %S %M %x' make -j1 calistir_dizi_sinir_test
```

Toplu ölçümde geçici bir make parçası `SHELL` ile `.SHELLFLAGS = $@ -c` ayarladı. Kabuk baştaki hedefi ayırıp yukarıdaki biçimde GNU time üzerinden `/bin/bash -c` çalıştırdı. Böylece ortak önkoşullar kendi adları altında kaldı. Yıldızlı satırda bütün make çağrısı ölçüldü. Diskte ramdisk önkoşulu da buna dahil. Yalnız bu ölçümde güç kesintisi havuzu üç işçiden bire indirildi. Tohum 23015 ve 21 kesinti korundu.

Döküm sütunundaki süre tarihsel en uzun tariftir. Diğer süreler yerel saniye, RSS KiB. **İlk** yerel örneği, **son** aynı hedefin ayrı doğrulamasını gösterir. Tek ölçüm olan yerlerde ikinci sayı üretmedim. Ortak bekleme yardımcısı ve testler ölçüm boyunca farklı aşamalardaydı. Tüm satırlar için aynı revizyonda iki tam koşum yapılmadı.

Sınıf için kullanıcı ve sistem sürelerinin toplamını duvar süresine böldüm. %70 ve üzerinde CPU, %50 altında bekleme baskın. Arası karışık. Bu oran tek başına beklemenin nedenini söylemez. Tariften doğrulanan temiz yapım, imaj veya yinelenen derleme varsa ayrıca gösterdim. Yüzde 100'ü aşanlar alt süreçleri eşzamanlı çalıştırdı.

| Kapı | Döküm | İlk | Kullanıcı | Sistem | RSS | Baskın yük | Son |
|---|---:|---:|---:|---:|---:|---|---:|
| `kurulum_komutlari` ★ | 624,28 | 585,22 | 550,56 | 11,54 | 1641688 | CPU + kurma %96,0 | — |
| `calistir_x86_surucu_seri` | 455,81 | 625,34 rc=2 | 485,10 | 54,25 | 573520 | CPU + kurma %86,2 | 604,14 |
| `calistir_kem_os_arm_ag` | 342,17 | 408,11 | 202,55 | 50,97 | 862252 | karışık %62,1 | — |
| `calistir_bm_x86_boru` | 296,66 | 447,36 | 307,19 | 30,48 | 862628 | CPU %75,5 | — |
| `calistir_surucu_konak` | 223,01 | 231,45 rc=2 | 138,96 | 37,86 | 221540 | CPU %76,4 | 250,65 |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | 222,00 | 251,61 | 96,99 | 17,70 | 363940 | bekleme %45,6 | — |
| `calistir_arm_surucu_ssh` | 184,46 | 142,29 | 111,40 | 9,10 | 599184 | CPU %84,7 | — |
| `calistir_bm_x86_tftp_teshis` | 178,81 | 186,63 | 21,20 | 4,82 | 298804 | bekleme %13,9 | — |
| `calistir_x86_surucu_kabuk` | 177,76 | 165,58 | 133,89 | 12,65 | 573016 | CPU + kurma %88,5 | — |
| `calistir_surum143` ★ | 175,02 | 150,52 | 127,59 | 11,27 | 573632 | CPU + kurma %92,3 | — |
| `calistir_bm_x86_kabuk_tahliye` | 168,89 | 177,86 | 91,64 | 23,63 | 337376 | karışık %64,8 | — |
| `calistir_dizi_sinir_test` ★ | 154,50 | 134,10 | 3,21 | 2,40 | 98348 | bekleme %4,2 | 8,39 |
| `calistir_gunluk_masa127` | 149,79 | 132,21 | 97,20 | 23,02 | 451712 | CPU %90,9 | — |
| `kesinti93` | 142,44 | 36,11 | 27,37 | 2,88 | 296328 | CPU %83,8 | — |
| `calistir_kem_os_pc_matris_mbr` | 137,06 | 190,07 | 109,15 | 22,01 | 293868 | karışık %69,0 | — |
| `calistir_bm_x86_disk` ★ | 135,06 | 513,23 | 333,52 | 43,43 | 466748 | CPU %73,4 | — |
| `calistir_ortak_kur` | 126,72 | 115,61 | 95,25 | 5,83 | 425816 | CPU + kurma %87,4 | — |
| `calistir_bm_x86_kabuk14_1` ★ | 126,63 | 155,24 | 68,79 | 20,12 | 316012 | karışık %57,3 | — |
| `calistir_bm_x86_tcp_kayip` | 126,37 | 120,88 | 11,93 | 2,45 | 288300 | bekleme %11,9 | — |
| `calistir_kem_os_pc_matris_gpt` | 124,81 | 178,78 | 109,84 | 23,83 | 294272 | CPU %74,8 | — |
| `calistir_bm_x86_uefi_kabuk` | 123,05 | 195,82 | 117,10 | 19,62 | 303928 | karışık %69,8 | — |
| `calistir_bm_x86_surec` | 121,91 | 156,72 | 80,46 | 18,07 | 428732 | karışık %62,9 | — |
| `calistir_bm_arm_es101` | 119,56 | 83,61 | 76,70 | 7,57 | 159456 | CPU %100,8 | — |
| `calistir_asan_denetim` ★ | 115,07 | 96,44 | 70,21 | 14,52 | 117624 | CPU %87,9 | — |
| `calistir_bm_x86_kabuk` | 112,12 | 105,74 | 88,81 | 9,42 | 333672 | CPU %92,9 | — |
| `calistir_bellek_bitti` ★ | 111,62 | 133,34 | 13,94 | 3,14 | 2098752 | bekleme %12,8 | 30,70 |
| `calistir_bm_x86_apic` | 111,36 | 162,08 | 59,73 | 4,70 | 170796 | bekleme %39,8 | — |
| `calistir_bm_x86_cok_surec_arka` | 110,67 | 156,41 | 103,16 | 16,66 | 362256 | CPU %76,6 | — |
| `calistir_bm_x86_belge15` | 110,37 | 134,06 | 67,59 | 17,80 | 296668 | karışık %63,7 | — |
| `calistir_x86_e1000e_kopma` | 107,16 | 110,35 | 99,74 | 2,41 | 297456 | CPU %92,6 | — |
| `calistir_bm_x86_ag_iki` ★ | 106,13 | 166,83 | 146,08 | 12,34 | 573716 | CPU %95,0 | — |
| `calistir_tampon144` ★ | 105,50 | 77,43 | 61,00 | 7,60 | 572492 | CPU + kurma %88,6 | — |
| `calistir_x86_akicilik89` | 104,24 | 103,70 | 34,52 | 2,99 | 424288 | bekleme %36,2 | — |
| `calistir_esdeger` ★ | 103,73 | 109,22 | 165,24 | 128,60 | 209188 | CPU %269,0 | — |
| `calistir_bm_x86_klavye16` | 99,30 | 232,74 | 168,31 | 11,52 | 302320 | CPU %77,3 | — |
| `calistir_bm_x86_ag_saglamlik_aktarim` | 97,50 | 107,33 | 74,46 | 3,30 | 336692 | CPU %72,4 | — |
| `calistir_bm_x86_http` | 96,92 | 147,14 | 60,58 | 10,92 | 325776 | bekleme %48,6 | — |
| `calistir_cekirdek_onbellek` ★ | 94,55 | 77,20 | 62,20 | 3,72 | 218092 | CPU + kurma %85,4 | — |
| `calistir_arm_kabuk_tahliye` | 93,78 | 85,69 | 60,75 | 2,46 | 559944 | CPU %73,8 | — |
| `calistir_bm_x86_ps2_irq` | 91,14 | 251,89 | 134,76 | 20,79 | 305176 | karışık %61,8 | — |

Kabuk14 için ilk ölçümde iki konuklu bölümün diğer sırayla çakışmaması için bekledim. Tabloda beş turu tek işçiyle baştan ölçtüğüm kesintisiz örnek yer alıyor.

Son doğrulamalar tam make çağrılarının süreleridir. İlk seri ölçümü ve konak ölçümü rc=2 ile bitti. Seri kapıda 135'in iki çizim şablonu dokuz argümanlı işlevin hasar durumunu geçirmiyordu. 131'de 173'ün gerçek tarifi kullanıcı kitaplığını eklerken ABI kâhini eklemiyordu. Şablonlara `&h` ve kâhine eksik birleşim eklendi. İki kapı da yeniden geçti. Başarısız örnekler hız karşılaştırması için geçerli değil. T010 ve T002 doğru tanılardı. Derleyici kusuru saptanmadı.

## Aynı koşulları koruyan değişiklikler

- **Dizi ve bellek**. Linux döküm yardımcısı boru üzerinden çağrıldığında sıfır baytlık core sınırı bile yardımcıyı çalıştırıyordu. Sadece sınama alt sürecinde, destek varsa `prlimit --core=1:1` kullanılıyor. Sinyal, panik metni, bellek sınırları, tahliye kipleri ve sağlam çıktılar korunuyor. Dinleyicinin kapısı en çok 10 saniyede borudan geliyor. 68 dizi vakası, satır içi 96 ve 108 denetimi ile bellek kapısındaki 87 koşu geçti. Panik programının yerine başarılı işlem koymak her iki kopyayı da düşürdü.
- **Bekleme**. Linux'ta değişen dosya ile çocuk süreç çıkışı aynı poll çağrısını uyandırabiliyor. Dosya yoksa QMP gözleminin aralığı korunuyor. pidfd açılamazsa eski yoklama çalışıyor. Son çıkıştan önce yazılmış UART metni yine okunuyor. Kabul kararını beklenen veri belirliyor. Sessiz çıkış kodu 17, son veri ve iki ardışık UART bildirimi sınandı.
- **Ortak ARM üretimi**. Kök yapımda seri ve kabuk şemsiyeleri `calistir_kem_os_arm` doğrulamasını bekliyor. Alt make çağrılarında mevcut D84 yolu üç dolu ürünü denetliyor. ELF, disk ve birleşik kaynak üst yapımda hazır. Bağımsız alt yapım eski üretim yolunu kullanabiliyor. Sahte yapımda tek üretim, iki okuma ve yanlış D84 değeriyle hata doğrulandı.
- **Seri QMP**. Aygıt testi ile masaüstü denemeleri bağımsız. Sürüm kurtarma, prova ve editör ayrı geçici dizinlerde. İki arşivin eşliğini sınayan prova kendi içinde sıralı. Masa141'de ARM tuş, x86 PS/2 ile USB, masa ve ekran dört bağımsız tarif. Eski komutlar, tuş sayıları, görüntü ve ortam seçimleri korunuyor. PS/2 ve USB aynı kâhinde. Silinen parça kapsam testini düşürdü. Çizim kapıları 36 sahne, 144 kare ve 68 piksel bozmasını sınadı.
- **Kurulum**. Kullanıcı kılavuzundaki temiz klon aynı çalışma dizini ve boş ev diziniyle deneniyor. İlk derleme sonraki 42 ve 21 çıktılarını, LSP'yi ve imajları besliyor. Aynı ilk.kem ve çıktı yolları sırayla yeniden yazılıyor. İmajlar oluşmadan sanal PXE ve masaüstü açılamıyor. Kılavuzun tek oturuma bağlı 79 ve 178 komutu, ARM örnekleri, iki masaüstü ve kapanış sıralı kaldı. Yönetici ayrıcalığı gerektiren iki adım ve fiziksel USB adımı önceki gibi yürütülmedi.

### İki işli doğrulama

Ölçüm kabuğuyla `make -j2 calistir_x86_surucu_seri calistir_x86_surucu_kabuk` birlikte geçti. Üst ARM yapımı dahil 357,85 sn duvar, 458,20 sn kullanıcı ve 69,10 sn sistem süresi. RSS 573.928 KiB. Zaman günlüğündeki 259 satırın tümü rc=0. ARM için bir LLVM üretimi, 191 kök tarif satırı ve iki alt ürün kontrolü var. Kabuk tarifinin 78,79 saniyesi seri tarifle tamamen örtüştü.

Kayıtlar `build/182/sonra/seri.tsv` ve `build/182/ikili/ikili.tsv` altında. Aynı seri iş kümesinin iki başarılı çalışmasında, üst ARM üretimi hariç, tarif süresi tek işte 604,06 sn, iki işte 319,11 sn. İki koşumda da iki sürüm, dört masa ve bir aygıt parçası tamamlandı. Konak yükü ve derleme önbelleği değiştiği için %47,2'lik farkın tümünü paralelliğe bağlamıyorum. 135 ve 139 şablon onarımları iki başarılı ölçümde de vardı.

## Yük altında dört kapı

| Kapı | Döküm sn (rc) | Yerel ilk sn | Yerel son sn | Kullanıcı | Sistem | RSS KiB |
|---|---:|---:|---:|---:|---:|---:|
| `calistir_arm_http111` | 2,07 (1) | 9,47 | 13,48 | 0,88 | 0,31 | 156104 |
| `calistir_arm_oturum104` | 72,88 (1) | 35,06 | 20,02 | 9,24 | 6,40 | 317376 |
| `calistir_arm_smp` | 11,98 (0) | 18,92 | 18,93 | 17,02 | 1,96 | 165504 |
| `calistir_bm_x86_acilis_suresi` | 23,02 (0) | 145,84 | 68,49 | 48,18 | 5,31 | 296144 |

Son üç kaynak sütunu son koşuma ait. ARM için ilk örnekler değişiklikten önce, x86 için iki örnek de değişiklikten sonra alındı. ARM'de hazır ürün kullandım. x86 açılışının son ölçümünde kesinti93 önkoşulu 35,62 sn, açılış tarifi 32,53 sn sürdü. Beş açılışta konak/konuk medyanları ilkinde 460,8/395,4, sonuncuda 424,6/369,8 ms. İkisinde de çekişme 3 ve karar `OLCULEMEDI`. İşlevsel kontroller rc=0. Sessiz süre kabulü gösterilemedi.

Son HTTP dosyasında 152 bağlantı, 2.214 kesit, sıfır yineleme var. Oturumda EL0 dönüşü ve FAT içerikleri geçti. SMP'de iki TCG GIC kipi ve bir KVM kipi toplam 12 yapılandırmada geçti.

- HTTP111 aynı gövdeyi, durum kodunu, SYN ile ayrılan bağlantıları, veri ve FIN tekrarlarını denetliyor. 120 tekil, beş kez altılı istek ve son iki bağlantı korunuyor. Kâhin QEMU'nun henüz bitirmediği PCAP kaydını vCPU saatiyle bekliyor. Tam kayıttaki uyuşmazlıkta isteği yeniden göndermiyor. Süreç normal kapandıktan sonra son kesitler de doğrulanıyor. Eksik son kayıt ve çift SYN reddedildi.
- Oturum104'te tuşa bağlı 20 ms bekleme kalktı. Bir sonraki tuşa basma ve bırakma dizisi öncesi Virtio halkasında 64 tanıtıcının geri verildiği, yazan ve okuyan sayacın eşit olduğu, kayıp olmadığı doğrulanıyor. 16 bit sarma, bekleyen veri ve kayıp örnekleri sınandı. Pencere, dosya, UTF-8 içerik, dönüş kodu ve boş bellek kontrolleri duruyor. Süreli pencere dayanıklılığı aralığı korunuyor.
- ARM SMP'de açılış ve örnek beklemesi çalışan vCPU saatini kullanıyor. GICv2/v3, 1/2/4/8 CPU, DTB, QMP, seri çıktı, yığın, CPU_ON ve her CPU'da en az 50 PPI hâlâ denetleniyor. Hız bandı 75–125 Hz. 74 ve 126 reddedildi. Konak hızı tanı için, konuk zamanı CNTV'den geliyor.
- x86 UART bildirimiyle EFI devrini ve tek kabuk işaretini izliyor. Yedi TSC aşaması ile artış şartı, beş açılış, konak ve konuk medyanlarında sıkı 650 ms sınırı korunuyor. Her medyanda eşitlik ayrı ayrı kırmızı. Çekişme sayımı, ölçülemeyen tur kaydı ve karar kuralı aynı. TCG saati konak yükünden tamamen bağımsız değil.

ARM sabotaj104, SMP kilit ve açılış karar sınamaları da geçti. Dört kopyada kesit benzersizliğini, klavye tüketimini, PPI alt sınırını ve konuk medyanını ayrı ayrı bozdum. Dört birim testi de rc=1 verdi. Döküm geçmişte HTTP ve oturumun hata verdiğini gösteriyor, hata izini içermiyor. Bu iki arıza yerel ilk çalıştırmada üremedi. Deneyler belirli yarışları ve çekişme yollarını kapsıyor. Tarihsel hatanın bire bir tekrarını göstermiyor.

## İş ve bellek kabulü

Ölçümlü Linux koşucusu yerel geçmiş medyanını tercih ediyor. Yoksa `test/olcum/agirlik182.tsv` ilk süreyi sağlıyor. Derleyici, altın sonuç ve disk önceliği korunarak uzun bağımlılık zincirleri öne alınıyor. 308 farklı kök önkoşul sıralama öncesi ve sonrası aynı.

Aynı havuzda en çok 12 CPU payı var. Bekleyen işler genellikle bir, hesap yoğun işler iki, çok işçili tarifler üç pay alıyor. Dört hassas kapı ayrı ayrı 12 pay istiyor. Başka bir ölçümlü tarif çalışırken kabul edilmiyorlar. Bu dış süreçleri ya da başka kullanıcıları durdurmuyor. Seri şemsiyede çocuklar bağımsız kabul ediliyor. Diğer alt yapımlar üstteki rezervasyonu devralıyor. Dosya kilidi miras alan son süreç kapandığında düşüyor.

Bellek üst sınırı 16.384 MiB ile o anda kullanılabilir belleğin küçüğü. 2.048 MiB konak için ayrıldı. Çalışan her iş 1.024 MiB, kendi konuk bütçesi ve varsa ek payını aynı kilit altında tutuyor. Dört matriste tek derleyici turları sıralı. PC21'e bir 6 GiB, GPT, MBR ve NIC'e birer 4 GiB konuk ayrılıyor. İki derleyicili koşucu için kayıtlı tavanlar ve aynı anda iki konuklu ağ deneyi değişmedi. Yeni test sıralı kabuk turunu ve QEMU çağrısını da denetliyor. Bu hesap başlatılacak iş sayısını sınırlıyor. İşletim sisteminin fiziksel bellek ayarları değişmiyor.

## Benzetim

```bash
python3 -B tools/kapi/takim182.py ~/kemgu_benim/takim/ham.txt --benzet
```

Model, sabit tabandaki 1.518 döküm satırını ve bu dalın GNU make bağımlılıklarını okuyor. Salt okunur tarif sorgusu boş hedefle çalışıyor. Hiçbir takım başlatılmıyor. Aynı isimdeki komutlar toplanıyor. Alt make süreleri şemsiye ile iki kez toplanmıyor. Seri şemsiyenin yerini 15 parça ve sıfır saniyelik bitiş düğümü aldı. Önceki sürüm143 ve masa141 satırları başlangıç sırasına göre iki ve dört parçaya eşlendi. Eski dökümdeki 576 ARM tarif satırı üç adet 192 satırlık üretimden geldi. Süreleri çakıştığı ve işlem kimliği bulunmadığı için tek üretimin maliyetini ortalamayla hesapladım. Kabuk üst tarifinin içinde kalan eski kurulum yükünü ayrıca düşmedim.

Dökümde yer almayan iki seri parça için yerel ölçüm eklendi. Yeni kök ve önkoşullarda PC21 için koşucunun 69,136 sn ilk değeri, ARM masa eşliği, 170, 174, 175 ve yeni hızlı kapı için yerel süreler kullanıldı. Toplam 368 iş ve 13.126,02 sn. Önceden derlenmiş, süre kaydı olmayan dosyaların soğuk kurulum maliyeti yok. İki başarısız tarihsel kaydın kendi süreleri korundu. Dizi ve bellek paniği hızlanmalarını başka makineye yansıtmadım.

Sıra puanı, saniye × (1 + iş sayısı × en büyük kaynak oranı). Oranlar CPU payı / 12 ve MiB / 14.336. Uzun iş ve yüksek kaynak talebi birlikte öne çıkıyor. Diğer işleri durduracak dört kapı son grupta. Açılışın uzun kesinti93 önkoşulu önceden sıraya giriyor. Olay hesabı, aynı anda biten işlerin paylarını birlikte bırakıyor.

| İş sayısı | Uygun iş öne geçebilirse | Kota bekleyen kabuk yuva tutarsa |
|---:|---:|---:|
| 4 | 56,11 dk | 56,23 dk |
| 6 | 38,05 dk | 39,73 dk |
| 8 | 33,69 dk | 34,81 dk |

Sekiz işte iki tahmin de 35 dakikanın altında. İkinci senaryoda yalnızca 11,35 saniye pay var. Karışık yüklü üç x86 tarifini de tek paya indiren denemede aynı senaryo 35,84 dakikaya çıktı. Sıra ve kaynak tahminleri sonucu değiştirebiliyor. Bunlar iki kuyruk varsayımı. GNU make'in gerçek tarama sırası, iç iş sunucusu, kilit uyandırma gecikmeleri, önbellek, makine yükü ve yeniden ölçüm maliyetleri bire bir modellenmedi. 16 GiB'nin tamamı başlangıçta kullanılabilir varsayıldı. Daha az bellekle kabul sıkılaşır. Hedefte doğrulama entegrasyona kaldı.
