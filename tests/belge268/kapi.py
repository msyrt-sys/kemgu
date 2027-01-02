"""ARM64 TCG'de kurulu masaüstünün gerçek olay ve FAT yolları."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa261')
from masa import END, ENTER, HOME, KAYNAK, bekle, ctrl, degis, eklenti, kaynak, m, oku
from gunluk import ALT_F4
sys.path.insert(0, 'tests/masa248')
import olc248

MIB = 1 << 20
SATIR = ('Köy yolu ' + '.' * 53 + '\n').encode()
assert len(SATIR) == 64
SON = 'çiğdem'.encode()
METIN = (SATIR * (4*MIB//len(SATIR)))[:-len(SON)-1]+SON+b'\n'
ILK = b'<p>' + b'a' * (16383-3) + 'ş'.encode() + b'</p>'
GIZLI = b'<script>deneme</script><!-- ' + SON + b' --><style>stil</style><title>ad</title>'
KISA = """<p title="a>b">Işık &amp; yol</p>""".encode()
GORUNEN = 'Işık & yol\n'.encode()
PARCA = b'<p>Deneme ' + b'b'*50 + b'</p>'
SON_HTML = b'<p>'+SON+b'</p>'
ADET, ARTAN = divmod(MIB-len(ILK+GIZLI+KISA+SON_HTML), len(PARCA))
HTML = ILK + GIZLI + KISA + PARCA*ADET + b' '*ARTAN + SON_HTML
SIK = b'<pre>'+b'\n'*(MIB-len(b'<pre>son</pre>'))+b'son</pre>'
assert len(SIK) == len(HTML) == MIB and len(METIN) == 4*MIB


def ac(ad, tur):
    return f'yol135="/ev/is/{ad}"; ac135=MENU_{tur};'


HATALAR = {
    'yarim.log': 'Okuma yarım kaldı. Yeniden açın.',
    'aygit.html': 'Aygıta erişilemiyor. Bağlantıyı denetleyin.',
    'degis.log': 'Dosya değişti. Yeniden açın.',
    'oncesi.txt': 'Dosya değişti. Yeniden açın.',
    'fazla.log': 'Belge çok büyük',
}


def adimlar():
    yield 'hazir', [ac('kisa.log', 'GORUNTULEYICI')], 't.belge.t.boy==64'
    # Her yeni pencere yuvasının ızgarası sonraki açılışlara kalır.
    # Bellek karşılaştırmasından önce iki yuvayı küçük dosyalarla kullan.
    yield 'yuva', [ac('ufak.txt', 'DUZENLE'), 337, ctrl('f'), 'yol', ENTER], (
        f'm.odak==3 ve t.belge.sec=={SATIR.index(b"yol")}')
    yield 'yuva_don', [ALT_F4], 'm.odak==2 ve t.belge.t.boy==64'
    yield 'ilk_kapat', [ALT_F4], 'm.odak==1'
    for ad, tur in [('metin', 'GORUNTULEYICI'), ('duzen', 'DUZENLE')]:
        yield ad, [ac('gun.log', tur)], f't.tur==MENU_{tur} ve t.belge.t.boy=={len(METIN)} ve değil t.belge.onizleme'
        yield ad+'_sayfa', [337], 't.belge.t.ust>0 ve t.belge.t.yer==t.konsol.satirlar*64'
        yield ad+'_ara', [ctrl('f'), SON.decode(), ENTER], f't.belge.sec=={METIN.index(SON)} ve t.belge.t.yer=={len(METIN)-1}'
        if ad == 'duzen':
            # ARM64 akışı 1 MiB kaydeder. Kaydedilemeyecek değişiklik baştan reddedilir.
            yield 'degistir', ['x'], (
                f'değil t.belge.t.kirli ve t.belge.t.boy=={len(METIN)} ve t.belge.ileti=="Belge büyük: yalnız okunur"')
            yield 'geri_al', [ctrl('z')], f'değil t.belge.t.kirli ve t.belge.t.boy=={len(METIN)}'
        else:
            yield 'salt', ['x'], f'değil t.belge.t.kirli ve t.belge.t.boy=={len(METIN)}'
            # İki adet 4 MiB veri tek sürecin yığınını aşar.
            yield 'ikinci', [ac('gun.log', tur)], (
                'm.odak==3 ve t.belge.t.boy==0 ve kag_esit(t.belge.ileti,"Bellek az. Pencere kapatın")')
            yield 'ilkine_don', [ALT_F4], f'm.odak==2 ve t.belge.t.boy=={len(METIN)}'
        yield ad+'_kapat', [ALT_F4], 'm.odak==1'
    yield 'ekle', [ac('ekle.txt', 'DUZENLE'), 'ş'], f't.belge.t.kirli ve t.belge.t.boy=={MIB} ve t.belge.t.yer==2'
    yield 'ekle_geri', [ctrl('z')], f'değil t.belge.t.kirli ve t.belge.t.boy=={MIB-2}'
    yield 'ekle_kapat', [ALT_F4], 'm.odak==1'
    yield 'html', [ac('kitap.html', 'TARAYICI')], f't.web.bolge!=0 ve t.web.govde_boy=={MIB} ve web_son_satir(&t)>{ADET-50}'
    # İlk 16 KiB sınırı iki baytlık ş harfinin ortasından geçiyor.
    yield 'html_utf8', [ctrl('f'), 'ş', ENTER], f't.web.eslesme_bas=={ILK.index("ş".encode())-3} ve t.web.eslesme_son==t.web.eslesme_bas+2'
    yield 'html_katla', [ctrl('f'), 'ışık', ENTER], (
        f't.web.eslesme_bas=={len(ILK)-6} ve t.web.eslesme_son==t.web.eslesme_bas+{len("Işık".encode())} ve '
        't.web.kaynak[t.web.eslesme_son+1]==38')
    yield 'html_son', [END], 't.web.kaydir>0 ve t.web.kaydir==web_son_satir(&t)'
    yield 'html_bas', [HOME], 't.web.kaydir==0'
    yield 'html_ara', [ctrl('f'), SON.decode(), ENTER], f't.web.eslesme_bas=={len(ILK)-7+1+len(GORUNEN)+ADET*(len(PARCA)-7+1)} ve t.web.kaydir==web_son_satir(&t)'
    yield 'html_yine', [61], f't.web.eslesme_son==dizi_boyut(t.web.kaynak)-1 ve t.web.kaydir==web_son_satir(&t)'
    yield 'html_kaydet', [ctrl('s'), 'asli.htm', ENTER], 'kag_esit(t.web.ileti,"Sayfa /ev altına kaydedildi")'
    yield 'html_kapat', [ALT_F4], 'm.odak==1'

    yield 'sik', [ac('sik.htm', 'TARAYICI'), END], (
        f't.web.kaydir=={SIK.count(bytes([10]))+1}-(t.konsol.satirlar-3) ve '
        f't.konsol.kodlar[(t.konsol.satirlar-1)*t.konsol.sutunlar]=={ord("s")}')
    yield 'sik_kapat', [ALT_F4], 'm.odak==1'
    for dosya, ileti in HATALAR.items():
        ad, tur = dosya.split('.')
        kip = {'log': 'GORUNTULEYICI', 'txt': 'DUZENLE', 'html': 'TARAYICI'}[tur]
        alan = 'web' if tur == 'html' else 'belge'
        bos = 't.web.bolge==0 ve t.web.govde_boy==0' if tur == 'html' else 't.belge.t.boy==0 ve değil t.belge.onizleme'
        yield ad, [ac(dosya, kip)], f'{bos} ve kag_esit(t.{alan}.ileti,"{ileti}")'
        yield ad+'_kapat', ([1] if ad == 'fazla' else [])+[ALT_F4], 'm.odak==1'


def kesintiler(s):
    # Yalnız bu ELF ve bu geçici FAT. İlk başarılı kısa okuma,
    # erken EOF ve ENODEV okuma sınırında. İki değişiklik gerçek kesme.
    bas, s = s.split('işlev belge_veri_oku(')
    s, son = s.split('işlev belge_baytlar(')
    yer = 'değişken n: tam64=sis_oku(fd,hedef,adet);'
    s = degis(s, yer, '''değişken istek268: tam64=adet;
        eğer t.boy==0 ve yol=="/ev/is/kisa.log" { istek268=7; }
        değişken n: tam64=sis_oku(fd,hedef,istek268);
        eğer t.boy==16384 {
            eğer yol=="/ev/is/yarim.log" { n=0; }
            eğer yol=="/ev/is/aygit.html" { n= -19; }
        }''')
    for yer, ad in [('değişken son: tam64=belge_damga(yol,is);', 'degis.log'),
                    ('eğer onizleme { ver damga; }', 'oncesi.txt')]:
        s = degis(s, yer, f'''eğer yol=="/ev/is/{ad}" {{
            eğer sis_kapat(sis_ac(yol,11))<0 {{ sis_cik(88); }}
        }}
        '''+yer)
    return bas+'işlev belge_veri_oku('+s+'işlev belge_baytlar('+son


def program(s, dizi):
    # Aynı sayacı kullan. Olay döngüsüne Dalga 248'in başka adımlarını ekleme.
    ornek = olc248.kaynak(s, False, 0)
    i = ornek.index('çıplak işlev sayac218(')
    sayac = ornek[i:ornek.index('\n}', i)+2]
    s = kaynak(kesintiler(s), dizi, False)+'\n'+sayac+'\n'+oku(Path('tests/masa248/bellek.kem.in'))
    for i, (ad, _, _) in enumerate(dizi):
        yer = f'kag_satir("RET261 {ad}"); }}'
        s = degis(s, yer, yer+f' bellek248({i},is);')
    return s


def kos(w, s, olc=True):
    dizi = list(adimlar())
    adlar = [a for a, _, _ in dizi]
    p = w/'masaustu.kem'
    p.write_text(program(s, dizi), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    veri = {'is': {'gun.log': METIN, 'kitap.html': HTML, 'kisa.log': SATIR, 'ufak.txt': SATIR, 'ekle.txt': METIN[:MIB-2], 'sik.htm': SIK},
            'bin': {elf.name: elf.read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\nsaat_dilimi=+03:00\n'}}
    for ad in HATALAR:
        veri['is'][ad] = METIN+b'x' if ad=='fazla.log' else METIN[:65537]
    disk = m.disk_kur(w, veri, yonetici=True)
    ek, say = eklenti(w, adlar) if olc else ([], None)
    with m.kabuk_ac(w/'ac', Path('build/kem_os.img').resolve(), True, disk=disk,
                    ek=(*m.EK, '-no-reboot', *ek)) as (k, q, _):
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        m.yonetici_giris(k)
        try:
            b = bekle('son', k.seri.read_bytes, lambda x: b'BITTI261\n' in x or b'\nkemgu> ' in x.split(b'GIRIS yon', 1)[-1] and b'GIRIS yon' in x, sure=35, surec=k.surec)
        finally:
            print(k.seri.read_bytes()[-3000:].decode('utf-8', errors='replace'))
    assert b.count(b'GIRIS HAZIR') == b.count(b'BITTI261\n') == 1, b[-300:]
    fat = m.veri_fat(disk)
    fat.verify_info()
    assert fat.get('/asli.htm') == HTML
    assert fat.get('/IS/gun.log') == METIN
    assert fat.get('/IS/ekle.txt') == METIN[:MIB-2]
    for ad in ('degis.log', 'oncesi.txt'):
        assert fat.get('/IS/'+ad) == b'', ad
    durum = re.findall(r'(OK|RET)261 (\w+)\n', b.decode('utf-8', errors='replace'))
    assert [ad for _, ad in durum] == adlar
    ram = [tuple(map(int, r)) for r in re.findall(rb'RAM248 (\d+) (\d+) (\d+)\n', b)]
    assert [i for i, _, _ in ram] == list(range(len(adlar)))
    if olc:
        for ad, (n, agir) in zip(adlar, say(), strict=True):
            assert n>0, ad
            print('IS268', ad, n, agir)
    return [a for sonuc, a in durum if sonuc != 'OK'], dict(zip(adlar, ram, strict=True))


def bellek(ram):
    ilk = ram['ilk_kapat'][1]
    for ad, (_, dolu, tepe) in ram.items():
        assert 0 < dolu <= tepe <= 8*MIB, ('tepe', ad, dolu, tepe)
        if ad.endswith('_kapat'):
            assert dolu == ilk, ('kapat', ad, ilk, dolu)
    for ad, boy in [('duzen', 4*MIB), ('metin', 4*MIB), ('html', MIB)]:
        ek = ram[ad][1]-ilk
        assert boy <= ek <= boy+2*MIB, ('boy', ad, ek)


def denetle(ret, ram):
    assert not ret, ret
    bellek(ram)
    for ad, dolu, tepe, neden in [('metin_kapat', 16, 0, 'kapat'),
                                  ('html', 0, 8*MIB, 'tepe'), ('duzen', -4*MIB, 0, 'boy')]:
        i, b, t = ram[ad]
        try:
            bellek({**ram, ad: (i, b+dolu, t+tepe)})
        except AssertionError as e:
            assert e.args[0][0] == neden, e
        else:
            raise AssertionError(ad)
    print('BELGE268 OK', len(ram), 'olay, 3 bellek bozması')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='b268-') as td:
        ret, ram = kos(Path(td).resolve(), oku(KAYNAK))
        denetle(ret, ram)
