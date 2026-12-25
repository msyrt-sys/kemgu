# Dalga 102 · H6 ve H7 fark defteri

## A · Değişiklikten önce

Taban `origin/h1/paket100` ve Dalga 101 birleşimi `89805360`. Aşağıdaki tablolar başlangıç durumunu gösterir. Kapı adlarının başına `calistir_` gelir. “Var” yolun varlığıdır. Davranışın birebir eşitliği yalnız aşağıda oturumda ölçülen satırlar için sınanır.

| Uygulama | x86 | ARM64 RAMFB | Neden | Kapı |
|---|---|---|---|---|
| Terminal | geçmiş, pano, kesme, dizme | eksik, tek çıktı | ayrı komut tamponu | x86_masa100, arm_masa100 |
| Dosyalar | klasör, kopya, taşı, çöp | eksik, çöp var | ayrı tuşlar | x86_masa100, arm_masa100 |
| Düzenle | değiştir, geri al, yinele | eksik, ara ve kayıt var | ayrı tuşlar | x86_masa100, arm_masa100 |
| Görüntüleyici | sığdır, büyüt, komşu | eksik, tek resim | ayrı çizici | x86_masa100, arm_masa100 |
| Ayarlar | kalıcı | var, farklı dosya kümesi | GOP ve RAMFB | x86_ayar100, arm_masa100 |
| Görev yöneticisi | PID seç, sonlandır | eksik, salt okunur | iş tablosuna bağlanmamış | x86_masa100, arm_masa100 |
| Pencere | 10 pencere ve 100 tur | eksik, 100 turda başlık | boş çerçeve ölçülmemiş | x86_pencere100, arm_masa100 |

### Ayrı yazılmış işler

Satır sayısı ilk bildirimden sütun sıfırdaki kapanışa kadar, ikisi dahil. Eş görevli girişlerin boyudur. Metin olarak eş kopya sayısı değildir.

| İş | x86 işlevi | Satır | ARM64 işlevi | Satır |
|---|---|---:|---|---:|
| Komut | kb_tek_komut | 511 | av_tek_komut | 196 |
| Döngü | komut | 4 | av_komut | 22 |
| İş listesi | ks_isleri_yaz | 13 | av_is_komut | 34 |
| Terminal | term_komut | 62 | arf_terminal | 37 |
| Dosyalar | dosya_tus | 60 | arf_masa_dosya_tus | 31 |
| Belge | belge_tus | 7 | arf_belge_tus | 13 |
| Ayar | masa_ayar_tus | 79 | arf_masa_ayar_girdi | 21 |
| Masaüstü | masa_yurut | 1436 | av_masa_yurut | 112 |

### Kabuk

`kem_os_x86_kabuk.kem` 12541–13480 ve `kem_vfs_hw.kem` 1848–2390 komut karşılaştırmaları ve metin araçları. Harici ELF paketlerinin tamamı bu sayıya dahil değildir. Kısaltmalar K = arm_fat_kabuk ve bm_x86_uefi_kabuk (aile sınaması), M = arm_masa100 ve x86_masa100. Çizgi karşılıklı ölçüm bulunmadığını gösterir.

