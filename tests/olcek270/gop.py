"""Uzun doğrulama. Beş ayrı x86_64 açılışında konuğun GOP belleğini oku."""
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from PIL import Image
from olcek import ADET, DIZIN, KAYNAK, KIPLER, ORAN, bekle, ciz, degis, m, matris, oku

# Denetimden sonra gerçek kareyi sun. QMP okuyana kadar içerik değişmesin.
KARE = '''
                h.adet=0;
                masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
                eğer değil masa_arka_ciz(&değişken h,&m,baglam) veya
                    değil masa_cubuk(&m,&h,olay+64,is,saat,durum,olcum,oturumlar,erisim.ses) { ver 90; }
                değişken p270: Pencere=dizi_al(m.pencereler,1);
                değişken t270: MasaTerminal=dizi_al(oturumlar,1);
                sis_metin("GOP270 "); sis_metin(tam_metin(sira270 olarak tam64));
                için n270: [p270.x,p270.y,p270.gen,p270.yuk] {
                    sis_metin(" "); sis_metin(tam_metin(n270 olarak tam64));
                }
                değişken i270: tam32=0;
                için e270: masa_eylemler(&t270) {
                    değişken d270: PencereAlan=masa_arac_alani(p270,&t270,i270);
                    sis_metin(" "); sis_metin(tam_metin(d270.x olarak tam64));
                    sis_metin(" "); sis_metin(tam_metin(d270.y olarak tam64));
                    i270=i270+1;
                }
                kag_satir(" ok");
                değişken bekle270: mantıksal=doğru;
                iken bekle270 {
                    eğer sis_terminal_olay(olay,500)<0 { ver 91; }
                    eğer sis_alan(olay,0)==1 ve sis_alan(olay,3)==1 ve sis_alan(olay,1)==28 { bekle270=yanlış; }
                }
'''
# Düğme sırasını ve etiketleri çizimden bağımsız al.
ARAC = {1: 'Kopyala|Yapıştır|Geçmiş', 2: 'Yardım|Aç|Kopyala|Yapıştır|Görünüm|Ara|Dizin|Kopya|Taşı|Çöp',
        3: 'Kaydet|Bul|Geri al', 4: 'Yaklaştır|Sığdır|Önceki|Sonraki',
        5: 'Ağ|Tema|Arayüz|Seç', 9: 'Süre|Çekirdek|Sonlandır'}


def kaynak():
    s, turler = matris(oku(KAYNAK))
    # Her fiziksel kip kendi QEMU'sunda başlar. ARM boyut girdisini kullanma.
    s = degis(s, 'sira270: tam32= -7;', 'sira270: tam32=0;')
    s = degis(s, oku(DIZIN/'gecis.kem.in'), '            eğer doğru {')
    s = degis(s, 'sira270==400', 'sira270==80')
    s = degis(s, 'dizi_al(genler270,kip270)', 'ekran_gen olarak tam32')
    s = degis(s, 'dizi_al(yukler270,kip270)', 'ekran_yuk olarak tam32')
    s = degis(s, 'boyut270(&değişken m,&değişken erisim,is,g270 olarak tam64,y270 olarak tam64)',
              'masa_boyut_degistir(&değişken m,&değişken erisim,is)')
    yer = '                eğer değil pnc_kimlik_kapat(&değişken m,2) { kag_satir("DUR270 82");'
    return degis(s, yer, KARE+yer), turler


