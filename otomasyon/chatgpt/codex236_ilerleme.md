# Dalga 236 ilerlemesi

30 Aralık 2026 TSİ. Taban 10cf87887, görev 3f2ab6808. Paralel koşum
eki gereği seçici önce çalıştırmadan sorgulanır. Tam, geniş ve dayanıklılık
takımları yok. Elle koşulan programlar sinirli.sh altında.

- 14.34 · 1. Hazırlık 24 sn, ilk VirtIO ölçümü 32 sn, ikisi de rc=0.
  16 MiB/yön, 1000 kısa bağ, 0 kayıp, dört bildirim bozması reddedildi.
  LLVM ve llvm-objdump dökümü x86_64'te 20, ARM64'te 24 işlev gösterdi.
  İlk ARM denemesi yalnız x86 simgesi aradığı için durdu. İki giriş adıyla
  denetlendi. Seçici 3f2ab6808 için test_tumu önerdi, çalıştırılmadı.