| Komut | x86 | ARM64 | Neden | Kapı |
|---|---|---|---|---|
| ag | var | var | ayrı dağıtıcı | — |
| aktar | var | yok | ayrı dağıtıcı | — |
| arka | var | yok | ayrı dağıtıcı | — |
| arsiv | var | var | ayrı dağıtıcı | — |
| ayarla | var | var | ayrı dağıtıcı | — |
| ayir | — | var | ayrı dağıtıcı | — |
| ayna | var | yok | ayrı dağıtıcı | — |
| bag | var | var | ayrı dağıtıcı | — |
| bagla | var | var | ayrı dağıtıcı | — |
| base64 | var | yok | ayrı dağıtıcı | — |
| baslat | var | eksik | ARM kabuk işi, x86 ELF süreci | M |
| bekle | var | eksik | ARM kabuk işi, x86 ELF süreci | — |
| bicimle | var | yok | ayrı dağıtıcı | — |
| bildir | var | yok | ayrı dağıtıcı | — |
| bilgi | var | yok | ayrı dağıtıcı | — |
| bolum | var | yok | ayrı dağıtıcı | — |
| bolumle | var | yok | ayrı dağıtıcı | — |
| bul | var | var | ayrı dağıtıcı | — |
| cal | var | var | ayrı dağıtıcı | — |
| calistir | var | var | ayrı dağıtıcı | — |
| cat | var | var | ayrı dağıtıcı | K |
| cd | var | var | ayrı dağıtıcı | K |
| cikis | var | var | ayrı dağıtıcı | — |
| cokme | var | yok | ayrı dağıtıcı | — |
| cozumle | var | var | ayrı dağıtıcı | — |
| cozumle6 | var | yok | ayrı dağıtıcı | — |
| cp | var | var | ayrı dağıtıcı | K |
| dayanim | var | yok | ayrı dağıtıcı | — |
| df | var | var | ayrı dağıtıcı | — |
| diff | var | var | ayrı dağıtıcı | — |
| disa | var | yok | ayrı dağıtıcı | — |
| diskler | var | yok | donanım ve sürücü yolu | — |
| dokun | var | var | ayrı dağıtıcı | — |
| don | var | yok | ayrı dağıtıcı | — |
| donanim | var | yok | donanım ve sürücü yolu | — |
| du | var | var | ayrı dağıtıcı | — |
| durum | var | yok | ayrı dağıtıcı | — |
| duzen | var | yok | ayrı dağıtıcı | — |
| duzenle | var | var | ayrı dağıtıcı | — |
| dön | var | yok | ayrı dağıtıcı | — |
| dışa | var | yok | ayrı dağıtıcı | — |
| echo | var | var | ayrı dağıtıcı | K |
| ekran | — | var | ayrı dağıtıcı | — |
| ext2_buyut | var | yok | ayrı dağıtıcı | — |
| eşleş | var | yok | ayrı dağıtıcı | — |
| find | var | var | ayrı dağıtıcı | — |
| fsck | var | yok | ayrı dağıtıcı | — |
| geri_yukle | var | yok | ayrı dağıtıcı | — |
| girdisay | var | yok | donanım ve sürücü yolu | — |
| giris | var | var | ayrı dağıtıcı | — |
| gizli | var | var | ayrı dağıtıcı | — |
| goster | var | var | ayrı dağıtıcı | — |
| grep | var | var | ayrı dağıtıcı | — |
| guncelle | var | yok | ayrı dağıtıcı | — |
| gunluk | var | yok | ayrı dağıtıcı | — |
| gzip | var | var | ayrı dağıtıcı | — |
| gzip_ac | var | var | ayrı dağıtıcı | — |
| hassasiyet | var | yok | ayrı dağıtıcı | — |
| hata_durdur | var | yok | ayrı dağıtıcı | — |
| head | var | var | ayrı dağıtıcı | — |
| indir | var | var | ayrı dağıtıcı | — |
| islemci | var | yok | donanım ve sürücü yolu | — |
| isler | var | eksik | ARM kabuk işi, x86 ELF süreci | — |
| iz | var | yok | ayrı dağıtıcı | — |
| izle | var | yok | ayrı dağıtıcı | — |
| kapat | — | var | ayrı dağıtıcı | — |
| kaynak | var | yok | ayrı dağıtıcı | — |
| kedi | var | var | ayrı dağıtıcı | — |
| kesme | var | yok | donanım ve sürücü yolu | — |
| kilavuz | var | yok | ayrı dağıtıcı | — |
| kimlik | var | var | ayrı dağıtıcı | — |
| kip | var | var | ayrı dağıtıcı | — |
| klavye | var | yok | donanım ve sürücü yolu | — |
| kopyala | var | yok | ayrı dağıtıcı | — |
| kosul | var | var | ayrı dağıtıcı | — |
| koşul | var | var | ayrı dağıtıcı | — |
| kullanici | var | var | ayrı dağıtıcı | — |
| kur | var | yok | ayrı dağıtıcı | — |
| log | var | yok | ayrı dağıtıcı | — |
| ls | var | var | ayrı dağıtıcı | K |
| mavlink | var | var | ayrı dağıtıcı | — |
| mkdir | var | var | ayrı dağıtıcı | K |
| mv | var | var | ayrı dağıtıcı | K |
| oku | var | yok | ayrı dağıtıcı | — |
| okubag | var | var | ayrı dağıtıcı | — |
| oldur | var | yok | ayrı dağıtıcı | — |
| on | var | yok | ayrı dağıtıcı | — |
| oncelik | var | yok | ayrı dağıtıcı | — |
| onplan | var | eksik | ARM kabuk işi, x86 ELF süreci | — |
| ortam | var | var | ayrı dağıtıcı | — |
| ozet | var | yok | ayrı dağıtıcı | — |
| parola | var | var | ayrı dağıtıcı | — |
| pci | var | yok | donanım ve sürücü yolu | — |
| ping | var | var | ayrı dağıtıcı | — |
| ping6 | var | var | ayrı dağıtıcı | — |
| profil | var | var | ayrı dağıtıcı | — |
| ps | var | yok | ayrı dağıtıcı | — |
| pwd | var | var | ayrı dağıtıcı | K |
| rm | var | var | ayrı dağıtıcı | K |
| rmdir | var | var | ayrı dağıtıcı | — |
| rota | var | yok | ayrı dağıtıcı | — |
| saat | var | yok | ayrı dağıtıcı | — |
| sahiplik | var | var | ayrı dağıtıcı | — |
| seri | var | yok | donanım ve sürücü yolu | — |
| ses | var | yok | donanım ve sürücü yolu | — |
| sifreli | var | yok | ayrı dağıtıcı | — |
| sil | var | var | ayrı dağıtıcı | — |
| sistem | var | yok | ayrı dağıtıcı | — |
| sonlandir | var | eksik | ARM kabuk işi, x86 ELF süreci | — |
| sonuc | var | yok | ayrı dağıtıcı | — |
| sort | var | var | ayrı dağıtıcı | — |
| stat | var | var | ayrı dağıtıcı | — |
| sunucu | — | var | ayrı dağıtıcı | — |
| sync | var | var | ayrı dağıtıcı | — |
| tail | var | var | ayrı dağıtıcı | — |
| takma | var | yok | ayrı dağıtıcı | — |
| takvim | var | yok | ayrı dağıtıcı | — |
| tarih | var | yok | ayrı dağıtıcı | — |
| tasi | var | yok | ayrı dağıtıcı | — |
| temizle | var | yok | ayrı dağıtıcı | — |
| ton | var | var | ayrı dağıtıcı | — |
| top | var | eksik | ARM kabuk işi, x86 ELF süreci | — |
| tuzak | var | yok | ayrı dağıtıcı | — |
| uniq | var | var | ayrı dağıtıcı | — |
| unzip | var | var | ayrı dağıtıcı | — |
| wc | var | var | ayrı dağıtıcı | — |
| yardim | var | yok | ayrı dağıtıcı | — |
| yaz | var | var | ayrı dağıtıcı | K |
| yedek_liste | var | yok | ayrı dağıtıcı | — |
| yedek_zamanla | var | yok | ayrı dağıtıcı | — |
| yedekle | var | yok | ayrı dağıtıcı | — |
| yerel | var | yok | ayrı dağıtıcı | — |
| yilan | — | var | ayrı dağıtıcı | — |
| yonetici | var | var | ayrı dağıtıcı | — |
| zaman | var | yok | ayrı dağıtıcı | — |
| zamanla | var | yok | ayrı dağıtıcı | — |
| zip | var | var | ayrı dağıtıcı | — |

