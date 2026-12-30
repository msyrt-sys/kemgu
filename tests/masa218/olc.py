"""Tek vCPU'da iki saat okuması arasında masaüstü ELF komutlarını say."""
import argparse
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = 'tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex'.split()
from bekle import bekle
from cizim135 import fare, tus, m
from psf_kahin import screendump

KAYNAK = Path('test/kullanici/masaustu.kem')
D = Path(__file__).parent
OLAY = {
    'bos': (),
    'tut': fare(138, 76),
    'surukle': fare(244, 168),
    'birak': fare(244, 168, 0),
    'uygulama': 'ac135=MENU_TERMINAL;',
    'belge': 'ac135=MENU_DUZENLE; yol135="/ev/is/not.txt";',
    'yaz': tus(30, 97),
    'sayfa': tus(337),
    'kaydir': tus(336),
    'liste': 'ac135=MENU_DOSYALAR; cwd218="/ev/liste";',
    'sec': tus(336),
    'resim': 'ac135=MENU_GORUNTULEYICI; yol135="/ev/is/a.png";',
}


def oku(p):
    return p.read_text(encoding='utf-8')


def degis(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)


def kaynak(s, rgb):
    # Dalga 135 ile aynı olay giriş noktası. Sayaçlar yalnız geçici ELF'te.
    yer = 'güvensiz { masa_kare_profili=kare_profili; masa_font_baglam=baglam; }'
    s = degis(s, yer, '''
    değişken say218: tam64=kag_ayir(24);
    değişken yazi218: tam64=kag_ayir(32);
    değişken sira135: tam64=0;
    eğer say218==0 veya yazi218==0 { ver 78; }
    ''' + yer.replace('=kare_profili;', '=say218;'))
    for ad, n in [('satiri', 'gen'), ('dikdortgeni', 'sis_alan(alan,2)*sis_alan(alan,3)')]:
        yer = 'eğer masa_oran==100 { ver sis_piksel_' + ad
        s = degis(s, yer, f'sayac218(0,{n}); '+yer)
    yer = 'eğer masa_oran==100 veya masa_font_baglam==0'
    s = degis(s, yer, '''değişken j218: tam32=0;
        iken j218<metin_uzunluk(s) {
            eğer ((metin_bayt(s,j218) olarak tam32)&192)!=128 { sayac218(0,128); }
            j218=j218+1;
        }
        '''+yer)
    yer = 'değişken yaz: tam64=yuzey_alan_adresi(d,x,y,g,h);'
    s = degis(s, yer, 'sayac218(1,(g*h) olarak tam64); '+yer)
    yer = 'no=no+1; hedef=hedef+32; x=x+8;'
    s = degis(s, yer, 'sayac218(1,8); '+yer)
    if 'işlev belge_satir_tasi(' in s:
        yer = 'değişken boy: tam32=(n-1)*gen;'
        s = degis(s, yer, yer+' sayac218(1,(boy*3) olarak tam64);')
    yer = 'değişken kalan: tam32=a.yuk;'
    s = degis(s, yer, 'sayac218(2,(a.gen*a.yuk) olarak tam64); '+yer)
    s += '''
çıplak işlev sayac218(i: tam64,n: tam64) {
    güvensiz {
        değişken p: tam64=masa_kare_profili;
        eğer p!=0 { term_sayi_koy(p,i,sis_alan(p,i)+n*4); }
    }
}
'''
    s = degis(s, 'değişken saat: tam64=masa_saat(is,erisim.saat_farki,olcum.saat_dakika);',
              'değişken saat: tam64=123456; olcum.cpu_grafik=0; olcum.bellek=42; olcum.disk=7;')
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    s = degis(s, 'eğer m.giris>0 {', 'm.giris=0; eğer m.giris>0 {')
    yer = 'değişken son_girdi: tam64=sis_tik();'
    s = degis(s, yer, yer+' bildirimler=0;')
    kalip = oku(Path('tests/qemu/cizim135.kem.in'))
    ac = kalip[kalip.index('            eğer ac135!=0'):]
    ac = degis(ac, 'ac135,"/ev/is"', 'ac135,cwd218')
    bekleme = kalip[kalip.index('değişken bekle135'):kalip.index('\n                }\n            }')]
    if rgb:
        # Kâhinde satır boyu ve glif önbelleğine başvurma.
        s += """
küresel değişken tam218_acik: mantıksal=yanlış;
işlev tam218_mi() -> mantıksal { güvensiz { ver tam218_acik; } }
"""
        s = degis(s, 'eğer olcek==1 ve bas==x ve son==x+8 {', 'eğer değil tam218_mi() ve olcek==1 ve bas==x ve son==x+8 {')
        s = degis(s, 'eğer t.geri!=0 veya t.sec_bas!=t.sec_son veya t.konsol.y>=adet', 'eğer tam218_mi() veya t.geri!=0 veya t.sec_bas!=t.sec_son veya t.konsol.y>=adet')
        # İkinci sunum bütün gövdeyi izsiz çizer. Ölçüm penceresi kapalıdır.
        bekleme += """
                değişken iz218: tam64=h.iz;
                h.iz=0; güvensiz { tam218_acik=doğru; }
                değişken t218: MasaTerminal=dizi_al(oturumlar,m.odak-1);
                eğer t218.tur==MENU_DUZENLE {
                    belge_satirlar(&değişken t218,is);
                    dizi_yaz(oturumlar,m.odak-1,t218);
                }
                masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
                eğer değil masa_arka_ciz(&değişken h,&m,baglam) veya
                    değil masa_cubuk(&m,&h,olay+64,is,saat,durum,olcum,oturumlar,erisim.ses) { ver 77; }
                h.iz=iz218; güvensiz { tam218_acik=yanlış; }
                sis_metin("TAM218 "); kag_satir(masa_izleme_sayi(sira135,yazi218));
                """ + bekleme.replace('bekle135', 'tam218')
        ac = degis(ac, 'masa_hasar_fark(', 'm.giris=0; masa_hasar_fark(')
    olaylar = []
    for i, o in enumerate(OLAY.values()):
        kod = o if isinstance(o, str) else ' '.join(f'term_sayi_koy(olay,{j},{v});' for j, v in enumerate(o) if v)
        olaylar.append(f'{i}=>{{ {kod} }}')
    giris = '''
        değilse {
            eğer sira135>0 {
                masa_profil_saat();
                sis_metin("IS218 ");
                sis_metin(masa_izleme_sayi(sira135,yazi218));
                değişken i218: tam64=0;
                iken i218<3 {
                    sis_metin(" "); sis_metin(masa_izleme_sayi(sis_alan(say218,i218),yazi218));
                    i218=i218+1;
                }
                sis_metin(" "); kag_satir(masa_izleme_sayi(dizi_boyut(dizi_al(oturumlar,m.odak-1).dosya.girdiler) olarak tam64,yazi218));
                BEKLE
            }
            eğer sira135==SON { kag_satir("SON218"); ver 0; }
            değişken alan218: tam64=0;
            iken alan218<7 { term_sayi_koy(olay,alan218,0); alan218=alan218+1; }
            term_sayi_koy(say218,0,0); term_sayi_koy(say218,1,0); term_sayi_koy(say218,2,0);
            değişken ac135: tam32=0;
            değişken yol135: metin="";
            değişken cwd218: metin="/ev/is";
            masa_profil_saat();
            eşleş sira135 {
                OLAY
                _=>{ ver 79; }
            }
'''.replace('BEKLE', bekleme if rgb else '').replace('==SON ', f'=={len(OLAY)} ').replace('OLAY', '\n'.join(olaylar))
    return degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', giris+ac)


