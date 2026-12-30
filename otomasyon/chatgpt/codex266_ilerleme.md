# Dalga 266 · Kitaplık tutarlılığı

30 Aralık 2026, TSİ. Başlangıç 22.31. Dal codex/dalga266, taban
h0/k120 (520de9d51), görev 3d572e5ac. Hazır derleyici ve yerel
kdl_runtime.o kullanıldı. Koşumlar sinirli.sh içinde, make en çok
-j2, tek QEMU. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

## 1 · 22.38

13 kaydı ayırdım, iki dizi hatasını tabanda ürettim. Üç ayrı SIGABRT
ve C260-002/003 çıktılarını ölçtüm. Onarım241 ve Hız185 metin geçti.
`make -j2 test_secili TABAN=h0/k120` geçti. Belge 9/9, x86 QEMU
BELGE15 8 kaynak ve 178 komut. 52 başvuru programının taban özetini aldım.
