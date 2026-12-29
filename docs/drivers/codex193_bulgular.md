# Dosya önbelleği ölçümleri

## Hangi okuma hızlandı?

ARM64 EL0 FAT32 yolunda 4 KiB, 1 MiB ve 16 adlık dizin tekrarlarında
QMP sıfır disk isteği saydı. İlk turu içeren dizin ortalaması ile tüm
turları sıcak olan dizinin süresi farklıdır. Aşağıdaki iki deneyde bu
ayrım korunuyor.

## Dalga 186 ile aynı ölçüm

KEMGU tabanı e9a4b9bc6 ile aynı kaynakları içeren 52d851d77 imajı.
Sonraki imaj 47ec15fe3. Konuk ARM64 virt, 128 MiB, tek vCPU, KVM,
GICv3. Konak Linux 7.0.0-1028-nvidia. İstemci ve vCPU işlemci 12'ye
sabitlendi. Aynı dosyalar, aynı doğrulama, aynı yerel TCP sunucusu.
Her çiftte sıra değişti. İlk istem QEMU başlatmadan kabuğa kadardır.
Uygulama başlatma satırı sekiz küçük çocuk süreci başlatıp bekler.

Her sütun iş başına ns cinsinden ortanca. Oran son iki sistemin
sürelerini karşılaştırır. İlk okumada KEMGU veya Linux dosyası için
fsync ve POSIX_FADV_DONTNEED kullanıldı. Bu istek donanımın da soğuk
olduğunu kanıtlamaz. Okuma saati açmadan sonra başlar. Hedef sayfalar
önceden dokunulmuştur. Her bayt saat durduktan sonra doğrulanır.

### 31 çift, 30 Aralık 2026

| İş | Linux | KEMGU önce | KEMGU sonra | Sonra / Linux |
|---|---:|---:|---:|---:|
| PID | 108,7 | 53,1 | 53,0 | 0,49 |
| 128 sayfada ilk temas | 2 627,2 | 4 622,0 | 4 626,2 | 1,76 |
| Süreç başlatma | 510 888 | 802 612 | 941 598 | 1,84 |
| Süreç geçişi tahmini | 2 211,1 | 7 298,1 | 7 390,8 | 3,34 |
| Boru turu | 4 422,2 | 14 596,2 | 14 781,5 | 3,34 |
| Boru aktarımı | 277 200 | 572 512 | 571 408 | 2,06 |
| 4 KiB ilk | 256 144 | 766 816 | 352 448 | 1,38 |
| 4 KiB tekrar | 784 | 380 160 | 656 | 0,84 |
| 1 MiB ilk | 1 721 184 | 50 101 696 | 49 674 800 | 28,86 |
| 1 MiB tekrar | 144 576 | 28 581 696 | 86 368 | 0,60 |
| Dizin, ilk tur dahil | 12 220 | 736 986 | 129 696 | 10,61 |
| Oluştur ve sil | 24 632 | 12 620 556 | 19 223 436 | 780,43 |
| Üst dizini eşitleyerek | 6 738 664 | 12 620 556 | 19 223 436 | 2,85 |
| TCP turu | 331 196 | 900 531 | 994 491 | 3,00 |
| TCP aktarımı | 105 520 | 7 572 176 | 7 909 840 | 74,96 |

İlk istem 169,17 ms'den 144,41 ms'ye indi. Uygulama başlatma bu seride
%17 uzadı. Oluşturup silme de uzadı. Yazım sırası değişmedi. Linux
normal silmede kalıcılığı beklemediği için ek karşılaştırmada üst dizin
eşitleniyor. Çiftlerin kendi içindeki son/ilk oranlarının ortancası
soğuk 4 KiB için 0,922, soğuk 1 MiB için 0,992. Sırasıyla 17 ve 16
çiftte son imaj daha hızlıydı. İki sıcak okuma 31 çiftin tümünde hızlandı.

İlk dokuz çiftlik ayrı koşuda ilk istem 166,95 → 172,78 ms, süreç
936 844 → 931 626 ns, ilk 4 KiB 240 736 → 244 912 ns ve ilk 1 MiB
39,25 → 41,53 ms idi. Sıcak oranlar 0,78 ve 0,51, ilk tur dahil dizin
5,31 çıktı. Paylaşımlı konakta soğuk okumanın hiç gerilemeyeceği veya
uygulamanın her durumda yavaşladığı bu ölçümlerle söylenemez.

### Sıcak dizini ayırma

Özgün araçta sekiz dizin turunun ilki soğuk. Ek deney aynı kaynakların
geçici kopyalarında her iki tarafta dokuzuncu turu ekler, ilk tur
tamamlanınca saati yeniden başlatır. Aynı sekiz açma, 16 adı sayma,
EOF ve kapama kalır. Dokuz çiftin ortancası Linux 5 612 ns, önce
747 386 ns, sonra 8 670 ns. Sıcak dizin 1,54 kat ile üç kat hedefinde.
Özgün karışık ölçüm üç kat hedefinin dışında kaldı.

## Komut ve istek sayımı

