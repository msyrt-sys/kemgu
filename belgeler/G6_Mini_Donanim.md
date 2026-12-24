# HP EliteDesk 800 G6 Desktop Mini ve ThinkCentre M900 Tiny

İlk açılışta önce SMBIOS Type 1 üretici ve ürün satırlarını, sonra
`PCI_AYGIT` satırlarını karşılaştırın. Aşağıdaki numaralar yerel
`/usr/share/hwdata/pci.ids` kataloğunda Intel (8086) altında bulunan
**adaylardır**. İki kasada da gerçek alt sistem, revizyon ve takılı
bileşen kimlikleri **DOĞRULANACAK**. Model adı sürücü seçmez.

| Bileşen | M900 Tiny (10FL) | EliteDesk 800 G6 Mini | KEMGU denetimi |
| --- | --- | --- | --- |
| CPU ve PCH | Skylake, Q170 LPC 8086:a146 | Comet Lake i5-10500T, Q470 LPC/eSPI 8086:0687 | CPU sayısını MADT ile karşılaştırın. |
| Ethernet | Sunrise Point I219-LM 8086:156f veya (2) 8086:15b7 | Comet Lake I219-LM (10) 8086:0d4e, (11) 8086:0d4c veya (12) 8086:0d53 | Deneysel. PCI sınıfı, kimliği ve PHY yanıtını birlikte kaydedin. |
| Yönetim | MEI 8086:a13a, KT 8086:a13d | HECI 8086:06e0, KT 8086:06e3 | SOL için firmware seçeneği, seri sınıfı ve atanmış BAR gerekli. vPro tek başına yeterli değil. |
| USB | xHCI 8086:a12f | xHCI 8086:06ed | Sınıf 0c0330, USB klavye ve dağıtım belleğini kontrol edin. |
| Ses | HDA 8086:a170 | cAVS 8086:06c8, Realtek bekleniyor | Bunlar denetleyici kimlikleri. Kodek VID/DID, pin yönlendirmesi ve HDA uyum kipi DOĞRULANACAK. |
| Görüntü | HD 530 8086:1912, DP/VGA | UHD 630 8086:9bc5 veya 8086:9bc8, DP | GOP kipleri, satır adımı ve piksel düzenini firmware'den alın. |
| Depolama | M.2 SATA, AHCI 8086:a102 veya RAID 8086:a106 | 256 GB NVMe, iki M.2 2280 yuvası | NVMe sınıfı 010802. Denetleyici kimliği ve dolu yuva DOĞRULANACAK. İkinci disk zorunlu değil. |
| ACPI | Q170 firmware tabloları | Q470 firmware tabloları | MADT, MCFG, FADT ve DSDT varlığı, kesme yolları ve güç nesneleri DOĞRULANACAK. |
| Önyükleme | UEFI, Secure Boot ve TPM durumu DOĞRULANACAK | UEFI, Secure Boot, TPM ve HP Sure Start politikası DOĞRULANACAK | İmzasız imaj için önyükleme politikasını kontrol edin. TPM temizlemeyin. Sure Start firmware bütünlüğünü izler. |

## PHY ve NVM sınırı

Sunrise Point yolunda ME geçerliyse H2ME üzerinden ULP çıkışı istenir.
Aksi halde yazılım kilidi altında LANPHYPC ve MDIO sayfa 779 kullanılır.
Comet Lake için ME sahipliği, düşük güçten dönüş ve K1 pazarlığı
ayrıca doğrulanmalıdır. PHY sıfırlama iznini FWSM belirler. Süre
bütçeleri sürücü tercihidir, fiziksel ölçüm gerektirir. İki kuşakta da
önce firmware'in yüklediği MAC adresini kontrol edin. Flash bölgesi,
NVM bankası ve izinler makineye bağlıdır. Doğrudan flash yazmayın.

Kaynaklar [M900 ilk açılış notları](M900_Tiny_Ilk_Acilis.md),
[PCI eşlemeleri](../drivers/pci/donanim.kem), [PHY işlemleri](../drivers/ag/i219.kem)
ve yerel PCI kataloğudur. QEMU q35, sanal e1000e ve sanal seri uç
işletim sistemi yollarını sınar. Q470 PHY, AMT ve Sure Start fiziksel
doğrulama gerektirir.

## PCI benzerliğini okuma

`python3 tools/donanim/rapor_oku.py build/tani.img` her modelde PCH,
görüntü birimi, I219-LM kuşağı ve depolama denetleyicisi için birer
eşleşme arar. İlk üçünde sınıf ve Intel kimliği birlikte aranır.
Depolamada denetleyici sınıfı yeterlidir. İkinci NVMe aynı ölçütü
yeniden saydırmaz. İki modelde de yaygın xHCI ve HDA ayrıca listelenir.

Q35 üzerinde hem AHCI denetleyicisi hem NVMe bulunduğunda iki model
de 1/4 alabilir. Bu satırlar PCI benzerliğini gösterir. `Makine`
satırını SMBIOS, sürücü bağını tek tek PCI işlevleri belirler.

## Comet Lake USB ve ses uyumluluğu