def eklenti(w, adlar=OLAY):
    # Dalga 207 eklentisi, adres aralıklarına göre blok komut sayısı.
    simge = {0: '?', 0x54200000: 'ELF', 0x54600000: 'son'}
    for s in subprocess.check_output(['llvm-nm', '-n', w/'masaustu.elf'], text=True).splitlines():
        r = re.fullmatch(r'([0-9a-f]+) [tT] (.+)', s)
        if r:
            simge[int(r[1], 16)] = r[2]
    tab = sorted(simge)
    assert tab[1] == 0x54200000 and tab[-1] == 0x54600000
    yol = w/'say.bin'
    with yol.open('wb') as f:
        f.write(struct.pack(f'={3+len(tab)}Q', 0, len(tab), len(adlar), *tab))
        f.truncate(8*(3+(1+len(adlar))*len(tab)))
    so = w/'say.so'
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC',
                    'tests/cekirdek207/say207.c', '-o', so], check=True)

    def say():
        b = yol.read_bytes()
        assert struct.unpack_from('=Q', b)[0] == 2*len(adlar), b[:24]
        for i in range(len(adlar)):
            sat = struct.unpack_from(f'={len(tab)}Q', b, 8*(3+(i+1)*len(tab)))
            agir = sorted(zip(sat[1:-1], tab[1:-1]), reverse=True)[:5]
            yield sum(sat[1:-1]), ' '.join(f'{simge[a]}={v}' for v, a in agir)
    return ['-plugin', f'{so},yol={yol}'], say


