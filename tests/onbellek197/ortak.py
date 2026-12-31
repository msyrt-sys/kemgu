"""İki gerçek çekirdekte aynı dosya çağrıları ve bağımsız ad tablosu okuması."""
from pathlib import Path
import struct
from olc import girdi
from surec_elf import derle

D = Path(__file__).parent


def veriler():
    veri = girdi()
    veri['veri']['yaz'] = b'A'
    return veri


def hazirla(w, arm=False):
    kaynak = (D.parent/'onbellek193/deney.kem.in').read_text(encoding='utf-8')
    i = kaynak.index('    kag_satir("HAZIR193");')
    j = kaynak.index('    eğer kag_esit(ad,"buyuk")', i)
    s = kaynak[:i].replace('argc!=2','argc!=3')+'    değişken kok: metin=sis_argv(argv,2);\n'
    s += kaynak[j:]
    if not arm:
        import re
        s = re.sub('"/ev(/[^"]*)"', r'metin_birlestir(kok,"\1")', s)
    s = s.replace('    ver 23;', '    ver yuk197(ad,kok,p);')
    assert s.count('ver yuk197(')==1
    s += (D/'yuk.kem.in').read_text(encoding='utf-8')
    (w/'d.kem').write_text(s, encoding='utf-8', newline='')
    derle('build/codegen', w/'d.kem', w/'d.elf', arm=arm)
    return {'d.elf': (w/'d.elf').read_bytes()}


def anlik(oku, h):
    veri = oku(h, 128+64*320)
    adlar = {}
    for i in range(128, len(veri), 320):
        kim, _, tur, _, _, n = struct.unpack_from('<QQqQQQ', veri, i)
        if kim and tur:
            assert 0<n<=255
            adlar[veri[i+64:i+64+n].decode()] = kim
    return adlar, struct.unpack_from('<Q', veri, 72)[0]


def tutarli(kos, bak, disk=''):
    kos('hazir')
    eski, ilk = bak()
    ilgili = {'/veri/yaz', '/veri/YAZ', '/veri'}
    assert ilgili <= eski.keys(), eski
    fark = kos('degistir')
    yeni, son = bak()
    print('yazma', eski, yeni, 'isabet', son-ilk)
    assert yeni['/veri/k'] == eski['/veri/k'] and son>ilk, (eski, yeni)
    assert not ilgili.intersection(yeni)
    anahtar = disk+'_' if disk else ''
    assert fark[anahtar+'wr_operations']==(20 if disk else 12)
    assert fark[anahtar+'flush_operations']=={'':6,'usb':9,'sata':9,'nvme':0}[disk]
    kos('dogrula')
