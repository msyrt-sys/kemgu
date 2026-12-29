"""Yalnız kâhinin sonlandıracağı CPU yükü ve canlı dilim gözlemi."""
from pathlib import Path
import struct

from bekle import bekle
from surec_elf import CODEGEN, derle


def yerel_yuk(w):
    # Ürün ELF'inde yerel ve surekli aynı argümanı kullanır.
    elf = w/'pay170.elf'
    derle(CODEGEN, Path('tests/qemu/uygulama/hesap.kem'), elf)
    return {elf.name: elf.read_bytes()}


def uyuyan(w):
    # Uyku durumunu gözleyen ps, top ve sinyal denetimleri bitene kadar yaşar.
    return olcum_elfi(w, 'surecden', [
        ('ver sis_uyu(60000);', 'iken doğru { eğer sis_uyu(60000)!=0 { ver 1; } }'),
    ])


def dilim_bekle(c, pid, alt):
    def oku():
        ham = c.mem(c.symbols['kdl_dilim_tablo'], 8*272)
        for kayit in struct.iter_unpack('<34Q', ham):
            if kayit[21] == pid:
                durum, dilim = kayit[20], kayit[23]
                assert durum in (1, 2), ('İş canlı değil', pid, durum, dilim)
                return dilim
        raise AssertionError(('PID yok', pid))
    bekle(f'PID {pid} en az {alt} dilim', oku, lambda n: n >= alt, surec=c.p)


def olcum_elfi(w, ad, degisiklikler):
    """Sınama eşzamanlamasını yalnız çalışma dizinindeki kopyaya uygula."""
    kaynak = Path('test/kullanici')/(ad+'.kem')
    with kaynak.open(encoding='utf-8', newline='') as f:
        metin = f.read()
    for yer, yeni in degisiklikler:
        if metin.count(yer) != 1:
            raise ValueError(f'{kaynak} içinde tek bir {yer!r} bekleniyordu')
        metin = metin.replace(yer, yeni)
    kopya = w/kaynak.name
    with kopya.open('w', encoding='utf-8', newline='') as f:
        f.write(metin)
    elf = w/(ad+'-olcum.elf')
    derle(CODEGEN, kopya, elf)
    return elf.read_bytes()
