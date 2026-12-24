# Dalga 86 doğrulama günlüğü

Taban 7209d5b1, görev 11af08e1. Çalışma ağacı kc86, ARM64 konak. Paralel koşum eki gereği
en çok dört make işi ve iki QEMU. Seçici alt make'e sabit -j10 geçiriyor. Bu yüzden yerel
bir MAKE sarmalayıcısı seçilen işleri tek tek çalıştırır ve yasak takımları başlamadan keser.
Üretilen tablolar kapanışa kadar yenilenmez.

## A · H3

- İlk ölçümde 1.019 kaynakta 125 yazma. Sekiz dosyada doğrudan yazma vardı.
  46 işlevin imzası değişti. Bunlara yazan işlevlere referans iletenler de dahil.
  Salt okuyan çağrılar korundu. Kapsam dışı bulgu yok.
- `make calistir_imza_tara` dokuz küçük örnek ve sıfır yazma. Sabotajda
  `ozet_sha256_blok` salt okunur yapıldığında derleme denetimi geçti, tarayıcı
  yerel w üzerinden iki yazma buldu (76, 82), make rc 2. Geri yüklemede sıfır.
- DHCP sunucusu, JPEG, özet ve AES-XTS için dogrula.sh 4/4. 15–18 örneklerinin
  LLVM çıktıları ayrı ayrı cmp ile eşit. `make calistir_kapi_kayit` 287 kök kapı.
- `make test_secili TABAN=11af08e1` tam takımı seçti, paralel koşum kuralı gereği
  alt çağrı engellendi. Seçici sonucu yeşil sayılmadı.
- `calistir_kem_os_arm` geçti. `calistir_kem_os_x86` tabanda da sonrasında da
  6. kanıtta durdu. llvm-objdump, kem_uart_bayt sonunda kem_uart_ham_yaz'a
  atlama ve yardımcıda inb/outb gösterdi. İki ELF'in SHA-256 değerleri değişmedi.
  ARM64 `31b9d75898c322c404e0d5a58157d9f30239932a37c66b597080e48c517eaa23`,
  x86_64 `fd12ad8b915bee07e2fb0282a0f706945ee9a650e0e67fc2ee1fc108e74630d3`.
- `build/kullanici/*.elf` ve `build/kullanici/self/*.elf` ayrı, boş çıktı dizinlerinden
  derlendi. build/kemgu ve build/codegen SHA-256 eşit. 74/74 ELF SHA-256 eşit.
  Güncelleme sürücüsü dogrula.sh ile geçti. Ek ölçümde UEFI kabuk ELF'i farklı
  çıktı (C86-001). Bu yüzden tüm imajlarda eşitlik sağlanamadı.
- 22.24–22.38 TSİ. İlk üç commit erken gönderildi. Kök Makefile'da yalnız
  86-dalga86.mk include satırı var. Kök açık liste kullanıyor.
