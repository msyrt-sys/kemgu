"""PL011 ve 16550A üzerinde aynı bayt akışlarını ayrı ayrı doğrula."""
import argparse
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path[:0] = 'tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex'.split()
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import Console, boot
from dalga31_arm_kullanici_kahin import kayit, parola_yurut
from dalga43_surec import CEKIRDEK, cekirdek_derle
from seri_akis import SeriAkis
from surec_imaj import imajlar
from surec_elf import derle
from terminal import dogrula

HAZIR = b'KABUK_HAZIR\n'
VERI = {'çığ.txt': 'Türkçe\n'.encode(), 'renk.txt': b'mavi\n',
        'güneş.txt': b'', 'günlük.txt': b''}
YUKARI, ASAGI, SAG, SOL = ('\x1b[' + k for k in 'ABCD')
SIL = '\x1b[3~'


# Her satır için tuşlar, bitmiş argüman, imlecin sağındaki kod noktası sayısı ve sütun.
EKRAN = {
    'geniş satır': ('ğ'*164+SOL*91+'İ', 'ğ'*73+'İ'+'ğ'*91, 91, 80),
    'sarmadan sil': ('x'*154+'ş'*8+'\x7f'*16, 'x'*146, 0, 80),
    'başa dön': ('ö'*168+'\x01'+SAG*5+'a', 'a'+'ö'*168, 168, 80),
    'son': ('ş'*81+'\x1b[H\x1b[F!', 'ş'*81+'!', 0, 80),
    'ileri sil': ('IŞık'+SOL*3+SIL+SAG+'l', 'Iılk', 1, 80),
    'emoji': ('İ🙂界Z'+SOL*3+'a', 'İa🙂界Z', 3, 80),
    'birleşen': ('a\u0301b'+SOL, 'a\u0301b', 1, 80),
    'dar satır': ('a'*75+SOL*36+'ö', 'a'*39+'ö'+'a'*36, 36, 32),
    'dar kes': ('ş'*68+SOL*50+'\x0b', 'ş'*18, 0, 32),
    'dar sınır': ('b'*57+SOL*5+'c', 'b'*52+'c'+'b'*5, 5, 32),
}


