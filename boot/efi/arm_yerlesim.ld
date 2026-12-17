/* QEMU virt'in 128 MiB EDK2 haritasında Runtime Services ve EFI
 * yükleyicisi RAM'in ilk 8 MiB'ındaki sayfaları kullanıyor.
 * Ham -kernel imajı kendi yükleme tabanını kullanır.
 */
__kem_yukleme_tabani = 0x40800000;
INCLUDE linker/bare-metal-aarch64.ld
ASSERT(__rodata_sayfa_sonu <= __kem_yukleme_tabani + 0x200000,
       "ARM EFI kodu ve salt okunur verileri ilk W^X bloguna sigmiyor")
