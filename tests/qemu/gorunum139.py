"""Masaüstü kâhinlerinin bağımsız renk ve yerleşim ölçüleri (mantıksal piksel)."""

ON, IC, ALT = 0xe6eef5, 0x17283b, 0x223249
ODAK, PASIF, KENAR = 0x2a6099, 0x384c65, 0x72839a
BEYAZ, SECIM, DIZIN = 0xffffff, 0x2563eb, 0x55ffff
ARAC, KISAYOL, IPUCU, CIZGI = 0x223042, 0xb1cce8, 0x9eb6d0, 0x829ab5
BASARI, HATA, HATA_ON = 0x68ce96, 0x2b1a20, 0xffe4e6
KAPAT, BOLME = 0xb91c1c, 0x101720
# İskeletsiz çekirdek penceresinin başlığı ve eski RAMFB seçim zemini.
PNC_ODAK, PANEL = 0x326fb2, 0x285482


GOSTERGE, SES_KAPALI, BEKLEYEN = 0x8ba1bb, 0xed9998, 0xf2b45d


def panel(satir):
    return 4*8, satir*16


def simge(sutun=0, satir=0):
    return 16+72*sutun, 16+72*satir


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


def kutu(gen, yuk, no=2, *, aciklama=False):
    x, y = onay(pencere(gen, yuk, no))
    return x, y+36 if aciklama else y


def onay(p):
    _, x, y, w, h = p
    return x+(w-384)//2+16, y+(h-148)//2+36


def baslik(no=1, gen=1280, yuk=800):
    _, x, y, _, _ = pencere(gen, yuk, no)
    return x+8, y+8


def hucre(no=1, sutun=0, satir=0, *, gen=1280, yuk=800):
    """Ortak araç çubuklu pencerenin 8×16 metin ızgarası."""
    x, y, _, _ = tuval(gen, yuk, no)
    return x + 8*sutun, y + 16*satir


def durum(no=2, gen=1280, yuk=800):
    x, y, _, h = tuval(gen, yuk, no)
    return x, y + (h+8)//16*16


def dosya(no=2, satir=1, gen=1280, yuk=800):
    """Disk sütunundan sonraki ilk ad. Sıfırıncı satır dizin yolu."""
    x, y, w, _ = tuval(gen, yuk, no)
    sutun = w//8
    return x + (160 if sutun >= 48 else min(10, sutun//3)*8), y + 16*satir


def belge(no=3, sutun=0, satir=0):
    # Beş haneli satır numarası ve iki sütun ayraç.
    return hucre(no, 7+sutun, satir)


def yalin(no, baslik=False, *, sutun=0, satir=0):
    """Ortak araç çubuğu olmayan Yardım, Hesap, Arama ve LLVM pencereleri."""
    return 64+16*(no-1)+8+8*sutun, 64+8*(no-1)+(4 if baslik else 28)+16*satir


def ayar_ilk(no, secim, olcek):
    """Seçili ayar ve grup araları metin alanına sığana kadar kaydır."""
    _, y = hucre(no)
    boy = ((durum(no)[1]-y)//(16*olcek)-1)*16
    ilk = 0
    while ilk < secim and ayar(no, secim, ilk=ilk)[1]-y-4+24 > boy:
        ilk += 1
    return ilk


def ayar(no, sira, olcek=1, deger=False, *, ilk=0):
    x, y, w, _ = tuval(1280, 800, no)
    ara = sum(ilk < i <= sira for i in (3, 8, 13))*10
    sutun = min(30, w//(16*olcek)) if deger else 1
    return x + 8*sutun*olcek, y + (24*(sira-ilk)+ara+4)*olcek


def panel_satir(satir):
    return 4*8, satir*16


def cubuk_klavye(gen, yuk):
    return (gen-168)//8*8, yuk-16


def istem(no=2):
    x, y = baslik(no)
    return x, y+32


def sigdir(p, gen, yuk):
    no, x, y, w, h = p
    w, h = min(w, gen), min(h, yuk)
    return no, min(x, gen-w), min(y, yuk-h), w, h


def menu_satiri(sira, adet, *, guc=False, gen=1280, yuk=800):
    """Kenar, çıkış ayracı ve satır ortası. Güç menüsünde oturum çıkışı yok."""
    boy = min(26, (yuk-24-8-6)//adet)
    x = gen-200-8 if guc else 8
    return x+12, yuk-24-8-6-(adet-sira)*boy+(boy-16)//2


def cubuk(yuk=800):
    return (yuk-16)//16*16


def kapat(no):
    _, x, y, w, _ = pencere(1280, 800, no)
    return x+w-4-11, y+3+11
