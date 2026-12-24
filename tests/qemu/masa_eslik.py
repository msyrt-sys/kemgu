"""GOP ve RAMFB üzerinde aynı kilit ve dosya arama beklentileri."""


def kilit_kontrol(tus, hucre):
    tus('l', 'ctrl', 'alt')
    hucre(32, 32, 'Masaüstü kilitli', arka=0x384c65)
    tus('esc')
    tus('f1', 'alt')
    tus('y')
    yol = hucre(32, 64, '* ', arka=0x326fb2)
    tus('backspace')
    hucre(32, 64, '  ', arka=0x326fb2)
    return yol


def arama_kontrol(hucre, mimari, sorgu, dosya):
    x, y = {'x86_64': (88, 132), 'aarch64': (104, 108)}[mimari]
    hucre(x, y, f'1 sonuç  {sorgu}')
    hucre(x, y+16, dosya, arka=0x285482)
