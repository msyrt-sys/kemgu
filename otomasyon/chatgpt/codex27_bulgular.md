# Dalga 27 bulguları

- Kök Makefile'da `bootstrap`, `test-drivers` ve `lint` hedefleri yok.
  Mevcut `build/kemgu`, `build/codegen`, runtime nesne hedefleri ve sürücü
  alt Makefile kullanıldı. Kurulu araçlar sayesinde sudo gerekmedi.
- Bölüm 1 için `mke2fs -d` ile üretilen 1 KiB ve 4 KiB imajlarında
  `debugfs -R 'ls -p /'` ve `stat` bağımsız kâhin olarak kullanıldı.
