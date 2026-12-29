"""Masaüstü kâhinlerinin bağımsız renk ve yerleşim ölçüleri (mantıksal piksel)."""

ON, IC, ALT = 0xe6eef5, 0x17283b, 0x223249
ODAK, PASIF, KENAR = 0x2a6099, 0x384c65, 0x72839a
BEYAZ, SECIM, DIZIN = 0xffffff, 0x2563eb, 0x55ffff
ARAC, KISAYOL, IPUCU, CIZGI = 0x223042, 0xb1cce8, 0x9eb6d0, 0x829ab5
BASARI, HATA, HATA_ON = 0x68ce96, 0x2b1a20, 0xffe4e6
KAPAT, BOLME = 0xb91c1c, 0x101720
# İskeletsiz çekirdek penceresinin başlığı ve eski RAMFB seçim zemini.
PNC_ODAK, PANEL = 0x326fb2, 0x285482


DUVAR = 0x101e30
SERIT = 24


def duvar_rengi(y):
    return DUVAR + 257*(y//SERIT)


def pencere(gen, yuk, no=1):
    """Ekran boyutundan ilk ve basamaklı pencereyi hesapla."""
    en = min(gen, max(672, 8*(5*gen//64)))
    boy = min(yuk-24, max(472, 72+16*((2*yuk//3-64)//16)))
    ilk = min(64, max(0, yuk-24-boy-32))
    adet = 1+(yuk-24-boy-ilk)//32
    return no, min(gen-en, 96+16*(no-1)), ilk+32*((no-1) % adet), en, boy


def tuval(gen, yuk, no=3):
    _, x, y, w, h = pencere(gen, yuk, no)
    return x+8, y+64, w-16, h-96


def kutu(gen, yuk, no=2):
    _, x, y, w, h = pencere(gen, yuk, no)
    return x+(w-384)//2+16, y+(h-148)//2+36


def baslik(no=1, gen=1280, yuk=800):
    _, x, y, _, _ = pencere(gen, yuk, no)
    return x+8, y+8
