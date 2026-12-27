# KEMGU-OS telefon paketi

**Bu paket telefonda sınanmadı.** Yalnız ARM64 Linux'ta QEMU 8.2.2 ile denendi.

Termux'ta QEMU gerekir: `pkg install qemu-system-aarch64-headless`.
Paketin kendisi başka bir şey istemez, ağdan bir şey indirmez.

- `sh baslat.sh` metin konsolunu açar.
- `sh baslat.sh masaustu` masaüstünü VNC ile `127.0.0.1:5901` adresinde sunar.
  `kemgu>` gelince `baslat masaustu oturum` yaz.
- Çıkmak için `kapat` yaz. Yanıt yoksa Ctrl+A, ardından X.

Dosyaların `kemgu.qcow2` içinde kalır. O dosyayı silersen disk ilk hâline döner.
Sürüm, kaynak deposundaki git karmasıdır ve `SURUM` dosyasında yazar.
