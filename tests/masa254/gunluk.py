"""Dalga 254. Geçici ARM ELF'inde olay bekleme noktasına klavye dizileri ver."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, bekle, degis, eklenti, m, oku

# Set 1 için belgeler/KEMGU_OS_Klavye_Duzeni.md. Değerler ord ile hesaplanır.
KOD = {c: i + bas for bas, dizi in [(2, '1234567890'), (16, 'qwertyuıopğü'),
                                    (30, 'asdfghjklşi'), (44, 'zxcvbnmöç.')]
       for i, c in enumerate(dizi)}
KOD.update({' ': 57, '/': 8, 'İ': 40, 'I': 23})
TR = 'şİğüöçıĞÜÖÇŞ'
SATIR = 'Güneş doğuyor.\n'.encode()
BUYUK = SATIR * 8192
VERI = {
    'is': {'not.txt': 'çığ çığ\nson'.encode(), 'uzun.txt': BUYUK},
    'tek': {'a.txt': b'ilk'}, 'sil': {'b.txt': b'ikinci'},
    'cok': {'a.txt': b'a', 'b.txt': b'b', 'c.txt': b'c'}, 'hedef': {},
}
ENTER, ESC, HOME, END, ALT_F4 = 28, 1, 327, 335, (62, 4)


def ctrl(c):
    return KOD[c], 2


def tuslar(adim):
    if isinstance(adim, str):
        for c in adim:
            yield KOD[c if c in KOD else c.lower()], int(c.isupper() or c == '/'), ord(c)
    elif isinstance(adim, int):
        yield adim, 0, 0
    elif len(adim) == 2:
        yield (*adim, 0)
    else:
        yield adim


def senaryolar():
    # Beklenen konum UTF-8 baytıdır. Örnek hesap: len('çığ çığ\n'.encode()).
    yield 'ac', ['@/ev/is/not.txt'], 'b.t.boy==17 ve değil b.t.kirli'
    yield 'bul', [ctrl('f'), 'çığ', ENTER], 'b.sec==0 ve b.t.yer==6'
    yield 'sonraki', [61], 'b.sec==7 ve b.t.yer==13'
    yield 'sar', [(END, 2), 61], 'b.sec==0 ve b.t.yer==6'
    yield 'bulunamadi', [ctrl('f'), 'yok', ENTER], 'b.sec<0 ve kag_esit(b.ileti,"Bulunamadı")'
    yield 'satir', [ctrl('g'), '2', ENTER], 'b.t.yer==14'
    yield 'gecersiz', [ctrl('g'), '0', ENTER], 'b.t.yer==14 ve kag_esit(b.ileti,"Satır bulunamadı")'
    yield 'kelime', [(331, 2)], 'b.t.yer==7 ve b.sec<0'
    yield 'tek', [(HOME, 2), ctrl('h'), 'çığ', ENTER, 'iş', ENTER, '1', ENTER], 'b.t.boy==14 ve b.t.yer==3'
    yield 'geri', [ctrl('z')], 'b.t.boy==17 ve değil b.t.kirli'
    yield 'yinele', [(44, 3)], 'b.t.boy==14 ve b.t.kirli'
    yield 'tumu', [ctrl('z'), ctrl('h'), 'çığ', ENTER, 'iş', ENTER, '2', ENTER], 'kag_esit(b.ileti,"Değiştirilen 2") ve b.t.boy==11'
    yield 'toplu_geri', [ctrl('z')], 'b.t.boy==17 ve değil b.t.kirli'
    yield 'turkce', [ctrl('a'), TR], f'b.t.boy=={len(TR.encode())} ve b.t.kirli'
    yield 'uyari', [ALT_F4], 'b.kapat_onay ve t.kutu.tur==KUTU_ONAY'
    yield 'vazgec', [ESC], 'değil b.kapat_onay ve b.t.kirli ve t.kutu.tur==0'
    yield 'f_kapat_h', [ALT_F4, (24, 0, ord('h'))], 'değil b.kapat_onay ve b.t.kirli'
    yield 'kayit', [ctrl('s')], 'değil b.t.kirli ve kag_esit(b.ileti,"Kaydedildi")'
    yield 'kayit_geri', [ctrl('z'), ctrl('y')], 'değil b.t.kirli'
    yield 'kapat', [ALT_F4], 'm.odak==1'
    yield 'buyuk', ['@/ev/is/uzun.txt'], f'b.t.boy=={len(BUYUK)} ve değil b.onizleme'
    yield 'son_satir', [ctrl('g'), '8192', ENTER], f'b.t.yer=={len(BUYUK)-len(SATIR)} ve b.t.ust>0'
    yield 'buyuk_geri', ['ş', ctrl('z')], f'b.t.boy=={len(BUYUK)} ve değil b.t.kirli'
    yield 'secimsiz', [ALT_F4, '@/ev/tek', 64], 't.kutu.tur==KUTU_HATA ve d.sec<0'
    yield 'cakisma', [ESC, HOME, 64, 'a.txt', ENTER], 'kag_esit(d.ileti,"Hedef zaten var") ve t.kutu.tur==KUTU_HATA'
    yield 'ad', [ESC, 64, 'yeni.txt', ENTER], 'sis_bilgi("/ev/tek/yeni.txt",is)==0 ve sis_bilgi("/ev/tek/a.txt",is)== -2'
    yield 'tasi', [HOME, 64, '/ev/hedef/yeni.txt', ENTER], 'sis_bilgi("/ev/hedef/yeni.txt",is)==0 ve dizi_boyut(d.girdiler)==0'
    yield 'onay', [ALT_F4, '@/ev/sil', HOME, 339], 't.kutu.tur==KUTU_ONAY ve sis_bilgi("/ev/sil/b.txt",is)==0'
    yield 'hayir', ['h'], 'd.islem==0 ve sis_bilgi("/ev/sil/b.txt",is)==0'
    yield 'evet', [339, 'e'], 'd.islem==0 ve sis_bilgi("/ev/sil/b.txt",is)== -2'
    yield 'geri_getir', [65, HOME, 66], 'sis_bilgi("/ev/sil/b.txt",is)==0'

    yield 'tumunu_sec', [ALT_F4, '@/ev/cok', ctrl('a')], 'd.capa==0 ve d.sec==2'
    yield 'on_kontrol', [64, '/ev/sil', ENTER], 'kag_esit(d.ileti,"Hedef zaten var") ve sis_bilgi("/ev/cok/a.txt",is)==0 ve sis_bilgi("/ev/sil/a.txt",is)== -2'
    yield 'hedef_yok', [ESC, 63, '/ev/yok', ENTER], 't.kutu.tur==KUTU_HATA ve kag_esit(d.ileti,"Hedef klasör bulunamadı")'
    yield 'ters_kopya', [ESC, END, (327, 1), 63, '/ev/tek', ENTER], 'sis_bilgi("/ev/tek/a.txt",is)==0 ve sis_bilgi("/ev/tek/b.txt",is)==0 ve dizi_boyut(d.girdiler)==3'
    yield 'secim_iptal', [ctrl('a'), ESC], 'm.odak==2 ve d.capa<0 ve d.sec==2'
    yield 'coklu', [ALT_F4, '@/ev/cok', HOME, (336, 1), 64, '/ev/hedef', ENTER], 'dizi_boyut(d.girdiler)==1 ve sis_bilgi("/ev/hedef/b.txt",is)==0'
    yield 'coklu_h', [ALT_F4, '@/ev/tek', ctrl('a'), 339, 'h'], 'd.islem==0 ve dizi_boyut(d.girdiler)==3'
    yield 'coklu_e', [339, 'e'], 'd.islem==0 ve dizi_boyut(d.girdiler)==0'
    # Türkçe F set 1: 18=ğ, 24=h, 32=e (drivers/ps2/klavye_tr.kem KL_F_DUZ).
    yield 'f_yanlis', [ALT_F4, '@/ev/sil', HOME, 339, (18, 0, ord('ğ'))], 'd.islem==339 ve sis_bilgi("/ev/sil/b.txt",is)==0'
    yield 'f_h', [(24, 0, ord('h'))], 'd.islem==0 ve sis_bilgi("/ev/sil/b.txt",is)==0'
    yield 'f_e', [ALT_F4, '@/ev/cok', HOME, 339, (32, 0, ord('e'))], 'd.islem==0 ve sis_bilgi("/ev/cok/c.txt",is)== -2'


# Her iki uygulamada da yazı alanı araç çubuğuna taşınır.
ISTEM = {'bul': 'Bul: çığ', 'ad': 'Taşı hedefi: yeni.txt',
         'tasi': 'Taşı hedefi: /ev/hedef/yeni.txt',
         'coklu': 'Hedef klasör: /ev/hedef'}


def kaynak(s, olc, kare):
    olay, kontrol = [], []
    son_ad = list(senaryolar())[-1][0]
    for ad, adimlar, kosul in senaryolar():
        for a in adimlar:
            if a == TR:
                # Bu dizi sentetik olay kullanmaz. Konak her karakter için
                # gerçek virtio klavyeden bas/bırak gönderir.
                for i in range(len(TR)):
                    olay.append(f'kag_satir("TUS254 {i}"); klavye254(olay);')
            elif isinstance(a, str) and a.startswith('@'):
                a = a[1:]
                tur = 'MENU_DUZENLE' if a.endswith('.txt') else 'MENU_DOSYALAR'
                yol = f'yol135="{a}";' if tur == 'MENU_DUZENLE' else f'cwd254="{a}";'
                olay.append(f'ac135={tur}; {yol}')
            else:
                for kod, mod, u in tuslar(a):
                    olay.append(f'masa_tus_yolla(olay,{kod},{mod},{u});')
        if ad in ISTEM and kare:
            assert adimlar[-1] == ENTER
            olay[-1] = f'kag_satir("KARE254 {ad}"); klavye254(olay); ' + olay[-1]
        son = 'masa_profil_saat();' if olc else ''
        bas = son if ad != son_ad else ''
        kontrol.append(f'{len(olay)}=>{{ {son} eğer {kosul} {{ kag_satir("OK254 {ad}"); }} '
                       f'değilse {{ kag_satir("RET254 {ad}"); }} {bas} }}')
    if olc:
        kontrol.append('0=>{ masa_profil_saat(); }')
    yer = 'değişken son_girdi: tam64=sis_tik();'
    s = degis(s, yer, yer+' değişken sira135: tam64=0; bildirimler=0;')
    s = degis(s, 'eğer m.giris>0 {', 'm.giris=0; eğer m.giris>0 {')
    # Zamanlayıcıdan bağımsız. Her tuşun çizimi bitince önce sonucu oku.
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    ac = oku(Path('tests/qemu/cizim135.kem.in'))
    ac = degis(ac[ac.index('            eğer ac135!=0'):], 'ac135,"/ev/is"', 'ac135,cwd254')
    giris = '''
        değilse {
            değişken t: MasaTerminal=dizi_al(oturumlar,m.odak-1);
            değişken b: MasaBelge=t.belge;
            değişken d: MasaDosya=t.dosya;
            eşleş sira135 { KONTROL _=>{} }
            eğer sira135==SON { kag_satir("BITTI254"); ver 0; }
            değişken ac135: tam32=0;
            değişken yol135: metin="";
            değişken cwd254: metin="/ev/is";
            değişken j254: tam64=0;
            iken j254<7 { term_sayi_koy(olay,j254,0); j254=j254+1; }
            eşleş sira135 { OLAY _=>{ver 81;} }
'''.replace('SON', str(len(olay))).replace('KONTROL', '\n'.join(kontrol)).replace(
        'OLAY', '\n'.join(f'{i}=>{{ {kod} }}' for i, kod in enumerate(olay)))
    s += """