Yerel PCI ID Project listesinin 2024.03.31 sürümünde **8086**
üreticisi altında 06ed Comet Lake USB 3.1 xHCI ve 06c8 Comet Lake
PCH cAVS olarak geçer. Fiziksel G6 üzerindeki PCI işlevleri henüz
okunmadı. 06c8 için sınıf 040300 ise HDA keşfi süre bekçisiyle
çalışır. 040100 ve 040380 için KEMGU DSP yolunu atlar. Bu seçim
bir PCI sınıfı kuralıdır. DSP ürün yazılımının durumunu ölçmez.

[xHCI devir kaydı](KEMGU_OS_Donanim_Yol_Haritasi.md),
[xHCI §7.1 uygulaması](../test/ornekler/kem_os_x86_kabuk.kem)
ve [PORTSC denetimleri](../tests/drivers/usb/xhci_kayit_test.kem)
aşağıdaki ayrımı destekliyor.

* **Sahiplik.** HCRST öncesi USBLEGSUP varsa işletim sistemi
  sahiplik ister, BIOS bitini en çok 1.000 kez birer ms bekler ve
  SMI ayarını günceller. Süre aşımında BIOS bitini kendisi temizlemeyi
  dener. Firmware'in gerçekten çekildiği ve portların G6'da doğru
  yönlendirildiği doğrulanmadı. G6'ya özgü bir yönlendirme yazmacı
  varsayılmadı.
* **Güç.** [Kök port taraması](../drivers/usb/xhci_cekirdek.kem)
  bağlantı gördüğünde sıfırlamada PORTSC.PP bitini kurar. Gücü
  kapalı olduğu için bağlantı göstermeyen bir port taramada
  atlanabilir. Soğuk açılış, D3'ten dönüş ve firmware'in güç
  kesmesi açık risklerdir. USB bellek ve klavyeyi ayrı portlarda
  kontrol edin, görünmeyen portu ve açılış türünü kaydedin.
* **Ölçüm.** `make -f tests/drivers/Makefile.drivers dalga55-usb`
  QMP üzerinden iki denetleyicinin BAR'ını ve genişletilmiş
  yetenek zincirini okur. QEMU 8.2.2'de qemu-xhci ve nec-usb-xhci
  için iki derleyicide de sekiz kök portun sekizinde PP açıktı,
  ikisinde bağlantı vardı. USBLEGSUP yoktu. Bu deney BIOS'un
  sahipliği bırakmadığı koşulu veya G6 güç yönetimini kapsamaz.

## Seri konsoldan tam HD masaüstü deneyi

Önce Linux'ta `make calistir_gop_tam_hd` çalıştır. Deney q35 üzerinde
OVMF ile imzalı PXE açılışı yapar. x86_64 konakta kullanılabiliyorsa
KVM, diğer konaklarda TCG kullanır. QEMU'nun seri çıktısını ve
1920×1080 GOP görüntüsünü aynı açılışta okur.

Fiziksel prova için aynı çekirdeği ve masaüstü programını içeren,
otomatik masaüstü açılışı kapalı bir test yayını hazırla. RAM diskinin
`KEMGU` dizininde `MASAUSTU.ELF` ve
[örnek PNG üretecinin](../tests/qemu/dalga42_masaustu_kahin.py)
`duvar_ornekleri()[0][1]` baytlarını içeren `RESIM.PNG` bulunmalı.
Varsayılan menü, açık tema, normal yazı boyutu ve yönetici konsolu
gerekir. GOP satırı `GOP 1920 1080 7680 1` olmalı.
Seri yolu `SERI` değişkenine ata. Yeni bir günlük adı kullan.
İlk komutu açılıştan önce başlat. Tur bitince ikinci komutu çalıştır.

```bash
python3 tools/g6/kabul.py --tam-hd --baglanti "$SERI" --gunluk build/tam-hd.jsonl
python3 tools/g6/masaustu_denetle.py --tam-hd build/tam-hd.jsonl
```

İlk kareden sonra Terminal, Dosyalar, Görüntüleyici, Düzenle, Ayarlar ve
Görev yöneticisi için açma, taşıma ve kapatma satırlarında `OK` bekle.
Görüntüleyici, Dosyalar içindeki PNG üzerinden açılır. Tur
`H6 1920x1080 aç/taşı/kapat OK` ile biter. Fiziksel kayıtta
`atlanan=0 eksik=0 [] yasak=0 []` beklenir. QEMU kaydına
`--qemu` eklenince yalnız fiziksel aygıtlara özgü kurallar dışarıda kalır.

Her adımda duvar, çubuk, başlık ve içerik bölümlerinin konumu ve
SHA-256 özeti okunur. Görev yöneticisinin işlemci ve bellek yüzdeleri
değişir. Bu içerik alanında seri kayıt tek başına yalnız biçim ve
konumu doğrular. QEMU ayrıca o anki piksel karmasını karşılaştırır ve
süreç sütunlarını denetler. Fiziksel ekranda sayaçları gözle de kontrol et.
Bu kısa tur uzun süreli oturumun ve fiziksel kabulün yerini tutmaz.
