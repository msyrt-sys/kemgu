"""Yalnız geçici ESP içindeki derlenmiş üretim kodunda tek komutluk değişiklikler."""
import re
import shutil
import struct
import subprocess

from sira207 import ac, baslat, bitti, bekle, durumlar
from bekle import tik_bekle


def komutlar(elf, ad):
    metin = subprocess.check_output(['llvm-objdump', '-d', '--disassemble-symbols='+ad, elf],
                                    encoding='utf-8')
    assert '<'+ad+'>:' in metin
    return [(int(a, 16), bytes.fromhex(b), ' '.join(k.split()))
            for a, b, k in re.findall(r'^ *([0-9a-f]+): ((?:[0-9a-f]{2} )+)\s*([^\n]+)$', metin, re.M)]


def konum(veri, adres, n):
    # ELF64 little endian. Yalnız yürütülebilir LOAD içindeki dosya baytları.
    assert veri[:6] == b'\x7fELF\x02\x01'
    ph, = struct.unpack_from('<Q', veri, 32)
    boy, adet = struct.unpack_from('<HH', veri, 54)
    for i in range(adet):
        tur, bayrak, of, bas, _, uzunluk = struct.unpack_from('<IIQQQQ', veri, ph+i*boy)
        if tur == 1 and bayrak & 1 and bas <= adres <= bas+uzunluk-n:
            return of+adres-bas
    raise AssertionError(adres)


def bozmalar(elf):
    boru = komutlar(elf, 'ks_boru_veri')
    ilet = komutlar(elf, 'ks_ilet')
    for ad, liste, islem in [('veri', boru, 'andq '), ('kapat', ilet, 'movq $0x0,')]:
        satir, = [x for x in liste if x[2].startswith(islem) and '<ks_boru_uyku>' in x[2]]
        yield ad, satir, b'\x90'*len(satir[1]), None
    # Yazma yetkisi olmayan okur ucunu yazıcı gibi kabul et.
    uc, = [x for x in ilet if x[2].startswith('cmpl $-0x4,')]
    assert uc[1][-1] == 252
    yield 'hata', uc, uc[1][:-1]+b'\xfd', 42
    # Okuma başını ilerletirken düşük biti sil. Kısmi okuma sonrası
    # eski bayt yeni sahibin verisinin üzerine gelir.
    bas, = [x for x, y in zip(boru, boru[1:]) if x[2].startswith('andl $0xfff,')
            and re.fullmatch(r'movq %\w+, \(%\w+\)', y[2])]
    assert bas[1][-4:] == (4095).to_bytes(4, 'little')
    yield 'sar', bas, bas[1][:-4]+(4094).to_bytes(4, 'little'), 54


def durdu(c, ad):
    # Çocuk ilk boruda veri/EOF varken hâlâ bekliyor. Zaman aşımı kanıt sayılmaz.
    def kilitli():
        p = c.sayi('kb_havuz')
        if not p or not c.sayi('ks_boru_uyku'):
            return False
        _, dolu, okur, yazar = struct.unpack('<4Q', c.mem(p, 32))
        durum = durumlar(c, 2)
        return (durum == [6, 8] and okur > 0 and
                (dolu == 1 if ad == 'veri' else yazar == 0 and dolu == 0))

    bekle('gerçek boru bekleyeni', kilitli, sure=8, surec=c.p)
    tik_bekle(lambda: int.from_bytes(c.mem(c.symbols['kdl_cekirdek_bsp']+16, 8), 'little'),
              4, surec=c.p)
    assert kilitli(), ad


def boz(w, pc, elf):
    ilk = (pc/'k.elf').read_bytes()
    assert ilk == (pc/'esp/KEMGU/CEKIRDEK.ELF').read_bytes()
    for ad, (adres, eski, metin), yeni, kod in bozmalar(pc/'k.elf'):
        k = w/('b'+ad)
        shutil.copytree(pc/'esp', k/'esp')
        veri = bytearray(ilk)
        i = konum(veri, adres, len(eski))
        assert veri[i:i+len(eski)] == eski and eski != yeni and len(eski) == len(yeni)
        veri[i:i+len(eski)] = yeni
        (k/'k.elf').write_bytes(veri)
        (k/'esp/KEMGU/CEKIRDEK.ELF').write_bytes(veri)
        with ac(k/'q', k, elf, 1) as (c, uart):
            assert c.mem(adres, len(yeni)) == yeni, ad
            baslat(uart, ad)
            if kod is None:
                durdu(c, ad)
            else:
                bitti(uart, kod)
        print('BOZ207 OK', ad, metin, kod or '4 tık bekledi', flush=True)
    assert (pc/'k.elf').read_bytes() == ilk
