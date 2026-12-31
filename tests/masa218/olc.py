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
# Kısayolun işlendiği uygulama durumu, sonraki olay verilmeden sınanır.
KONTROL = {
    'uygulama': 't218.tur==MENU_TERMINAL',
    'belge': 't218.tur==MENU_DUZENLE ve t218.belge.t.boy>10000',
    'yaz': 't218.belge.t.kirli ve t218.belge.t.yer==1',
    'kaydir': 't218.belge.t.ust>0',
    'liste': 'dizi_boyut(t218.dosya.girdiler)==1000',
    'resim': 'resim_mi(t218.belge.yol) ve t218.kutu.tur==0',
}
TUSLAR = {
    'yakin': (tus(13, 43), 't218.galeri.yakin==2'),
    'sigdir': (tus(11, 48), 't218.galeri.yakin==1'),
    'resim_kopya': (tus(46, mod=2), 'kag_esit(pano,"/ev/is/a.png")'),
    'son_resim': (tus(335), 'belge_uzanti(t218.belge.yol,"png") ve t218.galeri.sec==1'),
    'ilk_resim': (tus(327), 'kag_esit(t218.belge.yol,"/ev/is/a.png")'),
    'ayar': ('ac135=MENU_AYARLAR;', 't218.tur==MENU_AYARLAR'),
    'ayar_son': (tus(335), 'erisim.sec>=16'),
    'ayar_bas': (tus(327), 'erisim.sec==0'),
    'ayar_alt': (tus(336), 'erisim.sec==1'),
    'ayar_yol': (tus(336), 'erisim.sec==2'),
    'alan': (tus(28), 'erisim.duzen==2'),
    'yol_yapistir': (tus(47, mod=2), 'kag_esit(erisim.girdi,"/ev/is/a.png")'),
    'yol_geri': (tus(44, mod=2), 'metin_uzunluk(erisim.girdi)==0'),
    'iptal': (tus(1), 'erisim.duzen<0'),
    'izle': ('ac135=MENU_IZLEYICI;', 't218.tur==MENU_IZLEYICI'),
    'son_pid': (tus(335), 't218.gorev.sec>0 ve t218.gorev.sec==masa_son_pid(&t218)'),
    'pid': (tus(46, mod=2), 'kag_esit(pano,tam_metin(t218.gorev.sec))'),
    'komut': ('ac135=MENU_TERMINAL;', 't218.tur==MENU_TERMINAL'),
    'harf': (tus(30, 97), 'kag_esit(satir_metni(t218.duzen),"a")'),
    'tum': (tus(30, mod=2), 'satir_secili(&t218.duzen,0)'),
    'kopyala': (tus(46, mod=2), 'kag_esit(pano,"a")'),
    'degistir': (tus(48, 98), 'kag_esit(satir_metni(t218.duzen),"b")'),
    'geri': (tus(44, mod=2), 'kag_esit(satir_metni(t218.duzen),"a")'),
    'yapistir': (tus(47, mod=2), 'kag_esit(satir_metni(t218.duzen),"aa")'),
    'ac': ('ac135=MENU_DUZENLE; yol135="/ev/is/k.txt";', 't218.belge.t.boy==3'),
    'tum_belge': (tus(30, mod=2), 't218.belge.sec==0 ve t218.belge.t.yer==3'),
    'metin': (tus(47, mod=2), 't218.belge.t.boy==1'),
    'geri_al': (tus(44, mod=2), 't218.belge.t.boy==3'),
    'bos_secim': (tus(46, mod=2), 'kag_esit(t218.belge.ileti,"Önce metin seçin")'),
    'dizin': ('ac135=MENU_DOSYALAR; cwd218="/ev/liste";', 'dizi_boyut(t218.dosya.girdiler)==1000'),
    'son': (tus(335), 't218.dosya.sec==999 ve kag_esit(dizi_al(t218.dosya.girdiler,999).ad,"f999")'),
    'geri_sayfa': (tus(329), 't218.dosya.sec>0 ve t218.dosya.sec<999'),
    'bas': (tus(327), 't218.dosya.sec==0'),
    'bos_pano': (tus(47, mod=2), 't218.kutu.tur==KUTU_HATA ve kag_esit(t218.dosya.ileti,"Panoda dosya veya görüntü yok")'),
    'kapat': (tus(1), 't218.kutu.tur==0 ve t218.dosya.sec==0'),
    'dosya_kopya': (tus(46, mod=2), 'pano_dosya.bolge!=0 ve kag_esit(pano_dosya.yol,"/ev/liste/f000")'),
    'ust': (tus(14), 'kag_esit(t218.dosya.yol,"/ev")'),
    'dosya_yapistir': (tus(47, mod=2), 'kag_esit(t218.dosya.ileti,"İşlem tamamlandı") ve sis_bilgi("/ev/f000",is)==0'),
}
for ad, (olay, kosul) in TUSLAR.items():
    OLAY[ad] = olay
    KONTROL[ad] = kosul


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
        s = degis(s, 'eğer gen<=4096 ve yuk<=4096 ve z>=1', 'eğer değil tam218_mi() ve gen<=4096 ve yuk<=4096 ve z>=1')
        s = degis(s, 'eğer dogrudan { h=masa_izgara_hucresi', 'eğer değil tam218_mi() ve dogrudan { h=masa_izgara_hucresi')
        s = degis(s, 'eğer r!=once {', 'eğer tam218_mi() veya r!=once {')
        # İkinci sunum bütün gövdeyi izsiz çizer. Ölçüm penceresi kapalıdır.
        bekleme += """
                değişken iz218: tam64=h.iz;
                h.iz=0; güvensiz { tam218_acik=doğru; }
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
    kontroller = [f'{i}=>{{ eğer değil ({KONTROL[ad]}) {{ kag_satir("HATA218 {ad}"); ver 80; }} }}'
                  for i, ad in enumerate(OLAY, 1) if ad in KONTROL]
    giris = '''
        değilse {
            eğer sira135>0 {
                masa_profil_saat();
                değişken t218: MasaTerminal=dizi_al(oturumlar,m.odak-1);
                eşleş sira135 { KONTROLLER _=>{} }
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
    return degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', giris.replace('KONTROLLER', '\n'.join(kontroller))+ac)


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


def kos(w, arm, s, rgb=False, ret=None):
    p = w/'masaustu.kem'
    program = kaynak(s, rgb)
    if ret:
        assert program.count('HATA218 ') == len(KONTROL)
        program = program.replace('HATA218 ', 'RET218 ').replace('"); ver 80; } }', '"); } }')
        assert 'ver 80; } }' not in program
    p.write_text(program, encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=arm)
    ek, say = eklenti(w)
    veri = {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'liste': {f'f{i:03}': b'' for i in range(1000)},
            'is': {'not.txt': ''.join(f'{i:04} Güneşli bir gün {i*i}\n' for i in range(512)).encode(),
                   'a.png': m.PNG[1], 'b.png': m.PNG[1], 'k.txt': 'ağ'.encode()}, 'bin' if arm else '': {elf.name: elf.read_bytes()}}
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
            ham = seri.read_bytes()
            # Program hızlı kapanırsa bitiş satırından sonra yeni istem gelir.
            son = ham.find(b'SON218\n')
            b = (ham if son < 0 else ham[:son+7]).split(b'KABUK_HAZIR')[-1]
            if b'PANIK' in b or b'HATA218' in b:
                raise AssertionError(b[-500:])
            return b

        try:
            if rgb:
                for i, ad in enumerate(OLAY, 1):
                    bekle(ad, oku_seri, lambda b: f'IS218 {i} '.encode() in b and b.endswith(b'\n'), sure=45, surec=proc)
                    g, h, ham = screendump(q.f, w/'alan.ppm', q.response)
                    assert (g, h, len(ham)) == (1280, 800, 1280*800*3)
                    if ad == 'yaz':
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
    if ret:
        redler = {ad.decode() for ad in re.findall(rb'RET218 (\w+)\n', b)}
        assert ret <= redler, (ret, redler)
        print('KIRMIZI', sorted(redler))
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
    kip = ap.add_mutually_exclusive_group()
    kip.add_argument('--rgb', action='store_true')
    kip.add_argument('--trafik', type=Path, metavar='KAYNAK',
                     help='İlk 12 olayda renkli iz yazımlarını da RAM kopyasına kat')
    args = ap.parse_args()
    s = oku(args.trafik or KAYNAK)
    if args.trafik:
        # Taban ve güncel gövdeye aynı iş yükü. Eski liste 512 kayıtta
        # kesildiğinden kapasiteyi iki tarafta da ölç, burada dayatma.
        for ad in TUSLAR:
            del OLAY[ad]
        del KONTROL['liste']
        # İzde yalnız gerçekten yazılmış sekizli satırları say. Sıcak
        # döngüdeki ek sayaç bu yüzden kapının komut ölçümünde yok.
        yer = 'term_sayi_koy(q,0,a); term_sayi_koy(q,1,b);'
        s = degis(s, yer, 'sayac218(1,8); '+yer)
    with TemporaryDirectory(dir='build', prefix='m218-') as td:
        kos(Path(td).resolve(), not args.x86, s, args.rgb)