def ornekler():
    yield 'giriş', 'echo ÇĞİÖŞÜçğıöşü', 'ÇĞİÖŞÜçğıöşü'
    yield 'eski', 'echo çizgi eski', 'çizgi eski'
    yield 'yeni', 'echo çizgi yeni', 'çizgi yeni'
    yield 'yukarı', YUKARI, 'çizgi yeni'
    yield 'arama', '\x12çizgi\x12', 'çizgi eski'
    yield 'taslak', 'echo taslak'+YUKARI+ASAGI, 'taslak'
    yield 'komut', 'ech\t tamam', 'tamam'
    yield 'yol', 'cat veri/ren\t', 'mavi'
    yield 'Türkçe', 'cat veri/ç\t', 'Türkçe'
    yield 'silme', 'echo ağaçş\x7f', 'ağaç'
    yield 'ekleme', 'echo aç'+SOL+'ğa', 'ağaç'
    yield 'ileri', 'echo aŞb'+SOL*2+SIL, 'ab'
    yield 'kes', 'echo kesX'+SOL+'\x0b', 'kes'
    yield 'iptal', 'echo iptal\x03', '^C'
    yield 'durum', 'echo $?', '130'
    yield 'yinele', 'echo yine', 'yine'
    yield 'tekrar', '!-1', 'yine'
    yield 'numara', '!2', 'çizgi eski'
    yield 'yanlış numara', '!x', 'HATA gecmis numarasi gecersiz'
    yield 'sıfır', '!-0', 'HATA gecmis numarasi yok'
    yield 'bulunamadı', 'geçmiş ara yok262', 'HATA gecmis eslesme yok'
    yield 'hata kodu', 'echo $?', '1'
    yield 'sorgu', 'gecmis ara çizgi yeni', '3 echo çizgi yeni'
    yield 'başarı kodu', 'echo $?', '0'
    yield 'aramayı sil', '\x12çizgi yenX\x7fi', 'çizgi yeni'
    yield 'aramayı bırak', '\x12yok262\x15echo çık', 'çık'
    # python3 -c 'print(list(range(65))[-64:])'
    for i in range(65):
        yield f'kayıt {i}', f'echo k{i}', f'k{i}'
    yield 'aynı komut', 'echo k64', 'k64'
    yield 'taşan kayıt', '!65', 'HATA gecmis numarasi yok'
    yield 'düşen kayıt', 'geçmiş ara k0', 'HATA gecmis eslesme yok'
    yield 'en eski kayıt', '!1', 'k1'
    yield 'FAT harf', 'cat veri/ÇI\t', 'Türkçe'
    # python3 -c 'import os; print(os.path.commonprefix(["güneş.txt","günlük.txt"]))'
    yield 'çoklu eş', 'echo veri/g\t', 'veri/gün'
    yield 'eksik yol', 'echo veri/zzz\t', 'veri/zzz'
    yield 'sonek', 'echo veri/çX son'+SOL*5+'\t', 'veri/çığ.txt son'
    yield 'dizin', 'cat ver\tç\t', 'Türkçe'
    yield 'Türkçe komut', 'geç\t ara yok262', 'HATA gecmis eslesme yok'
    yield 'takma ata', 'takma bahar=echo', ''
    yield 'takma', 'bah\t çağrı', 'çağrı'
    yield 'boru', 'echo sözcük | baslat gre\t sözcük', 'sözcük'
    yield 'üç bayt geri', 'echo üç界\x7f', 'üç'
    yield 'CRLF', 'echo tek', 'tek'
    yield 'CRLF sonrası', 'echo sonra', 'sonra'
    yield 'dört bayt geri', 'echo meyve🍎\x08', 'meyve'
    yield 'dört bayt ileri', 'echo a🙂ç'+SOL*2+SIL, 'aç'
    yield 'bozuk', b'echo a\xffb', 'a�b'
    yield 'yarım', b'echo b\xc5', 'b'
    yield 'fazla uzun kod', b'echo c\xe0\x80\x80', 'c�'
    yield 'taşan kod', b'echo d\xf4\x90\x80\x80', 'd�'
    yield 'tanımsız CSI', 'echo a\x1b[99~b', 'ab'
    # 5 kod noktası komut, kalan 1019 argüman. Fazla tek kod, komutu kesmemeli.
    yield 'tam sınır', 'echo '+'t'*1018+'ş', 't'*1018+'ş'
    yield 'taşma', 'echo '+'z'*1020, 'HATA satir siniri'
    yield 'taşma kodu', 'echo $?', '1'
    yield 'taşan geçmiş', 'gecmis ara zzzzzzzz', 'HATA gecmis eslesme yok'
    yield 'taşmadan dön', 'echo '+'x'*1020+'\x15echo tamam', 'tamam'
    en = 80
    for ad, (tus, hedef, _, gen) in EKRAN.items():
        if gen != en:
            yield 'genişlik', f'ayarla COLUMNS={gen}', ''
            en = gen
        yield ad, 'echo '+tus, hedef


def beklenen(metin):
    return (metin+'\n').encode() if metin else b''


def dene(ad, gonder, q):
    assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
    sonuclar = {}
    for konu, tus, hedef in ornekler():
        veri = tus.encode() if isinstance(tus, str) else tus
        iptal = veri.endswith(b'\x03')
        son = b'\r\n' if konu == 'CRLF' else b'\r'
        b = gonder(veri if iptal else veri+son)
        yanki, ayrac, yanit = b.partition(b'\n')
        assert ayrac, (ad, konu, b[-100:])
        if iptal:
            yanit = yanki[-2:]+b'\n'+yanit
        if konu == 'çoklu eş':
            # Adaylar yazılan sözcüğe bitişmemeli. Yeniden çizimi de doğrula.
            aday1, aday2, cizim, yanit = yanit.split(b'\n', 3)
            assert [aday1, aday2] == ['güneş.txt'.encode(), 'günlük.txt'.encode()], (ad, aday1, aday2)
            dogrula(ad, konu, cizim, 80, 'echo veri/gün', len('echo veri/gün'))
        if konu == 'arama':
            assert "ara 'çizgi': echo çizgi eski".encode() in yanki
        if konu == 'aramayı bırak':
            assert "ara 'yok262': eşleşme yok".encode() in yanki
        if konu in EKRAN:
            _, metin, sag, en = EKRAN[konu]
            print(ad, konu, len(yanki), 'bayt')
            dogrula(ad, konu, yanki, en, 'echo '+metin, 5+len(metin)-sag)
        assert konu not in sonuclar
        sonuclar[konu] = yanit
        if yanit != beklenen(hedef):
            print(ad, konu, 'beklenen', repr(hedef), 'gelen', repr(yanit))
    return sonuclar


