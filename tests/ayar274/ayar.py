"""Kurulu masaüstünü aynı FAT ile yeniden başlat ve dosyaları konak tarafında da oku."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa218')
from olc import KAYNAK, bekle, eklenti, m, oku
from dalga43_masaustu import ayar_dosyasi

DIZIN = Path(__file__).parent
ISLER = 'yazi tema efekt parlaklik sure gecikme hiz yumusak yuzelli ikiyuz yuzyirmibes otomatik'.split()
ESKI = {'sistem.cfg': b'ekran=1280x800\r\nsaat_dilimi=+03:00\r\nklavye=tr-q', 'erisim': b'10'}


BOZUK = {
    'sistem.cfg': (b'bilinmeyen=37\nsaat_dilimi=+02:00\r\ntekrar_hizi=99\nabc\x00d\n'
                   b'tekrar_gecikme=350\ntekrar_gecikme=750\narayuz_olcegi=150'),
    'ses': bytes([1, 101, 3]), 'erisim': b'2', 'ekran': bytes([50, 5]), 'kisayol': b'\x01',
}


def derle(w, s, arm):
    w.mkdir()
    # Gerçek açılış ve ayar işleyicileri. Sonsuz olay döngüsü yerine tuş dizisi.
    p = w/'masaustu.kem'
    ilk = s.index('    değişken son_girdi: tam64=sis_tik();')
    son = s.index('işlev masa_izleme_gorunum(', ilk)
    bas = s.index('        eğer oturum ve değil guc_onay_paneli ve (bildirim_son')
    bit = s.index('\n        }', bas)+len('\n        }')
    olay = oku(DIZIN/'olay.kem.in').replace('BILDIRIM274', s[bas:bit])
    olay = olay.replace('BOZUK_DK', '120' if arm else '0').replace('BOZUK_ORAN', '150' if arm else '100')
    p.write_text(s[:ilk]+olay+s[son:], encoding='utf-8', newline='')
    m.derle('build/codegen', p, w/'masaustu.elf', arm=arm)


def sonuc(yol, surec, asama, marka):
    try:
        b = bekle(asama, yol.read_bytes, lambda x: b'SON274\n' in x or b'cikis=' in x
                  or x.count(b'kemgu> ')>1, sure=12, surec=surec)
    finally:
        print(yol.read_bytes()[-640:].decode('utf-8', errors='replace'), flush=True)
    assert b.count(marka) == b.count(b'SON274\n') == b.count(asama.encode()+b'274\n') == 1
    if b'RET274' in b:
        raise AssertionError([a.decode() for a in re.findall(rb'RET274 (\w+)\n', b)])


def fat_oku(fat, arm):
    fat.verify_info()

    def oku(ad):
        return ayar_dosyasi(fat, ad)

    cfg = oku('sistem.cfg').splitlines()
    print('FAT274', cfg)
    for s in (b'arayuz_olcegi=200', b'#arayuz_olcegi=125', (b'klavye=tr-q' if arm else b'klavye=us'), b'saat_dilimi=-03:30',
              b'tekrar_gecikme=750', b'tekrar_hizi=25', b'guc_dugmesi=kapat', b'ekran=1024x768',
              b'ag=sabit', b'adres=192.0.2.2/24', b'gecit=192.0.2.1', b'dns=192.0.2.3',
              b'dns2=192.0.2.4', b'oturum=acik', b'tema=otomatik'):
        assert [a for a in cfg if a.startswith(s.split(b'=')[0]+b'=')] == [s], s
    assert oku('ekran') == bytes([75, 60//5])
    assert oku('ses') == bytes([1, 40, 3])
    assert oku('kisayol') == bytes([1, 16, 2, 17, 2, 18, 2])
    assert oku('erisim') == bytes([50, 48+4+8+int(not arm), 10, ord('-')])
    if arm:
        ad = next(a for a in fat.get('/SISTEM') if a.lower() == 'masa-0')
        assert fat.get('/SISTEM/'+ad) == bytes([1, 1])


def kos(w, arm, olc=False):
    elf = (w/'masaustu.elf').read_bytes()
    veri = {'ayarlar': ESKI.copy()}
    if arm:
        veri['bin'] = {'masaustu.elf': elf}
        disk = m.disk_kur(w, veri, yonetici=True)
    else:
        m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
        disk, bolum = m.kurulu_imaj(w)
        sata = m.imaj(w, 'sata.img', 32*2048)
        veri[''] = {'masaustu.elf': elf}
        m.veri_yukle(w, bolum, veri)
    for asama in ['YAZ', 'OKU', 'SIFIR', 'BOZUK']:
        if asama == 'BOZUK':
            veri['ayarlar'] = BOZUK.copy()
            if arm:
                alt = w/'bozuk'
                alt.mkdir()
                disk = m.disk_kur(alt, veri, yonetici=True)
            else:
                m.veri_yukle(w, bolum, veri)
        if arm:
            ek = []
            if olc and asama == 'YAZ':
                ek, say = eklenti(w, ISLER)
            with m.kabuk_ac(w/asama, Path('build/kem_os.img').resolve(), True, disk=disk,
                            ek=(*m.EK, '-no-reboot', *ek)) as (k, q, _):
                assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
                m.yonetici_giris(k)
                sonuc(k.seri, k.surec, asama, b'GIRIS HAZIR')
            if olc and asama == 'YAZ':
                for ad, (n, agir) in zip(ISLER, say(), strict=True):
                    print('IS274', ad, n, agir)
        else:
            with m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                        smp=1) as (q, p, ser):
                c = m.acilis_konsolu(w, q, p, ser)
                komut = 'baslat /ev/masaustu.elf oturum'
                if asama == 'OKU':
                    # Yeniden açıldığında klavye US, slash ve dot tuşları değişti.
                    for ch in komut:
                        c.vurus({' ': 'spc', '/': 'slash', '.': 'dot'}.get(ch, ch))
                    c.vurus('ret')
                else:
                    c.input(komut)
                sonuc(ser, p, asama, b'KEMGU-OS kabuk v0\n')
                if asama == 'BOZUK':
                    assert ser.read_bytes().count(b'UYARI ayarlar varsayilan, yedek /ayarlar/ayar0.bak') == 1
            if asama == 'BOZUK':
                assert ayar_dosyasi(m.Fat(bolum.read()), 'ayar0.bak') == BOZUK['sistem.cfg']
        if asama == 'YAZ':
            fat_oku(m.veri_fat(disk) if arm else m.Fat(bolum.read()), arm)
        if asama == 'OKU':
            fat = m.veri_fat(disk) if arm else m.Fat(bolum.read())
            fat.verify_info()
            cfg = ayar_dosyasi(fat, 'sistem.cfg').splitlines()
            assert [s for s in cfg if b'arayuz_olcegi' in s] == [b'arayuz_olcegi=100'], cfg
            assert ayar_dosyasi(fat, 'ekran') == bytes([100, 300//5])
            assert ayar_dosyasi(fat, 'erisim') == b'10\n'
    print('AYAR274 OK', w.name, flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='a274-') as td:
        kok = Path(td).resolve()
        if sys.argv[1:] not in ([], ['arm'], ['pc']):
            raise SystemExit('ayar.py [arm|pc]')
        mim = sys.argv[1:] or ['arm', 'pc']
        with ThreadPoolExecutor(max_workers=2) as havuz:
            isler = [havuz.submit(derle, kok/ad, oku(KAYNAK), ad == 'arm') for ad in mim]
            for ad, islem in zip(mim, isler, strict=True):
                islem.result()
                kos(kok/ad, ad == 'arm', len(mim)==1)


if __name__ == '__main__':
    main()
