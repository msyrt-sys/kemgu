# Dalga 22 · ilerleme

Başlangıç 6 Aralık 2026, 19.56 TRT. aarch64, 20 işlemci, QEMU 8.2.2,
x86_64 konuk TCG. `make -j10` rc=0.

## Bölüm 1 · G47 ağ kâhinleri

- ARP önbellek ömrü 30.000 konuk ms. İlk ping turu aralıksız 20 yankı çalıştırır.
  Kâhin aynı monoton saati `ag saat` komutuyla örnekler. PCAP soğuk çözümlemeyi,
  sıcak turun sıfır yeni sorgusunu ve süre dolduktan sonraki yeni sorgu/yanıtı denetler.
  Dışarıdan 100 yankı, loopback ve SLIRP denetimleri de çalıştı.
- Eski ARP kâhini QMP ile 5 sn duraklatıldığında 31 host saniyesinden sonra
  `AssertionError: 1` verdi. Yeni kâhin aynı duraklatmada `L3 OK dgram 250` ve
  `ARP OK: ilk ve süre sonu çözümlemesi, 2 tel sorgusu` verdi. Konuk saati örneği
  sıcak turda 911 ms, yaşlanma boyunca 31.666 ms.
- TCP'de FIN ACK'sini 17 sn geciktirince 15 sn'lik sabit FIN zaman aşımı, RTO
  yeniden iletimleri sürerken yuvayı kapattı. Sonraki ACK telde `flags=4`,
  `ag_tcp_rst=1`, `ag_tcp_red=1` ve `Konuk RST gönderdi` üretti. Düzeltmeyle
  aynı sonda dört FIN yeniden iletimi, `ag_tcp_bitti=1`, `ag_tcp_rst=0`,
  `ag_tcp_red=0` ve sağlam 65.536 bayt verdi. Onaylanmamış FIN, sürücünün
  mevcut RTO bütçesini kullanıyor. QEMU TCP temel kapısı aynı FIN'in dört
  yeniden iletimini C ve self ile gördü (91 sn, bütçe 137 sn).

18 ayrı Python CPU işçisi altında kapılar eşzamanlı, her kapı içinde turlar ardışık.
Başlangıç işçileri ilk sonraki üç turla çakıştı. İşçiler kapatıldı, 18 etkin işçi
doğrulandı ve çakışan turların yerine üç yeni ölçüm alındı.

| Kapı | Önce kırmızı | Süre | Sonra kırmızı | Süre |
|---|---:|---:|---:|---:|
| `calistir_bm_x86_ag_l3` | 0/10 | 100–119 sn | 0/10 | 99–104 sn |
| `calistir_bm_x86_tcp_verim_self_olcekli` | 0/10 | 99–135 sn | 0/10 | 103–115 sn |

Sabotajlar, yama eşleşmesi `grep -Fc` ile her iki durumda da 1.

- ARP süre kontrolünü kaldırma → make rc=2, `süresi dolan ARP kaydı yeniden çözülmedi`.
  PCAP'te yalnız ilk sorgu ve yanıt görüldü.
- FIN'e 15 sn sınırını geri koyma → make rc=2, `FIN yeniden iletimi 4/4 gelmedi`.
- Sabotaj kaynakları geri alındı. Üretilen nesneler, konuk ikilileri ve sabotaj önbelleği silindi.
  QEMU TCP temel kapısı C ve self ile yeniden rc=0 verdi.

Ek kapılar 151 sn'de rc=0 verdi. `calistir_chatgpt_kopru`, `calistir_ag_kosum`,
`calistir_surucu_diff`, `calistir_surucu_kosum`, `calistir_kem_os_arm_ag`,
`calistir_qemu_cekirdek`. Bölüm süresi 43 dk 6 sn.

## Bölüm 2 · U045 tavanı

- Taban öncesi tam envanter 250 dosyada 19.405 uyarı. Üç derleyici fikstür
  dizini 17 dosyada 136 uyarı taşıyor. Kapsam içi başlangıç 233 dosyada
  19.269 uyarı ve 127 yapıda 705 alan.
- `calistir_u045_tavan`, C `--check` ile 858 kaynak dosyasını depo kökünden
  tarıyor. Derleyici 247 dosyada hata özeti döndürdü. Bağımsız denetimde hata
  veren fikstürler ve birleşik kaynak parçalarının stderr'i de sayılıyor.
  Derleyici çağrısı tanı özeti üretmezse kapı kırmızı.
