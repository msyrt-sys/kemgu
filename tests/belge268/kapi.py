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
PARCA = b'<p>Deneme ' + b'b'*50 + b'</p>'
SON_HTML = b'<p>'+SON+b'</p>'
ADET, ARTAN = divmod(MIB-len(ILK)-len(SON_HTML), len(PARCA))
HTML = ILK + PARCA*ADET + b' '*ARTAN + SON_HTML
assert len(HTML) == MIB and len(METIN) == 4*MIB


def ac(ad, tur):
    return f'yol135="/ev/is/{ad}"; ac135=MENU_{tur};'


def adimlar():
    yield 'hazir', [ac('kisa.log', 'GORUNTULEYICI')], 't.belge.t.boy==64'
    yield 'ilk_kapat', [ALT_F4], 'm.odak==1'
    for ad, tur in [('metin', 'GORUNTULEYICI'), ('duzen', 'DUZENLE')]:
        yield ad, [ac('gun.log', tur)], f't.tur==MENU_{tur} ve t.belge.t.boy=={len(METIN)} ve değil t.belge.onizleme'
        yield ad+'_sayfa', [337], 't.belge.t.ust>0 ve t.belge.t.yer==t.konsol.satirlar*64'
        yield ad+'_ara', [ctrl('f'), SON.decode(), ENTER], f't.belge.sec=={METIN.index(SON)} ve t.belge.t.yer=={len(METIN)-1}'
        yield ad+'_kapat', [ALT_F4], 'm.odak==1'
    yield 'html', [ac('kitap.html', 'TARAYICI')], f't.web.bolge!=0 ve t.web.govde_boy=={MIB} ve web_son_satir(&t)>{ADET-50}'
    # İlk 16 KiB sınırı iki baytlık ş harfinin ortasından geçiyor.
    yield 'html_utf8', [ctrl('f'), 'ş', ENTER], f't.web.eslesme_bas=={ILK.index("ş".encode())-3} ve t.web.eslesme_son==t.web.eslesme_bas+2'
    yield 'html_son', [END], 't.web.kaydir>0 ve t.web.kaydir==web_son_satir(&t)'
    yield 'html_bas', [HOME], 't.web.kaydir==0'
    yield 'html_ara', [ctrl('f'), SON.decode(), ENTER], f't.web.eslesme_bas=={len(ILK)-7+1+ADET*(len(PARCA)-7+1)} ve t.web.kaydir==web_son_satir(&t)'
    yield 'html_kapat', [ALT_F4], 'm.odak==1'


def program(s, dizi):
    # Aynı sayacı kullan. Olay döngüsüne Dalga 248'in başka adımlarını ekleme.
    ornek = olc248.kaynak(s, False, 0)
    i = ornek.index('çıplak işlev sayac218(')
    sayac = ornek[i:ornek.index('\n}', i)+2]
    s = kaynak(s, dizi, False)+'\n'+sayac+'\n'+oku(Path('tests/masa248/bellek.kem.in'))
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
    veri = {'is': {'gun.log': METIN, 'kitap.html': HTML, 'kisa.log': SATIR},
            'bin': {elf.name: elf.read_bytes()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\nsaat_dilimi=+03:00\n'}}
    disk = m.disk_kur(w, veri, yonetici=True)
    ek, say = eklenti(w, adlar) if olc else ([], None)
    with m.kabuk_ac(w/'ac', Path('build/kem_os.img').resolve(), True, disk=disk,
                    ek=(*m.EK, '-no-reboot', *ek)) as (k, q, _):
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        m.yonetici_giris(k)
        try:
            b = bekle('son', k.seri.read_bytes, lambda x: b'BITTI261\n' in x, sure=35, surec=k.surec)
        finally:
            print(k.seri.read_bytes()[-1600:].decode('utf-8', errors='replace'))
    assert b.count(b'GIRIS HAZIR') == b.count(b'BITTI261\n') == 1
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
