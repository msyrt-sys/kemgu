# Dalga 99 · Dosya envanteri ve bulgular

## B99-01 · Türkçe sütun hizası · orta · onarıldı

H5 kabuğunda `bicimle --metin` sağa ve sola hizalanan Türkçe alanları kısa
yazıyordu. `İş` iki hücre ve dört bayt tutar. `%5s` eski hesapta bir boşluk,
yeni hesapta üç boşluk ekliyor. `drivers/uygulama/bicim.kem` sıfır genişlikte
metni doğrudan döndürüyor. Diğer genişliklerde konsolla aynı UTF-8 çözücüsünü
kullanıyor. Genişlik metni kesmez. Ölçü birimi kod noktasıdır.

Aynı kalıp için tabanda `git grep -nE -- '-[[:space:]]*metin_uzunluk\(' 5638dc5e -- drivers runtime test/kullanici 'test/ornekler/kem_os*.kem'`
kullanıldı. Düzenleyicideki satır numarası ASCII rakamlarından oluşuyor.
Konsolun hata etiketleri ile sistem izleyicisinin sabit etiketleri de ASCII.
Bunlarda Türkçe hizalama sorunu gösterilemedi.

[Konak sınaması](../../tests/drivers/dalga99/bicim_test.kem) ve
[ölçümler](codex99_ilerleme.md) sağ ve sol hizayı, alanı dolduran veya aşan
değeri, üç ve dört baytlı kod noktalarını, boş metni ve genişlik reddini kapsar.

## B99-02 · İki panelli dosya yöneticisi · orta · onarıldı

H6 dosya yöneticisi, 11 sütuna tam sığan `/ev/İşlerim` başlığı ve
`ağaç.txt  3` etiketi için uzunluk uyarısı gösteriyordu. İkisi de 13 bayt.
Ekran çağrısı `ksv_ekran_isle` UTF-8'i çözüp sütunları kod noktalarıyla
karşılaştırıyor. Artık `ge_panel` başlık, kısaltılmış başlık ve etiket
için aynı ölçüyü kullanıyor. Bayt sayısı zaten sığıyorsa çözümleme gerekmiyor.

`git grep -nE 'metin_uzunluk\(.*\) *(>|>=|<=|<) *(gen|sutun|alan|en)([^a-z]|$)' 5638dc5e -- test/kullanici drivers`
üç yeri de buldu. [Konak sınaması](../../tests/drivers/dalga99/panel.kem.in)
gerçek panel işlevine girdi veriyor. Sistem çağrısına gönderilen altı metnin
ilk üçü düzeldi, diğerleri korundu. ASCII, uzun yol ve sınırı bir hücre aşan
etiket de sınandı. QEMU'da aynı hesap gerçek ekran pikselleriyle karşılaştırıldı.

## Ek havuz · Kâhinlerde süre ve sessiz geçiş

417 Python dosyasının sözdizimi ağacında 3.474 `assert` ve 10 dosyada 11 doğrudan
`sleep` çağrısı sayıldı. Sabit beklemelerin çevresini, süre aşımı dallarını ve
sonuç koşullarını ayrıca okudum. Aşağıdakiler kâhin gözlemleri. Bu dosyaları
değiştirmedim ve ek havuz için QEMU başlatmadım.

| Önem | Yer | Gözlem ve kanıt sınırı |
|---|---|---|
| Orta | `dalga46_log_duzey.py:29–39` | Alıcı 0,7 saniye sessizlikte çıkar. Boş bir paket listesiyle iki koşul birlikte bilgi ve uyarı için yanlış, hata için doğru çıktı. Hata kipinde beklenen sessizlik ile o turda hiç gözlem yapılamaması ayırt edilemiyor. Seri ve kabuk denetimleri ayrıca var. Gerçek paket kaybı gösterilemedi. |
| Orta | `dalga46_udp_gunluk.py:32–44` | Olumlu dalda her paket 12 saniyelik soket beklemesini yeniden başlatıyor. Beklenen son satır gelmezken başka paketler gelirse döngü için toplam süre sınırı yok. Olumsuz dallar ilk 0,6 saniyeyi gözlüyor. Yük altında geç paket gösterilemedi. |
| Düşük | `dalga12_kahin.py:214–225` | OVMF yeniden eşleme yolunda baytlar arasında 20 ms bekleniyor. Sokete yazılabilmesi firmware'in baytı işlediğini ölçmüyor. Sonraki kabuk hazırlık denetimi var. Bu koşumda tuş kaybı gösterilemedi. |
| Düşük | `dalga47_dayanik.py:128–155` | Doğrudan kısa çağrıda dört ölçümün altında masa bölgesi, beşin altında kısa kabuk büyümesi karşılaştırılmıyor. Dalga 47 ve 48 kısa make tarifleri en az dört tur ve son örnekle beş ölçüm sağlıyor. Bu tariflerde atlama gösterilemedi. |

Süre denetimi için karşı örnekler de var. `seri_akis.py:27`, `bekle.py:111`,
`arm_mcs_kahin.py:77` ve `dalga42_saglam_kahin.py:85` bir durumu tekrar
denetliyor. `dalga42_saglam_kahin.py:163`, `dalga43_yuk.py:216` ve
`dalga47_dayanik.py:121` yük sıklığını ayarlıyor. `ag_ntp_kahin.py:45`
ve `ag_saglamlik_tel.py:124` eş gecikmesi üretiyor. `dalga31_parola_kahin.py:50`
süre dolumunu bekliyor. `guc_kahin.py:53` son QMP yanıtı gelmeyince devam ediyor
ancak QEMU çıkış kodunu, tek açılışı ve tam seri çıktıyı ayrıca denetliyor.

## İnceleme sınırı ve 1.0 sonrası

Ayarlar metin alanlarında görünen son bölümün hesabı ve sistem izleyicisinde
süreç adının gösterimi (`test/kullanici/masaustu.kem:2901,2970,6319,6462`)
okundu. İlgili ekranda Türkçe girişle sorun gösterilemedi. Masaüstü kaydırması
ve yardım süzme alanlarına dokunulmadı. Birleşik işaretler ve geniş glifler
için farklı bir hücre modeli 1.0 sonrası değerlendirmesine bırakıldı.

## Envanterin kapsamı

Taban `5638dc5e`. Tablolar o sürümdeki 391 ana dosyayı ve ek havuzdaki 538 dosyayı gösterir.
Kabuk için `test/ornekler/kem_os*.kem` bütününü aldım. `drivers/` ve `runtime/` altında
iki README ile salt okunur kaynaklar da sayıldı. Ek havuzda `test/kullanici/` ağacı ve
`tests/qemu/*.py` var.

- **Okuma** sütununda “tarama”, dosyanın tamamının araçla okunup sayıldığı anlamına gelir.
  Konu adı, ilgili işlevlerin ayrıca incelendiğini belirtir. Her dosyanın tüm yolları elle doğrulanmadı.
- **Son kayıt**, önceki 67 `docs/drivers/codex*_bulgular.md` içinde tam yolu veya
  depoda tekil dosya adını içeren en yüksek dalga ve belgenin Git'teki son değişiklik
  tarihidir. Bağlantı ilgili satıra gider. 23 dosyada bu iz var. Tarih inceleme günü
  olarak doğrulanamaz. Çizgi, önceki incelemenin belgelendirilemediğini gösterir.
- Satır sayısı boş ve yorum satırlarını içerir. KEMGU'da adlandırılmış işlev imzaları,
  C'de gövdeli tanımlar metinden sayıldı. C sayısı makro ve koşullu derleme nedeniyle
  yaklaşık. Python'da iç işlevler ve yöntemler dahil sözdizimi ağacı kullanıldı.
- **Boy / kes / UTF-8** sırasıyla `metin_uzunluk`, `metin_kes` ve `utf8_*` çağrı
  yerlerinin sayısıdır. Çizgi, eşleşme olmadığını veya dosyanın KEMGU olmadığını belirtir.
  **Uyku / assert** sütunu Python'da `sleep` adlı çağrıları ve `assert` deyimlerini sayar.
  Bu sayılar tek başına kusur veya test kapsamı göstermez.

### Dosya, ağ, aygıt ve biçimler

129 dosya, 14900 satır, 1036 işlev.