- Taban yazımı, tavan, alan uyarısı, bütçe, seçici, kapı kaydı ve yüzey
  denetimi yeşil. Kayıt `test_tumu` altında 251 kapı buldu. Yüzey denetimi
  1.633 kaynak dosyasını doğruladı. Toplu U045 taraması mevcut fikstür
  kapsam denetiminde ek ölçüm olarak tutuluyor.
- Sabotaj `drivers/ag/http.kem` içinde `TcpBaslik.h` erişimi ekledi.
  `grep -Fc` 1, doğrudan C `--check` rc=0 ve U045, Make kapısı rc=2.
  `drivers/ag/http.kem: U045 tavanı aşıldı (0 → 1)`. İçe aktaran dosyalarla
  birlikte toplam 19.278 uyarı görüldü. Erişim geri alınınca kapı rc=0
  ve 19.269 uyarıya döndü. `--check` nesne veya ikili üretmedi.
- Tavan denetimi 5 sn'nin altında, bütçesi 60 sn. Bölüm yaklaşık 25 sn.


## Bölüm 3 · USB ve dosya sistemi

| Tanım dizini | Genel yapılan alan | Toplam U045 | Hedefli kapılar |
|---|---:|---:|---:|
| `drivers/usb` | 148 | 19269 → 14948 | rc=0, 155 sn |
| `drivers/fs` | 66 | 14948 → 12035 | rc=0, 177 sn |
| `tests/drivers/usb` | 18 | 12035 → 6266 | rc=0, 56 sn |

- `tests/drivers/fs` içindeki uyarılar içe aktarılan tanımlardan geldi.
  Bu dizinde alan değişikliği yok, köprü 21 dosyada C ve self ile yeşil.
- Her değişiklik grubunda tavan, sürücü farkı, geniş tip kontrolü,
  tip kontrol kapısı, köprü ve mimariye uygun QEMU kapıları geçti.
  USB için qtest, birleşik aygıt matrisi, çıkar/tak ve CDC ECM çalıştı.
  FS için ARM FAT32/kabuk/bölüm ile x86 blok, disk ve RTC/FAT çalıştı.
- Artışsızlık denetimi her adımda geçti. İlk USB adımında eski tabanla
  `drivers/usb/cdc_ecm.kem: U045 tabanı bayat (33 → 0)` ve make rc=2
  görüldü. Taban yazıldıktan sonra aynı kapı rc=0 verdi.
- Tam takım `make -k -j10 --output-sync=target test_tumu_olcum` rc=0.
  Ölçülen 240 kapı, duvar saati 21 dk 00 sn.
  Günlükte `ATLANDI` geçen 18 satır. Bölüm süresi 27 dk 51 sn.


## Bölüm 4 · Kalan alanlar

| Tanım dizini | Genel yapılan alan | Toplam U045 | Hedefli kapılar |
|---|---:|---:|---:|
| `drivers` | 454 | 6266 → 41 | rc=0, 104 sn |
| `tests/drivers` | 18 | 41 → 1 | rc=0, 57 sn |
| `tests/qemu` | 1 | 1 → 0 | rc=0, 58 sn |

- `test/kullanici`, `test/ornekler` ve `runtime/mimari` altındaki uyarılar
  içe aktarılan sürücü ya da test alanlarının göçüyle sıfırlandı.
- Son taramada 858 kapsam içi `.kem` dosyasında sıfır U045. Taban boş.
  Toplam 705 alan `genel` olarak işaretlendi.
- Her değişiklik grubunda tavan, sürücü farkı, geniş tip kontrolü,
  tip kontrol kapısı, köprü ve ilgili QEMU kapıları yeşil.
- Sıfır taban sabotajı `TcpBaslik.h` alanının `genel` işaretini geçici
  kaldırdı. `grep -Fc` 1, make rc=2, `test/ornekler/kem_os_x86_kabuk.kem: U045 tavanı aşıldı (0 → 2)`.
  İşaret geri konunca kapı rc=0 verdi. `--check` nesne veya ikili üretmedi.
  Bölüm süresi 4 dk 2 sn.

Dizinler, uyarının bildirildiği kaynak dosyasına göre sayıldı.