def etiket(im, o, x, y, ad, renk, ilk):
    # Hücreyi PSF ile bağımsız kur. Renk maskesiyle tüm satırları karşılaştır.
    gen = len(ad)*8
    maske = ciz(ad, 0, 0xffffff)
    on = tuple(renk.to_bytes(3, 'big'))
    for j in range((y*o+99)//100, ((y+16)*o+99)//100):
        for i in range((x*o+99)//100, ((x+gen)*o+99)//100):
            k = (j*100//o-y)*gen+i*100//o-x
            if (im.getpixel((i, j-ilk)) == on) != bool(maske[k*3]):
                return ad, i, j
    return None


def kos(w, boy, turler, adlar):
    g, h = boy
    d = w/str(g)
    d.mkdir()
    shutil.copytree(w/'esp', d/'esp')
    shutil.copyfile(w/'k.elf', d/'k.elf')
    disk, bolum = m.kurulu_imaj(d)
    sata = m.imaj(d, 'sata.img', 32*2048)
    m.veri_yukle(d, bolum, {'ayarlar': {'sistem.cfg': b'arayuz_olcegi=100\n'},
                            'is': {'a.png': m.PNG[1], 'not.txt': 'Kıyı\nİğde\n'.encode()},
                            '': {'masaustu.elf': (w/'masaustu.elf').read_bytes()}})
    sorun = []
    with m.boot(d, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                smp=1, gop_coz=boy) as (q, p, ser):
        c = m.acilis_konsolu(d, q, p, ser)
        bilgi = {int(i): int(n) for i, n in re.findall(rb'^BILGI (\d+) (\d+)$', ser.read_bytes(), re.M)}
        fb, kapasite, en, yuk, adim, bicim = (bilgi[i] for i in range(3, 9))
        assert (g, h, 1) == (en, yuk, bicim) and kapasite >= h*adim
        c.input('baslat /ev/masaustu.elf oturum')
        for no, (ad, tur) in enumerate(turler*4, 1):
            o = ORAN[(no-1)//20]
            desen = re.compile(rb'GOP270 '+str(no).encode()+rb' ((?:\d+ )+)ok\n')
            b = bekle(ad, ser.read_bytes, lambda b: desen.search(b) or b'DUR270' in b or b'cikis=' in b,
                      sure=15, surec=p)
            assert desen.search(b), b[-400:]
            x, y, gen, yuk, *isi = map(int, desen.search(b)[1].split())
            assert len(isi) == 2*ADET.get(tur, 0)
            # Yalnız başlık ve araç şeridini taşı. GOP adımı görünen enden farklı olabilir.
            sat = ((y+64)*o+99)//100
            ilk = (y*o+99)//100
            ham = c.mem(fb+ilk*adim, (sat-ilk)*adim)
            im = Image.frombytes('RGB', (g, sat-ilk), ham, 'raw', 'BGRX', adim)

            def dene(dx, dy, s, on):
                hata = etiket(im, o, x+dx, y+dy, s, on, ilk)
                if hata:
                    sorun.append((boy, o, ad, hata))
                    return
                # İlk pikselin ön plan üyeliğini tersle. Aynı piksel reddedilmeli.
                i, j = ((x+dx)*o+99)//100, ((y+dy)*o+99)//100
                nokta = (i, j-ilk)
                eski = im.getpixel(nokta)
                renk = tuple(on.to_bytes(3, 'big'))
                im.putpixel(nokta, (0, 0, 0) if eski == renk else renk)
                assert etiket(im, o, x+dx, y+dy, s, on, ilk) == (s, i, j)
                im.putpixel(nokta, eski)

            dene(8, 8 if tur in ADET else 4, adlar[ad], 0xe6eef5)
            if isi:
                for isim, dx, dy in zip(ARAC[tur].split('|'), isi[::2], isi[1::2], strict=True):
                    dene(dx+8, dy+4, isim, 0xffffff)
            c.vurus('ret')
            if no%20 == 0:
                print('GOP', boy, o, no, 'hata', len(sorun), sorun[-1:], flush=True)
        b = bekle('son', ser.read_bytes, lambda b: b'BITTI270\n' in b, surec=p)
        assert b'RET270' not in b and b.count(b'GOP270 ') == 80, b[-500:]
    return sorun


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kod, turler = kaynak()
    assert {i: len(s.split('|')) for i, s in ARAC.items()} == ADET
    adlar = dict(re.findall(r'kimlik==MENU_(\w+) \{ ver "([^"]+)"', oku(Path('drivers/uygulama/masa_menu.kem'))))
    adlar['TERMINAL'] = 'Terminal 2'
    with TemporaryDirectory(dir='build', prefix='pc270-') as td:
        w = Path(td).resolve()
        p = w/'masaustu.kem'
        p.write_text(kod, encoding='utf-8', newline='')
        m.derle('build/codegen', p, w/'masaustu.elf')
        m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
        ret = [s for boy in KIPLER for s in kos(w, boy, turler, adlar)]
        assert not ret, ret[:10]
        print('GOP270 OK 400 başlık, 540 araç, 940 bozma')