| Dosya | Satır | İşlev | Son kayıt | Boy / kes / UTF-8 | Okuma |
|---|---:|---:|---|---|---|
| `drivers/acpi/fadt.kem` | 79 | 6 | — | — | tarama |
| `drivers/acpi/hpet.kem` | 23 | 2 | — | — | tarama |
| `drivers/acpi/islemci_guc.kem` | 148 | 5 | — | — | tarama |
| `drivers/acpi/kok.kem` | 9 | 1 | — | — | tarama |
| `drivers/acpi/madt.kem` | 40 | 1 | — | — | tarama |
| `drivers/acpi/mcfg.kem` | 28 | 2 | — | — | tarama |
| `drivers/acpi/pil.kem` | 116 | 5 | — | — | tarama |
| `drivers/acpi/s5.kem` | 69 | 6 | — | — | tarama |
| `drivers/acpi/tablo.kem` | 63 | 6 | — | — | tarama |
| `drivers/acpi/yonlendirme.kem` | 28 | 2 | — | — | tarama |
| `drivers/ag/arayuz.kem` | 7 | 2 | — | — | tarama |
| `drivers/ag/arp.kem` | 53 | 6 | — | — | tarama |
| `drivers/ag/bayt.kem` | 77 | 10 | [56 · 2026-12-18](codex56_bulgular.md#L84) | 1 / 0 / 0 | tarama |
| `drivers/ag/dhcp.kem` | 98 | 6 | — | — | tarama |
| `drivers/ag/dhcp_sunucu.kem` | 107 | 2 | — | — | tarama |
| `drivers/ag/dns.kem` | 158 | 11 | — | 3 / 0 / 0 | tarama |
| `drivers/ag/dns_sunucu.kem` | 107 | 4 | — | 1 / 0 / 0 | tarama |
| `drivers/ag/e1000.kem` | 103 | 8 | — | — | tarama |
| `drivers/ag/eth.kem` | 18 | 4 | — | — | tarama |
| `drivers/ag/http.kem` | 469 | 41 | — | 28 / 2 / 2 | tarama |
| `drivers/ag/i219.kem` | 79 | 14 | — | — | tarama |
| `drivers/ag/icmp.kem` | 10 | 2 | — | — | tarama |
| `drivers/ag/icmp6.kem` | 120 | 8 | — | — | tarama |
| `drivers/ag/ipv4.kem` | 20 | 3 | — | — | tarama |
| `drivers/ag/ipv6.kem` | 79 | 14 | — | — | tarama |
| `drivers/ag/ipv6_metin.kem` | 109 | 5 | — | 1 / 0 / 0 | tarama |
| `drivers/ag/l3.kem` | 72 | 3 | — | — | tarama |
| `drivers/ag/ntp.kem` | 58 | 9 | — | — | tarama |
| `drivers/ag/paket.kem` | 39 | 4 | — | 6 / 0 / 0 | tarama |
| `drivers/ag/parca.kem` | 65 | 5 | — | — | tarama |
| `drivers/ag/rota.kem` | 63 | 4 | — | — | tarama |
| `drivers/ag/rtl8139.kem` | 17 | 2 | — | — | tarama |
| `drivers/ag/slaac.kem` | 43 | 1 | — | — | tarama |
| `drivers/ag/ssh.kem` | 211 | 24 | — | 3 / 0 / 0 | tarama |
| `drivers/ag/ssh_anahtar.kem` | 130 | 9 | — | 3 / 0 / 0 | tarama |
| `drivers/ag/ssh_kanal.kem` | 76 | 9 | — | — | tarama |
| `drivers/ag/ssh_kdf.kem` | 73 | 6 | — | — | tarama |
| `drivers/ag/ssh_konak.kem` | 84 | 6 | — | 3 / 0 / 0 | tarama |
| `drivers/ag/ssh_sftp.kem` | 80 | 7 | — | — | tarama |
| `drivers/ag/ssh_sifre.kem` | 196 | 13 | — | — | tarama |
| `drivers/ag/tasima6.kem` | 41 | 4 | — | — | tarama |
| `drivers/ag/tcp.kem` | 443 | 27 | — | — | tarama |
| `drivers/ag/tftp.kem` | 52 | 6 | — | 1 / 0 / 0 | tarama |
| `drivers/ag/tls_bayt.kem` | 78 | 12 | — | 1 / 0 / 0 | tarama |
| `drivers/ag/tls_el.kem` | 386 | 26 | — | 1 / 0 / 0 | tarama |
| `drivers/ag/tls_istemci.kem` | 696 | 37 | — | — | tarama |
| `drivers/ag/tls_kayit.kem` | 147 | 10 | — | — | tarama |
| `drivers/ag/udp.kem` | 26 | 5 | — | — | tarama |
| `drivers/ag/virtio_pci.kem` | 12 | 2 | — | — | tarama |
| `drivers/disk/bolum.kem` | 69 | 3 | — | 0 / 0 / 1 | tarama |
| `drivers/disk/bolum_kimlik.kem` | 255 | 19 | — | — | tarama |
| `drivers/disk/crc32.kem` | 39 | 3 | — | — | tarama |
| `drivers/disk/guid.kem` | 55 | 5 | — | 1 / 2 / 0 | tarama |
| `drivers/disk/guncelleme.kem` | 142 | 10 | — | — | tarama |
| `drivers/disk/kemgu_kimlik.kem` | 48 | 3 | — | — | tarama |
| `drivers/disk/kurulum.kem` | 116 | 7 | — | — | tarama |
| `drivers/disk/ortak_kur.kem` | 95 | 4 | — | — | tarama |
| `drivers/ekran/bmp.kem` | 101 | 9 | — | — | tarama |
| `drivers/ekran/gif.kem` | 155 | 7 | — | — | tarama |
| `drivers/ekran/jpeg.kem` | 341 | 21 | — | — | tarama |
| `drivers/ekran/png.kem` | 221 | 17 | — | — | tarama |
| `drivers/ekran/psf.kem` | 90 | 3 | — | 0 / 0 / 1 | tarama |
| `drivers/ekran/resim.kem` | 147 | 11 | — | — | tarama |
| `drivers/elf/elf64.kem` | 57 | 2 | — | — | tarama |
| `drivers/fs/bagla.kem` | 54 | 6 | — | 0 / 1 / 0 | tarama |
| `drivers/fs/dosya_kilit.kem` | 46 | 5 | — | — | tarama |
| `drivers/fs/ext2_bicim.kem` | 218 | 11 | — | 3 / 0 / 2 | tarama |
| `drivers/fs/ext2_bicimle.kem` | 54 | 2 | — | — | tarama |
| `drivers/fs/ext2_degisim.kem` | 345 | 20 | — | — | tarama |
| `drivers/fs/ext2_dizin.kem` | 119 | 5 | — | 2 / 1 / 0 | tarama |
| `drivers/fs/ext2_kontrol.kem` | 63 | 3 | — | — | tarama |
| `drivers/fs/ext2_oku.kem` | 157 | 10 | — | 1 / 0 / 2 | tarama |
| `drivers/fs/ext2_yaz.kem` | 615 | 29 | — | 4 / 0 / 0 | tarama |
| `drivers/fs/ext3_gunluk.kem` | 292 | 14 | — | — | tarama |
| `drivers/fs/ext4_extent.kem` | 62 | 2 | — | — | tarama |
| `drivers/fs/ext4_htree.kem` | 64 | 2 | — | — | tarama |
| `drivers/fs/ext_alan.kem` | 55 | 2 | — | — | tarama |
| `drivers/fs/fat32_bicimle.kem` | 51 | 1 | — | 2 / 0 / 0 | tarama |
| `drivers/fs/fat32_bpb.kem` | 65 | 5 | — | — | tarama |
| `drivers/fs/fat32_dizin.kem` | 112 | 7 | — | 2 / 0 / 2 | tarama |
| `drivers/fs/fat32_gunluk.kem` | 53 | 7 | — | — | tarama |
| `drivers/fs/fat32_imaj.kem` | 190 | 17 | — | 5 / 0 / 0 | tarama |
| `drivers/fs/fat32_kayit.kem` | 69 | 5 | — | 0 / 0 / 3 | tarama |
| `drivers/fs/fat32_kisa_ad.kem` | 105 | 9 | — | 8 / 4 / 1 | tarama |
| `drivers/fs/fat32_kontrol.kem` | 63 | 5 | — | — | tarama |
| `drivers/fs/fat32_oku.kem` | 64 | 4 | — | — | tarama |
| `drivers/fs/fat32_onar.kem` | 104 | 5 | — | — | tarama |
| `drivers/fs/fat32_sektor.kem` | 211 | 18 | — | — | tarama |
| `drivers/fs/fat32_sektor_yaz.kem` | 425 | 24 | — | 0 / 0 / 1 | tarama |
| `drivers/fs/fat32_yaz.kem` | 192 | 7 | — | 0 / 0 / 1 | tarama |
| `drivers/fs/fat_kucuk.kem` | 162 | 12 | — | 1 / 0 / 0 | tarama |
| `drivers/fs/gzip.kem` | 417 | 28 | — | — | tarama |
| `drivers/fs/iso9660.kem` | 164 | 7 | — | 6 / 1 / 0 | tarama |
| `drivers/fs/ram.kem` | 130 | 13 | — | 2 / 2 / 0 | tarama |
| `drivers/fs/ustar.kem` | 185 | 10 | — | 3 / 3 / 2 | tarama |
| `drivers/fs/yedek_takvim.kem` | 25 | 2 | — | 2 / 0 / 2 | tarama |
| `drivers/fs/yol.kem` | 45 | 2 | — | 2 / 1 / 0 | tarama |
| `drivers/fs/yol_harf.kem` | 59 | 5 | — | 2 / 2 / 2 | tarama |
| `drivers/fs/zip.kem` | 199 | 9 | — | 4 / 0 / 2 | tarama |
| `drivers/mavlink/baglanti.kem` | 41 | 4 | — | — | tarama |
| `drivers/mavlink/cerceve.kem` | 108 | 9 | — | — | tarama |
| `drivers/mavlink/imza.kem` | 63 | 4 | — | — | tarama |
| `drivers/mavlink/istasyon.kem` | 83 | 5 | — | — | tarama |
| `drivers/mavlink/kopru.kem` | 42 | 4 | — | — | tarama |
| `drivers/mavlink/mav_rota.kem` | 38 | 3 | — | — | tarama |
| `drivers/mavlink/mesaj.kem` | 19 | 2 | — | — | tarama |
| `drivers/mavlink/ortak.kem` | 28 | 2 | — | — | tarama |
| `drivers/mavlink/telsiz.kem` | 67 | 4 | — | — | tarama |
| `drivers/ses/ac97.kem` | 33 | 4 | — | — | tarama |
| `drivers/ses/ayar.kem` | 9 | 2 | — | — | tarama |
| `drivers/ses/hda.kem` | 153 | 9 | — | — | tarama |
| `drivers/ses/ton_pcm.kem` | 18 | 1 | — | — | tarama |
| `drivers/ses/wav.kem` | 55 | 2 | — | — | tarama |
| `drivers/usb/README.md` | 39 | 0 | — | — | tarama |
| `drivers/usb/cdc_ecm.kem` | 88 | 6 | — | — | tarama |
| `drivers/usb/cdc_ncm.kem` | 89 | 2 | — | — | tarama |
| `drivers/usb/depo.kem` | 237 | 22 | — | — | tarama |
| `drivers/usb/hid_fare.kem` | 9 | 2 | — | — | tarama |
| `drivers/usb/hid_kimlikli_fare.kem` | 18 | 1 | — | — | tarama |
| `drivers/usb/hid_klavye.kem` | 149 | 15 | — | — | tarama |
| `drivers/usb/hid_tanim.kem` | 67 | 2 | — | — | tarama |
| `drivers/usb/hid_tus_tablosu.kem` | 74 | 1 | — | — | tarama |
| `drivers/usb/hub.kem` | 34 | 5 | — | — | tarama |
| `drivers/usb/rndis.kem` | 67 | 9 | — | — | tarama |
| `drivers/usb/seri.kem` | 60 | 2 | — | — | tarama |
| `drivers/usb/tanim.kem` | 76 | 8 | — | — | tarama |
| `drivers/usb/xhci_cekirdek.kem` | 525 | 32 | — | — | tarama |
| `drivers/usb/xhci_kayit.kem` | 60 | 11 | — | — | tarama |
| `drivers/usb/xhci_trb.kem` | 81 | 19 | — | — | tarama |

### Bellek, çalışma zamanı ve diğer sürücüler

191 dosya, 39775 satır, 2804 işlev.

| Dosya | Satır | İşlev | Son kayıt | Boy / kes / UTF-8 | Okuma |
|---|---:|---:|---|---|---|
| `drivers/README.md` | 89 | 0 | — | — | tarama |
| `drivers/acilis/acilis_gunluk.kem` | 110 | 7 | — | 4 / 0 / 0 | tarama |
| `drivers/acilis/cekirdek_yuvasi.kem` | 26 | 2 | — | — | tarama |
| `drivers/acilis/multiboot2.kem` | 140 | 6 | — | 3 / 3 / 2 | tarama |
| `drivers/acilis/surucu_bekci.kem` | 8 | 2 | — | — | tarama |
| `drivers/acilis/uefi.kem` | 34 | 3 | — | — | tarama |
| `drivers/acilis/uefi_harita.kem` | 50 | 2 | — | — | tarama |
| `drivers/ahci/ata_kimlik.kem` | 22 | 2 | — | — | tarama |
| `drivers/ahci/cekirdek.kem` | 213 | 19 | — | — | tarama |
| `drivers/ahci/kayit.kem` | 33 | 7 | — | — | tarama |
| `drivers/ahci/komut.kem` | 73 | 5 | — | — | tarama |
| `drivers/bellek/cerceve.kem` | 117 | 9 | — | — | tarama |
| `drivers/bellek/harita.kem` | 109 | 8 | — | — | tarama |
| `drivers/blok/aes_xts.kem` | 257 | 19 | — | — | tarama |
| `drivers/blok/aygit.kem` | 103 | 10 | — | — | tarama |
| `drivers/blok/kurtarma.kem` | 2 | 1 | — | — | tarama |
| `drivers/blok/onbellek.kem` | 94 | 12 | — | — | tarama |
| `drivers/blok/pbkdf2.kem` | 98 | 6 | — | — | tarama |
| `drivers/blok/raid1.kem` | 77 | 6 | — | — | tarama |
| `drivers/blok/ram.kem` | 25 | 3 | — | — | tarama |
| `drivers/blok/sifreli.kem` | 92 | 9 | — | 3 / 0 / 0 | tarama |
| `drivers/blok/sifreli_veri.kem` | 167 | 17 | — | 1 / 0 / 0 | tarama |
| `drivers/blok/yazma.kem` | 13 | 2 | — | — | tarama |
| `drivers/kripto/aes_gcm.kem` | 206 | 16 | — | — | tarama |
| `drivers/kripto/buyuk_sayi.kem` | 175 | 14 | — | — | tarama |
| `drivers/kripto/chacha20_poly1305.kem` | 84 | 8 | — | — | tarama |
| `drivers/kripto/der.kem` | 187 | 14 | — | — | tarama |
| `drivers/kripto/gizli_defter.kem` | 77 | 6 | — | — | tarama |
| `drivers/kripto/gizli_hat.kem` | 140 | 11 | — | — | tarama |
| `drivers/kripto/gizli_hibrit.kem` | 154 | 8 | — | — | tarama |
| `drivers/kripto/gizli_kdf.kem` | 29 | 3 | — | — | tarama |
| `drivers/kripto/gizli_oturum.kem` | 31 | 2 | — | — | tarama |
| `drivers/kripto/keccak.kem` | 108 | 6 | — | — | tarama |
| `drivers/kripto/ml_dsa.kem` | 348 | 17 | — | — | tarama |
| `drivers/kripto/ml_kem.kem` | 169 | 13 | — | — | tarama |
| `drivers/kripto/ml_polinom.kem` | 224 | 18 | — | — | tarama |
| `drivers/kripto/ocsp.kem` | 132 | 7 | — | — | tarama |
| `drivers/kripto/ozet.kem` | 12 | 1 | — | — | tarama |
| `drivers/kripto/p256.kem` | 326 | 31 | — | — | tarama |
| `drivers/kripto/rastgele_x86.kem` | 115 | 8 | — | — | tarama |
| `drivers/kripto/rsa_dogrula.kem` | 125 | 6 | — | — | tarama |
| `drivers/kripto/slh_dsa.kem` | 105 | 7 | — | — | tarama |
| `drivers/kripto/x25519.kem` | 13 | 1 | — | — | tarama |
| `drivers/kripto/x509.kem` | 337 | 14 | — | — | tarama |
| `drivers/kripto/x509_pem.kem` | 106 | 5 | — | 3 / 0 / 0 | tarama |
| `drivers/kripto/x509_zincir.kem` | 214 | 14 | — | 1 / 0 / 0 | tarama |
| `drivers/nvme/cekirdek.kem` | 278 | 17 | — | — | tarama |
| `drivers/nvme/kayit.kem` | 29 | 6 | — | — | tarama |
| `drivers/nvme/kimlik.kem` | 27 | 3 | — | — | tarama |
| `drivers/nvme/komut.kem` | 89 | 10 | — | — | tarama |
| `drivers/ortak/aritmetik.kem` | 171 | 14 | — | 9 / 0 / 0 | tarama |
| `drivers/ortak/bayt.kem` | 132 | 22 | — | 2 / 0 / 0 | tarama |
| `drivers/ortak/gc.kem` | 34 | 3 | — | — | tarama |
| `drivers/ortak/harf.kem` | 20 | 3 | — | 0 / 0 / 1 | harf dönüşümü |
| `drivers/ortak/harf_veri.kem` | 62 | 10 | — | 2 / 1 / 0 | tarama |
| `drivers/ortak/utf8.kem` | 106 | 9 | — | 1 / 0 / 8 | kod noktası |
| `drivers/pci/donanim.kem` | 73 | 5 | — | 1 / 1 / 0 | tarama |
| `drivers/pci/surucu.kem` | 72 | 6 | — | — | tarama |
| `drivers/pci/yapilandirma.kem` | 62 | 4 | — | — | tarama |
| `drivers/rpi/genet.kem` | 153 | 6 | — | — | tarama |
| `drivers/rpi/pcie.kem` | 108 | 4 | — | — | tarama |
| `drivers/smp/islemci.kem` | 29 | 1 | — | — | tarama |
| `drivers/smp/kilit_model.kem` | 21 | 4 | — | — | tarama |
| `drivers/virtio/constants.kem` | 38 | 0 | — | — | tarama |
| `drivers/virtio/dokuzp.kem` | 372 | 27 | — | 11 / 1 / 2 | tarama |
| `drivers/virtio/features.kem` | 76 | 16 | — | — | tarama |
| `drivers/virtio/mock_transport.kem` | 185 | 21 | — | — | tarama |
| `drivers/virtio/status.kem` | 124 | 11 | — | — | tarama |
| `drivers/virtio/virtio_blk.kem` | 309 | 5 | — | — | tarama |
| `drivers/virtio/virtio_blk_config.kem` | 109 | 4 | — | — | tarama |
| `drivers/virtio/virtio_blk_oku.kem` | 198 | 2 | — | — | tarama |
| `drivers/virtio/virtio_mmio.kem` | 357 | 11 | — | — | tarama |
| `drivers/virtio/virtqueue_bind.kem` | 142 | 5 | — | — | tarama |
| `drivers/virtio/virtqueue_layout.kem` | 149 | 25 | — | — | tarama |
| `drivers/zaman/rtc.kem` | 66 | 6 | — | — | tarama |
| `drivers/zaman/saat.kem` | 48 | 7 | — | 1 / 0 / 0 | tarama |
| `drivers/zaman/takvim.kem` | 127 | 11 | — | 3 / 1 / 0 | tarama |
| `runtime/kdl_bare_heap.c` | 152 | 7 | — | — | tarama |
| `runtime/kdl_bolge.c` | 553 | 44 | — | — | tarama |
| `runtime/kdl_bolge.h` | 143 | 0 | — | — | tarama |
| `runtime/kdl_dizi.inc` | 302 | 28 | — | — | tarama |
| `runtime/kdl_gorev.c` | 247 | 15 | — | — | tarama |
| `runtime/kdl_kanal.c` | 67 | 5 | — | — | tarama |
| `runtime/kdl_kanal.h` | 40 | 0 | — | — | tarama |
| `runtime/kdl_kesme.c` | 817 | 21 | — | — | tarama |
| `runtime/kdl_metin_bare.c` | 40 | 2 | — | — | tarama |
| `runtime/kdl_mmio.h` | 78 | 0 | — | — | tarama |
| `runtime/kdl_mmu.c` | 148 | 5 | — | — | tarama |
| `runtime/kdl_panik.h` | 29 | 0 | — | — | tarama |
| `runtime/kdl_runtime.c` | 2871 | 185 | [90 · 2026-12-25](codex90_bulgular.md#L47) | — | tarama |
| `runtime/kdl_runtime_mmio.c` | 142 | 19 | — | — | tarama |
| `runtime/kdl_runtime_panik.c` | 67 | 3 | — | — | tarama |
| `runtime/kdl_runtime_uart_16550.c` | 206 | 12 | — | — | tarama |
| `runtime/kdl_runtime_uart_16550_mmio.c` | 33 | 3 | — | — | tarama |
| `runtime/kdl_runtime_uart_pl011.c` | 199 | 12 | — | — | tarama |
| `runtime/kdl_runtime_yazdir_bare.c` | 298 | 20 | — | — | tarama |
| `runtime/kdl_uart.h` | 131 | 0 | — | — | tarama |
| `runtime/kdl_virtio.c` | 184 | 7 | — | — | tarama |
| `runtime/kdl_virtio_net.c` | 180 | 7 | — | — | tarama |
| `runtime/kdl_yazdir_bare.h` | 58 | 0 | — | — | tarama |
| `runtime/kdl_yetki_bare.c` | 58 | 4 | — | — | tarama |
| `runtime/kdl_zaman.c` | 155 | 16 | — | — | tarama |
| `runtime/kem_ag_arm.kem` | 977 | 66 | [87 · 2026-12-25](codex87_bulgular.md#L57) | 7 / 0 / 0 | tarama |
| `runtime/kem_dizi_genis.kem` | 237 | 27 | — | — | tarama |
| `runtime/kem_dtb.kem` | 556 | 42 | — | 2 / 0 / 0 | tarama |
| `runtime/kem_elf.kem` | 268 | 13 | — | — | tarama |
| `runtime/kem_gorev.kem` | 713 | 37 | — | 1 / 0 / 0 | tarama |
| `runtime/kem_gorev_cekirdek.kem` | 333 | 23 | — | — | tarama |
| `runtime/kem_heap.kem` | 634 | 37 | — | 1 / 0 / 0 | tarama |
| `runtime/kem_kanal_abi.kem` | 24 | 1 | — | — | tarama |
| `runtime/kem_minifs.kem` | 74 | 4 | — | — | tarama |
| `runtime/kem_mmu.kem` | 778 | 45 | — | 1 / 0 / 0 | tarama |
| `runtime/kem_tahliye.kem` | 315 | 29 | — | — | tarama |
| `runtime/kem_virtio_blk.kem` | 230 | 20 | — | — | tarama |
| `runtime/kem_virtio_net.kem` | 217 | 12 | [84 · 2026-12-24](codex84_bulgular.md#L58) | — | tarama |
| `runtime/kem_zaman.kem` | 35 | 3 | — | — | tarama |
| `runtime/kullanici/x86_64/kem_ag.kem` | 84 | 16 | — | 4 / 0 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_basla.kem` | 54 | 6 | — | — | tarama |
| `runtime/kullanici/x86_64/kem_guven.kem` | 153 | 8 | — | 3 / 4 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_http.kem` | 326 | 22 | — | 2 / 0 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_metin_arac.kem` | 221 | 23 | — | 5 / 1 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_sis.kem` | 166 | 74 | — | 2 / 0 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_ssh_kanal.kem` | 266 | 13 | — | 3 / 2 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_ssh_kimlik.kem` | 171 | 10 | — | 3 / 3 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_ssh_konak.kem` | 135 | 9 | — | 4 / 2 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_ssh_sftp.kem` | 248 | 12 | — | 4 / 0 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_ssh_terminal.kem` | 47 | 3 | — | — | tarama |
| `runtime/kullanici/x86_64/kem_ssh_ulasim.kem` | 492 | 27 | — | 3 / 0 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_ssh_yon.kem` | 137 | 7 | — | 1 / 3 / 0 | tarama |
| `runtime/kullanici/x86_64/kem_tls.kem` | 32 | 8 | — | — | tarama |
| `runtime/mimari/arm64/kem_bariyer.kem` | 27 | 4 | — | — | tarama |
| `runtime/mimari/arm64/kem_blok_hw.kem` | 386 | 22 | — | — | tarama |
| `runtime/mimari/arm64/kem_cerceve_hw.kem` | 131 | 8 | — | — | tarama |
| `runtime/mimari/arm64/kem_dosya_abi.kem` | 37 | 26 | — | — | tarama |
| `runtime/mimari/arm64/kem_fd_hw.kem` | 652 | 39 | — | 5 / 1 / 0 | tarama |
| `runtime/mimari/arm64/kem_gic_eski_hw.kem` | 39 | 2 | — | — | tarama |
| `runtime/mimari/arm64/kem_gic_hw.kem` | 218 | 16 | — | — | tarama |
| `runtime/mimari/arm64/kem_gorev_hw.kem` | 112 | 15 | — | — | tarama |
| `runtime/mimari/arm64/kem_ipi_hw.kem` | 79 | 5 | — | — | tarama |
| `runtime/mimari/arm64/kem_kesif.kem` | 22 | 1 | — | — | tarama |
| `runtime/mimari/arm64/kem_kilit_hw.kem` | 111 | 10 | — | — | tarama |
| `runtime/mimari/arm64/kem_panik_hw.kem` | 68 | 7 | — | — | tarama |
| `runtime/mimari/arm64/kem_platform.kem` | 23 | 0 | — | — | tarama |
| `runtime/mimari/arm64/kem_smp_hw.kem` | 304 | 17 | — | — | tarama |
| `runtime/mimari/arm64/kem_surec_hw.kem` | 437 | 30 | — | — | tarama |
| `runtime/mimari/arm64/kem_tlb_hw.kem` | 33 | 3 | — | — | tarama |
| `runtime/mimari/arm64/kem_uart.kem` | 15 | 2 | — | — | tarama |
| `runtime/mimari/arm64/kem_vfs_hw.kem` | 5156 | 272 | — | 70 / 14 / 33 | tarama |
| `runtime/mimari/arm64/kem_zaman_hw.kem` | 109 | 9 | — | — | tarama |
| `runtime/mimari/arm64/kullanici/ir_calisma.kem` | 54 | 15 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/arm64/kullanici/kem_arac_svc.kem` | 86 | 15 | — | 2 / 0 / 0 | tarama |
| `runtime/mimari/arm64/kullanici/kem_llvm.kem` | 64 | 10 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/arm64/kullanici/kem_token.kem` | 32 | 2 | — | — | tarama |
| `runtime/mimari/arm64/rpi/dwc2.kem` | 119 | 8 | — | — | tarama |
| `runtime/mimari/arm64/rpi/fat.kem` | 143 | 7 | — | — | tarama |
| `runtime/mimari/arm64/rpi/gic.kem` | 9 | 1 | — | — | tarama |
| `runtime/mimari/arm64/rpi/kabuk.kem` | 147 | 11 | [67 · 2026-12-20](codex67_bulgular.md#L37) | 1 / 0 / 0 | tarama |
| `runtime/mimari/arm64/rpi/kesif.kem` | 195 | 12 | — | — | tarama |
| `runtime/mimari/arm64/rpi/kesme.kem` | 57 | 2 | — | — | tarama |
| `runtime/mimari/arm64/rpi/sd.kem` | 130 | 7 | — | — | tarama |
| `runtime/mimari/arm64/rpi/seri.kem` | 73 | 5 | — | — | tarama |
| `runtime/mimari/arm64/rpi/smp.kem` | 59 | 5 | — | — | tarama |
| `runtime/mimari/arm64/rpi/video.kem` | 112 | 6 | — | — | tarama |
| `runtime/mimari/x86_64/kem_acpi_uefi.kem` | 214 | 14 | — | — | tarama |
| `runtime/mimari/x86_64/kem_apic_hw.kem` | 886 | 67 | [89 · 2026-12-25](codex89_bulgular.md#L110) | — | tarama |
| `runtime/mimari/x86_64/kem_bariyer.kem` | 11 | 1 | — | — | tarama |
| `runtime/mimari/x86_64/kem_bellek_harita.kem` | 392 | 27 | — | — | tarama |
| `runtime/mimari/x86_64/kem_ekran_bga.kem` | 296 | 27 | — | 2 / 0 / 2 | tarama |
| `runtime/mimari/x86_64/kem_ekran_gop.kem` | 8 | 1 | — | — | tarama |
| `runtime/mimari/x86_64/kem_gc_yurut.kem` | 219 | 16 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kem_gorev_hw.kem` | 202 | 21 | — | — | tarama |
| `runtime/mimari/x86_64/kem_guc_hw.kem` | 297 | 21 | [85 · 2026-12-24](codex85_bulgular.md#L38) | — | tarama |
| `runtime/mimari/x86_64/kem_kesif.kem` | 14 | 1 | — | — | tarama |
| `runtime/mimari/x86_64/kem_kilit_hw.kem` | 123 | 15 | — | — | tarama |
| `runtime/mimari/x86_64/kem_mmu_hw.kem` | 838 | 55 | — | 6 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kem_pci_adres.kem` | 9 | 2 | — | — | tarama |
| `runtime/mimari/x86_64/kem_pci_hw.kem` | 228 | 28 | — | — | tarama |
| `runtime/mimari/x86_64/kem_platform.kem` | 88 | 4 | — | — | tarama |
| `runtime/mimari/x86_64/kem_ps2_hw.kem` | 225 | 26 | — | — | tarama |
| `runtime/mimari/x86_64/kem_pvh.kem` | 48 | 3 | — | — | tarama |
| `runtime/mimari/x86_64/kem_ring3_hw.kem` | 110 | 7 | — | — | tarama |
| `runtime/mimari/x86_64/kem_rtc_hw.kem` | 71 | 9 | — | — | tarama |
| `runtime/mimari/x86_64/kem_surec_hw.kem` | 945 | 67 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kem_uart.kem` | 259 | 28 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kem_uefi.kem` | 98 | 12 | — | — | tarama |
| `runtime/mimari/x86_64/kem_zaman_hw.kem` | 83 | 8 | — | — | tarama |
| `runtime/mimari/x86_64/kullanici/ir_calisma.kem` | 45 | 10 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kullanici/kem_fark.kem` | 319 | 24 | — | 5 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kullanici/kem_kullanici_arac.kem` | 129 | 14 | — | 1 / 0 / 0 | tarama |
| `runtime/mimari/x86_64/kullanici/kem_metin_elf.kem` | 83 | 7 | — | — | tarama |
| `runtime/mimari/x86_64/kullanici/kem_surec_abi.kem` | 40 | 18 | — | — | tarama |

### Çizim, giriş, uygulamalar ve kabuk

71 dosya, 32712 satır, 1754 işlev.

| Dosya | Satır | İşlev | Son kayıt | Boy / kes / UTF-8 | Okuma |
|---|---:|---:|---|---|---|
| `drivers/duzenle/islem.kem` | 220 | 28 | — | 3 / 0 / 2 | tarama |
| `drivers/duzenle/renk.kem` | 120 | 8 | — | 1 / 0 / 0 | tarama |
| `drivers/duzenle/tampon.kem` | 181 | 20 | — | 1 / 0 / 0 | tarama |
| `drivers/ekran/cerceve.kem` | 84 | 9 | — | — | tarama |
| `drivers/ekran/cizim.kem` | 92 | 8 | — | — | tarama |
| `drivers/ekran/font_tr16.kem` | 187 | 3 | — | 1 / 0 / 0 | tarama |
| `drivers/ekran/girdi.kem` | 18 | 2 | — | — | tarama |
| `drivers/ekran/istem.kem` | 28 | 1 | — | 1 / 2 / 0 | alanlar |
| `drivers/ekran/izleme.kem` | 124 | 9 | — | 1 / 0 / 0 | etiketler |
| `drivers/ekran/konsol.kem` | 272 | 22 | — | 1 / 0 / 2 | hücreler |
| `drivers/ekran/ornek.kem` | 13 | 1 | — | — | tarama |
| `drivers/ekran/pencere.kem` | 699 | 42 | — | — | tarama |
| `drivers/ekran/tarama.kem` | 14 | 3 | — | — | tarama |
| `drivers/ekran/vt.kem` | 335 | 23 | — | 3 / 0 / 9 | tarama |
| `drivers/ekran/yazi.kem` | 55 | 3 | — | 0 / 0 / 1 | tarama |
| `drivers/ekran/yazi_gri.kem` | 21 | 2 | — | — | tarama |
| `drivers/ekran/yuzey.kem` | 112 | 12 | — | — | tarama |
| `drivers/girdi/halka.kem` | 24 | 5 | — | — | tarama |
| `drivers/girdi/imlec.kem` | 35 | 3 | — | — | tarama |
| `drivers/girdi/klavye_tablo.kem` | 24 | 1 | — | — | tarama |
| `drivers/girdi/klavye_us.kem` | 58 | 3 | — | — | tarama |
| `drivers/girdi/satir.kem` | 249 | 22 | — | 5 / 2 / 11 | tarama |
| `drivers/girdi/secim.kem` | 44 | 5 | — | — | tarama |
| `drivers/girdi/seri_tus.kem` | 63 | 3 | — | — | tarama |
| `drivers/girdi/terminal_tus.kem` | 26 | 1 | — | 1 / 0 / 0 | tarama |
| `drivers/ps2/fare.kem` | 39 | 2 | — | — | tarama |
| `drivers/ps2/klavye_tr.kem` | 282 | 14 | — | 1 / 0 / 0 | tarama |
| `drivers/sim/kabuk.kem` | 48 | 3 | — | 3 / 2 / 2 | tarama |
| `drivers/uygulama/ayarlar.kem` | 351 | 23 | — | 13 / 9 / 0 | tarama |
| `drivers/uygulama/bicim.kem` | 139 | 9 | — | 8 / 5 / 0 | B99-01 |
| `drivers/uygulama/bul.kem` | 104 | 9 | — | 3 / 0 / 3 | harf katlama |
| `drivers/uygulama/degistir.kem` | 161 | 9 | [90 · 2026-12-25](codex90_bulgular.md#L6) | 10 / 9 / 0 | tarama |
| `drivers/uygulama/durum.kem` | 74 | 5 | — | 7 / 1 / 0 | desen adımı |
| `drivers/uygulama/gezgin.kem` | 14 | 2 | — | 2 / 0 / 0 | ad ve kip |
| `drivers/uygulama/hesap_tablo.kem` | 148 | 13 | — | 1— | tarama |
| `drivers/uygulama/hesapla.kem` | 5 | 3 | — | — | tarama |
| `drivers/uygulama/html_metin.kem` | 344 | 22 | — | 2 / 0 / 4 | tarama |
| `drivers/uygulama/ilk_acilis.kem` | 60 | 7 | — | 2 / 2 / 0 | tarama |
| `drivers/uygulama/kayan.kem` | 198 | 19 | — | 9 / 7 / 0 | tarama |
| `drivers/uygulama/kelime_avi.kem` | 95 | 10 | — | 2 / 0 / 0 | tarama |
| `drivers/uygulama/kullanici.kem` | 181 | 13 | — | 12 / 2 / 2 | tarama |
| `drivers/uygulama/masa_menu.kem` | 110 | 5 | — | 3 / 1 / 0 | tarama |
| `drivers/uygulama/metin_arac.kem` | 196 | 15 | — | 6 / 0 / 2 | tarama |
| `drivers/uygulama/notlar.kem` | 122 | 12 | — | 7 / 3 / 3 | satır ve arama |
| `drivers/uygulama/ozet.kem` | 227 | 14 | — | 0 / 2 / 0 | tarama |
| `drivers/uygulama/yilan.kem` | 69 | 6 | — | — | tarama |
| `test/ornekler/kem_os.kem` | 1002 | 30 | — | 1 / 0 / 0 | tarama |
| `test/ornekler/kem_os_algoritma.kem` | 1060 | 61 | — | — | tarama |
| `test/ornekler/kem_os_cekirdek_ortak.kem` | 139 | 3 | — | — | tarama |
| `test/ornekler/kem_os_iz_adlari.kem` | 14 | 1 | — | — | tarama |
| `test/ornekler/kem_os_kabuk_ikame.kem` | 150 | 9 | — | 9 / 2 / 0 | tarama |
| `test/ornekler/kem_os_kilavuz_indeks.kem` | 5 | 0 | — | — | tarama |
| `test/ornekler/kem_os_resim.kem` | 38 | 3 | — | — | tarama |
| `test/ornekler/kem_os_vfs_ortak.kem` | 3735 | 212 | — | 97 / 41 / 4 | tarama |
| `test/ornekler/kem_os_x86.kem` | 858 | 7 | — | — | tarama |
| `test/ornekler/kem_os_x86_ahci.kem` | 80 | 5 | — | — | tarama |
| `test/ornekler/kem_os_x86_blok.kem` | 51 | 3 | — | — | tarama |
| `test/ornekler/kem_os_x86_blok_ortak.kem` | 1284 | 90 | — | — | tarama |
| `test/ornekler/kem_os_x86_ekran.kem` | 47 | 2 | — | — | tarama |
| `test/ornekler/kem_os_x86_guc.kem` | 13 | 1 | — | — | tarama |
| `test/ornekler/kem_os_x86_heap_uzat.kem` | 94 | 5 | — | 1 / 0 / 0 | tarama |
| `test/ornekler/kem_os_x86_istisna.kem` | 41 | 2 | — | — | tarama |
| `test/ornekler/kem_os_x86_kabuk.kem` | 14937 | 698 | [86 · 2026-12-24](codex86_bulgular.md#L24) | 209 / 65 / 35 | yol dilimleri |
| `test/ornekler/kem_os_x86_nvme.kem` | 80 | 5 | — | — | tarama |
| `test/ornekler/kem_os_x86_panik.kem` | 23 | 2 | — | — | tarama |
| `test/ornekler/kem_os_x86_ps2.kem` | 10 | 1 | — | — | tarama |
| `test/ornekler/kem_os_x86_surec_abi.kem` | 26 | 2 | — | — | tarama |
| `test/ornekler/kem_os_x86_tahliye.kem` | 126 | 11 | — | 1 / 0 / 0 | tarama |
| `test/ornekler/kem_os_x86_uefi.kem` | 71 | 4 | — | — | tarama |
| `test/ornekler/kem_os_x86_usb.kem` | 109 | 10 | — | 3 / 0 / 0 | tarama |
| `test/ornekler/kem_os_x86_vfs_ortak.kem` | 2654 | 133 | — | 14 / 3 / 3 | ekran çağrısı |

### Ek havuz · kullanıcı programları

121 dosya, 22220 satır, 1136 işlev.

| Dosya | Satır | İşlev | Son kayıt | Boy / kes / UTF-8 | Okuma |
|---|---:|---:|---|---|---|
| `test/kullanici/ag.kem` | 38 | 3 | — | — | tarama |
| `test/kullanici/agacden.kem` | 62 | 4 | — | — | tarama |
| `test/kullanici/agakim.kem` | 24 | 1 | — | — | tarama |
| `test/kullanici/alanla.kem` | 147 | 11 | — | 4 / 6 / 0 | tarama |
| `test/kullanici/bicimle.kem` | 30 | 4 | — | 1 / 0 / 0 | B99-01 çağrısı |
| `test/kullanici/bolme.kem` | 5 | 1 | — | — | tarama |
| `test/kullanici/boruden.kem` | 15 | 1 | — | — | tarama |
| `test/kullanici/bul.kem` | 76 | 3 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/buyukelf.kem` | 65 | 3 | — | — | tarama |
| `test/kullanici/cevir.kem` | 95 | 5 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/ciz.kem` | 72 | 4 | — | — | tarama |
| `test/kullanici/cozumle.kem` | 5 | 1 | — | — | tarama |
| `test/kullanici/daha.kem` | 133 | 9 | — | 1 / 0 / 0 | arama girişi |
| `test/kullanici/dalga43_gorev_yuku.kem` | 7 | 1 | — | — | tarama |
| `test/kullanici/dalga50_izin_olcum.kem` | 36 | 2 | — | — | tarama |
| `test/kullanici/dalga50_oturum_tanik.kem` | 29 | 1 | — | 2 / 1 / 0 | tarama |
| `test/kullanici/degistir.kem` | 51 | 1 | — | — | tarama |
| `test/kullanici/diff.kem` | 3 | 1 | — | — | tarama |
| `test/kullanici/dosyalar.kem` | 460 | 24 | — | 12 / 0 / 1 | B99-02 |
| `test/kullanici/duzenle.kem` | 308 | 10 | — | 6 / 3 / 1 | satır numarası |
| `test/kullanici/echo.kem` | 9 | 1 | — | — | tarama |
| `test/kullanici/ekranden.kem` | 16 | 1 | — | — | tarama |
| `test/kullanici/ext2_dolu_deney.kem` | 11 | 1 | — | — | tarama |
| `test/kullanici/fark.kem` | 3 | 1 | — | — | tarama |
| `test/kullanici/goster.kem` | 364 | 19 | — | 1 / 1 / 1 | tarama |
| `test/kullanici/grep.kem` | 133 | 6 | — | 8 / 3 / 0 | tarama |
| `test/kullanici/guven.kem` | 34 | 1 | — | — | tarama |
| `test/kullanici/head.kem` | 17 | 1 | — | — | tarama |
| `test/kullanici/herbiri.kem` | 108 | 6 | — | 1 / 1 / 0 | tarama |
| `test/kullanici/hesap.kem` | 86 | 4 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/hesapla.kem` | 9 | 1 | — | — | tarama |
| `test/kullanici/indir.kem` | 340 | 10 | — | 16 / 4 / 0 | tarama |
| `test/kullanici/ir_kesir.c` | 77 | 5 | — | — | tarama |
| `test/kullanici/isden.kem` | 22 | 1 | — | — | tarama |
| `test/kullanici/izden.kem` | 22 | 2 | — | — | tarama |
| `test/kullanici/izin.kem` | 11 | 1 | — | — | tarama |
| `test/kullanici/izlemeyuk.kem` | 6 | 1 | — | — | tarama |
| `test/kullanici/kaynakden.kem` | 30 | 1 | — | — | tarama |
| `test/kullanici/kedi.kem` | 20 | 1 | — | — | tarama |
| `test/kullanici/kelime_avi.kem` | 86 | 7 | — | — | tarama |
| `test/kullanici/kemgu.kem` | 272 | 7 | — | 3 / 3 / 0 | tarama |
| `test/kullanici/kemgu_arm_llvm.kem.in` | 5 | 1 | — | — | tarama |
| `test/kullanici/kemgu_denetim.kem.in` | 30 | 2 | — | — | tarama |
| `test/kullanici/kemgu_kesir_abi.c` | 128 | 13 | — | — | tarama |
| `test/kullanici/kemgu_ondalik.c` | 283 | 16 | — | — | tarama |
| `test/kullanici/kes.kem` | 117 | 6 | — | 4 / 4 / 0 | alanlar |
| `test/kullanici/kilavuz/aktarornek.kem` | 6 | 1 | — | — | tarama |
| `test/kullanici/kilavuz/bekleornek.kem` | 28 | 2 | — | — | tarama |
| `test/kullanici/kilavuz/ilk.kem` | 4 | 1 | — | — | tarama |
| `test/kullanici/kilavuz/okuornek.kem` | 13 | 1 | — | — | tarama |
| `test/kullanici/kilavuz/olayornek.kem` | 9 | 1 | — | — | tarama |
| `test/kullanici/kilavuz/pencere.kem` | 40 | 3 | — | — | tarama |
| `test/kullanici/kilavuz/yakornek.kem` | 8 | 1 | — | — | tarama |
| `test/kullanici/kilavuz/yankiornek.kem` | 15 | 1 | — | — | tarama |
| `test/kullanici/kilitle.kem` | 33 | 2 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/masaustu.kem` | 9162 | 440 | [78 · 2026-12-22](codex78_bulgular.md#L46) | 137 / 40 / 18 | ayar ve izleyici |
| `test/kullanici/merhaba.kem` | 29 | 1 | — | — | tarama |
| `test/kullanici/metin_esit.kem` | 8 | 1 | — | — | tarama |
| `test/kullanici/nc.kem` | 78 | 3 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/notlar.kem` | 175 | 13 | — | 6 / 0 / 0 | tarama |
| `test/kullanici/ortamden.kem` | 17 | 1 | — | — | tarama |
| `test/kullanici/paket.kem` | 315 | 25 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/paralel.kem` | 101 | 9 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/parcalar/ir_arm64.kem` | 290 | 20 | — | — | tarama |
| `test/kullanici/parcalar/ir_arm_giris.kem` | 50 | 9 | — | — | tarama |
| `test/kullanici/parcalar/ir_arm_kaynak.kem` | 12 | 1 | — | — | tarama |
| `test/kullanici/parcalar/ir_elf.kem` | 1455 | 66 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/parcalar/ir_olc.kem` | 46 | 2 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/parcalar/ir_x86_64.kem` | 47 | 2 | — | — | tarama |
| `test/kullanici/parcalar/kemgu_arac_metin.kem` | 86 | 5 | — | 8 / 0 / 0 | tarama |
| `test/kullanici/ping.kem` | 34 | 2 | — | — | tarama |
| `test/kullanici/resim.kem` | 128 | 5 | — | 1 / 1 / 0 | tarama |
| `test/kullanici/saat.kem` | 73 | 6 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/say.kem` | 89 | 2 | — | 6 / 0 / 0 | tarama |
| `test/kullanici/sinyal.kem` | 28 | 2 | — | — | tarama |
| `test/kullanici/smpden.kem` | 74 | 5 | — | — | tarama |
| `test/kullanici/sohbet.kem` | 59 | 3 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/soketdeney.kem` | 129 | 9 | — | — | tarama |
| `test/kullanici/sort.kem` | 197 | 10 | — | 3 / 3 / 0 | tarama |
| `test/kullanici/ssh-anahtar.kem` | 61 | 4 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/ssh.kem` | 130 | 7 | [37 · 2026-12-11](codex37_bulgular.md#L61) | 4 / 0 / 0 | tarama |
| `test/kullanici/sunucu.kem` | 429 | 21 | — | 14 / 6 / 0 | tarama |
| `test/kullanici/surecden.kem` | 101 | 3 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/tablo.kem` | 455 | 21 | — | 10 / 0 / 8 | tarama |
| `test/kullanici/tail.kem` | 38 | 1 | — | — | tarama |
| `test/kullanici/tarayici/baglanti.kem` | 175 | 12 | — | 15 / 9 / 0 | tarama |
| `test/kullanici/tarayici/blok.kem` | 102 | 7 | — | 3 / 1 / 0 | tarama |
| `test/kullanici/tarayici/boya.kem` | 187 | 8 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/tarayici/butce.kem` | 50 | 0 | — | — | tarama |
| `test/kullanici/tarayici/cerez.kem` | 138 | 7 | — | 15 / 5 / 0 | tarama |
| `test/kullanici/tarayici/css.kem` | 202 | 10 | — | 4 / 0 / 0 | tarama |
| `test/kullanici/tarayici/dis.kem` | 116 | 4 | — | 3 / 1 / 0 | tarama |
| `test/kullanici/tarayici/dokum.kem` | 38 | 2 | — | — | tarama |
| `test/kullanici/tarayici/dom.kem` | 157 | 10 | — | 4 / 1 / 0 | tarama |
| `test/kullanici/tarayici/form.kem` | 197 | 10 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/tarayici/gezin.kem` | 71 | 4 | — | 5 / 1 / 1 | tarama |
| `test/kullanici/tarayici/gonder.kem` | 83 | 5 | — | 10 / 3 / 0 | tarama |
| `test/kullanici/tarayici/html.kem` | 219 | 14 | — | 6 / 0 / 0 | tarama |
| `test/kullanici/tarayici/icerik.kem` | 100 | 7 | — | 4 / 2 / 0 | tarama |
| `test/kullanici/tarayici/indirme.kem` | 45 | 3 | — | 3 / 4 / 0 | tarama |
| `test/kullanici/tarayici/kaynak.kem` | 66 | 10 | [52 · 2026-12-17](codex52_bulgular.md#L11) | 2 / 0 / 1 | tarama |
| `test/kullanici/tarayici/kutu.kem` | 99 | 4 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/tarayici/liste.kem` | 78 | 3 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/tarayici/metin_sec.kem` | 102 | 6 | — | 7 / 4 / 0 | tarama |
| `test/kullanici/tarayici/okuma.kem` | 328 | 18 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/tarayici/onbellek.kem` | 89 | 6 | — | 6 / 2 / 0 | tarama |
| `test/kullanici/tarayici/resim.kem` | 70 | 4 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/tarayici/sec.kem` | 83 | 5 | — | 3 / 1 / 0 | tarama |
| `test/kullanici/tarayici/sinir.kem` | 17 | 0 | — | — | tarama |
| `test/kullanici/tarayici/stil.kem` | 221 | 13 | — | 12 / 3 / 0 | tarama |
| `test/kullanici/tarayici/tablo.kem` | 128 | 2 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/tarayici/yerlesim.kem` | 546 | 20 | — | 1 / 1 / 0 | tarama |
| `test/kullanici/tee.kem` | 46 | 2 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/teshis.kem` | 24 | 2 | — | 1 / 0 / 0 | tarama |
| `test/kullanici/tftp.kem` | 79 | 4 | — | — | tarama |
| `test/kullanici/tls.kem` | 82 | 3 | — | 0 / 0 / 1 | tarama |
| `test/kullanici/tus.kem` | 31 | 2 | — | — | tarama |
| `test/kullanici/uniq.kem` | 57 | 2 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/wc.kem` | 57 | 2 | — | 3 / 0 / 0 | tarama |
| `test/kullanici/yazdene.kem` | 64 | 2 | — | 2 / 0 / 0 | tarama |
| `test/kullanici/yilan.kem` | 121 | 5 | — | 7 / 2 / 0 | tarama |

### Ek havuz · QEMU kâhinleri

417 dosya, 48429 satır, 2147 işlev.

| Dosya | Satır | İşlev | Son kayıt | Uyku / assert | Okuma |
|---|---:|---:|---|---|---|
| `tests/qemu/acilis_karar.py` | 96 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/acilis_kaydi.py` | 50 | 2 | — | 0 / 6 | tarama |
| `tests/qemu/acilis_suresi.py` | 146 | 9 | — | 0 / 6 | tarama |
| `tests/qemu/acpi_uefi_kahin.py` | 42 | 3 | — | 0 / 7 | tarama |
| `tests/qemu/ag_arac_es.py` | 119 | 4 | — | 0 / 16 | tarama |
| `tests/qemu/ag_arac_kahin.py` | 161 | 9 | — | 0 / 25 | tarama |
| `tests/qemu/ag_arm_derle.py` | 85 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/ag_arm_kahin.py` | 131 | 6 | — | 0 / 8 | tarama |
| `tests/qemu/ag_arp_sessiz.py` | 9 | 0 | — | 0 / 1 | tarama |
| `tests/qemu/ag_dayaniklilik.py` | 91 | 4 | — | 0 / 9 | tarama |
| `tests/qemu/ag_dns_kahin.py` | 152 | 7 | — | 0 / 14 | tarama |
| `tests/qemu/ag_es.py` | 265 | 25 | — | 0 / 0 | tarama |
| `tests/qemu/ag_es_test.py` | 135 | 6 | — | 0 / 4 | tarama |
| `tests/qemu/ag_gercek_sinir.py` | 143 | 7 | — | 0 / 15 | tarama |
| `tests/qemu/ag_http_ham_es.py` | 143 | 9 | — | 0 / 5 | tarama |
| `tests/qemu/ag_http_kahin.py` | 693 | 27 | [40 · 2026-12-12](codex40_bulgular.md#L245) | 0 / 69 | tarama |
| `tests/qemu/ag_iki_konuk.py` | 208 | 8 | — | 0 / 20 | tarama |
| `tests/qemu/ag_l3_kahin.py` | 163 | 8 | — | 0 / 19 | tarama |
| `tests/qemu/ag_ntp_kahin.py` | 111 | 5 | — | 1 / 16 | bekleme |
| `tests/qemu/ag_paket_buyuk.py` | 47 | 1 | — | 0 / 6 | tarama |
| `tests/qemu/ag_paket_kahin.py` | 175 | 9 | — | 0 / 36 | tarama |
| `tests/qemu/ag_parca_kahin.py` | 110 | 6 | — | 0 / 16 | tarama |
| `tests/qemu/ag_pc_matris.py` | 69 | 1 | — | 0 / 11 | tarama |
| `tests/qemu/ag_saglamlik_tel.py` | 270 | 7 | — | 1 / 17 | bekleme |
| `tests/qemu/ag_soket_kahin.py` | 179 | 6 | — | 0 / 13 | tarama |
| `tests/qemu/ag_tablo_imaj.py` | 16 | 0 | — | 0 / 1 | tarama |
| `tests/qemu/ag_tcp_kahin.py` | 178 | 5 | — | 0 / 22 | tarama |
| `tests/qemu/ag_tcp_kayip.py` | 208 | 6 | — | 0 / 21 | tarama |
| `tests/qemu/ag_tcp_secenek.py` | 376 | 11 | — | 0 / 45 | tarama |
| `tests/qemu/ag_tftp_kahin.py` | 229 | 10 | — | 0 / 21 | tarama |
| `tests/qemu/ag_udp_kahin.py` | 174 | 4 | — | 0 / 19 | tarama |
| `tests/qemu/ag_usb_kahin.py` | 83 | 2 | — | 0 / 12 | tarama |
| `tests/qemu/akicilik89.py` | 114 | 3 | — | 0 / 3 | tarama |
| `tests/qemu/apic_kahin.py` | 91 | 4 | — | 0 / 24 | tarama |
| `tests/qemu/arac16_kahin.py` | 196 | 8 | — | 0 / 15 | tarama |
| `tests/qemu/arm_acilis_suresi.py` | 36 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/arm_ag_yalitim.py` | 125 | 5 | — | 0 / 9 | okuyucu |
| `tests/qemu/arm_bag_nesli.py` | 50 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/arm_bellek_kahin.py` | 73 | 2 | — | 0 / 10 | tarama |
| `tests/qemu/arm_blok_kahin.py` | 98 | 4 | — | 0 / 4 | tarama |
| `tests/qemu/arm_deney_derle.py` | 15 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/arm_dtb.py` | 56 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/arm_dtb_ornegi.py` | 42 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/arm_fat_kahin.py` | 106 | 5 | — | 0 / 8 | tarama |
| `tests/qemu/arm_fd_kahin.py` | 34 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/arm_fd_yalitim.py` | 37 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/arm_gic_kahin.py` | 79 | 2 | — | 0 / 10 | tarama |
| `tests/qemu/arm_ipi_kahin.py` | 62 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/arm_kabuk_kahin.py` | 47 | 1 | — | 0 / 4 | tarama |
| `tests/qemu/arm_kabuk_parite.py` | 271 | 11 | — | 0 / 20 | tarama |
| `tests/qemu/arm_kilit_kahin.py` | 184 | 8 | — | 0 / 15 | tarama |
| `tests/qemu/arm_kuyruk_kahin.py` | 58 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/arm_mcs_kahin.py` | 129 | 4 | — | 1 / 1 | bekleme |
| `tests/qemu/arm_nvme_kahin.py` | 58 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/arm_omur_kahin.py` | 109 | 3 | — | 0 / 10 | tarama |
| `tests/qemu/arm_paralel_kahin.py` | 86 | 4 | — | 0 / 5 | tarama |
| `tests/qemu/arm_paralel_tara.py` | 55 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/arm_ramfb_kahin.py` | 90 | 3 | — | 0 / 4 | tarama |
| `tests/qemu/arm_saglamlik_kahin.py` | 60 | 4 | — | 0 / 7 | tarama |
| `tests/qemu/arm_smp_kahin.py` | 264 | 14 | [74 · 2026-12-21](codex74_bulgular.md#L29) | 0 / 32 | tarama |
| `tests/qemu/arm_surec_kahin.py` | 64 | 1 | — | 0 / 7 | tarama |
| `tests/qemu/arm_tlb_kahin.py` | 50 | 2 | — | 0 / 6 | tarama |
| `tests/qemu/arm_tlb_yayin.py` | 46 | 1 | — | 0 / 6 | tarama |
| `tests/qemu/arm_usb_kahin.py` | 80 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/arm_yigin_kahin.py` | 46 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/arm_zaman_kahin.py` | 116 | 7 | — | 0 / 8 | tarama |
| `tests/qemu/bekle.py` | 178 | 19 | — | 1 / 0 | bekleme |
| `tests/qemu/belge15_kahin.py` | 116 | 5 | — | 0 / 3 | tarama |
| `tests/qemu/blok_kahin.py` | 27 | 0 | — | 0 / 4 | tarama |
| `tests/qemu/bm_ekran.py` | 70 | 5 | — | 0 / 2 | tarama |
| `tests/qemu/bm_istisna.py` | 56 | 3 | — | 0 / 9 | tarama |
| `tests/qemu/bm_kabuk.py` | 126 | 10 | — | 0 / 9 | tarama |
| `tests/qemu/bm_panik.py` | 41 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/bm_ps2.py` | 43 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/bm_uefi.py` | 206 | 7 | [63 · 2026-12-19](codex63_bulgular.md#L19) | 0 / 30 | tarama |
| `tests/qemu/boru_kahin.py` | 297 | 9 | — | 0 / 9 | tarama |
| `tests/qemu/bozuk_elf_kahin.py` | 27 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/calisma_dizini.py` | 69 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/cpu_cekisme.py` | 104 | 8 | — | 0 / 0 | tarama |
| `tests/qemu/dalga12_fat.py` | 98 | 6 | — | 0 / 10 | tarama |
| `tests/qemu/dalga12_imaj.py` | 228 | 11 | — | 0 / 4 | tarama |
| `tests/qemu/dalga12_kahin.py` | 713 | 43 | [88 · 2026-12-25](codex88_bulgular.md#L30) | 1 / 55 | bekleme |
| `tests/qemu/dalga26_uygulama.py` | 188 | 12 | — | 0 / 15 | panel pikselleri |
| `tests/qemu/dalga27_acilis.py` | 27 | 1 | — | 0 / 1 | tarama |
| `tests/qemu/dalga27_acilis_ekran.py` | 61 | 4 | — | 0 / 8 | tarama |
| `tests/qemu/dalga27_arm_ag_kahin.py` | 163 | 5 | — | 0 / 8 | tarama |
| `tests/qemu/dalga27_istatistik_kahin.py` | 84 | 4 | — | 0 / 10 | tarama |
| `tests/qemu/dalga27_sohbet_kahin.py` | 46 | 2 | — | 0 / 4 | tarama |
| `tests/qemu/dalga27_tcp32_kahin.py` | 79 | 3 | — | 0 / 9 | tarama |
| `tests/qemu/dalga28_arm_acilis_kahin.py` | 92 | 3 | — | 0 / 7 | tarama |
| `tests/qemu/dalga28_arm_ext2_kahin.py` | 68 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga28_arm_izleme_kahin.py` | 100 | 3 | — | 0 / 8 | tarama |
| `tests/qemu/dalga28_arsiv_kahin.py` | 58 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga28_betik_kahin.py` | 62 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga28_daha_kahin.py` | 61 | 4 | — | 0 / 1 | tarama |
| `tests/qemu/dalga28_ext2_fsck_kahin.py` | 73 | 3 | — | 0 / 7 | tarama |
| `tests/qemu/dalga28_gzip_kahin.py` | 54 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga28_gzip_yaz_kahin.py` | 46 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/dalga28_ortam_kahin.py` | 37 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga28_tablo_kahin.py` | 45 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga28_targz_kahin.py` | 44 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/dalga29_alan_kahin.py` | 96 | 6 | — | 0 / 4 | tarama |
| `tests/qemu/dalga29_arac_kahin.py` | 122 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/dalga29_arm_ag_kahin.py` | 124 | 5 | — | 0 / 7 | tarama |
| `tests/qemu/dalga29_arm_dosya_kahin.py` | 95 | 3 | — | 0 / 10 | tarama |
| `tests/qemu/dalga29_bmp_kahin.py` | 97 | 5 | — | 0 / 3 | tarama |
| `tests/qemu/dalga29_ciz_kahin.py` | 62 | 3 | — | 0 / 0 | tarama |
| `tests/qemu/dalga29_dns6_kahin.py` | 67 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/dalga29_durum_kahin.py` | 45 | 1 | — | 0 / 1 | tarama |
| `tests/qemu/dalga29_ext4_kahin.py` | 61 | 2 | — | 0 / 7 | tarama |
| `tests/qemu/dalga29_fare_kahin.py` | 59 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/dalga29_fark_r_kahin.py` | 62 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/dalga29_grup_kahin.py` | 76 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga29_htree_kahin.py` | 65 | 3 | — | 0 / 8 | tarama |
| `tests/qemu/dalga29_ipv6_kahin.py` | 230 | 13 | — | 0 / 36 | tarama |
| `tests/qemu/dalga29_ses_kahin.py` | 83 | 3 | — | 0 / 8 | tarama |
| `tests/qemu/dalga29_wav_cal_kahin.py` | 75 | 3 | — | 0 / 4 | tarama |
| `tests/qemu/dalga30_arm6_kahin.py` | 156 | 4 | — | 0 / 17 | tarama |
| `tests/qemu/dalga30_armmedya_kahin.py` | 61 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/dalga30_bul_kahin.py` | 56 | 2 | — | 0 / 2 | tarama |
| `tests/qemu/dalga30_cgi_kahin.py` | 54 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga30_dhcp_kahin.py` | 148 | 9 | — | 0 / 8 | tarama |
| `tests/qemu/dalga30_dizi_kahin.py` | 32 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga30_dns_kahin.py` | 55 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/dalga30_fat_kahin.py` | 95 | 4 | — | 0 / 2 | tarama |
| `tests/qemu/dalga30_http304_kahin.py` | 55 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/dalga30_iso_kahin.py` | 62 | 2 | — | 0 / 4 | tarama |
| `tests/qemu/dalga30_joliet_kahin.py` | 59 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga30_oku_kahin.py` | 30 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga30_ozet_kahin.py` | 41 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/dalga30_pano_kahin.py` | 57 | 4 | — | 0 / 1 | tarama |
| `tests/qemu/dalga30_sanal_kahin.py` | 51 | 3 | — | 0 / 3 | tarama |
| `tests/qemu/dalga30_tablo_kahin.py` | 54 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga30_takvim_kahin.py` | 35 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga30_tuzak_kahin.py` | 38 | 1 | — | 0 / 1 | tarama |
| `tests/qemu/dalga30_usbnet_kahin.py` | 65 | 2 | — | 0 / 10 | tarama |
| `tests/qemu/dalga30_zip_kahin.py` | 65 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/dalga30_zipyaz_kahin.py` | 60 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/dalga31_arm_kullanici_kahin.py` | 159 | 5 | — | 0 / 19 | tarama |
| `tests/qemu/dalga31_arm_parite_kahin.py` | 210 | 8 | — | 0 / 15 | tarama |
| `tests/qemu/dalga31_ayna_kahin.py` | 108 | 6 | — | 0 / 11 | tarama |
| `tests/qemu/dalga31_betik_kahin.py` | 64 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga31_bicimle_kahin.py` | 72 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/dalga31_bolumle_kahin.py` | 85 | 2 | — | 0 / 13 | tarama |
| `tests/qemu/dalga31_buyut_kahin.py` | 109 | 3 | — | 0 / 14 | tarama |
| `tests/qemu/dalga31_duzelt_kahin.py` | 69 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga31_giris_kahin.py` | 45 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/dalga31_izin_kahin.py` | 123 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/dalga31_izin_olcum_kahin.py` | 76 | 3 | — | 0 / 3 | tarama |
| `tests/qemu/dalga31_kullanici_kahin.py` | 71 | 3 | — | 0 / 7 | tarama |
| `tests/qemu/dalga31_parola_kahin.py` | 61 | 3 | — | 1 / 7 | bekleme |
| `tests/qemu/dalga31_png_kahin.py` | 153 | 12 | — | 0 / 1 | tarama |
| `tests/qemu/dalga31_rekor_kahin.py` | 67 | 3 | — | 0 / 2 | tarama |
| `tests/qemu/dalga31_resim_kahin.py` | 79 | 3 | — | 0 / 13 | tarama |
| `tests/qemu/dalga31_takmagecmis_kahin.py` | 37 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga31_ton_kahin.py` | 50 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga31_yilan_kahin.py` | 70 | 3 | — | 0 / 1 | tarama |
| `tests/qemu/dalga31_yonetici_kahin.py` | 47 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/dalga31_zaman_kahin.py` | 44 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga32_agac_kahin.py` | 63 | 4 | — | 0 / 7 | tarama |
| `tests/qemu/dalga32_arm_medya_kahin.py` | 124 | 4 | — | 0 / 8 | tarama |
| `tests/qemu/dalga32_arm_tcp_kahin.py` | 276 | 13 | — | 0 / 30 | tarama |
| `tests/qemu/dalga32_arm_ton_kahin.py` | 52 | 2 | — | 0 / 4 | tarama |
| `tests/qemu/dalga32_betik_kahin.py` | 87 | 3 | — | 0 / 5 | tarama |
| `tests/qemu/dalga32_ext3_kahin.py` | 111 | 5 | — | 0 / 8 | tarama |
| `tests/qemu/dalga32_ext3_meta_kahin.py` | 117 | 6 | — | 0 / 10 | tarama |
| `tests/qemu/dalga32_ext_oku_kahin.py` | 119 | 6 | — | 0 / 7 | tarama |
| `tests/qemu/dalga32_fat_harf_kahin.py` | 65 | 4 | — | 0 / 4 | tarama |
| `tests/qemu/dalga32_kilavuz_kahin.py` | 113 | 5 | — | 0 / 8 | tarama |
| `tests/qemu/dalga32_kilavuz_kopya_kahin.py` | 14 | 0 | — | 0 / 0 | tarama |
| `tests/qemu/dalga32_kilitle_kahin.py` | 54 | 5 | — | 0 / 1 | tarama |
| `tests/qemu/dalga32_oncelik_kahin.py` | 79 | 7 | — | 0 / 5 | tarama |
| `tests/qemu/dalga32_renk_kahin.py` | 67 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga32_resim_kahin.py` | 65 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga32_sinyal_kahin.py` | 71 | 5 | — | 0 / 4 | tarama |
| `tests/qemu/dalga32_tcp_kucuk_kahin.py` | 119 | 7 | — | 0 / 8 | tarama |
| `tests/qemu/dalga32_zaman_kahin.py` | 87 | 7 | — | 0 / 7 | tarama |
| `tests/qemu/dalga33_9p_kahin.py` | 100 | 4 | — | 0 / 11 | tarama |
| `tests/qemu/dalga33_arm_fs_kahin.py` | 98 | 4 | — | 0 / 5 | tarama |
| `tests/qemu/dalga33_arm_io_kahin.py` | 112 | 5 | — | 0 / 10 | tarama |
| `tests/qemu/dalga33_arm_masaustu_kahin.py` | 125 | 6 | — | 0 / 6 | tarama |
| `tests/qemu/dalga33_bicim_kahin.py` | 92 | 6 | — | 0 / 2 | biçim çıktısı |
| `tests/qemu/dalga33_istem_kahin.py` | 152 | 13 | — | 0 / 3 | tarama |
| `tests/qemu/dalga33_kitaplik_kahin.py` | 84 | 2 | — | 0 / 2 | tarama |
| `tests/qemu/dalga33_notlar_kahin.py` | 136 | 5 | — | 0 / 8 | tarama |
| `tests/qemu/dalga33_parola_kahin.py` | 83 | 2 | — | 0 / 13 | tarama |
| `tests/qemu/dalga33_pencere_kahin.py` | 399 | 19 | — | 0 / 14 | tarama |
| `tests/qemu/dalga33_sifreli_fat_kahin.py` | 100 | 4 | — | 0 / 8 | tarama |
| `tests/qemu/dalga33_sifreli_kahin.py` | 116 | 6 | — | 0 / 5 | tarama |
| `tests/qemu/dalga33_takvim_kahin.py` | 51 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga33_terminal_kahin.py` | 10 | 0 | — | 0 / 0 | tarama |
| `tests/qemu/dalga34_arm_http_kahin.py` | 86 | 1 | — | 0 / 15 | tarama |
| `tests/qemu/dalga34_arm_medya_kahin.py` | 98 | 4 | — | 0 / 7 | tarama |
| `tests/qemu/dalga34_gunluk_kahin.py` | 45 | 3 | — | 0 / 9 | tarama |
| `tests/qemu/dalga34_ifade_kahin.py` | 89 | 4 | — | 0 / 5 | tarama |
| `tests/qemu/dalga34_iz_kahin.py` | 53 | 3 | — | 0 / 13 | tarama |
| `tests/qemu/dalga34_izleme_kahin.py` | 103 | 7 | — | 0 / 4 | tarama |
| `tests/qemu/dalga34_jpeg_ilerleme_kahin.py` | 43 | 3 | — | 0 / 4 | tarama |
| `tests/qemu/dalga34_kelime_kahin.py` | 120 | 10 | — | 0 / 6 | tarama |
| `tests/qemu/dalga34_metin_kahin.py` | 69 | 4 | — | 0 / 6 | tarama |
| `tests/qemu/dalga34_png_kahin.py` | 66 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/dalga34_resim_kahin.py` | 100 | 5 | — | 0 / 4 | tarama |
| `tests/qemu/dalga34_tablo_grafik_kahin.py` | 55 | 4 | — | 0 / 5 | tarama |
| `tests/qemu/dalga34_tablo_kahin.py` | 57 | 3 | — | 0 / 9 | tarama |
| `tests/qemu/dalga35_arm_omur_kahin.py` | 104 | 5 | — | 0 / 13 | tarama |
| `tests/qemu/dalga35_arm_parite_kahin.py` | 174 | 7 | — | 0 / 7 | tarama |
| `tests/qemu/dalga35_bag_kahin.py` | 80 | 1 | — | 0 / 6 | tarama |
| `tests/qemu/dalga35_bul_kahin.py` | 86 | 2 | — | 0 / 2 | tarama |
| `tests/qemu/dalga35_dns_kahin.py` | 124 | 5 | — | 0 / 11 | tarama |
| `tests/qemu/dalga35_duzenle_kahin.py` | 83 | 4 | — | 0 / 1 | tarama |
| `tests/qemu/dalga35_gezgin_kahin.py` | 151 | 10 | — | 0 / 6 | tarama |
| `tests/qemu/dalga35_http_kahin.py` | 104 | 5 | — | 0 / 10 | tarama |
| `tests/qemu/dalga35_is_kahin.py` | 62 | 3 | — | 0 / 2 | tarama |
| `tests/qemu/dalga35_izle_kahin.py` | 63 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga35_lfn_kahin.py` | 56 | 1 | — | 0 / 4 | tarama |
| `tests/qemu/dalga35_resim_kahin.py` | 91 | 5 | — | 0 / 7 | tarama |
| `tests/qemu/dalga35_tab_kahin.py` | 76 | 3 | — | 0 / 0 | tarama |
| `tests/qemu/dalga35_zip_kahin.py` | 96 | 4 | — | 0 / 11 | tarama |
| `tests/qemu/dalga36_fare_kahin.py` | 65 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga36_terminal_kahin.py` | 80 | 3 | — | 0 / 0 | tarama |
| `tests/qemu/dalga36_tus_kahin.py` | 71 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/dalga42_arm_kahin.py` | 119 | 7 | — | 0 / 5 | tarama |
| `tests/qemu/dalga42_masaustu_kahin.py` | 1155 | 62 | — | 0 / 15 | tarama |
| `tests/qemu/dalga42_saglam_kahin.py` | 198 | 9 | — | 2 / 8 | bekleme |
| `tests/qemu/dalga43_arm.py` | 353 | 20 | — | 0 / 9 | tarama |
| `tests/qemu/dalga43_etki_olcum.py` | 49 | 1 | — | 0 / 1 | tarama |
| `tests/qemu/dalga43_gorev.py` | 166 | 7 | — | 0 / 3 | tarama |
| `tests/qemu/dalga43_masaustu.py` | 2733 | 133 | — | 0 / 125 | tarama |
| `tests/qemu/dalga43_profil.py` | 78 | 5 | — | 0 / 10 | tarama |
| `tests/qemu/dalga43_surec.py` | 173 | 9 | — | 0 / 14 | tarama |
| `tests/qemu/dalga43_tarayici.py` | 323 | 5 | — | 0 / 11 | tarama |
| `tests/qemu/dalga43_yuk.py` | 320 | 14 | — | 1 / 18 | bekleme |
| `tests/qemu/dalga46_acilis_menu.py` | 56 | 0 | — | 0 / 10 | tarama |
| `tests/qemu/dalga46_acilis_olcum.py` | 110 | 4 | — | 0 / 10 | tarama |
| `tests/qemu/dalga46_arm_tani.py` | 187 | 8 | — | 0 / 23 | tarama |
| `tests/qemu/dalga46_esp_gunluk.py` | 83 | 2 | — | 0 / 7 | tarama |
| `tests/qemu/dalga46_gunluk_uygulama.py` | 58 | 1 | — | 0 / 1 | tarama |
| `tests/qemu/dalga46_kara_liste.py` | 31 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/dalga46_kur_onay.py` | 62 | 0 | — | 0 / 6 | tarama |
| `tests/qemu/dalga46_log_duzey.py` | 42 | 0 | — | 0 / 6 | UDP sessizliği |
| `tests/qemu/dalga46_m900.py` | 40 | 1 | — | 0 / 7 | tarama |
| `tests/qemu/dalga46_m900_kurulu.py` | 93 | 0 | — | 0 / 13 | tarama |
| `tests/qemu/dalga46_panik.py` | 104 | 3 | — | 0 / 11 | tarama |
| `tests/qemu/dalga46_sol.py` | 61 | 2 | — | 0 / 9 | tarama |
| `tests/qemu/dalga46_udp_gunluk.py` | 46 | 0 | — | 0 / 2 | süre sınırı |
| `tests/qemu/dalga47_acilis_olcum.py` | 94 | 3 | — | 0 / 7 | tarama |
| `tests/qemu/dalga47_dayanik.py` | 223 | 7 | — | 1 / 12 | bekleme |
| `tests/qemu/dalga47_guc.py` | 74 | 1 | — | 0 / 12 | tarama |
| `tests/qemu/dalga47_karart.py` | 54 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga47_nvme.py` | 54 | 1 | — | 0 / 9 | tarama |
| `tests/qemu/dalga47_rapor.py` | 97 | 3 | — | 0 / 13 | tarama |
| `tests/qemu/dalga47_saat.py` | 32 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/dalga47_saglik.py` | 37 | 1 | — | 0 / 4 | tarama |
| `tests/qemu/dalga48_arm_kilit.py` | 46 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga48_bekci.py` | 112 | 5 | — | 0 / 18 | tarama |
| `tests/qemu/dalga48_duzenle.py` | 212 | 12 | — | 0 / 8 | tarama |
| `tests/qemu/dalga48_erken.py` | 89 | 3 | — | 0 / 10 | tarama |
| `tests/qemu/dalga48_guvenli.py` | 101 | 2 | — | 0 / 15 | tarama |
| `tests/qemu/dalga48_http_ps2.py` | 85 | 3 | — | 0 / 5 | tarama |
| `tests/qemu/dalga48_yuk.py` | 310 | 11 | — | 0 / 0 | tarama |
| `tests/qemu/dalga49_yuk_test.py` | 104 | 7 | — | 0 / 0 | tarama |
| `tests/qemu/dalga50_oturum.py` | 138 | 6 | — | 0 / 9 | tarama |
| `tests/qemu/dalga51_acpi.py` | 109 | 7 | — | 0 / 7 | tarama |
| `tests/qemu/dalga51_arm.py` | 188 | 8 | [52 · 2026-12-17](codex52_bulgular.md#L29) | 0 / 13 | tarama |
| `tests/qemu/dalga51_bos.py` | 121 | 3 | — | 0 / 10 | tarama |
| `tests/qemu/dalga51_cekirdek.py` | 155 | 8 | — | 0 / 0 | tarama |
| `tests/qemu/dalga51_guc_ayari.py` | 127 | 4 | — | 0 / 14 | tarama |
| `tests/qemu/dalga51_guncel.py` | 181 | 4 | — | 0 / 21 | tarama |
| `tests/qemu/dalga51_kare.py` | 77 | 3 | — | 0 / 1 | tarama |
| `tests/qemu/dalga51_yuva.py` | 104 | 5 | — | 0 / 10 | tarama |
| `tests/qemu/dalga52_arama.py` | 75 | 2 | — | 0 / 1 | tarama |
| `tests/qemu/dalga52_arm_token.py` | 111 | 4 | — | 0 / 5 | tarama |
| `tests/qemu/dalga52_baslangic.py` | 75 | 2 | — | 0 / 5 | tarama |
| `tests/qemu/dalga52_duzenle.py` | 277 | 5 | — | 0 / 11 | tarama |
| `tests/qemu/dalga52_kemgu_kahin.py` | 145 | 2 | — | 0 / 9 | tarama |
| `tests/qemu/dalga52_png_pano.py` | 78 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/dalga52_son_dosyalar.py` | 83 | 3 | — | 0 / 1 | tarama |
| `tests/qemu/dalga53_arm_ilk_acilis.py` | 142 | 3 | — | 0 / 9 | tarama |
| `tests/qemu/dalga53_arm_llvm.py` | 118 | 2 | — | 0 / 7 | tarama |
| `tests/qemu/dalga53_ilk_acilis.py` | 186 | 6 | — | 0 / 11 | tarama |
| `tests/qemu/dalga53_ilk_acilis_olcum.py` | 159 | 6 | — | 0 / 4 | tarama |
| `tests/qemu/dalga53_llvm.py` | 136 | 4 | — | 0 / 9 | tarama |
| `tests/qemu/dalga53_ondalik.py` | 137 | 6 | — | 0 / 14 | tarama |
| `tests/qemu/dalga54_arm.py` | 42 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/dalga54_benzerlik.py` | 27 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/dalga54_elf.py` | 72 | 4 | — | 0 / 6 | tarama |
| `tests/qemu/dalga54_g6.py` | 107 | 2 | — | 0 / 15 | tarama |
| `tests/qemu/dalga54_m2.py` | 52 | 1 | — | 0 / 12 | tarama |
| `tests/qemu/dalga54_menu.py` | 70 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/dalga54_model.py` | 61 | 2 | — | 0 / 9 | tarama |
| `tests/qemu/dalga54_olcum.py` | 87 | 4 | — | 0 / 6 | tarama |
| `tests/qemu/dalga54_sol.py` | 11 | 0 | — | 0 / 0 | tarama |
| `tests/qemu/dalga54_solmenu.py` | 60 | 2 | — | 0 / 7 | tarama |
| `tests/qemu/dalga55_cavs.py` | 77 | 3 | — | 0 / 12 | tarama |
| `tests/qemu/dalga55_ir.py` | 238 | 11 | — | 0 / 12 | tarama |
| `tests/qemu/dalga55_korpus.py` | 100 | 4 | — | 0 / 10 | tarama |
| `tests/qemu/dalga55_usb.py` | 48 | 2 | — | 0 / 7 | tarama |
| `tests/qemu/dalga56_arm.py` | 172 | 5 | — | 0 / 18 | tarama |
| `tests/qemu/dalga56_bolge.py` | 83 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/dalga56_kapsam.py` | 70 | 3 | — | 0 / 8 | tarama |
| `tests/qemu/dalga56_korpus.py` | 95 | 2 | — | 0 / 2 | tarama |
| `tests/qemu/dalga56_oz_konuk.py` | 173 | 10 | — | 0 / 21 | tarama |
| `tests/qemu/dalga56_sinir.py` | 96 | 4 | — | 0 / 4 | tarama |
| `tests/qemu/dalga56_yazmac.py` | 84 | 2 | — | 0 / 8 | tarama |
| `tests/qemu/dalga57_arm_oz.py` | 66 | 3 | — | 0 / 12 | tarama |
| `tests/qemu/dalga57_ayikla.py` | 97 | 6 | — | 0 / 12 | tarama |
| `tests/qemu/dalga57_derle.py` | 70 | 4 | — | 0 / 5 | tarama |
| `tests/qemu/dalga57_korpus.py` | 59 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga57_olcum.py` | 30 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/dalga58_yuk.py` | 87 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/dalga60_ag.py` | 192 | 10 | — | 0 / 8 | tarama |
| `tests/qemu/dalga60_ekran.py` | 103 | 4 | — | 0 / 6 | tarama |
| `tests/qemu/dalga60_yuk.py` | 24 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga61.py` | 360 | 20 | — | 0 / 26 | tarama |
| `tests/qemu/dalga61_yuk.py` | 42 | 1 | [61 · 2026-12-19](codex61_bulgular.md#L28) | 0 / 0 | tarama |
| `tests/qemu/dalga62.py` | 378 | 26 | — | 0 / 7 | tarama |
| `tests/qemu/dalga62_yuk.py` | 50 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga63.py` | 254 | 13 | — | 0 / 37 | tarama |
| `tests/qemu/dalga63_bar.py` | 32 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga63_disk.py` | 89 | 4 | — | 0 / 12 | tarama |
| `tests/qemu/dalga63_yuk.py` | 50 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/dalga64_test.py` | 221 | 15 | — | 0 / 0 | tarama |
| `tests/qemu/dalga65_sol_test.py` | 67 | 9 | — | 0 / 0 | tarama |
| `tests/qemu/dalga68.py` | 657 | 30 | — | 0 / 111 | tarama |
| `tests/qemu/dalga71_hda.py` | 64 | 2 | — | 0 / 10 | tarama |
| `tests/qemu/disk_hata_kahin.py` | 68 | 4 | — | 0 / 8 | tarama |
| `tests/qemu/donanim_kahin.py` | 146 | 9 | — | 0 / 22 | tarama |
| `tests/qemu/dsdt_kahin.py` | 62 | 1 | — | 0 / 7 | tarama |
| `tests/qemu/duzenle_kahin.py` | 169 | 13 | — | 0 / 3 | piksel |
| `tests/qemu/e1000_kahin.py` | 142 | 6 | — | 0 / 16 | tarama |
| `tests/qemu/ek89.py` | 91 | 2 | — | 0 / 10 | tarama |
| `tests/qemu/erken_gop.py` | 56 | 3 | — | 0 / 5 | tarama |
| `tests/qemu/fat_kahin.py` | 57 | 7 | — | 0 / 11 | tarama |
| `tests/qemu/fat_yazici.py` | 123 | 11 | — | 0 / 5 | tarama |
| `tests/qemu/girdi15_kahin.py` | 119 | 7 | — | 0 / 2 | tarama |
| `tests/qemu/gop_konsol_kahin.py` | 146 | 10 | — | 0 / 10 | tarama |
| `tests/qemu/guc_kahin.py` | 66 | 1 | — | 0 / 9 | çıkış |
| `tests/qemu/hizlandirici.py` | 102 | 5 | — | 0 / 0 | tarama |
| `tests/qemu/hizlandirici_test.py` | 76 | 10 | — | 0 / 0 | tarama |
| `tests/qemu/ir_calisma.py` | 135 | 2 | — | 0 / 2 | tarama |
| `tests/qemu/ir_donus_karsilastir.py` | 42 | 2 | [82 · 2026-12-23](codex82_bulgular.md#L61) | 0 / 0 | tarama |
| `tests/qemu/is_kahin.py` | 102 | 6 | — | 0 / 1 | tarama |
| `tests/qemu/kabuk14_kahin.py` | 58 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/kabuk21_kahin.py` | 125 | 6 | — | 0 / 3 | tarama |
| `tests/qemu/kabul87.py` | 94 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/kalici_ev.py` | 50 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/kapat_kahin.py` | 41 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/kaynak14_kahin.py` | 108 | 4 | — | 0 / 10 | tarama |
| `tests/qemu/kilavuz_oturum.py` | 80 | 3 | — | 0 / 0 | tarama |
| `tests/qemu/kisa_yardim.py` | 13 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/klavye16_kahin.py` | 342 | 17 | — | 0 / 21 | tarama |
| `tests/qemu/kok_guvenligi.py` | 41 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/kurulum77.py` | 121 | 4 | — | 0 / 0 | tarama |
| `tests/qemu/lfn_kahin.py` | 110 | 2 | — | 0 / 12 | tarama |
| `tests/qemu/log_kahin.py` | 50 | 2 | — | 0 / 4 | tarama |
| `tests/qemu/m900_usb_imaj.py` | 91 | 3 | — | 0 / 3 | tarama |
| `tests/qemu/masa_eslik.py` | 22 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/masa_ozet.py` | 41 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/msi_kahin.py` | 104 | 6 | — | 0 / 18 | tarama |
| `tests/qemu/okuyucu63.py` | 244 | 12 | — | 0 / 13 | tarama |
| `tests/qemu/okuyucu65.py` | 140 | 8 | — | 0 / 5 | tarama |
| `tests/qemu/omur_kahin.py` | 147 | 6 | — | 0 / 14 | tarama |
| `tests/qemu/ovmf_gop_kipi.py` | 20 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/pat_kahin.py` | 63 | 3 | — | 0 / 8 | tarama |
| `tests/qemu/pc21_matris.py` | 79 | 3 | — | 0 / 10 | tarama |
| `tests/qemu/pc_cpu_matris.py` | 45 | 1 | — | 0 / 5 | tarama |
| `tests/qemu/pc_matris.py` | 99 | 3 | — | 0 / 6 | tarama |
| `tests/qemu/pcap_oku.py` | 182 | 5 | — | 0 / 6 | tarama |
| `tests/qemu/pci16_kahin.py` | 129 | 5 | — | 0 / 21 | tarama |
| `tests/qemu/program15_kahin.py` | 151 | 12 | — | 0 / 1 | tarama |
| `tests/qemu/protokol_suresi.py` | 9 | 0 | — | 0 / 0 | tarama |
| `tests/qemu/ps2_irq_kahin.py` | 112 | 10 | — | 0 / 15 | tarama |
| `tests/qemu/psf_kahin.py` | 215 | 13 | — | 0 / 6 | tarama |
| `tests/qemu/pvh_uart_girdi.py` | 35 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/qmp_akisi_test.py` | 24 | 1 | — | 0 / 3 | tarama |
| `tests/qemu/qtest_portu.py` | 32 | 2 | — | 0 / 0 | tarama |
| `tests/qemu/ramdisk_kahin.py` | 191 | 7 | — | 0 / 18 | tarama |
| `tests/qemu/rpi.py` | 171 | 4 | — | 0 / 35 | tarama |
| `tests/qemu/rpi_belge.py` | 39 | 2 | — | 0 / 6 | tarama |
| `tests/qemu/rpi_birim.py` | 105 | 4 | — | 0 / 27 | tarama |
| `tests/qemu/rpi_derle.py` | 53 | 3 | [67 · 2026-12-20](codex67_bulgular.md#L38) | 0 / 1 | tarama |
| `tests/qemu/rpi_dtb.py` | 101 | 8 | — | 0 / 0 | tarama |
| `tests/qemu/rpi_ekran.py` | 27 | 1 | — | 0 / 2 | tarama |
| `tests/qemu/rpi_kuyruk.py` | 90 | 4 | — | 0 / 12 | tarama |
| `tests/qemu/rpi_kuyruk_derle.py` | 33 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/rpi_qmp.py` | 37 | 5 | — | 0 / 3 | tarama |
| `tests/qemu/rpi_sd.py` | 79 | 6 | — | 0 / 19 | tarama |
| `tests/qemu/rpi_seri.py` | 59 | 2 | — | 0 / 13 | tarama |
| `tests/qemu/rtc_fat_damga.py` | 41 | 1 | — | 0 / 6 | tarama |
| `tests/qemu/saglamlik_kahin.py` | 60 | 2 | — | 0 / 4 | tarama |
| `tests/qemu/seri_akis.py` | 29 | 3 | — | 1 / 0 | bekleme |
| `tests/qemu/seri_belirteci.py` | 35 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/smp_kahin.py` | 656 | 30 | [83 · 2026-12-23](codex83_bulgular.md#L11) | 0 / 106 | tarama |
| `tests/qemu/smp_paralel_kahin.py` | 85 | 4 | — | 0 / 3 | tarama |
| `tests/qemu/smp_saglamlik_kahin.py` | 251 | 11 | — | 0 / 19 | tarama |
| `tests/qemu/smp_sayfa.py` | 96 | 5 | — | 0 / 16 | tarama |
| `tests/qemu/smp_surec_kahin.py` | 238 | 10 | — | 0 / 22 | tarama |
| `tests/qemu/spark_imaj.py` | 92 | 3 | — | 0 / 7 | tarama |
| `tests/qemu/sure_takimi.py` | 64 | 3 | [83 · 2026-12-23](codex83_bulgular.md#L15) | 0 / 0 | tarama |
| `tests/qemu/surec_abi.py` | 128 | 6 | — | 0 / 5 | tarama |
| `tests/qemu/surec_elf.py` | 319 | 11 | [78 · 2026-12-22](codex78_bulgular.md#L45) | 0 / 0 | tarama |
| `tests/qemu/surec_imaj.py` | 139 | 9 | — | 0 / 0 | tarama |
| `tests/qemu/surec_kahin.py` | 565 | 25 | — | 0 / 62 | tarama |
| `tests/qemu/tani_esp.py` | 85 | 2 | — | 0 / 3 | tarama |
| `tests/qemu/tani_urun.py` | 60 | 2 | — | 0 / 7 | tarama |
| `tests/qemu/uefi_imaj.py` | 189 | 6 | — | 0 / 18 | tarama |
| `tests/qemu/uefi_kabuk_kahin.py` | 78 | 8 | — | 0 / 8 | tarama |
| `tests/qemu/usb14_imaj.py` | 46 | 1 | — | 0 / 8 | tarama |
| `tests/qemu/usb_aygit_matris.py` | 98 | 2 | — | 0 / 4 | tarama |
| `tests/qemu/usb_cikar_tak.py` | 205 | 12 | — | 0 / 15 | tarama |
| `tests/qemu/usb_cok_uc.py` | 54 | 3 | — | 0 / 3 | tarama |
| `tests/qemu/usb_harness.py` | 121 | 8 | — | 0 / 0 | tarama |
| `tests/qemu/usb_hub_kahin.py` | 183 | 8 | — | 0 / 11 | tarama |
| `tests/qemu/v1_kahin.py` | 54 | 3 | — | 0 / 2 | tarama |
| `tests/qemu/yardim_kayit.py` | 9 | 1 | — | 0 / 0 | tarama |
| `tests/qemu/yuklu_kahin.py` | 39 | 3 | — | 0 / 0 | tarama |
| `tests/qemu/yuklu_kahin_test.py` | 94 | 9 | — | 0 / 0 | tarama |
