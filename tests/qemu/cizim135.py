"""Gerçek ARM masaüstünde aynı olayı iki çizim yolundan geçir ve RAMFB baytlarını karşılaştır."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from bekle import bekle
from ekran135 import KAYNAK, bellek_bekle, m
from psf_kahin import screendump


def tus(kod, u=0, mod=0):
    return 1, kod, u, 1, mod


def fare(x, y, dugme=1):
    return 2, 0, 0, x, y, dugme


OLAY = {
    'başlangıç': (),
    'terminal': tus(30, 97),
    'imleç': tus(331),
    'menü aç': tus(59, mod=4),
    'menü seç': tus(336),
    'menü kapat': tus(1),
    'tut': fare(138, 76),
    'köşeye': fare(46, 16),
    'sürükle': fare(540, 272),
    'bırak': fare(540, 272, 0),
    'dosya aç': 'ac135=MENU_DOSYALAR;',
    'dosya seç': tus(336),
    'dosya kapat': tus(62, mod=4),
    'belge aç': 'ac135=MENU_DUZENLE; yol135="/ev/is/not.txt";',
    'belge imleci': tus(333),
    'kaydır': tus(337),
    'yaz': tus(30, 97),
    'kaydet': tus(31, mod=2),
    'kapat': tus(62, mod=4),
    'saat': 'eğer değil masa_saat_fark(&m,is,saat,123457) { ver 77; } saat=123457;',
    'bildirim': 'bildirimler=8; bildirim_son=0;',
    'bildirim sonu': 'bildirim_son=1;',
}


def kaynak(hizli, oturum=False):
    s = KAYNAK.read_text(encoding='utf-8')

    def degis(a, b):
        nonlocal s
        assert s.count(a) == 1, a
        s = s.replace(a, b)

    if not hizli:
        # B sonundaki tam çizime dön. Üretim kodunda deney anahtarı yok.
        degis('değil tam_kare ve h.taban!=0 ve t.iskelet', 'yanlış')
        degis('değişken fark: mantıksal=h.taban!=0 ve t.geri==0;', 'değişken fark: mantıksal=yanlış;')
        degis('değişken sayfa: mantıksal=t.tur==MENU_DUZENLE ve t.geri==0',
              'değişken sayfa: mantıksal=t.tur==MENU_DUZENLE ve (kod==329 veya kod==337) ve mod==0 ve t.belge.girdi==0 ve t.geri==0')
        degis('değişken tum: mantıksal=h.taban==0', 'değişken tum: mantıksal=değil fare veya h.taban==0')
        degis('eski<0 veya yeni<0 veya eski/100', 'doğru veya eski<0 veya yeni<0 veya eski/100')
        degis(' ve zarf<=b.gen*b.yuk+(sag-x)*(alt-y)', '')

    degis('yapı MasaIcerik {', 'yapı MasaIcerik {say135: tam64;')
    degis('MasaIcerik {font:f,', 'MasaIcerik {say135:0,font:f,')
    degis('(*ptr).klip_sol=sol;', '(*ptr).say135=masa_kare_profili; (*ptr).klip_sol=sol;')
    yer = 'güvensiz { masa_kare_profili=kare_profili; masa_font_baglam=baglam; }'
    degis(yer, '''
    değişken say135: tam64=kag_ayir(16);
    eğer say135==0 { ver 78; }
    term_sayi_koy(say135,0,0); term_sayi_koy(say135,1,0);
    '''+yer.replace('baglam;', 'baglam; masa_kare_profili=say135;'))
    # Piksel sunum alanı, üst üste çizim her geçişte sayılır.
    for islev, adet in [('satiri', 'gen'), ('dikdortgeni', 'sis_alan(alan,2)*sis_alan(alan,3)')]:
        yer = 'eğer masa_oran==100 { ver sis_piksel_'+islev
        degis(yer, f'term_sayi_koy(masa_kare_profili,0,sis_alan(masa_kare_profili,0)+{adet}); '+yer)
    yer = 'eğer kod==32 veya bas>=son { ver; }'
    degis(yer, yer+' eğer satir==0 { term_sayi_koy(ic.say135,1,sis_alan(ic.say135,1)+1); }')
    # Dalga 231: saklanan hücrelerin sonraki 15 satırı aynı glifi kullanır.
    # term_glif_ciz ile aynı birim: boş olmayan hücrenin ilk tarama satırı.
    yer = 'değişken b: tam32=sis_bayt_al(glif+(glif_y olarak tam64));'
    degis(yer, 'eğer glif_y==0 { term_sayi_koy(ic.say135,1,sis_alan(ic.say135,1)+1); } '+yer)
    # Hizalı menüde masa_renkli_harf bir çağrıda 16 satırı birden çizer.
    yer = 'masa_renkli_harf(ilk,(MENU_GEN*4) olarak tam64,tablo,glif);'
    degis(yer, 'term_sayi_koy(ic.say135,1,sis_alan(ic.say135,1)+1); '+yer)
    # Toplu çubukta masa_hucre çağrılmaz. 100 ölçekte her çözülen glifi
    # bir kez say. Sunulan pikseller zaten dikdörtgen sayacına giriyor.
    yer = 'eğer i>=0 { glif=ic.glifler+((i*16) olarak tam64);'
    degis(yer, yer+' term_sayi_koy(ic.say135,1,sis_alan(ic.say135,1)+1);')
    yer = 'eğer masa_oran==100 veya masa_font_baglam==0'
    degis(yer, '''
        değişken k135: tam32=0;
        iken k135<metin_uzunluk(s) {
            değişken b135: tam32=(metin_bayt(s,k135) olarak tam32)&255;
            eğer (b135&192)!=128 {
                term_sayi_koy(masa_kare_profili,0,sis_alan(masa_kare_profili,0)+128);
                eğer b135!=32 ve (masa_oran==100 veya masa_font_baglam==0) { term_sayi_koy(masa_kare_profili,1,sis_alan(masa_kare_profili,1)+1); }
            }
            k135=k135+1;
        }
        '''+yer)
    degis('değişken saat: tam64=masa_saat(is,erisim.saat_farki,olcum.saat_dakika);',
          'değişken saat: tam64=123456; olcum.cpu_grafik=0; olcum.bellek=42; olcum.disk=7;')
    degis('eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    degis('eğer m.giris>0 {', 'm.giris=0; eğer m.giris>0 {')
    yer = 'değişken son_girdi: tam64=sis_tik();'
    degis(yer, yer+f'''
    bildirimler=0;
    değişken sira135: tam64=0;
    değişken yazi135: tam64=kag_ayir(24);
    değişken sinir135: tam64={len(OLAY)};
    değişken tur135: tam64={100 if hizli else 0};''')
    metin = Path(__file__).with_suffix('.kem.in').read_text(encoding='utf-8')
    if oturum:
        # Bırakılmış blokları da içeren yığın üst sınırını ölç.
        degis('say135: tam64=kag_ayir(16)', 'say135: tam64=kag_ayir(24)')
        yer = 'eğer masa_oran==100 { ver sis_piksel_satiri'
        degis(yer, 'term_sayi_koy(masa_kare_profili,2,kem_bump-kul_heap_alt()); '+yer)
        metin = metin.replace('eğer sira135<=sinir135 {', """
                sis_metin("BELLEK139 "); kag_satir(masa_izleme_sayi(sis_alan(say135,2),yazi135));
                eğer sira135<sinir135+tur135*5 {""")
    olaylar = []
    for i, o in enumerate(OLAY.values()):
        kod = o if isinstance(o, str) else ' '.join(f'term_sayi_koy(olay,{j},{v});' for j, v in enumerate(o) if v)
        olaylar.append(f'{i}=>{{ {kod} }}')
    degis('değilse { r=sis_terminal_olay(olay,ms); }', metin.replace('// OLAYLAR', '\n'.join(olaylar)))
    return s


def kos(w, hizli, oturum=None):
    bellek_bekle()
    p = w/'masaustu.kem'
    p.write_text(kaynak(hizli, oturum is not None), encoding='utf-8', newline='')
    m.derle('build/codegen', p, w/'masaustu.elf', arm=True)
    veri = {'bin': {'masaustu.elf': (w/'masaustu.elf').read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'},
            'is': {'not.txt': ''.join(f'{i:02} Güneşli bir gün\n' for i in range(40)).encode(),
                   'tur.txt': b'x'}}
    disk = m.disk_kur(w, veri, yonetici=True)
    img = Path('build/kem_os.img').resolve()
    kareler = {}
    bellek_bekle()
    with m.kabuk_ac(w/'arm', img, True, disk=disk, ek=(*m.EK, '-no-reboot')) as (s, q, _):
        c = m.Tablet(w, s, q, img)
        m.yonetici_giris(s)

        def oku():
            b = s.seri.read_bytes()
            if b'PANIK' in b or (b'IS135 ' in b and b'SON135' not in b and b.endswith(m.ISTEM)):
                raise AssertionError(b[-300:])
            return b

        for i, ad in enumerate(OLAY, 1):
            desen = rb'IS135 '+str(i).encode()+rb' (\d+) (\d+) ok\n'
            r = bekle(ad, lambda: re.search(desen, oku()), sure=25, surec=c.p)
            g, h, rgb = screendump(q.f, w/'alan.ppm', q.response)
            assert (g, h, len(rgb)) == (1280, 800, 1280*800*3)
            kareler[ad] = int(r[1]), int(r[2]), rgb
            print(ad, *kareler[ad][:2], flush=True)
            c.vurus('ret')
        if oturum:
            oturum(c, oku)
        b = bekle('SON135', oku, lambda veri: b'SON135\n' in veri, sure=240, surec=c.p)
        s.bekle(m.ISTEM)
        s.komut('sonuc', b'0\n')
    sayilar = re.findall(rb'IS135 (\d+) (\d+) (\d+) ok\n', b)
    turlar = [tuple(map(int, v)) for v in sayilar[len(OLAY):]]
    assert len(sayilar) == len(OLAY)+(100 if hizli else 0)
    if hizli:
        assert [i for i, _, _ in turlar] == [len(OLAY)+5*j for j in range(1, 101)]
        fat = m.veri_fat(disk)
        fat.verify_info()
        ad = next(a for a in fat.get('/IS') if a.lower() == 'tur.txt')
        assert fat.get('/IS/'+ad) == b'b', fat.get('/IS/'+ad)[:40]
        print('Tur 1 ve 100', turlar[0], turlar[-1])
        for j in (1, 2):
            assert min(t[j] for t in turlar) > 0 and turlar[-1][j]*100 <= turlar[0][j]*105
    return kareler


def karsilastir(once, sonra):
    for ad in sorted(OLAY, key=lambda a: -once[a][0]):
        p, g, resim = once[ad]
        q, h, yeni = sonra[ad]
        if resim != yeni:
            i = next(j for j, (a, b) in enumerate(zip(resim, yeni)) if a != b)//3
            raise AssertionError((ad, 'ilk fark', i%1280, i//1280))
        print(ad, p, q, g, h, 'RGB eşit')
    for ad in ('terminal', 'menü seç', 'sürükle', 'dosya seç', 'belge imleci', 'saat'):
        assert 0 < sonra[ad][0] < once[ad][0], ad
    for ad in ('kaydır', 'bildirim', 'yaz'):
        assert sonra[ad][0] > 0, ad


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='c135-') as td:
        w = Path(td).resolve()
        for ad in ('once', 'sonra'):
            (w/ad).mkdir()
        karsilastir(kos(w/'once', False), kos(w/'sonra', True))
        print('C135 OK')
