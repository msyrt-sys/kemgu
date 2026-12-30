"""Kullanıcı ELF'inde önce/sonra. TCG komutu ve KVM süresi farklı serilerdir."""
from contextlib import nullcontext
import os
from pathlib import Path
import re
from statistics import median
import struct
import subprocess
import zlib
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import Console, boot
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from surec_imaj import imajlar
from surec_elf import CODEGEN, derle
from ikili import eski, dokum, denetle
import olc200

D = Path(__file__).parent
K = Path('test/kullanici')
OKU = olc200.oku
VERI = (b'a'*29+b'#1\n')*256


def saat(arm):
    if arm:
        return (olc200.olc.parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')+
                olc200.olc.parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq'))
    return olc200.olc.parca('runtime/mimari/x86_64/kem_pci_hw.kem', 'bm_tsc_oku').replace(
        'bm_tsc_oku', 'masa_profil_saat')+'\nişlev kz_cntfrq() -> tam64 { ver 1; }\n'


def resim(ad):
    # 128×128, girdi üretimi pencerenin dışında. JPEG'de 256 bloğun
    # her biri DC farkı 0 ve EOB için birer sıfır bit kullanır.
    if ad == 'jpeg':
        kaynak = OKU(Path('tests/drivers/ekran/jpeg_test.kem'))
        b = bytearray(map(int, kaynak.split(' = [', 1)[1].split('];', 1)[0].split(',')))
        i = b.index(b'\xff\xc0')+5
        assert b[i:i+4] == bytes([0, 1, 0, 1]) and b[-3:] == b'\x3f\xff\xd9'
        b[i:i+4] = struct.pack('>HH', 128, 128)
        b[-3:-2] = bytes(64)
        return b, 'jpeg_coz', 'tarama_piksel', '0x808080'

    def parca(t, v):
        return struct.pack('>I', len(v))+t+v+struct.pack('>I', zlib.crc32(t+v))

    bas = struct.pack('>IIBBBBB', 128, 128, 8, 2, 0, 0, 0)
    satir = b'\x00'+bytes([10, 20, 30, 40, 50, 60])*64
    b = b'\x89PNG\r\n\x1a\n'+parca(b'IHDR', bas)+parca(b'IDAT', zlib.compress(satir*128))+parca(b'IEND', b'')
    return b, 'resim_png_coz', 'png_piksel', '0xff28323c'


def program(ad, arm):
    ek = ''
    once = ''
    islem = ''
    if ad in ('ara', 'regex'):
        ek = OKU(K/'bul.kem').replace('işlev kullanici_main(', 'işlev asil(')
        kip, desen, yol = ('-i', 'aaaaaaaaaaaaab', 't') if ad == 'ara' else ('-E', 'xyz123', 'rx')
        once = f'''kag_koy(p,0,sis_metin_adres("bul"));
        kag_koy(p,1,sis_metin_adres("{kip}"));
        kag_koy(p,2,sis_metin_adres("{desen}"));
        kag_koy(p,3,sis_metin_adres("/veri/{yol}"));'''
        islem = 'eğer asil(4,p)!=1 { ver 11; }'
    elif ad in ('araedit', 'renk'):
        ek = OKU(K/'duzenle.kem').replace('işlev kullanici_main(', 'işlev asil(')
        once = '''değişken t: DuTampon=du_bos();
        eğer du_yukle(&değişken t,"/veri/t",p)!=0 veya t.boy!=8192 { ver 12; }'''
        if ad == 'araedit':
            islem = 'eğer du_bul(&değişken t,"yok",yanlış,doğru)!= -1 { ver 13; }'
        else:
            once += ' t.yer=t.boy;'
            islem = '''du_ciz(&değişken t,"yazi.ks","",p,20,80,doğru);
            eğer t.ust!=238 veya t.sol!=0 { ver 14; }'''
    elif ad == 'matris':
        ek = 'kullan stdlib::matris::{ mat_olustur, mat_carp };'
        once = '''değişken a=mat_olustur(64,64,3);
        değişken b=mat_olustur(64,64,7);'''
        islem = '''değişken c=mat_carp(a,b,64,64,64);
        eğer dizi_boyut(c)!=4096 { ver 15; }
        için x: c { eğer x!=1344 { ver 16; } }'''
    elif ad == 'json':
        ek = OKU(Path('test/kesirli132/konuk.kem')).split('işlev kullanici_main(')[0]
        ek += OKU(Path('test/kesirli132/abi.kem'))+'\nkullan stdlib::json::{ JsonDeger, json_ayristir, tirnak };'
        once = '''değişken a="abcdefgh";
        iken metin_uzunluk(a)<8192 { a=metin_birlestir(a,a); }
        değişken g=metin_birlestir(tirnak(),metin_birlestir(a,tirnak()));'''
        islem = '''eşleş json_ayristir(g) {
            hata(e)=>{ ver 17; }
            tamam(d)=>{ eşleş d {
                JsonDeger::Metin(s)=>{ eğer değil metin_esit(s,a) { ver 18; } }
                _=>{ ver 19; }
            } }
        }'''
    elif ad in ('png', 'jpeg'):
        s = OKU(Path('tests/drivers/ekran')/(ad+'_test.kem'))
        ek = s.split('işlev main() -> tam32 {')[0]
        b, coz, piksel, renk = resim(ad)
        once = f'değişken b: Dizi<dtam8> = {list(b)};'
        islem = f'''eşleş {coz}(b) {{
            hata(e)=>{{ ver 1; }}
            tamam(r)=>{{
                eğer r.gen!=128 veya r.yuk!=128 veya {piksel}(r,127,127)!={renk} {{ ver 2; }}
            }}
        }}'''
    elif ad == 'masa':
        # Aynı bileştirme ve PSF kâhini, yalnız ilk pencere.
        s = olc200.kaynak(arm, OKU(olc200.MASA))
        return s[:s.index('    ozet200("resim1 "')]+'''    ozet200("resim1 ",c);
    ver 0;
}
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    kag_satir(metin_birlestir("hz ",tam_metin(kz_cntfrq())));
    ver ciz200(kag_ayir(524288));
}
'''.replace('kz_cntfrq()', 'kz_cntfrq()' if arm else '1')
    else:
        raise ValueError(ad)
    return saat(arm)+ek+f'''
işlev kdl_yazdir_hata(m: metin) {{ sis_metin(m); sis_cik(89); }}
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {{
    değişken p: tam64=kag_ayir(16384);
    eğer p==0 {{ ver 10; }}
    kag_satir(metin_birlestir("hz ",tam_metin(kz_cntfrq())));
    {once}
    değişken bas=masa_profil_saat();
    {islem}
    değişken fark=masa_profil_saat()-bas;
    kag_satir(metin_birlestir("olc ",tam_metin(fark)));
    ver 0;
}}
'''


def uret(w, ad, arm, ilk):
    p = w/(ad+'.kem')
    s = program(ad, arm)
    if not arm:
        s = s.replace('/veri/', '/diskler/usb0p2/veri/')
    p.write_text(s, encoding='utf-8', newline='')
    elf = p.with_suffix('.elf')
    with eski() if ilk else nullcontext():
        derle(CODEGEN, p, elf, arm=arm)
    print('ELF205', ad, arm, ilk, elf.stat().st_size, denetle(dokum(elf), arm), flush=True)
    return elf.read_bytes()


def sonuc(ad, ham, w, tcg, i):
    if ad == 'masa':
        # Dalga 200 denetle() ile aynı bağımsız piksel hesabı.
        ozet = 1
        for y in range(64):
            for x in range(128):
                renk = 13*(128*(y-4)+x-8) if 4 <= y < 60 and 8 <= x < 120 else 163
                ozet = (ozet*257+renk) & 0x7fffffff
        assert f'resim1 {ozet}\n'.encode() in ham, ham
    m = re.fullmatch(rb'hz (\d+)\n(?:olc|bilesik) (\d+)\n(?:resim1 \d+\n)?', ham)
    assert m and int(m[2]) > 0, (ad, ham)
    if not tcg:
        return round(int(m[2])*1e9/int(m[1]))
    _, n, *d = olc200.oku_say(w)
    assert n == 2*(i+1) and d[n-1] > d[n-2] > 0, (ad, n, d)
    return d[n-1]-d[n-2]


def kos(w, dosyalar, kip):
    tcg = kip != 'kvm'
    ek = olc200.eklenti(w) if tcg else []
    adlar = [isim[:-4] for isim in dosyalar]
    veri = {'t': VERI, 'rx': (b'a'*4095+b'\n')*2}
    sayi = {}
    if kip != 'pc':
        with patch.dict(os.environ, KEMGU_ARM_HIZ=kip), kabuk_ac(w/'q', Path('build/kem_os.img'),
                dosyalar={'bin': dosyalar, 'veri': veri}, ek=('-no-reboot', *ek)) as (c, q, _):
            cpu, = q.call('query-cpus-fast')
            assert q.call('query-kvm')['enabled'] != tcg
            if not tcg:
                os.sched_setaffinity(cpu['thread-id'], {12})
            for i, ad in enumerate(adlar):
                ham = c.komut('baslat '+ad, sure=30)
                kod = c.komut('sonuc')
                assert kod == b'0\n', (ad, kod, ham)
                sayi[ad] = sonuc(ad, ham, w, tcg, i)
    else:
        for ad in ('k.elf', 'esp'):
            (w/ad).symlink_to(Path('build/onbellek197_pc', ad).resolve())
        usb, nvme, sata = imajlar(w, dosyalar, ek_dizinler={'veri': veri})
        with boot(w, usb[0], nvme, sata, smp=1, klavye='ps2', seri_stdio=True,
                  ag_aygitlari=('-nic', 'user,model=e1000,restrict=on,ipv6=off'), qemu_ek=ek) as (q, p, seri), seri.open('rb') as f:
            c = Console(w, q, p, seri)
            assert not q.call('query-kvm')['enabled']
            f.seek(0, 2)
            uart = SeriAkis(p, f)
            for i, ad in enumerate(adlar):
                ham = seri_komut(uart, f'calistir /diskler/usb0p2/bin/{ad}.elf')
                m = re.fullmatch(rb'\n(.*)\['+ad.encode()+rb'\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n', ham, re.S)
                assert m, ham
                sayi[ad] = sonuc(ad, m[1], w, tcg, i)
            c.expected = c.output()
            c.shutdown()
    return sayi


def main(kip, adlar):
    with TemporaryDirectory(dir='build', prefix='o205-') as td:
        w = Path(td).resolve()
        arm = kip != 'pc'
        for ilk in (True, False):
            dosyalar = {}
            for ad in adlar:
                try:
                    dosyalar[ad+'.elf'] = uret(w, ad, arm, ilk)
                except subprocess.CalledProcessError as e:
                    beklenen = 'clang' if arm and ad in ('ara', 'regex', 'json') else None
                    if not arm and ad == 'json':
                        beklenen = 'ld.lld'
                    if not ilk or Path(e.cmd[0]).name != beklenen:
                        raise
                    print('DERLENMEDI', ad, e, flush=True)
            if not dosyalar:
                continue
            for mod in (('tcg','kvm') if arm else ('pc',)):
                grup = []
                for i in range(3):
                    d = w/f'{mod}{ilk}{i}'
                    d.mkdir()
                    grup.append(kos(d, dosyalar, mod))
                    print('TUR205', mod, ilk, grup[-1], flush=True)
                print('OLC205', mod, ilk, {k: median(r[k] for r in grup) for k in grup[0]}, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    if len(sys.argv) < 2 or sys.argv[1] not in ("arm", "pc"):
        raise SystemExit("olc205.py arm|pc [iş ...]")
    main(sys.argv[1], sys.argv[2:] or 'ara regex araedit renk json matris masa png jpeg'.split())
