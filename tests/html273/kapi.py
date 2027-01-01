"""Aynı geçici masaüstünü iki mimaride, ayrı FAT imajlarıyla çalıştır."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import struct
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import zlib

sys.path[:0] = ['tests/masa261', 'tests/masa248', 'tests/html264']
from duzen import Duzen, KITAP
from masa import ALT_F4, ENTER, END, HOME, ctrl, KAYNAK, bekle, degis, eklenti, kaynak, m, oku
import olc248


def png():
    # Masaüstünün kaydettiği gibi her satır ayrı, sıkıştırılmamış IDAT.
    def blok(ad, veri):
        return struct.pack('>I', len(veri))+ad+veri+struct.pack('>I', zlib.crc32(ad+veri))
    en, boy = 800, 450
    bas = struct.pack('>IIBBBBB', en, boy, 8, 2, 0, 0, 0)
    satir = b'\0'+bytes((42, 95, 189))*en
    veri = bytearray(b'\x89PNG\r\n\x1a\n'+blok(b'IHDR', bas))
    for y in range(boy):
        s = struct.pack('<BHH', y == boy-1, len(satir), 65535-len(satir))+satir
        if not y:
            s = b'\x78\x01'+s
        if y == boy-1:
            s += struct.pack('>I', zlib.adler32(satir*boy))
        veri.extend(blok(b'IDAT', s))
    return bytes(veri)+blok(b'IEND', b'')


def ac(ad, tur='TARAYICI'):
    return f'yol135="/ev/is/{ad}"; ac135=MENU_{tur};'


# İlk href, 16 KiB okuma sınırının iki yanına düşsün.
MIB = 2**20
BAS = ('<h2>İçerik</h2><a title="a>b" HREF = ').encode()
BAS = b'<!--'+b'x'*(2**14-7-len(BAS)-3)+b'-->'+BAS
BAS += ("'#son'>Başa dön</a><ul><li>Elma</li></ul><ol><li>Bir</li><li>İki</li></ol>"
        "<table><tr><th>Ad</th><th>Yer</th></tr><tr><td>Ali</td><td>Van</td></tr></table>").encode()
SON = ('<h3 id="son">Kapanış</h3><a href="#yok">Eksik</a><p>Çiğdem</p>').encode()
PARCA = b'<p>Yol '+b'a'*48+b'</p>'
ADET, KALAN = divmod(MIB-len(BAS+SON), len(PARCA))
HTML = BAS + PARCA*ADET + b' '*KALAN + SON
assert len(HTML) == MIB and HTML.index(b'#son') < 2**14 < HTML.index(b'#son')+4


def hucre(y, s, renk=None):
    yer = f'{y+3}*t.konsol.sutunlar' if y>=0 else f'(t.konsol.satirlar{y+3})*t.konsol.sutunlar'
    kosul = [f't.konsol.kodlar[{yer}+{i}]=={ord(c)}' for i, c in enumerate(s)]
    if renk:
        kosul.append(f't.konsol.renkler[{yer}]=={renk}')
    return ' ve '.join(kosul)


# Son kayda bir açılış denk gelsin. Kapanış sığmadığında kalan
# metin o hedefe tıklanabilir olmamalı.
YOGUN = b'<p id="bas">'+b'<a href="#bas">abc</a>'*(2**13)+b'<p>Son</p>'
DAR = b'<ol>'+b'<li>x'*20000+b'</ol><p>Son</p>'


KITAPLAR = {p.name: p.read_bytes() for p in sorted(KITAP.glob('*.html'))}


def olaylar():
    yield 'resim', [ac('ekran.png', 'GORUNTULEYICI')], 't.galeri.bolge!=0 ve t.kutu.tur==0'
    yield 'ilk_kapat', [ALT_F4], 'm.odak==1'
    yield 'kesik', [ac('kesik.png', 'GORUNTULEYICI')], 't.galeri.bolge==0 ve t.kutu.tur==KUTU_HATA'
    yield 'kesik_kapat', [1, ALT_F4], 'm.odak==1'
    yield 'icerik', ['ac135=MENU_ARAMA;', ctrl('l'), '/ev/ara', ENTER, 60, 'şafak', ENTER], (
        'dizi_boyut(t.arama.sonuc)==1 ve kag_esit(t.arama.sonuc[0].yol,"/ev/ara/uzun.txt")')
    yield 'ara_kapat', [ALT_F4], 'm.odak==1'
    yield 'html', [ac('buyuk.htm')], f't.web.govde_boy=={MIB} ve '+hucre(0, 'İçerik', 'WEB_IKI')
    yield 'bag', [HOME], hucre(1, 'Başa dön', 'WEB_LINK_ON')
    yield 'liste', [HOME], hucre(2, '• Elma')+' ve '+hucre(3, '1. Bir')+' ve '+hucre(4, '2. İki')
    yield 'tablo', [HOME], hucre(5, 'Ad | Yer')+' ve '+hucre(6, 'Ali | Van')
    yield 'asagi', [337], 't.web.kaydir==t.konsol.satirlar-3 ve '+hucre(0, 'Yol')
    yield 'son', [END], 't.web.kaydir==web_son_satir(&t) ve '+hucre(-6, 'Kapanış', 'WEB_UC')
    yield 'odak', [15], 't.web.bag_odak>=0 ve t.web.kaydir==1 ve kag_esit(t.web.ileti,"#son")'
    hedef = ('t.web.hedef>0 ve t.web.kaydir==web_son_satir(&t) ve '
             'kag_esit(web_adres(&t.web),"/ev/is/buyuk.htm#son")')
    yield 'capa', [ENTER], hedef
    yield 'geri', [(331, 4)], 't.web.konum==0 ve t.web.kaydir==1'
    yield 'ileri', [(333, 4)], 't.web.konum==1 ve '+hedef
    yield 'ters', [(15, 1)], 'kag_esit(t.web.ileti,"#yok")'
    yield 'eksik', [ENTER], 't.web.hedef<0 ve kag_esit(t.web.ileti,"Hedef yok. Adresi denetleyin.")'
    yield 'fare', [HOME, 'web_fare(&değişken t,7,4,0,0,1,is); dizi_yaz(oturumlar,m.odak-1,t);'], hedef
    yield 'ara', [HOME, ctrl('f'), 'çiğdem', ENTER], (
        't.web.eslesme_bas>0 ve t.web.eslesme_son==dizi_boyut(t.web.kaynak)-1 ve t.web.kaydir==web_son_satir(&t)')
    yield 'f3', [HOME, 61], 't.web.eslesme_bas>0 ve t.web.kaydir==web_son_satir(&t)'
    yield 'yok', [ctrl('f'), 'zz', ENTER], 't.web.eslesme_bas<0 ve kag_esit(t.web.ileti,"Eşleşme bulunamadı")'
    yield 'html_kapat', [ALT_F4], 'm.odak==1'
    yield 'yogun', [ac('sik.htm'), END], (
        'kag_esit(t.web.belge.baslik,"Biçim sınırı. Devamı düz metin") ve '+hucre(-4, 'Son', 'TERM_ON'))
    yield 'yogun_kapat', [ALT_F4], 'm.odak==1'
    yield 'dar', [ac('dar.htm'), END], 'dizi_boyut(t.web.kaynak)<=t.web.govde_boy ve '+hucre(-4, 'Son')
    yield 'dar_kapat', [ALT_F4], 'm.odak==1'
    assert len(KITAPLAR) >= 46
    for i, (ad, veri) in enumerate(KITAPLAR.items()):
        d = Duzen(veri.decode())
        assert d.harf and d.baslik and '"' not in d.baslik
        yol = '/ev/is/'+ad
        girdi = [ac(ad)] if not i else [ALT_F4, ac(ad)]
        yield f'kitap{i}', girdi, (
            f't.web.bolge!=0 ve t.pid==0 ve kag_esit(web_adres(&t.web),"{yol}") ve '
            f'kag_esit(t.web.belge.baslik,"{d.baslik}") ve dizi_boyut(t.web.belge.harfler)=={len(d.harf)} ve '
            f'dizi_boyut(t.web.belge.baglar)=={len(d.bag)} ve t.web.govde_boy=={len(veri)}')
    yield 'kitap_kapat', [ALT_F4], 'm.odak==1'


def program(s, dizi):
    ornek = olc248.kaynak(s, False, 0)
    i = ornek.index('çıplak işlev sayac218(')
    sayac = ornek[i:ornek.index('\n}', i)+2]
    s = kaynak(s, dizi, False)+'\n'+sayac+'\n'+oku(Path('tests/masa248/bellek.kem.in'))
    for i, (ad, _, _) in enumerate(dizi):
        yer = f'kag_satir("RET261 {ad}"); }}'
        s = degis(s, yer, yer+f' bellek248({i},is);')
    # Dalga 207 sayacı en çok 64 aralık tutar. Kitaplık açılışlarının
    # toplamını say, ayrı sayfa denetimlerini ve RAM satırlarını koru.
    i = s.index('kag_satir("OK261 kitap0")')
    j = s.index('kag_satir("OK261 kitap_kapat")')
    son = s.rindex('masa_profil_saat();', 0, i)
    s = s[:son]+s[son:j].replace('masa_profil_saat();', '', len(KITAPLAR))+s[j:]
    i = s.index('ac135=MENU_TARAYICI;', s.index('yol135="/ev/is/'+next(iter(KITAPLAR))+'"'))
    j = s.index('eğer ac135!=0', i)
    assert s[i:j].count('masa_profil_saat();') == len(KITAPLAR)
    return s[:i]+s[i:j].replace('masa_profil_saat();', '')+s[j:]


def derle(w, arm, s):
    w.mkdir()
    p = w/'masaustu.kem'
    p.write_text(s, encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=arm)
    print(w.name, 'deney ELF', elf.stat().st_size)
    return elf.read_bytes()


def konuk(w, arm, pc, elf, adlar):
    resim = png()
    assert len(resim) > 2**20
    veri = {'is': {**KITAPLAR, 'sik.htm': YOGUN, 'dar.htm': DAR, 'ekran.png': resim, 'kesik.png': resim[:-1], 'buyuk.htm': HTML},
            # Ş harfinin ikinci baytı 1 MiB sınırının ötesinde.
            'ara': {'uzun.txt': b'x'*(2**20-1)+'Şafak'.encode()},
            'ayarlar': {'sistem.cfg': b'ekran=1280x800\nklavye=tr-q\nsaat_dilimi=+03:00\n'},
            'bin' if arm else '': {'masaustu.elf': elf}}
    sayilan = adlar[:adlar.index('kitap0')]+['kitaplik']
    ek, say = eklenti(w, sayilan)
    if arm:
        disk = m.disk_kur(w, veri, yonetici=True)
        vm = m.kabuk_ac(w/'q', Path('build/kem_os.img').resolve(), True, disk=disk,
                        ek=(*m.EK, '-no-reboot', *ek))
    else:
        for ad in ('k.elf', 'esp'):
            (w/ad).symlink_to((pc/ad).resolve())
        disk, bolum = m.kurulu_imaj(w)
        sata = m.imaj(w, 'sata.img', 32*2048)
        m.veri_yukle(w, bolum, veri)
        vm = m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                    smp=1, gop_coz=(1280, 800), qemu_ek=ek)
    with vm as oturum:
        if arm:
            k, q, _ = oturum
            seri, proc = k.seri, k.surec
            m.yonetici_giris(k)
        else:
            q, proc, seri = oturum
            c = m.acilis_konsolu(w, q, proc, seri)
            c.input('baslat /ev/masaustu.elf oturum')
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        try:
            b = bekle('son', seri.read_bytes, lambda x: b'BITTI261\n' in x, sure=30, surec=proc)
        finally:
            print(seri.read_bytes()[-1400:].decode(errors='replace'))
    bas = b'GIRIS HAZIR' if arm else b'KABUK_HAZIR'
    assert b.count(bas) == 1 and b'PANIK' not in b.split(bas)[1]
    assert b.count(b'BITTI261\n') == 1
    durum = re.findall(r'(OK|RET)261 (\w+)\n', b.decode(errors='replace'))
    assert [a for _, a in durum] == adlar, durum
    ram = [tuple(map(int, r)) for r in re.findall(rb'RAM248 (\d+) (\d+) (\d+)\n', b)]
    assert [i for i, _, _ in ram] == list(range(len(adlar)))
    for ad, (n, agir) in zip(sayilan, say(), strict=True):
        assert n > 0, ad
        print('IS273', w.name, ad, n, agir)
    return [a for sonuc, a in durum if sonuc == 'RET'], dict(zip(adlar, ram, strict=True))


def bellek(ram):
    ilk = ram['ilk_kapat'][1]
    for ad, (_, dolu, tepe) in ram.items():
        assert 0 < dolu <= tepe <= 8*MIB, ('tepe', ad, dolu, tepe)
        if ad.endswith('_kapat'):
            assert dolu == ilk, ('kapat', ad, dolu, ilk)
    assert 0 < ram['html'][1]-ilk <= 3*MIB, ('html', ram['html'], ilk)
    assert ram['asagi'][1] == ram['son'][1] == ram['html'][1], ('kaydir', ram['asagi'])


def olcum(ram):
    bellek(ram)
    for ad, ek, artis, neden in [('html_kapat', 16, 0, 'kapat'), ('son', 0, 8*MIB, 'tepe'),
                                 ('html', MIB, MIB, 'html'), ('asagi', 16, 0, 'kaydir')]:
        i, b, t = ram[ad]
        try:
            bellek({**ram, ad: (i, b+ek, t+artis)})
        except AssertionError as e:
            assert e.args[0][0] == neden, e
        else:
            raise AssertionError(ad)
    print('BELLEK273 ek', ram['html'][1]-ram['ilk_kapat'][1],
          'tepe', max(t for _, _, t in ram.values()), '4 bozma')


def kos(s, pc):
    dizi = list(olaylar())
    adlar = [a for a, _, _ in dizi]
    assert len(adlar) == len(set(adlar))
    kod = program(s, dizi)
    with TemporaryDirectory(dir='build', prefix='h273-') as td, ThreadPoolExecutor(2) as havuz:
        kok = Path(td).resolve()
        yollar = [kok/'arm64']
        if pc:
            assert pc.resolve().is_relative_to(Path('build').resolve())
            yollar.append(kok/'x86_64')
        isler = {w: havuz.submit(derle, w, w == yollar[0], kod) for w in yollar}
        for w in yollar:
            ret, ram = konuk(w, w == yollar[0], pc, isler[w].result(), adlar)
            print('HTML273', w.name, len(ram)-len(ret), '/', len(ram), ret)
            assert not ret, ret
            olcum(ram)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path)
    bas = monotonic()
    kos(oku(KAYNAK), p.parse_args().pc)
    print('HTML273 OK', round(monotonic()-bas, 2))
