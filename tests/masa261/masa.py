"""Dalga 261. Kurulu ARM masaüstüne olay ver, ikinci açılışı aynı FAT'tan yap."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa254')
from gunluk import ALT_F4, END, ENTER, ESC, HOME, KAYNAK, bekle, ctrl, degis, eklenti, m, oku, tuslar
from cizim135 import fare
from olc import eslik, screendump
from dalga43_masaustu import ayar_dosyasi

# Set 1 sayıları Dalga 254'teki tabloya göre. Unicode değerleri ord ile.
SOL, SAG, ASAGI_OK, UST = 331, 333, 336, 328
YUKARI, ASAGI = 329, 337
ADET = 1000
DILIM = -(3*60+30)
SUTUN = (1280*5//64*8-16)//8
KALICI = f'erisim.sistem.saat_dakika=={DILIM} ve erisim.sistem.us ve erisim.tema==3 ve m.tema==3'
COCUK = '''
    j261=sis_surec_listesi(is,8);
    eğer j261<1 veya j261>=8 { ver 82; }
    iken j261<8 {
        pid261=sis_baslat("/bin/bekle.elf",0);
        eğer pid261<=0 { ver 82; }
        j261=j261+1;
    }
    ac135=MENU_IZLEYICI;
'''
GECMIS = '''
    term_gecmis_hazirla(&değişken t);
    j261=0; iken j261<100 { term_satir(&değişken t,tam_metin(j261)); j261=j261+1; }
    dizi_yaz(oturumlar,m.odak-1,t);
'''


def senaryolar():
    yield 'yazi', ['çığ taş'], 'kag_esit(satir_metni(t.duzen),"çığ taş")'
    yield 'ters_sec', [(SOL, 1)]*3, 't.duzen.imlec==4 ve kag_esit(satir_sec_metni(&t.duzen),"taş")'
    yield 'kopya', [ctrl('c')], 'kag_esit(pano,"taş")'
    yield 'yapistir', [END, (47, 3)], 'kag_esit(satir_metni(t.duzen),"çığ taştaş")'
    yield 'geri_al', [ctrl('z')], 'kag_esit(satir_metni(t.duzen),"çığ taş")'
    yield 'basa_sec', [(HOME, 1)], 't.duzen.imlec==0 ve kag_esit(satir_sec_metni(&t.duzen),"çığ taş")'
    yield 'sona_sec', [HOME, (END, 1)], 't.duzen.imlec==7 ve kag_esit(satir_sec_metni(&t.duzen),"çığ taş")'
    yield 'degistir', [ctrl('a'), ctrl('v')], 'kag_esit(satir_metni(t.duzen),"taş")'
    yield 'daralt', [(SOL, 5)], f't.konsol.sutunlar=={SUTUN-1} ve kag_esit(satir_metni(t.duzen),"taş")'
    yield 'genislet', [(SAG, 5)], f't.konsol.sutunlar=={SUTUN}'
    yield 'gecmis', [GECMIS, YUKARI], 't.geri==t.gorunur_satir ve t.geri>0'
    yield 'tavan', [YUKARI]*4, 't.geri==t.konsol.gecmis_boy ve t.geri>0'
    yield 'asagi', [ASAGI], 't.geri==t.konsol.gecmis_boy-t.gorunur_satir'
    yield 'canli', ['a'], 't.geri==0 ve kag_esit(satir_metni(t.duzen),"taşa")'

    yield 'ayar', ['ac135=MENU_AYARLAR;', HOME], 'erisim.sec==0 ve erisim.kisisel ve erisim.kurulu'
    yield 'saat', [ASAGI_OK]*4+[ENTER], 'erisim.duzen==4'
    yield 'gecersiz', ['+14:01', ENTER], 't.kutu.tur==KUTU_HATA ve erisim.sistem.saat_dakika==180'
    yield 'iptal', [ESC, ENTER, '12', ESC], 'erisim.duzen<0 ve erisim.sistem.saat_dakika==180'
    yield 'eksi', [ENTER, '-03:30', ENTER], f'erisim.sistem.saat_dakika=={DILIM} ve t.kutu.tur==0'
    yield 'klavye', [UST, ENTER], 'erisim.sistem.us ve değil erisim.sistem.f'
    yield 'tema', [UST, UST, ENTER], KALICI
    yield 'yeniden', [ALT_F4, 'ac135=MENU_AYARLAR;'], 't.tur==MENU_AYARLAR ve '+KALICI

    yield 'izle', [ALT_F4, COCUK], 't.tur==MENU_IZLEYICI ve t.gorev.onay==0 ve dizi_al(t.gorev.pidler,7)==pid261'
    yield 'son', [END], 't.gorev.sec==pid261'
    yield 'pid', [ctrl('c')], 'kag_esit(pano,tam_metin(pid261)) ve t.kutu.tur==0'
    # Önceki PID kopyası hatalıysa reddi sakla ve kutuyu kapat.
    # Böylece onay senaryoları da aynı koşumda ölçülebilir.
    yield 'onay', ['eğer t.kutu.tur==KUTU_HATA { masa_tus_yolla(olay,1,0,0); }', END, 339], 't.gorev.onay==pid261 ve t.kutu.tur==KUTU_ONAY'
    yield 'kilit', [HOME], 't.gorev.onay==pid261 ve t.gorev.sec==pid261'
    yield 'vazgec', [ESC], 't.gorev.onay==0 ve t.kutu.tur==0 ve masa_son_pid(&t)==pid261'
    yield 'bitir', [END, 339, 'eğer t.gorev.onay!=pid261 { ver 83; } masa_tus_yolla(olay,28,0,0);'], (
        f't.gorev.onay==0 ve kag_esit(t.gorev.ileti,"Sonlandırma istendi") ve '
        f'sis_bekle(pid261,is)==0 ve sis_alan(is,0)==0 ve sis_alan(is,1)=={128+15}')
    yield 'yenile', [60], 't.gorev.on_dakika ve masa_son_pid(&t)!=pid261 ve sis_surec_listesi(is,8)==7'
    yield 'kendisi', [HOME, 339], 't.gorev.sec==sis_pid() ve t.gorev.onay==0 ve t.kutu.tur==KUTU_HATA'

    yield 'resim', [ESC, ALT_F4, 'ac135=MENU_GORUNTULEYICI; yol135="/ev/is/r000.png";'], 't.galeri.bolge!=0 ve t.kutu.tur==0'
    yield 'yakin', ['+'], 't.galeri.yakin==2'
    yield 'liste', [END], f'dizi_boyut(t.galeri.adlar)=={ADET} ve t.galeri.sec=={ADET-1} ve kag_esit(t.belge.yol,"/ev/is/r999.png")'
    yield 'sinir', [SAG], f't.galeri.sec=={ADET-1} ve t.galeri.bolge!=0'
    yield 'bozuk', [SOL], 't.kutu.tur==KUTU_HATA ve t.galeri.bolge==0 ve kag_esit(t.belge.yol,"/ev/is/r998.png")'
    yield 'donus', [ESC, SAG], 't.galeri.bolge!=0 ve t.kutu.tur==0 ve kag_esit(t.belge.yol,"/ev/is/r999.png")'
    yield 'ilk', [HOME], 't.galeri.sec==0 ve t.galeri.yakin==1 ve kag_esit(t.belge.yol,"/ev/is/r000.png")'

    yield 'ucuncu', ['ac135=MENU_TERMINAL;'], 'm.odak==3'
    yield 'gecis', [(15, 4)], 'm.odak==2'
    yield 'ters', [(15, 5)], 'm.odak==3'
    yield 'ters_sar', [(15, 5)], 'm.odak==1'
    yield 'ileri_sar', [(15, 4)], 'm.odak==3'
    yield 'sekme', ['ac135=MENU_TERMINAL;', 15], 'm.odak==4 ve m.sekme==1'
    yield 'kucult', [ENTER], 'm.odak!=4 ve kucuk261'
    yield 'geri_getir', [(15, 4)], 'm.odak==4 ve değil kucuk261'
    yield 'sol_ust', [fare('p.x+42', 'p.y+12'), fare(0, 0), fare(0, 0, 0)], 'p.x==0 ve p.y==0'
    yield 'sag_alt', [fare(42, 12), fare(1279, 775), fare(1279, 775, 0)], 'p.x+p.gen==m.gen ve p.y+p.yuk==m.yuk'


def olaylar(adim):
    if isinstance(adim, str) and ';' in adim:
        yield adim
    elif isinstance(adim, tuple) and len(adim) == 6:
        yield ' '.join(f'term_sayi_koy(olay,{i},({v}) olarak tam64);' for i, v in enumerate(adim))
    elif isinstance(adim, str) and len(adim) > 1:
        for c in adim:
            yield from olaylar(c)
    elif isinstance(adim, str) and adim in '+-:':
        kod = {'+': 5, '-': 12, ':': 52}[adim]
        yield f'masa_tus_yolla(olay,{kod},{int(adim != "-")},{ord(adim)});'
    else:
        for k, mod, u in tuslar(adim):
            yield f'masa_tus_yolla(olay,{k},{mod},{u});'


KARE = ('basa_sec', 'tavan', 'saat', 'eksi', 'tema', 'ters_sar', 'sekme', 'kucult', 'sol_ust', 'sag_alt')


def kare_kodu(ad):
    # Tam çizimde iz tamponunu devreden çıkar. İki karede de girdi bekle.
    return f"""
        kag_satir("KARE261 {ad}"); bekle261(olay);
        değişken iz261: tam64=h.iz; h.iz=0;
        değişken ic261: MasaIcerik=masa_fontu();
        dizi_yaz(ic261.olcu,1,-1);
        masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
        eğer değil masa_arka_ciz(&değişken h,&m,baglam) {{ ver 84; }}
        dizi_yaz(ic261.olcu,1,0); h.iz=iz261;
        kag_satir("TAM261 {ad}"); bekle261(olay);
    """


def kaynak(s, dizi, kare):
    olay, kontrol = [], []
    for ad, adimlar, kosul in dizi:
        ilk = len(olay)
        olay.extend(kod for a in adimlar for kod in olaylar(a))
        olay[ilk] = 'masa_profil_saat(); '+olay[ilk]
        son = kare_kodu(ad) if kare and ad in KARE else ''
        if ad in ('saat', 'eksi'):
            olay[-1] = son+olay[-1]
            son = ''
        kontrol.append(f'{len(olay)}=>{{ masa_profil_saat(); eğer {kosul} {{ kag_satir("OK261 {ad}"); }} '
                       f'değilse {{ kag_satir("RET261 {ad}"); }} {son} }}')
    yer = 'değişken son_girdi: tam64=sis_tik();'
    s = degis(s, yer, yer+' değişken sira135: tam64=0; değişken pid261: tam64=0; bildirimler=0;')
    s = degis(s, 'eğer m.giris>0 {', 'm.giris=0; eğer m.giris>0 {')
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    s += """
işlev bekle261(olay: tam64) {
    iken doğru {
        eğer sis_terminal_olay(olay,500)<0 { ver; }
        eğer sis_alan(olay,0)==1 ve sis_alan(olay,3)==1 ve sis_alan(olay,1)==28 { ver; }
    }
}
"""
    if kare:
        # Geçerli satır uzunluğu negatif olamaz. Tam karede boş son
        # sütunları da çiz, aynı kısaltmayı iki kere sınamış olmayalım.
        yer = 'değişken satir_son: tam32=masa_satir_sonu(ic.olcu,tr,satir,adet);'
        s = degis(s, yer, '''değişken satir_son: tam32=sutunlar;
            eğer dizi_al(ic.olcu,1)>=0 { satir_son=masa_satir_sonu(ic.olcu,tr,satir,adet); }''')
    ac = oku(Path('tests/qemu/cizim135.kem.in'))
    giris = '''
        değilse {
            eğer sira135==0 ve (erisim.sistem.us veya erisim.sistem.saat_dakika!=180) {
                eğer KOSUL { kag_satir("KALICI261"); } değilse { kag_satir("RET261 kalici"); }
                ver 0;
            }
            değişken t: MasaTerminal=dizi_al(oturumlar,masa_ust(0,m.odak-1));
            değişken p: Pencere=dizi_al(m.pencereler,0);
            değişken kucuk261: mantıksal=yanlış;
            için q: m.pencereler {
                eğer q.kimlik==m.odak { p=q; }
                eğer q.kimlik==4 { kucuk261=q.kucuk; }
            }
            eşleş sira135 { KONTROL _=>{} }
            eğer sira135==SON { kag_satir("BITTI261"); ver 0; }
            değişken ac135: tam32=0;
            değişken yol135: metin="";
            değişken j261: tam64=0;
            iken j261<7 { term_sayi_koy(olay,j261,0); j261=j261+1; }
            eşleş sira135 { OLAY _=>{ver 81;} }
'''.replace('KOSUL', KALICI).replace('SON', str(len(olay))).replace(
        'KONTROL', '\n'.join(kontrol)).replace('OLAY', '\n'.join(f'{i}=>{{ {kod} }}' for i, kod in enumerate(olay)))
    return degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', giris+ac[ac.index('            eğer ac135!=0'):])


def kos(w, s, olc=False):
    dizi = list(senaryolar())
    adlar = [ad for ad, _, _ in dizi]
    assert len(set(adlar)) == len(adlar) == 48
    p = w/'masaustu.kem'
    p.write_text(kaynak(s, dizi, not olc), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    cocuk = w/'bekle.elf'
    m.derle('build/codegen', Path('tests/masa261/bekle.kem.in'), cocuk, arm=True)
    resimler = {f'r{i:03}.png': m.PNG[1] for i in range(ADET)}
    resimler['r998.png'] = m.PNG[1][:12]
    resimler['oku.txt'] = b'ayikla'
    veri = {'is': resimler, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\nsaat_dilimi=+03:00\n'},
            'bin': {elf.name: elf.read_bytes(), cocuk.name: cocuk.read_bytes()}}
    disk = m.disk_kur(w, veri, yonetici=True)
    ek, say = eklenti(w, adlar) if olc else ([], None)

    def ac(ad, bitis, ek):
        with m.kabuk_ac(w/ad, Path('build/kem_os.img').resolve(), True, disk=disk,
                        ek=(*m.EK, '-no-reboot', *ek)) as (kabuk, q, _):
            assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
            m.yonetici_giris(kabuk)
            try:
                if ad == 'ilk' and not olc:
                    tablet = m.Tablet(w, kabuk, q, Path('build/kem_os.img'))

                    def gor(isaret):
                        bekle(isaret, kabuk.seri.read_bytes, lambda x: isaret.encode()+b'\n' in x,
                              surec=kabuk.surec)
                        g, h, rgb = screendump(q.f, w/'kare.ppm', q.response)
                        assert (g, h) == (1280, 800)
                        return rgb

                    for isim in KARE:
                        ham = gor('KARE261 '+isim)
                        if isim == 'saat':
                            r = m.gorunum139
                            m.hucre(tablet, *r.ayar(2, 4, deger=True), '180 dk', on=r.BEYAZ, arka=r.SECIM, sure=3)
                        if isim == 'eksi':
                            r = m.gorunum139
                            m.hucre(tablet, *r.istem(), '> -03:30', arka=r.ALT, sure=3)
                        tablet.vurus('ret')
                        eslik(isim, ham, gor('TAM261 '+isim))
                        print('RGB261', isim)
                        tablet.vurus('ret')
                return bekle(ad, kabuk.seri.read_bytes,
                             lambda x: bitis+b'\n' in x or b'RET261 kalici\n' in x,
                             sure=25, surec=kabuk.surec)
            finally:
                print(kabuk.seri.read_bytes()[-1200:].decode('utf-8', errors='replace'))

    b = ac('ilk', b'BITTI261', ek)
    assert b.count(b'BITTI261\n') == b.count(b'GIRIS HAZIR') == 1
    sonuc = re.findall(r'(OK|RET)261 (\w+)\n', b.decode('utf-8', errors='replace'))
    assert [a for _, a in sonuc] == adlar
    if olc:
        for ad, (n, agir) in zip(adlar, say(), strict=True):
            print('IS261', n, ad, agir)
    hata = [a for durum, a in sonuc if durum != 'OK']
    print('MASA261', len(adlar)-len(hata), '/', len(adlar), hata)
    fat = m.veri_fat(disk)
    fat.verify_info()
    cfg = ayar_dosyasi(fat, 'sistem.cfg').splitlines()
    for kayit in (b'saat_dilimi=-03:30', b'klavye=tr-q'):
        anahtar = kayit.split(b'=')[0]+b'='
        assert [s for s in cfg if s.startswith(anahtar)] == [kayit], cfg
    dosya = next(a for a in fat.get('/SISTEM') if a.lower() == 'masa-0')
    assert fat.get('/SISTEM/'+dosya) == bytes([3, 1])
    ikinci = ac('ikinci', b'KALICI261', [])
    assert ikinci.count(b'GIRIS HAZIR') == 1
    if b'RET261 kalici\n' in ikinci:
        hata.append('kalici')
    else:
        assert ikinci.count(b'KALICI261\n') == 1
        print('MASA261 FAT ve ikinci açılış tamam')
    return hata


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='m261-') as td:
        ret = kos(Path(td).resolve(), oku(KAYNAK), sys.argv[1:] == ['--olc'])
        if ret:
            raise AssertionError(ret)
