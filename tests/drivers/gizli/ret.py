"""ARM kabuğunun sekiz ret sayacı. Yalnız geçici CAT'te UDP uçlarını taklit eder."""
import os
from pathlib import Path
import struct
import sys

from cryptography.hazmat.primitives.poly1305 import Poly1305

from qemu66 import arm, calisma_dizini, derle, kabuk
from defter_uret import baslik
from surec_imaj import dosyali_fat
from dalga12_imaj import DATA, gpt
from dalga12_fat import Fat


def ornekler(kimlik, pad):
    def ustbilgi(yer):
        h = struct.pack('<2sBBBBxx16sQII', b'KG', 1, 1, 0, 1, kimlik, 0, yer, 5)
        return h + bytes(a ^ b for a, b in zip(b'\0\1\0\0\0', pad[yer+32:yer+37]))

    def degistir(b, i, deger):
        x = bytearray(b)
        x[i] = deger
        return bytes(x)

    # İlk geçerli başlık ve bir bayt gövde için 37+33 ayrılır.
    # İkinci başlığın etiketi yanlış olsa da son 37 bayt da tüketilir.
    h = ustbilgi(0)
    iyi = h + Poly1305.generate_tag(pad[:32], h)
    h = ustbilgi(70)
    bozuk = h + Poly1305.generate_tag(pad[70:102], h)
    return {1: iyi[:-1], 2: degistir(iyi, 3, 2), 3: degistir(iyi, 8, iyi[8] ^ 1),
            5: degistir(iyi, 24, 1), 4: iyi, 6: iyi,
            8: degistir(bozuk, -1, bozuk[-1] ^ 1), 7: degistir(iyi, 32, 107)}


def kaynak_yaz(w, ornek):
    s = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    for imza, kod in [
        ('işlev gizli_bekle(a: &değişken GizliAg, sure: tam64) -> Dizi<dtam8> {',
         ''.join('    eğer a.yerel==' + str(6600+k) + ' { ver [' +
                 ','.join(str(x)+' olarak dtam8' for x in v) + ']; }\n' for k, v in ornek.items())),
        ('işlev gizli_udp(a: &değişken GizliAg,b: Dizi<dtam8>) -> mantıksal {',
         '    eğer a.yerel==6604 { ver doğru; }\n')]:
        assert s.count(imza) == 1
        s = s.replace(imza, imza+'\n'+kod)
    # Aynı ayırma yolunu, eşitlemenin hemen iki yanında durdur.
    # İşaret görülünce konak QEMU sürecini sonlandırır.
    yer = '    eşleş gizli_sektor(d,f.yol,0,512,f.bas,yanlış) { hata(e)=>{ver hata(e);} tamam(v)=>{} }'
    assert s.count(yer) == 1
    def dur(kod):
        return f'    güvensiz {{ eğer kesinti=={kod} {{ ekran_cift_yaz("KESINTI {kod}"); iken doğru {{}} }} }}'
    s = s.replace(yer, dur(1)+'\n'+yer+'\n'+dur(2))
    imza = 'işlev gizli_bekle(a: &değişken GizliAg, sure: tam64) -> Dizi<dtam8> {'
    s = s.replace(imza, 'küresel değişken kesinti: tam32=0;\n'+imza+"""
    eğer a.yerel==6611 veya a.yerel==6612 {
        güvensiz { kesinti=a.yerel-6610; }
        a.yerel=6604;
    }
""")
    yol = w/'ret.kem'
    yol.write_text(s, encoding='utf-8')
    return yol


def dene(w, derleyici):
    kimlik, pad = os.urandom(16), os.urandom(214)
    ornek = ornekler(kimlik, pad)
    imaj = derle(w/'arm', derleyici, kaynak_yaz(w, ornek))
    dosyali_fat(w/'ret.fat', {'gizli': {'B.kgd': baslik(kimlik, 1, 214)+pad}})
    hedef, = gpt(w/'ret.img', [(w/'ret.fat', 0, DATA)])
    sayac = [0]*9
    komut = arm(imaj, hedef.disk, 'max') + ['-netdev', 'hubport,id=n,hubid=66',
                                          '-device', 'virtio-net-device,netdev=n']
    with kabuk(w, 'ret', komut, b'kemgu> ') as calistir:
        calistir('ag ayarla 192.0.2.2/24 192.0.2.1', 'AG AYAR OK')
        calistir('gizli sec otp b', 'GIZLI secildi otp b')
        for kod in ornek:
            hata = {7: 'defter tukendi', 8: 'cerceve reddedildi'}.get(kod, 'baslik reddi')
            calistir('gizli dinle '+str(6600+kod), hata)
            sayac[kod] += 1
            sira = int(kod == 4)
            durum = calistir('gizli durum', f'GIZLI sira ret neden {sira} {sum(sayac)} {kod}')
            for ad, d in [('bicim kip kimlik tekrar', sayac[1:5]), ('sira konum defter etiket', sayac[5:])]:
                assert ('GIZLI '+ad+' '+' '.join(map(str, d))).encode() in durum
            kalan = 107 - 70*sayac[4] - 37*sayac[8]
            assert f'GIZLI kalan AB BA {kalan} 107'.encode() in durum
    fat = Fat(hedef.read())
    defter = fat.get('/GIZLI/B.kgd')
    assert int.from_bytes(defter[40:48], 'little') == 107
    assert defter[512:] == bytes(107)+pad[107:]
    print('GIZLI sekiz ret ve FAT imleci OK')
    for nokta, konum in [(1, 0), (2, 37)]:
        # Her örneğe temiz bir imaj verilir, ikinci açılış aynı imajı okur.
        hedef, = gpt(w/f'kes{nokta}.img', [(w/'ret.fat', 0, DATA)])
        kos = arm(imaj, hedef.disk, 'max') + komut[-4:]
        for tur in (0, 1):
            with kabuk(w, f'kes{nokta}-{tur}', kos, b'kemgu> ') as calistir:
                calistir('ag ayarla 192.0.2.2/24 192.0.2.1', 'AG AYAR OK')
                calistir('gizli sec otp b', 'GIZLI secildi otp b')
                if tur == 0:
                    calistir(f'gizli dinle {6610+nokta}', f'KESINTI {nokta}', dur=True)
                else:
                    calistir('gizli durum', f'GIZLI kalan AB BA {107-konum} 107')
            x = Fat(hedef.read()).get('/GIZLI/B.kgd')
            assert int.from_bytes(x[40:48], 'little') == konum and x[512:] == pad
        print('GIZLI kesinti ve tekrar açılış OK', nokta, konum)


if __name__ == '__main__':
    with calisma_dizini(prefix='ret66-') as tmp:
        dene(Path(tmp), Path(sys.argv[1]))