def eslik(ad, ham, tam):
    assert len(ham) == len(tam) == 1280*800*3
    if ham != tam:
        i = next(i for i, (a, b) in enumerate(zip(ham, tam)) if a != b)//3
        raise AssertionError((ad, 'ilk fark', i%1280, i//1280))


def kos(w, arm, s, rgb=False):
    p = w/'masaustu.kem'
    p.write_text(kaynak(s, rgb), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=arm)
    ek, say = eklenti(w)
    veri = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'liste': {f'f{i:03}': b'' for i in range(1000)},
            'is': {'not.txt': ''.join(f'{i:04} Güneşli bir gün {i*i}\n' for i in range(512)).encode(),
                   'a.png': m.PNG[1]}, 'bin' if arm else '': {elf.name: elf.read_bytes()}}
    if arm:
        img = Path('build/kem_os.img').resolve()
        disk = m.disk_kur(w, veri, yonetici=True)
        vm = m.kabuk_ac(w/'q', img, True, disk=disk, ek=(*m.EK, '-no-reboot', *ek))
    else:
        m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
        disk, bolum = m.kurulu_imaj(w)
        sata = m.imaj(w, 'sata.img', 32*2048)
        m.veri_yukle(w, bolum, veri)
        vm = m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                    smp=1, gop_coz=(1280, 800), qemu_ek=ek)
    kare = {}
    with vm as oturum:
        if arm:
            kabuk, q, _ = oturum
            c = m.Tablet(w, kabuk, q, img)
            seri, proc = kabuk.seri, c.p
            m.yonetici_giris(kabuk)
        else:
            q, proc, seri = oturum
            c = m.acilis_konsolu(w, q, proc, seri)
            c.input('baslat /ev/masaustu.elf oturum')
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']

        def oku_seri():
            b = seri.read_bytes().split(b'KABUK_HAZIR')[-1]
            if b'PANIK' in b:
                raise AssertionError(b[-500:])
            return b

        try:
            if rgb:
                for i, ad in enumerate(OLAY, 1):
                    bekle(ad, oku_seri, lambda b: f'IS218 {i} '.encode() in b and b.endswith(b'\n'), sure=45, surec=proc)
                    g, h, ham = screendump(q.f, w/'alan.ppm', q.response)
                    assert (g, h, len(ham)) == (1280, 800, 1280*800*3)
                    kare[ad] = ham
                    c.vurus('ret')
                    bekle(ad, oku_seri, lambda b: f'TAM218 {i}\n'.encode() in b, sure=45, surec=proc)
                    _, _, tam = screendump(q.f, w/'tam.ppm', q.response)
                    eslik(ad, ham, tam)
                    print('RGB', ad, 'eşit')
                    c.vurus('ret')
            b = bekle('SON218', oku_seri, lambda b: b'SON218\n' in b, sure=75, surec=proc)
        except Exception:
            print(seri.read_bytes()[-700:])
            raise
    sonuc = {}
    for i, (ad, (n, agir), sat) in enumerate(zip(OLAY, say(), re.findall(rb'IS218 (\d+) (\d+) (\d+) (\d+) (\d+)\n', b), strict=True), 1):
        no, ekran, kopya, alan, adet = map(int, sat)
        assert no == i and n > 0
        sonuc[ad] = n, ekran, kopya, alan, adet
        print('ARM' if arm else 'X86', ad, *sonuc[ad], agir, flush=True)
    return sonuc, kare


if __name__ == '__main__':
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    ap = argparse.ArgumentParser()
    ap.add_argument('--x86', action='store_true')
    ap.add_argument('--rgb', action='store_true')
    args = ap.parse_args()
    with TemporaryDirectory(dir='build', prefix='m218-') as td:
        kos(Path(td).resolve(), not args.x86, oku(KAYNAK), args.rgb)