Tek vCPU TCG, Dalga 186 ELF'si, açılış sonrası kabuk komutu boyunca
sayım. Disk satırı iki dosyanın ilk ve ikinci okumasını, dizin satırı
dört oluşturma ve silmeyi de içerir. Komut sayıları zamanlayıcı ve
bekleme döngülerini içerir. Her iki çalışmada ilk CPU işi de koşturuldu.

| İş | Komut önce | Komut sonra | Okuma önce → sonra | Bayt önce → sonra |
|---|---:|---:|---:|---:|
| CPU | 15 545 566 | 15 617 994 | 12 → 12 | 110 592 → 110 592 |
| Disk | 103 653 503 | 50 174 088 | 165 → 92 | 2 202 112 → 1 116 672 |
| Dizin ve yazım | 13 502 599 | 7 408 809 | 59 → 59 | 51 712 → 51 712 |

İki imajda da 40 yazma, 24 flush. Dalga 186'nın kapısı en az iki
dosya boyu fiziksel okuma şartı koyar. Birleşik alt yapım bu kapıyı
geçici bir imaj kopyasında havuz kapalı çalıştırır. Üretim imajı açık
kalır. Açık ölçümler yukarıdaki ayrı araçtan ve aşağıdaki kapıdan gelir.

### Yalnız istek penceresi

ELF başlatma hariç. UART hazır işaretinden sonra QMP d0 farkı ve TCG
komutları. Verinin her baytını sınayan döngü de komut toplamında.
Ayrı PID'ler arasında, tek vCPU, ikinci 1 MiB baskı dosyası da diskte.

| İş | İlk komut | Tekrar komut | İlk okuma | Tekrar | Tekrarda isabet |
|---|---:|---:|---:|---:|---:|
| 4 KiB | 634 732 | 201 671 | 3 | 0 | 1 |
| 1 MiB | 42 179 274 | 12 231 557 | 88 | 0 | 256 |
| Dizin | 631 054 | 196 248 | 3 | 0 | 1 |

Kapalı durumda tekrarlar 1, 73, 0 okuma yaptı. Eski sektör katmanı
küçük dizini de tutabiliyor. Açık durumda iki vCPU'da ardışık PID'ler
farklı işlemcilerde çalıştı. Her iki koşuda 803 sayfa isabeti ve 460
yer değiştirme ölçüldü. Yazma hatası blkdebug ile üretildi. QMP bir
başarısız yazma saydı, bağımsız FAT okuyucusu eski A baytını doğruladı.

## Kapsam ve sınırlar

* Ortak havuz x86_64 QEMU'da 11 kural bozulduğunda kırmızıya döndü.
  x86_64 üretim dosya vekili kapsam dışındaki
  `test/ornekler/kem_os_x86_vfs_ortak.kem` içinde. Sisteme bağlantı
  ARM64 FAT32 için yapıldı. ext2 ve ISO özgün okuyucuda.
* ARM64'te nesil değişiminde adları düşürmeyi kaldıran geçici imaj
  yoktan oluşturma, yazma, kısaltma, taşıma, silme, yeniden kullanma ve
  süreçler arası değişimde sırasıyla 14, 15, 17, 20, 21, 34 ve 32 verdi.
  Sağlam imaj her seferinde 0 verdi. Gerçek ayırma ve QMP ile sanal disk
  kapasitesi değişimi sınandı. Fiziksel çıkarıp takma yapılmadı.
  Aynı adreste yeni aygıt ve bağ nesli ortak modülde ayrı ayrı sınandı.
* Taban ve geliştirme imajı 64 MiB'da 12 saniyede seri isteme varamadı.
  Sabit görev ve kullanıcı çerçeve adresleri 64 MiB'ın ötesinde.
  Ayrı ARM64 konuğunda gerçek çekirdek ayırıcısı, 32 sayfalık havuz,
  224 yer değiştirme ve 8 MiB ek tahsis doğrulandı. Ana sistemde
  128 MiB, iki büyük dosya, yerel TCP, bağlı virtio-net ve RAMFB,
  masaüstü oturumu ve terminal turu sınandı. TCP aktarımı masaüstü
  başlamadan tamamlandı. Çıkışta 3 584 kullanıcı çerçevesi boştu.
  Kapalı kipte aynı ağır sıra önceki tahsis sorununu koruyor.
* Açık tanıtıcıda dışarıdan yalnız yapılandırma değişirse tek CPU kısa
  yolunun sınırı [tasarımda](codex193_tasarim.md) açıklanıyor.

## Yeniden çalıştırma

Dalga tabanında üretilmiş imaj ve ELF önceden build/d193 altında
saklanmış olmalı. Ölçüm araçları o kopyayı değiştirmez. Depo kökünde
aşağıdaki komutlar kullanıldı.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_onbellek193 calistir_hizos186
kos193() {
    python3 -Bu -X utf8 tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex tests/hizos186 -- "$@"
}
kos193 tests/onbellek193/masa.py
kos193 tests/onbellek193/tutarlilik.py
kos193 tests/hizos186/olc.py --cpu 12 --tekrar 31 --taban build/d193/kem_os.img --imaj build/kem_os.img
kos193 tests/onbellek193/olc193.py --cpu 12 --tekrar 9 --taban build/d193/kem_os.img
kos193 tests/onbellek193/olc193.py --say --taban build/d193/kem_os.img
```