def ayir(giris, gonder):
    # Oturum, komut, sorgu ve çıkış birbirinden ayrı yanıtlar üretir.
    giris('ada')
    assert gonder(b'echo ada262\r').partition(b'\n')[2] == b'ada262\n'
    assert gonder(b'cikis\r').partition(b'\n')[2] == b'GIRIS HAZIR\n'
    giris('efe')
    assert gonder(b'gecmis\r').partition(b'\n')[2] == b''
    assert gonder(b'!1\r').partition(b'\n')[2] == b'HATA gecmis numarasi yok\n'
    assert gonder(b'echo yeni\r').partition(b'\n')[2] == b'yeni\n'
    assert gonder(b'gecmis\r').partition(b'\n')[2] == b'1 echo yeni\n'
    print('İki oturumun geçmişi ayrı')


def kos(w, arm, pc):
    elf = {}
    for ad in ('grep', 'echo'):
        yol = w/(ad+'.elf')
        derle('build/codegen', Path('test/kullanici')/(ad+'.kem'), yol, arm=arm)
        elf[yol.name] = yol.read_bytes()
    hesap = {'sistem': {'kullanicilar': kayit('ada', 1001, 42, 'denemekod') +
                                       kayit('efe', 1002, 42, 'denemekod')}}
    if arm:
        for ad, dosyalar in (('oturum', hesap), ('q', {'veri': VERI, 'bin': elf})):
            with kabuk_ac(w/ad, Path('build/kem_os.img'), dosyalar=dosyalar,
                          ek=['-no-reboot']) as (c, q, _):
                def gonder(b):
                    c.yaz(b)
                    return c.bekle(b'\n'+ISTEM)[:-len(ISTEM)]

                def giris(isim):
                    parola_yurut(c, 'giris '+isim, 'denemekod', f'GIRIS {isim}\n'.encode())

                if ad == 'oturum':
                    ayir(giris, gonder)
                else:
                    return dene('ARM64', gonder, q)
    if pc:
        for ad in ('k.elf', 'esp'):
            (w/ad).symlink_to((pc/ad).resolve())
    else:
        cekirdek_derle(w, 'build/codegen', CEKIRDEK)
    w2 = w/'oturum'
    w2.mkdir()
    for ad in ('k.elf', 'esp'):
        (w2/ad).symlink_to((w/ad).resolve())
    for yer in (w2, w):
        oturum = yer == w2
        usb, nvme, sata = imajlar(yer, {} if oturum else elf, ek_dizinler=hesap if oturum else {'veri': VERI})
        with boot(yer, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, smp=1,
                  ag_aygitlari=('-nic', 'none')) as (q, p, seri), seri.open('rb') as f:
            c = Console(yer, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n' if oturum else b'')
            f.seek(0, 2)
            uart = SeriAkis(p, f)

            def giris(isim):
                uart.gonder(f'giris {isim}\r'.encode())
                assert uart.bekle(b'OKU HAZIR\n', 10) == b'\nPAROLA\nOKU HAZIR\n'
                # PC yalnız parola alanında yerel klavyeyi okur.
                c.input('denemekod')
                assert uart.bekle(HAZIR, 10) == f'GIRIS {isim}\n'.encode()+HAZIR

            def gonder(b):
                uart.gonder(b)
                return uart.bekle(HAZIR, 10)[:-len(HAZIR)]

            if oturum:
                ayir(giris, gonder)
            else:
                yanit = dene('x86_64', gonder, q)
                c.expected = c.output()
                c.shutdown()
                return yanit


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path)
    a = p.parse_args()
    if a.pc and not a.pc.resolve().is_relative_to(Path('build').resolve()):
        p.error('Çekirdek build altında olmalı')
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    os.environ['KEMGU_ELF_ONBELLEK'] = '1'
    bas = monotonic()
    hedef = {k: beklenen(s) for k, _, s in ornekler()}
    son = []
    for arm in (True, False):
        with TemporaryDirectory(dir='build', prefix='s262-') as td:
            r = kos(Path(td).resolve(), arm, a.pc)
            print('ARM64' if arm else 'x86_64', sum(r[k] == v for k, v in hedef.items()), '/', len(hedef))
            son.append(r)
    assert son[0] == son[1] == hedef, 'Seri düzenleme farkı'
    print('SERI262 OK', round(monotonic()-bas, 2), 'sn')