### Sistem çağrıları

`belgeler/KEMGU_OS_Syscall_ABI.md` ve `kap_istisna`, `afd_vekil`. S = bm_x86_surec_abi (bildirim ve x86 dağıtıcı), F = arm_fd, P = arm_smp_surec. F/P aile kapılarıdır. Eski C dağıtıcısı ARM64 KEMGU süreci sayılmadı.

| No | Çağrı | x86 | ARM64 | Neden | Kapı |
|---:|---|---|---|---|---|
| 5 | eski_yaz | var | var | ayrı SVC | P |
| 7 | eski_satir | — | var | ayrı SVC | P |
| 10 | tik | var | var | ayrı SVC | P |
| 11 | pid | var | var | ayrı SVC | P |
| 12 | eski_spawn | — | var | ayrı SVC | P |
| 13 | cik | var | var | ayrı SVC | P |
| 14 | durum | var | var | ayrı SVC | P |
| 17 | eski_dosya_yaz | var | var | ayrı SVC | P |
| 18 | eski_dosya_oku | var | var | ayrı SVC | P |
| 24 | eski_ag_yolla | — | yok | ARM vekili yok | — |
| 25 | eski_ag_oku | — | yok | ARM vekili yok | — |
| 26 | eski_satir_oku | var | var | ayrı SVC | P |
| 27 | eski_saat | — | yok | ARM vekili yok | — |
| 40 | abi_surumu | var | var | ayrı SVC | F |
| 41 | ac | var | var | ayrı SVC | F |
| 42 | kapat | var | var | ayrı SVC | F |
| 43 | oku | var | var | ayrı SVC | F |
| 44 | yaz | var | var | ayrı SVC | F |
| 45 | konumla | var | var | ayrı SVC | F |
| 46 | bilgi | var | var | ayrı SVC | F |
| 47 | dizin_oku | var | var | ayrı SVC | F |
| 48 | olustur_dizin | var | var | ayrı SVC | F |
| 49 | sil | var | var | ayrı SVC | F |
| 50 | sil_dizin | var | var | ayrı SVC | F |
| 51 | yeniden_adlandir | var | var | ayrı SVC | F |
| 52 | calisma_dizini_al | var | var | ayrı SVC | F |
| 53 | calisma_dizini_degistir | var | var | ayrı SVC | F |
| 54 | esitle | var | var | ayrı SVC | F |
| 55 | tus_bekle | var | yok | ARM vekili yok | S |
| 56 | saat | var | yok | ARM vekili yok | S |
| 57 | uyu | var | yok | ARM vekili yok | S |
| 58 | baslat | var | yok | ARM vekili yok | S |
| 59 | bekle | var | yok | ARM vekili yok | S |
| 60 | surec_listesi | var | yok | ARM vekili yok | S |
| 61 | ekran_bilgi | var | yok | ARM vekili yok | S |
| 62 | ekran_yaz | var | yok | ARM vekili yok | S |
| 63 | ekran_temizle | var | yok | ARM vekili yok | S |
| 64 | imlec | var | yok | ARM vekili yok | S |
| 65 | fare_bekle | var | yok | ARM vekili yok | S |
| 66 | olay_bekle | var | yok | ARM vekili yok | S |
| 67 | onplan_baslat | var | yok | ARM vekili yok | S |
| 68 | piksel_satiri | var | yok | ARM vekili yok | S |
| 69 | boru | var | var | ayrı SVC | F |
| 70 | baslat_eslemeli | var | yok | ARM vekili yok | S |
| 71 | kopyala | var | yok | ARM vekili yok | S |
| 72 | tasi | var | yok | ARM vekili yok | S |
| 73 | ping | var | yok | ARM vekili yok | S |
| 74 | soket | var | var | ayrı SVC | F |
| 75 | bagla | var | yok | ARM vekili yok | S |
| 76 | baglan_dinle | var | var | ayrı SVC | F |
| 77 | kabul | var | yok | ARM vekili yok | S |
| 78 | gonder | var | yok | ARM vekili yok | S |
| 79 | al | var | yok | ARM vekili yok | S |
| 80 | udp_gonder_hedef | var | var | ayrı SVC | F |
| 81 | udp_al_kaynak | var | var | ayrı SVC | F |
| 82 | dns_coz | var | yok | ARM vekili yok | S |
| 83 | ag_bilgi | var | yok | ARM vekili yok | S |
| 84 | soket_secenek | var | yok | ARM vekili yok | S |
| 85 | bekle_coklu | var | var | ayrı SVC | F |
| 86 | icmp_yanki | var | yok | ARM vekili yok | S |
| 87 | yazmayi_kapat | var | yok | ARM vekili yok | S |
| 88 | ag_kayit | var | yok | ARM vekili yok | S |
| 89 | dosya_akis | var | yok | ARM vekili yok | S |
| 90 | paket_hedef | var | yok | ARM vekili yok | S |
| 91 | islemci_sayisi | var | yok | ARM vekili yok | S |
| 92 | islemci_no | var | yok | ARM vekili yok | S |
| 93 | yakinlik_ayarla | var | yok | ARM vekili yok | S |
| 94 | islemci_kayit | var | yok | ARM vekili yok | S |
| 95 | kilitle | var | var | ayrı SVC | F |
| 96 | sinyal_kaydet | var | var | ayrı SVC | P |
| 97 | sinyal_don | var | var | ayrı SVC | P |
| 98 | sinyal_gonder | var | var | ayrı SVC | P |
| 99 | masa_durum | var | yok | ARM vekili yok | S |
| 100 | sistem_olcum | var | yok | ARM vekili yok | S |
| 101 | terminal_boyutu | var | yok | ARM vekili yok | S |
| 102 | terminal_boyutu_bildir | var | yok | ARM vekili yok | S |
| 103 | piksel_dikdortgeni | var | yok | ARM vekili yok | S |
| 104 | piksel_satiri_oku | var | yok | ARM vekili yok | S |
| 105 | masa_ayar_yaz | var | yok | ARM vekili yok | S |
| 106 | masa_gop | var | yok | ARM vekili yok | S |
| 107 | masa_kilit | var | yok | ARM vekili yok | S |
| 108 | masa_ses | var | yok | ARM vekili yok | S |
| 109 | masa_guc | var | yok | ARM vekili yok | S |
| 110 | masa_donanim | var | yok | ARM vekili yok | S |
| 111 | usb_cikar | var | yok | ARM vekili yok | S |
| 112 | gop_parlaklik | var | yok | ARM vekili yok | S |
| 113 | dosya_kipi | var | yok | ARM vekili yok | S |

