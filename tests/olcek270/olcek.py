"""ARM64 konuğunda gerçek uygulama, yazı ve fare yolları. Geçici ürünler build/ altında."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, bekle, degis, m, oku

DIZIN = Path(__file__).parent
KIPLER = [(1024, 768), (1280, 800), (1366, 768), (1920, 1080), (2560, 1440)]
ORAN = [100, 125, 150, 200]
# Menü kimliklerinden güç eylemlerini çıkar. Sayılar görünür eylem listesinden.
ADET = {1: 3, 2: 10, 3: 3, 4: 4, 5: 4, 9: 3}


def matris(s):
    tur = [(ad, int(i)) for ad, i in re.findall(r'genel sabit MENU_(\w+): tam32 = (\d+);',
           oku(Path('drivers/uygulama/masa_menu.kem'))) if ad not in ('KAPAT', 'YENIDEN', 'UYKU')]
    assert len(tur) == len(set(i for _, i in tur)) == 20
    # ARM RAMFB sabittir. Yalnız aygıttan gelen iki ölçüyü değiştir.
    bas = s.index('işlev masa_boyut_degistir(')
    son = s.index('işlev masa_efi_oku(', bas)
    boy = s[bas:son]
    boy = degis(boy, 'masa_boyut_degistir(', 'boyut270(')
    boy = degis(boy, 'is: tam64)', 'is: tam64,gen: tam64,yuk: tam64)')
    boy = boy[:boy.index('    eğer sis_ekran_bilgi')] + boy[boy.index('    eğer gen<640'):]
    s += '\n'+boy+oku(DIZIN/'alan.kem.in').replace('ADET270', str([ADET.get(i, 0) for i in range(24)]))
    s = degis(s, 'ARAC_IPUCU, pnc_dugme_sol,', 'ARAC_IPUCU, pnc_dugme, pnc_dugme_sol,')
    yer = 'değişken son_girdi: tam64=sis_tik();'
    veri = dict(turler=[i for _, i in tur], genler=[g for g, _ in KIPLER],
                yukler=[y for _, y in KIPLER], oranlar=ORAN)
    s = degis(s, yer, yer+' değişken sira270: tam32=0; bildirimler=0;\n'+
              ''.join(f'    değişken {ad}270: Dizi<tam32> = {v};\n' for ad, v in veri.items()))
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    # Tam ekran yerine her pencerenin başlık ve araç satırları konuk RAM'ine çizilir.
    yer = '        eğer yenile {\n            eğer h.taban!=0 {'
    s = degis(s, yer, '        eğer sira270>0 { yenile=yanlış; cubuk_yenile=yanlış; }\n'+yer)
    s = degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }',
              'değilse {\n'+oku(DIZIN/'dongu.kem.in')+'        }')
    return s, tur


def kos(w, s):
    kod, tur = matris(s)
    p = w/'masaustu.kem'
    p.write_text(kod, encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    veri = {'is': {'not.txt': 'Kıyı\nİğde\n'.encode(), 'a.png': m.PNG[1]},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}, 'bin': {elf.name: elf.read_bytes()}}
    disk = m.disk_kur(w, veri, yonetici=True)
    img = Path('build/kem_os.img').resolve()
    with m.kabuk_ac(w/'q', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (k, q, _):
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        m.yonetici_giris(k)
        try:
            b = bekle('matris', k.seri.read_bytes, lambda x: b'BITTI270\n' in x or b'DUR270 ' in x or x.count(b'kemgu> ')>1,
                      sure=25, surec=k.surec)
        finally:
            print(k.seri.read_bytes()[-700:].decode('utf-8', errors='replace'))
    assert b.count(b'BITTI270\n') == b.count(b'GIRIS HAZIR') == 1
    assert list(map(int, re.findall(rb'DIZI270 (\d+)\n', b))) == list(range(0, 401, 20))
    hatalar = []
    for i, kod in re.findall(rb'RET270 (\d+) (\d+)\n', b):
        n = int(i)-1
        hatalar.append((KIPLER[n//80], ORAN[n//20 % 4], tur[n % 20][0], int(kod)))
    print('OLCEK270', 400-len(hatalar), '/ 400', hatalar)
    return hatalar


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='o270-') as td:
        assert not kos(Path(td).resolve(), oku(KAYNAK))
