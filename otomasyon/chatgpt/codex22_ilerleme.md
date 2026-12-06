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
