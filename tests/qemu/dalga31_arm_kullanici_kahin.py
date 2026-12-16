"""ARM oturumlarını PL011, FAT hesap kaydı ve Linux ext2 araçlarıyla ölçer."""
from hashlib import sha256
from pathlib import Path
import re
import struct
import subprocess
from time import monotonic
from traceback import print_exc

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA


def kayit(ad, uid, gid, parola):
    tuz = sha256(ad.encode()).hexdigest()[:32].encode()
    ozet = sha256(tuz + parola.encode()).hexdigest().encode()
    return f'{ad}:{uid}:{gid}:/ev:'.encode() + tuz + b':' + ozet + b'\n'


def parola_yurut(c, komut, parola, cikti, son=b'\n'):
    ham = komut.encode()
    c.yaz(ham + son)
    assert c.bekle(b'PAROLA\n') == ham + b'\nPAROLA\n'
    bas = monotonic()
    c.yaz(parola.encode() + son)
    b = c.bekle(ISTEM)
    assert b == cikti + ISTEM, (komut, b)
    assert parola.encode() not in b
    return monotonic() - bas


def ext2_imaj(w):
    kaynak = w / 'ext-kok'
    (kaynak / 'ortak').mkdir(parents=True)
    (kaynak / 'kapali').mkdir()
    for ad, icerik in {'sahip': 'sahip', 'grup': 'grup', 'gizli': 'gizli',
                      'kapali/dosya': 'deneme', 'is.ks': 'echo CALISTI'}.items():
        (kaynak / ad).write_text(icerik + '\n')
    e = w / 'ext2.img'
    with e.open('wb') as f:
        f.truncate(64 * 1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', kaynak, e], check=True)
    return e


def disk_bolum(disk, no):
    with disk.open('rb') as f:
        f.seek(2 * 512 + (no - 1) * 128 + 32)
        bas, son = struct.unpack('<QQ', f.read(16))
        f.seek(bas * 512)
        b = f.read((son - bas + 1) * 512)
        assert len(b) == (son - bas + 1) * 512
        return b


def kos(w, imaj):
    e = ext2_imaj(w)
    ilk = kayit('yon', 1001, 0, 'yonparola') + kayit('ada', 1000, 42, 'yerelparola')
    dosyalar = {'sistem': {'kullanicilar': ilk}}
    with kabuk_ac(w / 'kos', imaj, dosyalar=dosyalar, bolumler=((e, 0, DATA),)) as (c, q, _):
        assert b'GIRIS HAZIR\n' in c.seri.read_bytes()
        c.komut('echo kilit', b'HATA giris gerekli\n')
        for ad in ('ada', 'yok'):
            sure = parola_yurut(c, f'giris {ad}', 'yanlisparola', b'HATA giris basarisiz\n')
            assert .40 <= sure < 4, (ad, sure)
        parola_yurut(c, 'giris yon', 'yonparola', b'GIRIS yon\n', b'\r\n')
        c.komut('kimlik', b'yon 1001 0\n')
        c.komut('kullanici listele', b'HATA EACCES: izin reddedildi\n')
        c.komut('yonetici kullanici listele', b'yon 1001 0 /ev\nada 1000 42 /ev\n')
        parola_yurut(c, 'yonetici kullanici ekle eda 1050 42', 'edayeniparola', b'')
        parola_yurut(c, 'yonetici kullanici ekle sil 1051 42 /ev', 'silparola', b'')
        c.komut('yonetici kullanici sil sil', b'')
        c.komut('yonetici kimlik', b'yon 0 0\n')
        c.komut('kimlik', b'yon 1001 0\n')
        c.komut('yonetici bagla ext2-rw virtio0p3 /mnt/veri', b'')
        for ad, sahip, kip in (('sahip', '1000:42', '600'), ('grup', '0:42', '040'),
                               ('gizli', '0:0', '600'), ('kapali', '0:0', '700'),
                               ('ortak', '0:0', '777'), ('is.ks', '1000:42', '500')):
            c.komut(f'yonetici sahiplik {sahip} /mnt/veri/{ad}', b'')
            c.komut(f'yonetici kip {kip} /mnt/veri/{ad}', b'')
        c.komut('cikis', b'GIRIS HAZIR\n')
        parola_yurut(c, 'giris ada', 'yerelparola', b'GIRIS ada\n')
        c.komut('kimlik', b'ada 1000 42\n')
        c.komut('kimlik &', b'IS %1\n')
        c.komut('konsol sec 2', b'KONSOL etkin 2\n')
        c.komut('kimlik &', b'IS %2\n')
        c.komut('onplan %2', b'ada 1000 42\n')
        c.komut('konsol sec 1', b'KONSOL etkin 1\n')
        c.komut('onplan %1', b'ada 1000 42\n')
        c.komut('yonetici kimlik', b'HATA EACCES: izin reddedildi\n')
        for ad in ('gizli', 'kapali/dosya'):
            c.komut(f'cat /mnt/veri/{ad}', b'HATA EACCES: izin reddedildi\n')
        c.komut('cat /ev/sistem/kullanicilar', b'HATA EACCES: izin reddedildi\n')
        c.komut('yaz /ev/sistem/kullanicilar olmaz', b'HATA EACCES: izin reddedildi\n')
        c.komut('cat /mnt/veri/sahip', b'sahip\n')
        c.komut('cat /mnt/veri/grup', b'grup\n')
        c.komut('yaz /mnt/veri/grup olmaz', b'HATA EACCES: izin reddedildi\n')
        c.komut('yaz /mnt/veri/ortak/yeni yeni', b'')
        c.komut('kip 640 /mnt/veri/ortak/yeni', b'')
        c.komut('calistir /mnt/veri/is.ks', b'CALISTI\n')
        c.komut('kip 400 /mnt/veri/is.ks', b'')
        c.komut('calistir /mnt/veri/is.ks', b'HATA EACCES: izin reddedildi\n')
        c.komut('cikis', b'GIRIS HAZIR\n')
        parola_yurut(c, 'giris eda', 'edayeniparola', b'GIRIS eda\n')
        c.komut('onplan %1', b'HATA is bulunamadi\n')
        c.komut('pwd', b'/ev/eda\n')
        c.yaz(b'parola\n')
        assert c.bekle(b'PAROLA\n') == b'parola\nPAROLA\n'
        c.yaz(b'edayeniparola\n')
        assert c.bekle(b'YENI PAROLA\n') == b'YENI PAROLA\n'
        c.yaz(b'edasondan\n')
        assert c.bekle(b'YENI PAROLA TEKRAR\n') == b'YENI PAROLA TEKRAR\n'
        c.yaz(b'edasondan\n')
        assert c.bekle(ISTEM) == b'PAROLA DEGISTI\n' + ISTEM
        c.komut('cikis', b'GIRIS HAZIR\n')
        for parola in ('edayeniparola', 'yanlisparola', 'yanlisparola', 'yanlisparola', 'yanlisparola'):
            parola_yurut(c, 'giris eda', parola, b'HATA giris basarisiz\n')
        parola_yurut(c, 'giris eda', 'edasondan', b'HATA giris basarisiz\n')
        parola_yurut(c, 'giris yon', 'yonparola', b'GIRIS yon\n')
        q.call('quit')
        assert c.surec.wait(timeout=8) == 0
    seri = (w / 'kos/seri').read_bytes()
    for parola in (b'yonparola', b'yerelparola', b'edayeniparola', b'edasondan', b'silparola', b'yanlisparola'):
        assert parola not in seri
    disk = w / 'kos/disk.img'
    fat = Fat(disk_bolum(disk, 2))
    satirlar = fat.get('/SISTEM/kullanicilar').splitlines()
    assert len(satirlar) == 3 and satirlar[:2] == ilk.splitlines()
    ad, uid, gid, ev, tuz, ozet = satirlar[2].split(b':')
    assert (ad, uid, gid, ev) == (b'eda', b'1050', b'42', b'/ev/eda')
    assert isinstance(fat.get('/eda'), dict)
    assert len(tuz) == 32 and ozet == sha256(tuz + b'edasondan').hexdigest().encode()
    kayitlar = [s.split() for s in fat.get('/SISTEM/yonetici.log').splitlines()]
    assert len(kayitlar) == 18 and all(int(s[0]) > 0 and s[1:3] == [b'yon', b'1001'] for s in kayitlar)
    e.write_bytes(disk_bolum(disk, 3))
    for ad, uid, gid, kip in (('ortak/yeni', 1000, 42, '0640'), ('is.ks', 1000, 42, '0400')):
        durum = subprocess.check_output(['debugfs', '-R', f'stat /{ad}', e], text=True)
        assert f'Mode:  {kip}' in durum and re.search(rf'User:\s+{uid}\s+Group:\s+{gid}\b', durum), durum
    subprocess.run(['e2fsck', '-fn', e], check=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='arm31kul-') as td:
        sonuc = []
        for ad in ('kemgu', 'codegen'):
            w = Path(td) / ad
            try:
                imaj = derle(w / 'derle', Path('build') / ad, Path('build/kem_os_comb.kem'))
                kos(w, imaj)
                print(f'ARM {ad}: oturum, kullanıcı yönetimi, süreç kimliği, denetim günlüğü ve ext2 geçti')
            except Exception as e:
                sonuc.append((ad, repr(e)))
                print(f'ARM {ad} rc=1: {e!r}', flush=True)
                print_exc()
        assert not sonuc, sonuc