| Dizin | Göç öncesi | Bölüm 3 sonu | Bölüm 4 sonu |
|---|---:|---:|---:|
| `drivers/acilis` | 8 | 8 | 0 |
| `drivers/acpi` | 18 | 18 | 0 |
| `drivers/ag` | 37 | 37 | 0 |
| `drivers/ahci` | 44 | 44 | 0 |
| `drivers/bellek` | 19 | 19 | 0 |
| `drivers/blok` | 124 | 115 | 0 |
| `drivers/duzenle` | 36 | 36 | 0 |
| `drivers/ekran` | 45 | 45 | 0 |
| `drivers/fs` | 453 | 12 | 0 |
| `drivers/girdi` | 210 | 210 | 0 |
| `drivers/nvme` | 43 | 43 | 0 |
| `drivers/ortak` | 3 | 3 | 0 |
| `drivers/sim` | 36 | 0 | 0 |
| `drivers/smp` | 8 | 8 | 0 |
| `drivers/usb` | 337 | 61 | 0 |
| `drivers/virtio` | 41 | 41 | 0 |
| `runtime` | 70 | 70 | 0 |
| `runtime/kullanici` | 26 | 26 | 0 |
| `runtime/mimari/arm64` | 185 | 5 | 0 |
| `runtime/mimari/x86_64` | 214 | 214 | 0 |
| `test/kullanici` | 111 | 111 | 0 |
| `test/ornekler` | 2527 | 838 | 0 |
| `tests/drivers/acilis` | 53 | 53 | 0 |
| `tests/drivers/acpi` | 137 | 137 | 0 |
| `tests/drivers/ag` | 199 | 199 | 0 |
| `tests/drivers/ahci` | 407 | 343 | 0 |
| `tests/drivers/bellek` | 54 | 54 | 0 |
| `tests/drivers/blok` | 234 | 146 | 0 |
| `tests/drivers/bulanik` | 155 | 138 | 0 |
| `tests/drivers/disk` | 11 | 11 | 0 |
| `tests/drivers/ekran` | 140 | 140 | 0 |
| `tests/drivers/elf` | 25 | 25 | 0 |
| `tests/drivers/fs` | 880 | 53 | 0 |
| `tests/drivers/girdi` | 592 | 592 | 0 |
| `tests/drivers/nvme` | 401 | 337 | 0 |
| `tests/drivers/ortak` | 75 | 18 | 0 |
| `tests/drivers/pci` | 23 | 23 | 0 |
| `tests/drivers/ps2` | 479 | 479 | 0 |
| `tests/drivers/sim` | 362 | 197 | 0 |
| `tests/drivers/sinir` | 945 | 428 | 0 |
| `tests/drivers/smp` | 21 | 21 | 0 |
| `tests/drivers/usb` | 7561 | 349 | 0 |
| `tests/drivers/virtio` | 100 | 100 | 0 |
| `tests/qemu` | 1731 | 370 | 0 |
| `tools/codex` | 89 | 89 | 0 |
| **Toplam** | **19269** | **6266** | **0** |


## Bölüm 5 · Teslim doğrulaması

- `make -k -j10 --output-sync=target test_tumu_olcum` iki kez rc=0.
  Bölüm 3'te 240 kapı, 21 dk 00 sn. Teslimde 240 kapı, 20 dk 51 sn.
  Her iki koşumda da sonda sıfır geçici dizin.
- Teslim günlüğünde `ATLANDI` geçen 18 satır bulunuyor. Üst bellek
  senaryosunun düşük RAM dalları ve artımlı derlemenin önbellek sonuçları
  bu sayıya dahil. Ölçümlü raporda 0 bütçe aşımı ve 6 mevcut
  kapıda eksik bütçe kaydı.
- Kapsam içindeki 858 kaynak dosyasında son U045 sayısı 0.
  Ayrı fikstür taraması 40 kapsam dışı uyarı buldu. Başlangıçtaki 136'nın
  96'sı sürücü yapılarını içe aktaran fikstürlerdeydi ve göçle kalktı.
  D-920'nin `Kutu.gizli` kapısı üç uyarıyı doğruladı.
- `make -f tests/drivers/Makefile.drivers` iki VirtIO sürücü testini geçti.
  `make lint` hedefi depoda bulunmuyor. Değiştirilen yedi Python dosyasının
  sözdizimi ve `git diff --check` doğrulandı.
- D-921, koşum sırasında main'e belge güncellemesi olarak geldi.
  `git merge-tree` dalın güncel main ile temiz birleşim ağacını üretti.
- Bölüm süresi 20 dk 51 sn. Doğrulama bitiminde toplam 1 sa 36 dk 30 sn.