işlev klavye254(olay: tam64) {
    iken doğru {
        eğer sis_terminal_olay(olay,500)<0 { ver; }
        eğer sis_alan(olay,0)==1 ve sis_alan(olay,3)==1 ve sis_alan(olay,2)>=32 { ver; }
    }
}
"""
    return degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', giris+ac)


class Ret(AssertionError):
    """Yalnız konuğun sırayla bildirdiği davranış hataları."""


def kos(w, s, olc=False, kare=True):
    kare = kare and not olc
    p = w/'masaustu.kem'
    p.write_text(kaynak(s, olc, kare), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    veri = {**VERI, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}, 'bin': {elf.name: elf.read_bytes()}}
    disk = m.disk_kur(w, veri, yonetici=True)
    adlar = [ad for ad, _, _ in senaryolar()]
    ek, say = eklenti(w, adlar) if olc else ([], None)
    with m.kabuk_ac(w/'q', Path('build/kem_os.img').resolve(), True,
                    disk=disk, ek=(*m.EK, '-no-reboot', *ek)) as (kabuk, q, _):
        assert len(q.call('query-cpus-fast')) == 1
        tablet = m.Tablet(w, kabuk, q, Path('build/kem_os.img'))
        tus = {'ş': 'semicolon', 'İ': 'apostrophe', 'ğ': 'bracket_left', 'ü': 'bracket_right',
               'ö': 'comma', 'ç': 'dot', 'ı': 'i'}
        m.yonetici_giris(kabuk)
        try:
            def bekle254(isaret):
                bekle(isaret, kabuk.seri.read_bytes, lambda x: isaret.encode()+b'\n' in x,
                      surec=kabuk.surec)

            for ad in adlar:
                if ad in ISTEM and kare:
                    bekle254(f'KARE254 {ad}')
                    r = m.gorunum139
                    m.hucre(tablet, *r.istem(), ISTEM[ad], arka=r.ALT, sure=3)
                    if ad == 'coklu':
                        for j, isim in enumerate(['a.txt', 'b.txt'], 1):
                            m.hucre(tablet, *r.dosya(satir=j), isim, on=r.BEYAZ, arka=r.SECIM, sure=3)
                    tablet.vurus('a')
                if ad == 'turkce':
                    for i, c in enumerate(TR):
                        bekle254(f'TUS254 {i}')
                        tablet.vurus(tus.get(c) or tus[c.lower()], 'shift' if c.isupper() else None)
            b = bekle('BITTI254', kabuk.seri.read_bytes, lambda x: b'BITTI254\n' in x,
                      sure=25, surec=kabuk.surec)
        finally:
            print(kabuk.seri.read_bytes()[-1100:].decode('utf-8', errors='replace'))
    sonuc = re.findall(r'(OK|RET)254 (\w+)\n', b.decode('utf-8', errors='replace'))
    if olc:
        for ad, (n, agir) in zip(adlar, say(), strict=True):
            print('IS254', n, ad, agir)
    assert len(set(adlar)) == len(adlar) >= 30 and [a for _, a in sonuc] == adlar
    hata = [a for durum, a in sonuc if durum != 'OK']
    print('MASA254', len(adlar)-len(hata), '/', len(adlar), hata)
    if hata:
        raise Ret(hata)
    fat = m.veri_fat(disk)
    fat.verify_info()

    def dosyalar(dizin):
        return {a.lower(): fat.get(dizin+'/'+a) for a in fat.get(dizin) if a not in ('.', '..')}

    assert dosyalar('/IS') == {'not.txt': TR.encode(), 'uzun.txt': BUYUK}
    assert dosyalar('/TEK') == {} and dosyalar('/SIL') == VERI['sil']
    assert dosyalar('/HEDEF') == {'yeni.txt': b'ilk', 'a.txt': b'a', 'b.txt': b'b'}
    assert not dosyalar('/COK')
    print('MASA254 OK, FAT doğrulandı')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='m254-') as td:
        kos(Path(td).resolve(), oku(KAYNAK), sys.argv[1:] == ['--olc'])
