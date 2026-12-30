# Kurulum paketlerinin kaynakları

Masaüstünü denemek için [İlk gün kılavuzuna](kullanici/ilk_gun.md) git.

Kurulum için [derleyici paketlerini](kurulum/README.md) ve gerekiyorsa
[QEMU paketlerini](kurulum/qemu.md) kullan.
Linux arşiviyle sanal diskleri birlikte üretmek için
[sürüm taslağındaki paket adımlarını](surum/1.0.md#yerel-sürüm-paketini-dene) izle.

Bu tablo bakım içindir. CI ile yerel geliştirme ortamında açıkça
istenen paketleri gösterir. Temel sistem araçları ayrıca gerekir.

| Ortam | Paketler |
|---|---|
| Linux CI | `clang gcc make file llvm lld ovmf` |
| Linux ARM64 | `clang gcc make lld llvm libclang-rt-dev qemu-system-arm qemu-system-x86 util-linux time git python3` |
| Windows | `mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-make mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-compiler-rt file` |
