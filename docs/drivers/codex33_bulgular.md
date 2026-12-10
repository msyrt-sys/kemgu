# Dalga 33 bulguları

## x86 kabuk derleme belleği

- İlk `calistir_derleme_olcum` koşumunda öz derleyici tepe RSS
  364.280 KiB, sınır 360.816 KiB. C derleyicisi 75.968 KiB kullandı.
  Kayıt `build/d33-1-kapilar.log`.
- Yinelenen ve kullanılmayan içe aktarmaları azaltıp kalanları
  bağımlılık sırasına alırken 362.660 KiB ölçüldü.
  Kayıt `build/d33-1-olcum-3.log`.
- FSInfo imza denetimi BPB modülüne taşındı. Kabuktan tam imaj onarımı
  içe aktarımı kalktı. Ölçüm 358.052 KiB ile geçti.
  Kayıt `build/d33-1-olcum-4.log`.
