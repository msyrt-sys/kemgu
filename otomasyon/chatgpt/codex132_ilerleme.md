# Dalga 132 · H1, H5, H6

Taban `9b461ee5`. Son paralel koşum eki geçerli. Seçici tam takım önerirse
yalnız bölüm ve teslim kapıları çalıştırılır. Ayrı bir ek havuz belirtilmemiş.

- A1 · C uygulaması, dil başvurusu ve LLVM bildirimleri denetlendi.
  `make -j2 _kem_os_x86_derle build/kdl_runtime.o` geçti. Taban ELF 423048,
  llvm-size text 361911 bayt. Konak aarch64, mevcut tohumdan kurulu build/kemgu.
  `make -j1 test_secili TABAN=9b461ee5` ilk denemede rc=2, tabanda KAPI_YUZEY_HARITASI bayat. Yenileme son committe.
