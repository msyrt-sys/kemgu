# Dalga 265 · Yerel koşum

Taban 7bfbc5f1c (görev), ürün 520de9d51. ARM64, Clang 18.
Saatler 30 Aralık 2026, İstanbul. Komutları depo kökünden, üretilen
ikili çalıştıranları /home/msyrt/sinirli.sh altında koştum.
Seçiciyi her aşamada önce çalıştırmadan sorguladım. Eşlenmeyen
dosyalarda ve selfhost değiştiğinde test_tumu seçildiği için
paralel koşum eki gereği bu seçimi yürütmedim.

- 22.31–22.34 · Bölüm 1. lig217/olc.py --tur 41 ile 34 × 3 × 4 sonuç
  ve sayaçlı ikizler eşit. profil.py ile ARM64 komutları karşılıklı.
  Büyük boyda C karşısında 9 önde, 3 yakın, 22 geride.
