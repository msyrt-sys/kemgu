"""Metin soruları ve bağımsız deneyler. Beklentiler sorular134.tsv'de."""
from ornek129 import ana


def metinler():
    yield "M1", ana("""// Tahsis yetkisiyle ayrılan tek hücrenin bölge ömrünü sına.
değişken y: yetki<Bellek> = yetki_olustur(3, 3);
değişken p: *tam32 = bölge_al(y, 1);
güvensiz { p[0] = 25; }
geri_al(y);
güvensiz { yazdir_tam(p[0]); }""")
    yield "M2", ana("""değişken b: Dizi<tam8> = [0, 65, 0, 66];
yazdir_tam(metin_uzunluk(metin_baytlardan(b, 0, 4)));
yazdir_tam(metin_uzunluk(metin_baytlardan(b, 1, 3)));""")
    yield "M3", ana("""değişken a: tam32 = -2147483648;
değişken b: tam32 = 2147483647;
yazdir_tam64((a olarak karakter) olarak tam64);
yazdir_tam64((b olarak karakter) olarak tam64);
değişken c: tam64 = 4294967297;
yazdir_tam64((c olarak karakter) olarak tam64);""")
    yield "M4", ana("""değişken f = dosya_ac("yok", "okuma");
dosya_kapat(f);
dosya_kapat(dosya_gecersiz());
yazdir_tam(7);""")
