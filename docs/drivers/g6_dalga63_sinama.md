# HP EliteDesk 800 G6 için SOL sınaması

Bu adımlar fiziksel makineyi yöneten kişi içindir. Dalga 63 yalnız
QEMU'da koştu. Önceki Linux ölçümlerindeki adresler değişebilir.
USB'den açın, SOL kaydını güç vermeden önce başlatın. İç diski yazılabilir
bağlamayın. Bu kontrol için ses çalmak gerekmez.

## Açılış

1. `TAHSIS PANIK 1114112 32768` olağan 8 sayfalık tahsis kaydıdır.
   Başlangıç adresi değişebilir. Kabuk açılmazsa bundan sonraki son
   satırı, varsa istisna ve hata satırlarını da alın.
2. SATA bağlantısı yoksa `AHCI port 0 bos` beklenir. DET 0 ve 4 boştur.
   DET 1 için en çok 100 × 1 ms beklenir. Yalnız DET 1 sürerse
   `KABUK HATA ahci PxSSTS zaman asimi AHCI port 0` görülür.
   DET 3 bağlı aygıttır.
3. 00:1f.3 işlevi klasik HDA uyum kipindeyse aşağıdaki sırayı arayın.
   Üçüncü satırın son alanı bit maskesidir. Yalnız adres 0 görünürse
   1, adres 2 de görünürse 5 olur. Başlatma durursa son adımı ve
   `HDA_ADIM 7` ile başlayan hata açıklamasını saklayın.

```text
HDA_ADIM 1 BDF 251
HDA_ADIM 2 BAR 274878955520
HDA_ADIM 3 CRST STATESTS 5
HDA_ADIM 4 CORB RIRB
HDA_ADIM 5 codec 0
HDA_ADIM 6 DMA durdu
HDA_ADIM 7 bagli
```

## Kabuk

- `donanim rapor` ile `PCI_BAG 251 bağlı` ve
  `PCI_BAR 251 0 0x0000004000100000 16384` başlangıcını arayın.
  Bellek türünden sonra `yüksek eşlendi UC` gelmeli.
  BAR4, 0x4000000000 adresindeki 1 MiB DSP penceresidir.
  `PCI BAR ust yarisi bozuk`, `PCI BAR eslenemedi` veya
  `PCI BAR UC eslenemedi` görülürse ilgili BDF ve adresi kaydedin.
  Normal rapor, varsa yazılabilir /ev dizinine donanim.txt de kaydeder.
- `ses rapor` için `HDA_ADRES 0 yanıt 10ec0897` ve `HDA_CIKIS`
  beklenir. Düğüm numaraları kodeğe özgüdür. HDMI görünüyorsa
  `HDA_ADRES 2 yanıt 8086280b` veya `HDA_ADRES 2 yanıt yok` geçerlidir.
  HDMI sessiz kaldığında da analog çıkış seçilebilmelidir.
- `diskler` içinde `/diskler/nvme0p1 ESP salt okunur` ve
  `/diskler/nvme0p2 tanınmadı` beklenir. İkinci satır ext4 için
  envanter bilgisidir. Bağlama veya biçimlendirme yapılmaz.
  BPB 65. baytta bit 0 kuruluysa veya etkin FAT[1] girişinde temiz
  kapanış biti 27 sıfırsa `UYARI kirli FAT32 /diskler/nvme0p1`
  görülmelidir. Salt okunur bağlama bu bitleri değiştirmez.

## Ayrıcalıklı işlemlerin envanteri

Yeni KEMGU dosyalarında güvensiz blok yoktur. ARM64'te
`arm_pci_yuksek_esle` TCR_EL1'i ayrıcalıklı bir okumayla sorgular.
Fiziksel adres boyutu yetmiyorsa yüksek pencereyi kurmaz.
x86_64'te mevcut PCI ve sayfa tablosu erişim yordamları kullanılır.
Sabit disk denetimi, geçersiz BAR için sürücü açılış iznini kapatır.
Kullanıcı tarafında `web_paket_ac` önceden `web_bekle` içinde bulunan
bölge geçişini devralır. Sayaç tavanı aynı kalır.