### Oturum sürücüleri

| İş | x86 | ARM64 | Neden | Kapı |
|---|---|---|---|---|
| Ekran | GOP/BGA | var, RAMFB | farklı tampon ve kip | x86_gop100, arm_masa100 |
| Klavye | PS/2 ve USB | var, virtio-input | farklı aygıt | x86_klavye100, arm_girdi89 |
| Fare | PS/2 ve USB | var, virtio-tablet | mutlak koordinat | x86_pencere100, arm_girdi89 |
| Seri | 16550A | var, PL011 | port ve MMIO | bm_x86_uefi_kabuk, arm_fat_kabuk |
| Disk | NVMe ve AHCI | var, virtio-blk | farklı kuyruk, ortak FAT | x86_masa100, arm_masa100 |
| Kesme | APIC | var, GIC | mimari | bm_x86_es101, bm_arm_es101 |
| Bellek | x86 MMU | var, TTBR0 | ayrı adres uzayı | bm_x86_istisna, arm_yigin |

## B2 · EL0 deneyi

`test/kullanici/masaustu.kem` oturum yolunda önce isteğe bağlı ilk açılışı (105), sonra ekran bilgisi sorgusunu (61) yapıyor. `masa_yurut` içinde 61 başarısızsa dönüş 3. ARM64'te `kap_istisna` bu hizmeti sunmuyor. En küçük örnek `kul_kap_svc(61,KG_USER_MAX-1024,0)`. `tests/qemu/masa102_el0.kem` dört ayrı EL0 kaydında önce PID'yi doğruluyor. Konak TTBR ve çıkış kodunu okuyor. İki ve dört CPU'da sonuç -1. Bu bir derleyici kusuru değil.

Yalnız 61 eklemek yetmiyor. Özel alan 16 sayfa (64 KiB), altı kod ve koruma sayfası. x86 kullanıcı çalışma zamanı, ayrı uygulama bölgeleri, olay bekleme (66), dikdörtgen sunumu (103) ve masaüstü çağrıları ARM64'te bağlı değil. Programın beş x86 asm bloğu da var. Tam ELF çalıştırılmadı. Görevin ikinci yolu uygulanıyor, RAMFB işleyicileri korunuyor.
