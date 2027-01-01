"""ARM64 konuğunda gerçek uygulama, yazı ve fare yolları. Geçici ürünler build/ altında."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, bekle, degis, m, oku, screendump
from kosucu.masa120 import ciz

DIZIN = Path(__file__).parent
KIPLER = [(1024, 768), (1280, 800), (1366, 768), (1920, 1080), (2560, 1440)]
GECIS = [100, 150, 200, 125, 100]
ORAN = [100, 125, 150, 200]
# Menü kimliklerinden güç eylemlerini çıkar. Sayılar görünür eylem listesinden.
ADET = {1: 3, 2: 10, 3: 3, 4: 4, 5: 4, 9: 3}


def matris(s):
    tur = [(ad, int(i)) for ad, i in re.findall(r'genel sabit MENU_(\w+): tam32 = (\d+);',
           oku(Path('drivers/uygulama/masa_menu.kem'))) if ad not in ('KAPAT', 'YENIDEN', 'UYKU')]
    assert {i for _, i in tur} == set(range(1, 24)) - {6, 13, 14} and len(tur) == 20
    assert len(set(KIPLER)) == 5 and len(set(ORAN)) == 4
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
    veri = dict(gecis=GECIS, turler=[i for _, i in tur], genler=[g for g, _ in KIPLER],
                yukler=[y for _, y in KIPLER], oranlar=ORAN)
    s = degis(s, yer, yer+' değişken sira270: tam32= -7; bildirimler=0;\n'+
              ''.join(f'    değişken {ad}270: Dizi<tam32> = {v};\n' for ad, v in veri.items()))
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    # Tam ekran yerine her pencerenin başlık ve araç satırları konuk RAM'ine çizilir.
    yer = '        eğer yenile {\n            eğer h.taban!=0 {'
    s = degis(s, yer, '        eğer sira270>0 { yenile=yanlış; cubuk_yenile=yanlış; }\n'+yer)
    s = degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }',
              'değilse {\n'+oku(DIZIN/'gecis.kem.in')+oku(DIZIN/'dongu.kem.in')+'        } }')
    return s, tur


def yazi(rgb, o, x, y, ad, arka, on=0xe6eef5):
    # Her fiziksel pikselin kaynak hücresini tam sayı bölmesiyle bul.
    veri = ciz(ad, arka, on)
    en = 8*len(ad)
    for j in range((y*o+99)//100, ((y+16)*o+99)//100):
        for i in range((x*o+99)//100, ((x+en)*o+99)//100):
            a = 3*(1280*j+i)
            b = 3*((j*100//o-y)*en+i*100//o-x)
            if rgb[a:a+3] != veri[b:b+3]:
                return ad, o, i, j
    return None


def serit(rgb, oran):
    # Bağımsız ters dönüşüm. İlk dört evre, tek ve çift genişlikler.
    y = 79900//oran-30
    for j in range((y*oran+99)//100, 800):
        for i in range(1280):
            sx = i*100//oran
            bolum = min(3, sx//101)
            x = sx-bolum*101
            if bolum < 3 and x >= (96 if bolum == 0 else 97):
                continue
            a = (1280*j+i)*3
            if rgb[a:a+3] != bytes((j*100//oran-y, x//256, x % 256)):
                return 'şerit', oran, i, j
    return None


def kareler(w, k, q, img):
    tablet = m.Tablet(w, k, q, img)
    hata = []
    for i, oran in enumerate(GECIS):
        desen = re.compile(rb'KARE270 '+str(i).encode()+rb' (\d+) (\d+)\n')
        b = bekle('ölçek', k.seri.read_bytes, lambda b: desen.search(b) or b.count(b'kemgu> ')>1,
                  surec=k.surec)
        x, y = map(int, desen.search(b).groups())
        g, h, rgb = screendump(q.f, w/'kare.ppm', q.response)
        assert (g, h, len(rgb)) == (1280, 800, 1280*800*3)
        for dx, dy, ad, arka, on in [(8, 8, 'Ayarlar', 0x2a6099, 0xe6eef5),
                                     (16, 68, 'Yazı', 0x2563eb, 0xffffff),
                                     (16, 92, 'Tema', 0x17283b, 0xe6eef5)]:
            fark = yazi(rgb, oran, x+dx, y+dy, ad, arka, on)
            if fark:
                hata.append(fark)
        a = 3*(235*g+399)
        if rgb[a:a+3] != bytes([255]*3):
            hata.append(('artı', oran))
        if oran > 100:
            fark = serit(rgb, oran)
            if fark:
                hata.append(fark)
        tablet.vurus('ret')
    return hata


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
            hatalar = kareler(w, k, q, img)
            b = bekle('matris', k.seri.read_bytes, lambda x: b'BITTI270\n' in x or b'DUR270 ' in x or x.count(b'kemgu> ')>1,
                      sure=25, surec=k.surec)
        finally:
            print(k.seri.read_bytes()[-700:].decode('utf-8', errors='replace'))
    assert list(map(int, re.findall(rb'KARE270 (\d+) ', b))) == list(range(len(GECIS)))
    assert b.count(b'BITTI270\n') == b.count(b'GIRIS HAZIR') == 1
    assert list(map(int, re.findall(rb'DIZI270 (\d+)\n', b))) == list(range(0, 401, 20))
    goruntu = len(hatalar)
    hatalar.extend(a.decode() for a in re.findall(rb"RET270 ([a-z]+)\n", b))
    print("GEÇİŞ270", hatalar)
    once = len(hatalar)
    for i, kod in re.findall(rb'RET270 (\d+) (\d+)\n', b):
        n = int(i)-1
        hatalar.append((KIPLER[n//80], ORAN[n//20 % 4], tur[n % 20][0], int(kod)))
    print('OLCEK270', 400+once-len(hatalar), '/ 400', hatalar[once:once+8])
    assert b.count(b'RET270 ') == len(hatalar)-goruntu
    return hatalar


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='o270-') as td:
        assert not kos(Path(td).resolve(), oku(KAYNAK))
