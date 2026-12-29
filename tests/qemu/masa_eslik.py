"""GOP ve RAMFB üzerinde aynı kilit ve dosya arama beklentileri."""
import gorunum139


def kilit_kontrol(tus, hucre, ornek=None):
    tus('l', 'ctrl', 'alt')
    hucre(32, 32, 'Masaüstü kilitli', arka=gorunum139.PASIF)
    tus('esc')
    tus('f1', 'alt')
    tus('y')
    maske = hucre(32, 64, '* ', arka=gorunum139.PNC_ODAK)
    # Aynı PPM dosyası sonraki hücre ölçümünde yeniden yazılır.
    if ornek is not None:
        _, yol = maske
        ornek.write_bytes(yol.read_bytes())
    tus('backspace')
    hucre(32, 64, '  ', arka=gorunum139.PNC_ODAK)


def arama_kontrol(hucre, mimari, sorgu, dosya):
    x, y = {'x86_64': (88, 132), 'aarch64': (104, 108)}[mimari]
    hucre(x, y, f'1 sonuç  {sorgu}')
    hucre(x, y+16, dosya, arka=gorunum139.PANEL)
