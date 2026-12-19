"""Pi seri yazmaçlarını sahte bir MMIO alanında denetle."""
import ctypes as c
from pathlib import Path
from rpi_dtb import agac


def seri_sahte():
    return """
küresel değişken pi_sahte: tam64 = 0;
çıplak işlev seri_sahte(a: tam64) { pi_sahte = a; }
çıplak işlev kdl_mmio_oku32(a: tam64) -> tam32 {
    değişken p: *tam32 = (pi_sahte+(a & 131071)) olarak *tam32;
    ver *p;
}
çıplak işlev kdl_mmio_yaz32(a: tam64, v: tam32) {
    değişken p: *tam32 = (pi_sahte+(a & 131071)) olarak *tam32;
    *p = v;
}
""" + Path('runtime/mimari/arm64/rpi/seri.kem').read_text(encoding='utf-8')


def seri_dene(k):
    k.pi_hat_sec.restype = c.c_int64
    k.pi_hat_kur.restype = c.c_int64
    k.pi_hat_kur.argtypes = [c.c_int32, c.c_int32, c.c_int64, c.c_int64]
    k.pi_hat_yaz.argtypes = [c.c_int64, c.c_int32]
    k.pi_hat_oku.argtypes = [c.c_int64]
    for no in range(1, 6):
        m = (c.c_uint32 * 32768)()
        k.seri_sahte(m)
        assert not k.pi_hat_sec(agac(), 3)
        assert not k.pi_hat_kur(3, 2, 115200, 48000000)
        assert not k.pi_hat_kur(4, 6, 115200, 48000000)
        assert not k.pi_hat_kur(4, no, 0, 48000000)
        assert not any(m)
        kart = 3 if no == 1 else 4
        saat = 250000000 if no == 1 else 48000000
        pin = [None, 32, 0, 4, 8, 12][no]
        sec = pin // 10
        m[sec] = 0xaaaaaaaa
        u = k.pi_hat_sec(agac(kart, seri=(no, 115200, saat)), kart)
        assert u == [0, 0x3f215040, 0xfe201400, 0xfe201600, 0xfe201800, 0xfe201a00][no]
        maske = 63 << (3*(pin % 10))
        tur = 2 if no == 1 else 3
        assert m[sec] == (0xaaaaaaaa & ~maske) | (tur*9 << (3*(pin % 10)))
        a = (u & 131071)//4
        if no == 1:
            assert m[a+10] == round(saat/(8*115200))-1 and m[a+8] == 3
            durum, dolu, hazir = a+5, 0, 33
        else:
            assert (m[a+9], m[a+10]) == divmod(round(saat*4/115200), 64)
            assert m[a+12] == 769
            durum, dolu, hazir = a+6, 48, 0
        m[durum] = dolu
        assert not k.pi_hat_yaz(u, 65) and k.pi_hat_oku(u) == -1
        m[durum] = hazir
        assert k.pi_hat_yaz(u, 65) and m[a] == 65
        m[a] = 66
        assert k.pi_hat_oku(u) == 66
