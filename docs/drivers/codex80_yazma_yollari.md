# H5 yazma yolları

x86 kabuğunda sabit diskler başlangıçta salt okunur. Bağlama adı, açılış bölümü,
kullanıcı onayı ve tanı kipi bu sınırı değiştirmez. NVMe ad alanı 1 için
denetleyici BAR ve 32, AHCI için BAR ve 0–31 port numarası kullanılır.
İzinler aygıt nesnesindedir. Son sektör dahildir. Ret aygıta iletilmez.
Yazma sayacı komut gönderme girişimidir, başarılı kalıcılık göstergesi değildir.

| Çağıran / amaç | Önceki denetim ve atlama olanağı | Son yol |
|---|---|---|
| FAT32, VFS, fsync, kullanıcı ve masaüstü | kd_yazma_izni, ESP ve bağlama kipi. Tanı bunu atlayabilir | kd_yaz_adimlari, bd_koy, bd_bosalt, bd_ham_yaz |
| Büyük FAT32 zinciri, DMA | ksa_disk, çerçeve hizası sektör izni sağlamıyordu | bd_dma veya ksa_sifreli_disk |
| ext2/ext3 taşıma, yazma, onarım, günlük | kd_ext2_yaz_izni ve bölüm ofseti | bd_ham_yaz |
| FAT günlüğü, geri oynatma, ESP tanı raporu, kapanış, açılış ayarları | kd_gunluk_yayinla ve tanı kipi normal bağlama iznini atlar | bd_ham_yaz ya da bd_koy |
| kur, ağ kurulumu, MBR, yedek, EFI kopyası | hedef/kaynak ayrımı ve onay, dosya sistemi dışında | kd_kur_dma_yaz → bd_dma, kd_kur_ham_yaz → bd_ham_yaz, bd_dogrudan_yaz |
| bölümleme, geri alma, biçim, güncelleme yuvaları | GPT ve boy denetimi, ham LBA kullanabilir | kd_gpt_yayinla, kd_bicim_veri kullanan yol, güncelleme → bd_ham_yaz |
| Şifreli veri ve yansıtma | mantıksal sınır fiziksel yuva izni sağlamaz | bd_sifre_veri_yayinla → bd_dogrudan_yaz, üye başına blok yolu |
| Panik kaydı | önceden seçilen USB nesli, BOT doğrudan erişimi | kd_panik_usb_yaz yalnız USB |
| Ağ RAM diski ve /ram | fiziksel çerçeve boyu | RamBlok ya da ksa_kopya |
| Ayrı sürücü sınamaları | kem_os_x86_blok yalnız 8192 sektörlü fikstürde 200–264. kem_os_x86_nvme ve kem_os_x86_ahci sürücüyü doğrudan sınar | kabuk çekirdeğine bağlanmaz |
| VirtIO gösterimi ve ARM virt | kem_os, kem_os_x86 sektör 7, kem_minifs, kem_ag_arm, kem_vfs_hw FAT/ext2 ve panik | vblk_yaz ayrı yürütücü |
| Raspberry Pi FAT | pf katmanında dizin girdisi | sd_sektor ayrı yürütücü |

Ayrı bir disk takas yazıcısı bulunmadı. x86 kabuğunda blok_yaz yalnız
bd_dogrudan_yaz içinde, blok_cerceve_aktar yalnız bd_dma içinde çağrılır.
İkisi de bd_yazabilir kullanır. Kirli önbellek ve parçalanacak DMA da önceden
denetlenir. Bu nedenle boş bir iç diskte kur, bölümleme ve ESP'nin tanı
yazıları da reddedilir. USB kuralları değişmez.

ARM64 virt H5 girişinde `vblk_h5_kapat` ilk kurulumdan önce ve yeniden
kurulumda yazmayı kilitler. `ab_h5_bolum` iki GPT kopyasını ve bölüm
başlığını doğrular. `vblk_yaz` yalnız o MMIO tabanından tek sektörlük
FAT32 yazımına izin verir, sınır dışı isteği kuyruğa koymadan sayıp -7
döndürür. Bu giriş QEMU H5 profiline özgüdür. Eski ham sektör ve MiniFS
tanı çekirdekleri kendi deneylerini sürdürür.
