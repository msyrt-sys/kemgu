# KEMGU 1.0 belge koşumu

Başlangıç 24 Aralık 22.24 TSİ. Taban `7b2fefe7`, devralınan ağaç
`7209d5b1`. Linux aarch64. Seçicinin sabit -j10 çağrısı yerel make
sarmalayıcısında -j1 ile sınırlandı. Tam takım hedefleri engellendi.

## A · Kurulum

- README ve tek kurulum tarifi. Önceki paket karşılaştırması korundu.
  `make calistir_kurulum` temiz yerel klonda geçti. İlk program 42 yazdı.
  `maake all` sabotajı kabukta 127, make'te 2 verdi.
- İlk `calistir_kurulum_qemu` denemesinde kaldırılmış X86_KAHIN_C_ON
  yüzünden x86 nesneleri yoktu. X86_KAHIN_ON ile ARM, USB ve PXE açıldı.
  QEMU tariflerinde cihaz seçenekleri doğrulanıyor ve konsol otomatik bağlanıyor.
- Windows ve Linux x86_64 tohumları depoda. Bu konakta yalnız Linux ARM64
  yerel derlemesi sınandı. Paket kurulmadı. Seçici tabanı 7b2fefe7.
