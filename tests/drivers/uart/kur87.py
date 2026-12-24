"""Kurulumda GPT kopyaları, NBD kalıcılık sınırları ve salt okunur yollar."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import monotonic
import os
import shutil
import struct
import subprocess
import zlib

if __name__ == '__main__' and (os.name == 'nt' or not shutil.which('qemu-system-x86_64')
        or not Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists()):
    print('ATLANDI (POSIX, QEMU veya OVMF eksik): ortak kurulum')
    raise SystemExit(0)

from dalga12_imaj import ESP, DATA, KEMGU, gpt
from dalga12_fat import Fat
from dalga36_pty_qemu import uefi_komutu
from surec_imaj import dosyali_fat, usb_hazirla
from surec_elf import derle
from masa_soket import oturum
from nbd80 import aygit
from kesinti80 import geldi, ist

S = 512
N = 36*2048
BAS = 2048+N+2*2048
SON = BAS+N-1
RED = {'mbr': 'koruyucu MBR ve GPT gerekli', 'crc': 'birincil GPT bozuk',
       'fark': 'yedek GPT uyuşmuyor', 'alan': 'yeterli boş alan yok',
       'girdi': 'boş GPT girdisi yok', 'onay': 'açık ONAY gerekli'}


def hazirla(w):
    # Ürüne ham sektör komutu ekleme. Kâhin bu dalı yalnız kendi çekirdeğine bağlar.
    kaynak = Path('test/ornekler/kem_os_x86_kabuk.kem')
    s = kaynak.read_text(encoding='utf-8')
    yer = 'eğer bm_esit(cmd,"bolum") ve bm_esit(arg,"durum")'
    assert s.count(yer) == 1
    s = s.replace(yer, 'eğer bm_esit(cmd,"sinir87") { ver sinir87(d,arg); }\n    '+yer)
    (w/kaynak.name).write_text(s+'\n'+Path(__file__).with_name('sinir87.kem').read_text(encoding='utf-8'), encoding='utf-8')
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
        os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
        UEFI_DERLEYICI='build/codegen', UEFI_KAYNAK=str(w/kaynak.name)))

    subprocess.run(['ld.lld', '-m', 'elf_x86_64', '-T', 'linker/bare-metal-x86_64.ld',
                    '-o', w/'pvh.elf', w/'k.o', *[f'build/bm_x86_{x}.o' for x in
                    ('start', 'kesme', 'gorev', 'uart', 'yazdir', 'panik')]], check=True)


def sahne(w):
    esp, veri = w/'esp.fat', w/'veri.bin'
    dosyali_fat(esp, {'EFI': {'yabanci.efi': b'foreign'}, '': {'not.txt': b'koru'}}, sektor=N)
    veri.write_bytes(Random(87).randbytes(2*2048*S))
    p = w/'sahne.img'
    gpt(p, [(esp, 0, ESP), (veri, 0, DATA), (veri, 2048, DATA)],
        bolum_boylari={ESP: N, DATA: 2048})
    # GPT'nin sonuna, yedek tablodan önce boş alan bırak.
    with p.open('r+b') as f:
        f.seek(-33*S, 2)
        son = f.tell()//S+N+2048+32
        f.write(bytes(33*S))
        f.seek(458)
        f.write(struct.pack('<I', son))
        f.seek(2*S)
        t = f.read(32*S)
        f.seek(S)
        h = bytearray(f.read(S))
        for lba, karsi, tablo in ((1, son, 2), (son, 1, son-32)):
            struct.pack_into('<QQQQ', h, 24, lba, karsi, 34, son-33)
            struct.pack_into('<Q', h, 72, tablo)
            tablo_yaz(f, lba, h, tablo, t)
    return p


def tablo_yaz(f, lba, h, tablo, t):
    struct.pack_into('<I', h, 88, zlib.crc32(t))
    struct.pack_into('<I', h, 16, 0)
    struct.pack_into('<I', h, 16, zlib.crc32(h[:92]))
    f.seek(lba*S)
    f.write(h)
    f.seek(tablo*S)
    f.write(t)


def boz(p, neden):
    son = p.stat().st_size//S-1
    with p.open('r+b') as f:
        if neden in ('crc', 'mbr'):
            f.seek(S+16 if neden == 'crc' else 450)
            x = f.read(1)[0]
            f.seek(-1, 1)
            f.write(bytes([x ^ 1]))
            return
        for yer, tablo in ((1, 2), (son, son-32)):
            f.seek(yer*S)
            h = bytearray(f.read(S))
            f.seek(tablo*S)
            t = bytearray(f.read(32*S))
            if neden == 'alan':
                struct.pack_into('<Q', t, 2*128+40, son-33)
            if neden == 'girdi':
                for i in range(3, 128):
                    struct.pack_into('<16s16sQQ', t, i*128, DATA.bytes_le, i.to_bytes(16, 'little'), 32+i, 32+i)
            if neden == 'fark' and yer == son:
                t[56] ^= 1
            tablo_yaz(f, yer, h, tablo, t)


@contextmanager
def ac(w, p, ad, usb=None):
    with TemporaryDirectory(dir=w) as td:
        d = Path(td)
        with aygit(d, p) as (depo, drive):
            if usb:
                cmd = uefi_komutu(d, '512M')+['-device', 'qemu-xhci,id=x', '-drive', f'file={usb},format=raw,if=none,id=u,snapshot=on',
                                             '-device', 'usb-storage,bus=x.0,drive=u,bootindex=1']
            else:
                cmd = ['-M', 'q35', '-m', '512M', '-display', 'none', '-vga', 'none', '-kernel', str(w/'pvh.elf'), '-device', 'qemu-xhci,id=x']
            model = 'nvme,serial=K87' if ad == 'nvme' else 'ide-hd,bus=ide.0'
            cmd += ['-no-reboot', '-nic', 'none', '-drive', drive, '-device', model+',drive=d']
            with oturum(d, cmd, True) as (q, s):
                q.call('cont')
                bas = s.bekle(sure=60)
                assert bas.count(b'KABUK_HAZIR') == 1 and b'PANIK:' not in bas, bas[-500:]
                yield depo, q, s, bas


def kullanici(w):
    # Masaüstünün gerçek çöp kutusu kayıt işlevini hata kodunu gizlemeden çağır.
    p = w/'masaustu.kem'
    s = Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8')
    assert s.count('işlev kullanici_main(') == 1
    p.write_text(s.replace('işlev kullanici_main(', 'işlev masa_main(')+'''
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    eğer argc!=2 { ver 1; }
    değişken yol: metin=sis_argv(argv,1);
    değişken r: tam64=dosya_cop_yer_yaz(yol,"/ram/a");
    sis_metin(metin_birlestir("MASA ",tam_metin(r))); sis_bayt_yaz(1,10);
    değişken fd: tam64=sis_ac(dosya_yol(yol,"deneme"),3);
    sis_metin(metin_birlestir("AC ",tam_metin(fd))); sis_bayt_yaz(1,10);
    eğer r!= -30 veya fd!= -30 { ver 2; }
    ver 0;
}
''', encoding='utf-8')
    derle('build/codegen', p, w/'ret.elf')
    return usb_hazirla(w, {'ret.elf': (w/'ret.elf').read_bytes()})[0].disk


def kontrol(p, once):
    with p.open('rb') as f:
        son = p.stat().st_size//S-1
        assert f.read(S) == once[:S]
        tablolar = []
        for lba, diger, tablo in ((1, son, 2), (son, 1, son-32)):
            f.seek(lba*S)
            h = bytearray(f.read(S))
            crc, = struct.unpack_from('<I', h, 16)
            struct.pack_into('<I', h, 16, 0)
            assert h[:8] == b'EFI PART' and zlib.crc32(h[:92]) == crc
            assert struct.unpack_from('<QQ', h, 24) == (lba, diger)
            assert struct.unpack_from('<QII', h, 72) == (tablo, 128, 128)
            assert h[40:72] == once[S+40:S+72]
            f.seek(tablo*S)
            t = f.read(32*S)
            assert zlib.crc32(t) == struct.unpack_from('<I', h, 88)[0]
            tablolar.append(t)
        assert tablolar[0] == tablolar[1]
        assert t[:384] == once[2*S:2*S+384] and not any(t[512:])
        for i in range(3):
            l, r = struct.unpack_from('<QQ', t, 128*i+32)
            f.seek(l*S)
            b = f.read((r-l+1)*S)
            assert sha256(b).digest() == sha256(once[l*S:(r+1)*S]).digest()
            if i == 0:
                fat = Fat(b)
                assert fat.get('EFI/yabanci.efi') == b'foreign' and fat.get('not.txt') == b'koru'
        if not any(t[384:512]):
            return False
        tur, kim, l, r = struct.unpack_from('<16s16sQQ', t, 384)
        assert tur == KEMGU.bytes_le and (l, r) == (BAS, SON)
        assert kim != bytes(16) and kim not in [t[i+16:i+32] for i in range(0, 384, 128)]
        f.seek(l*S)
        h = f.read(S)
        assert h[:8] == b'KEMGU801' and h[24:40] == kim and zlib.crc32(h[:508]) == int.from_bytes(h[508:], 'little')
        Fat(f.read((r-l)*S))
        return True


def red(w, kaynak, ad):
    for neden, ileti in RED.items():
        p = w/'ret.img'
        shutil.copyfile(kaynak, p)
        boz(p, neden)
        once = sha256(p.read_bytes()).digest()
        with ac(w, p, ad) as (depo, q, s, _):
            cevap = s.komut('kur ortak '+ad+'0'+('' if neden == 'onay' else ' ONAY'))
            assert [x for x in cevap.splitlines() if b'HATA' in x] == [('HATA kur: '+ileti).encode()], (neden, cevap[-200:])
            assert not depo.araliklar and ist(q, 'd')['wr_operations'] == 0, depo.iz
        assert sha256(p.read_bytes()).digest() == once
        print(ad, neden, '0 yazı', flush=True)


def sinir(w, p, ad, usb):
    with ac(w, p, ad, usb) as (depo, q, s, bas):
        kok = '/diskler/'+ad+'0p'
        assert ('KEMGU BAGLI '+kok+'4').encode() in bas, bas[-800:]
        once = ist(q, 'd')['wr_bytes']
        n = len(depo.araliklar)
        ret = s.komut('yaz '+kok+'1/a.txt yaz')
        assert b'HATA ' in ret, ret[-200:]
        durum = s.komut('echo $?')
        assert b'\n1\n' in durum, durum[-100:]
        ret = s.komut('calistir /diskler/usb0p2/bin/ret.elf '+kok+'1')
        assert b'MASA -30\nAC -30\n' in ret and b'cikis=0' in ret, ret[-300:]
        assert len(depo.araliklar) == n and ist(q, 'd')['wr_bytes'] == once
        for lba in (BAS, SON+1, BAS+1, SON):
            n = len(depo.araliklar)
            yanit = s.komut('sinir87 '+str(lba))
            izin = BAS < lba <= SON
            assert (b'HATA ic disk salt okunur' in yanit) == (not izin), (lba, yanit[-300:])
            assert depo.araliklar[n:] == ([(lba, lba)] if izin else []), depo.araliklar
        assert b'HATA' not in s.komut('yaz '+kok+'4/a.txt deneme')
        assert b'HATA' not in s.komut('sync')
        assert all(BAS < l <= r <= SON for l, r in depo.araliklar), depo.araliklar
        print(ad, 'masa ve aç -30, kabuk ret, yazılar', depo.araliklar, flush=True)


def kur(w, kaynak, ad, usb):
    p = w/'kur.img'
    once = kaynak.read_bytes()
    shutil.copyfile(kaynak, p)
    komut = 'kur ortak '+ad+'0 ONAY'
    with ac(w, p, ad) as (depo, q, s, _):
        yanit = s.komut(komut)
        assert 'KEMGU bölümü hazır'.encode() in yanit, yanit[-200:]
        iz = depo.iz[:]
        assert iz[-1] == -1 and iz.count(-1) >= 4, iz
        son = len(once)//S-1
        assert all(BAS <= l <= r <= SON or 1 <= l <= r <= 33 or son-32 <= l <= r <= son
                   for l, r in depo.araliklar), depo.araliklar
    assert kontrol(p, once)
    sinir(w, p, ad, usb)
    assert kontrol(p, once)
    # NBD sunucusu FUA sunmaz. QEMU'nun dönüştürdüğü çift FLUSH dahil her isteği kes.
    print(ad, 'NBD', iz, flush=True)
    for i, x in enumerate(iz):
        if x != -1:
            continue
        shutil.copyfile(kaynak, p)
        with ac(w, p, ad) as (depo, q, s, _):
            depo.dur = i+1
            s.gonder((komut+'\r').encode())
            assert geldi(depo, s, 30) and depo.iz == iz[:i+1], (i, depo.iz)
            depo.kesildi = True
        yeni = kontrol(p, once)
        assert yeni == (-1 in iz[iz.index(1)+1:i]), (i, yeni)
        with ac(w, p, ad) as (depo, q, s, bas):
            assert (b'KEMGU BAGLI' in bas) == yeni, bas[-500:]
            assert not depo.araliklar
        assert kontrol(p, once) == yeni
        print(ad, i+1, 'yeni' if yeni else 'eski', flush=True)


def kos(w):
    bas = monotonic()
    hazirla(w)
    kaynak = sahne(w)
    usb = kullanici(w)
    for ad in ('nvme', 'sata'):
        red(w, kaynak, ad)
        kur(w, kaynak, ad, usb)
    print('ORTAK KUR OK', round(monotonic()-bas, 2), flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='kur87-') as td:
        kos(Path(td).resolve())
