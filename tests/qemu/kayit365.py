"""Kayıt, çöp ve taşıma: dolu disk, büyük dosya, iki pencerede aynı belge.

duzenle ile masaüstünün kendi işlevleri ekransız bir ELF'te koşar. Sonuç,
konuk kapandıktan sonra diskin kendisinden okunur.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import re
import struct
import subprocess
import sys

from ag104 import CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, derle, imajlar, kabuk_ac, seri_komut
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from surec_imaj import dosyali_fat

IMAJ = Path(os.environ.get('KAYIT365_IMAJ', 'build/kem_os.img')).resolve()
KAYNAK = Path(os.environ.get('KAYIT365_KAYNAK', 'test/kullanici'))
HAZIR = b'KABUK_HAZIR\n'
MiB = 1024**2


def doku(n, tohum):
    satir = f'{tohum} satir '.encode().ljust(63, b'z') + b'\n'
    return (satir * (n // 64 + 1))[:n]


BUYUK, DEV = doku(100_000, 'buyuk'), doku(MiB + MiB // 2, 'dev')
# Küme 512 bayt: bir bayt eklenince yeni küme gerekir.
TAM = doku(40_960, 'tam')
# M14: masaüstü betiği yapamadığı satırı düz metin saymaz. Sondaki betik geçerli kalır.
BETIK = {
    'YON.KS': b'echo once\necho merhaba > /ev/veri/CIKTI.TXT\n', 'ZIN.KS': b'echo a ; yaz /ev/veri/CIKTI.TXT b\n',
    'IKA.KS': b'echo "$(pwd)"\n', 'BEL.KS': b'cat <<SON\nveri\nSON\n', 'ARK.KS': b'echo a &\n', 'TIR.KS': b'echo "a\n',
    'DUZ.KS': ('echo "a > b ; c" \'$1\' "$1"  son\niçin f içinde "a b" c { echo $f }\n'
               'yaz /ev/veri/DUZ.TXT "x  y"\nkosul "$YOK" = ""\n').encode()}
# Tablo: 2. sütun sayı, 1. sütun Türkçe ad. L.CSV geçersiz UTF-8 taşır.
TABLO = {
    'S.CSV': 'ad,puan\nZeki,10\nirem,3000000000\nÇınar,-1\nIşık,-5\nCem,\nAli,9\nçınar,2.5\n'.encode(),
    'H.CSV': b'x,y\n2000000000,=A2+A2\n-1,=A2\n', 'L.CSV': b'ad,x\nA\xfeB,=B3\nc,1\n', 'G.CSV': 'Ürün,2026\na,1\nb,2\n'.encode(),
    'GEC.TXT': b'1 = 1\n'*10922}
TABLO_KOMUT = ['baslat tab365 /ev/veri/S.CSV --sirala 2', 'baslat tab365 /ev/veri/S.CSV --sirala 1',
               'baslat tab365 /ev/veri/H.CSV --hesapla --toplam 2', 'baslat tab365 konum /ev/veri/H.CSV',
               'baslat tab365 /ev/veri/L.CSV --kaydet /ev/veri/L2.CSV', 'baslat tab365 konum /ev/veri/G.CSV',
               'kopyala /ev/veri/GEC.TXT /ev/.hesap-gecmis', 'baslat hesap 1+1 ; echo $?', 'baslat hesap 1/0 ; echo $?']
DOSYA = {'BUYUK.TXT': BUYUK, 'DEV.TXT': DEV, 'ORTA.TXT': doku(200_000, 'orta'),
         'IKI.TXT': b'ilk\n', 'EZ.TXT': b'ilk\n', 'KUCUK.TXT': b'k\n', 'SIL.TXT': b'silinecek\n', **BETIK, **TABLO, 'VAR.TXT': b'var\n'}


GIZLI = ('gizli', 'gizli2')
EXT = {'DEV.BIN': DEV, 'gizli': doku(3000, 'gizli'), 'gizli2': doku(3000, 'gizli'), 'a.txt': b'eski\n', 'b.txt': b'kullanici\n',
       'dizin/ic.txt': b'ic\n', 'duz.txt': doku(100_000, 'duz'), 'bos.txt': b'silinecek\n', 'belge.txt': doku(100_000, 'belge'),
       # T4: küçük; T5: 64 KiB üstü; sonuncusunda hedef yok.
       'y1/yer': b'/mnt/e/b.txt', 'y1/veri': b'eski\n', 'y2/yer': b'/mnt/e/b2.txt', 'y2/veri': BUYUK, 'b2.txt': b'yeni\n',
       'y3/yer': b'/mnt/e/geldi.txt', 'y3/veri': BUYUK}


def elfler(w, d, arm):
    sonuc = {}
    for ad, kaynak, ek in (('duz365', 'duzenle', 'duzenle'), ('masa365', 'masaustu', 'masa'), ('tab365', 'tablo', 'tablo'),
                           ('hesap', 'hesap', '')):
        temel = (KAYNAK / f'{kaynak}.kem').read_text(encoding='utf-8')
        if ek == 'tablo':
            temel = temel.replace('\nişlev kullanici_main(', '\nişlev tablo_ana(')
        elif ek:
            temel = temel.split('\nişlev kullanici_main(')[0] + '\n'
        if ad == 'masa365':
            once = 'sis_terminal_olay(is,1)'
            assert temel.count(once) == 1
            temel = temel.replace(once, 'm365_olay(is)')
        # Derleyici sürücüsü masaüstünün eklerini dosya adından seçer.
        p = w / ad / f'{kaynak}.kem'
        p.parent.mkdir()
        ekle = Path(f'tests/qemu/kayit365_{ek}.kem.in').read_text(encoding='utf-8') if ek else ''
        p.write_text(temel + ekle, encoding='utf-8')
        derle(d, p, p.with_suffix('.elf'), arm=arm)
        sonuc[ad + '.elf'] = p.with_suffix('.elf').read_bytes()
    derle(d, Path('tests/qemu/kayit365_imlec.kem'), w / 'imlec.elf', arm=arm)
    sonuc['imlec.elf'] = (w / 'imlec.elf').read_bytes()
    return sonuc


def doldur(part):
    """Bölümde boş küme bırakma. FSInfo sayacı da sıfır olur."""
    with part.disk.open('r+b') as f:
        bas = part.start * 512
        f.seek(bas)
        b = f.read(512)
        ayr, fs, toplam = struct.unpack_from('<H', b, 14)[0], *struct.unpack_from('<I', b, 36), *struct.unpack_from('<I', b, 32)
        son = (toplam - ayr - 2*fs) // b[13] + 2
        f.seek(bas + ayr*512)
        fat = bytearray(f.read(fs*512))
        dolan = 0
        for i in range(2, son):
            if not any(fat[i*4:i*4+4]):
                struct.pack_into('<I', fat, i*4, 0x0FFFFFFF)
                dolan += 1
        assert dolan
        for k in (0, fs):
            f.seek(bas + (ayr+k)*512)
            f.write(fat)
        bilgi, = struct.unpack_from('<H', b, 48)
        f.seek(bas + bilgi*512 + 488)
        f.write(struct.pack('<I', 0))


def ext2(w):
    """İki ext2 bölümü. Çöp yuvalarında `yer` geri alınacak yolu, `veri` içeriği tutar."""
    sonuc = []
    for ad, dosyalar in (('e', EXT), ('f', {})):
        kok = w / f'ext-{ad}'
        for yol, b in dosyalar.items():
            (kok / yol).parent.mkdir(parents=True, exist_ok=True)
            (kok / yol).write_bytes(b)
        kok.mkdir(exist_ok=True)
        e = w / f'ext-{ad}.img'
        with e.open('wb') as f:
            f.truncate(64 * MiB)
        subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', kok, e], check=True)
        for yol in GIZLI if dosyalar else ():
            for alan, deger in (('mode', '0100600'), ('uid', '1000'), ('gid', '1000')):
                subprocess.run(['debugfs', '-w', '-R', f'sif /{yol} {alan} {deger}', e], check=True, capture_output=True)
        sonuc.append(e)
    return sonuc


class Ext:
    """Kapanan diskteki ext2 bölümünü debugfs ile okur."""
    def __init__(self, yol, part):
        self.yol = yol
        yol.write_bytes(part.read())
        denetim = subprocess.run(['e2fsck', '-fn', yol], capture_output=True, text=True)
        assert denetim.returncode == 0, denetim.stdout

    def _kos(self, komut):
        return subprocess.run(['debugfs', '-R', komut, self.yol], capture_output=True).stdout

    def nitelik(self, ad):
        b = self._kos(f'stat /{ad}').decode()
        m = re.search(r'Inode: (\d+).*?Mode:\s+(\d+).*?User:\s+(\d+)\s+Group:\s+(\d+)', b, re.S)
        return m and (int(m[1]), m[2], int(m[3]), int(m[4]))

    def get(self, ad):
        return self._kos(f'cat /{ad}') if self.nitelik(ad) else None


def kos(w, programlar, arm, dolu):
    """Komutları koşar, (komut, çıktı) listesi ile kapanıştan sonraki veri bölümünü döndürür."""
    w.mkdir(exist_ok=True)
    dosya = {'TAM.TXT': TAM} if dolu else DOSYA
    satirlar = dolu_komut if dolu else komutlar(arm)
    exts = [] if dolu else [(e, 0, DATA) for e in ext2(w)]
    sonuc = []
    if arm:
        esp, veri, disk = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
        dosyali_fat(esp, {})
        dosyali_fat(veri, {'bin': programlar, 'veri': dosya})
        _, bolum, *ext = gpt(disk, [(esp, 0, ESP), (veri, 0, DATA), *exts])
        if dolu:
            doldur(bolum)
        with kabuk_ac(w / 'vm', IMAJ, not dolu, disk=disk) as (s, q, _):
            for k in satirlar:
                sonuc.append((k, s.komut(k, sure=90).decode()))
            s.komut('sync')
            q.call('stop')
            return sonuc, Fat(bolum.read()), [Ext(w / f'son{i}.img', e) for i, e in enumerate(ext)]
    usb, nvme, sata = imajlar(w, programlar, dosyalar=dosya)
    ext = gpt(w / 'ext.img', exts) if exts else []

    if dolu:
        doldur(usb[1])
    with boot(w, usb[0], nvme, sata, ext[0] if ext else None, klavye='ps2', seri_stdio=True, ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        SurecConsole(w, q, p, ser)   # istemi bekler
        with ser.open('rb') as f:
            f.seek(0, 2)
            s = SeriAkis(p, f)
            for k in satirlar:
                b = seri_komut(s, k)
                assert b.startswith(b'\n') and b.endswith(HAZIR), (k, b)
                # x86 her ELF'in sonuna ad, PID ve kod satırı koyar.
                sonuc.append((k, '\n'.join(x for x in b[1:-len(HAZIR)].decode().split('\n') if not x.startswith('['))))
            seri_komut(s, 'sync')
        q.call('stop')
        veri = Fat(usb[1].read())
        son = [Ext(w / f'son{i}.img', e) for i, e in enumerate(ext)]
        q.call('quit')
        assert p.wait(timeout=10) == 0
        return sonuc, veri, son


V = '/ev/veri/'
BETIK_KOMUT = [f'baslat masa365 betik {V}{ad}' for ad in list(BETIK)[:6]] + [f'baslat masa365 betik {V}DUZ.KS "bir iki"']
M = 'baslat masa365'
EXT_KOMUT = [f'{M} tasi /mnt/e/DEV.BIN /mnt/e/yeni.bin', 'tasi /mnt/e/gizli /mnt/e/ad', 'tasi /mnt/e/dizin /mnt/e/dizin2',
             'tasi /mnt/e/gizli2 /mnt/f/gizli2', 'kopyala /mnt/e/a.txt /mnt/e/b.txt', f'{M} kop /mnt/e/a.txt /mnt/e/b.txt',
             'tasi /mnt/e/a.txt /mnt/e/b.txt', f'{M} geri /mnt/e/y1', f'{M} geri /mnt/e/y2', f'{M} geri /mnt/e/y3',
             'kopyala /mnt/e/a.txt /mnt/e/c.txt',
             'baslat duz365 /mnt/e/duz.txt', 'baslat duz365 /mnt/e/bos.txt bos', f'baslat duz365 {V}SIL.TXT bos',
             'baslat duz365 /mnt/e/olustu.txt', f'{M} belge /mnt/e/belge.txt']
dolu_komut = [f'baslat duz365 {V}TAM.TXT', f'baslat masa365 belge {V}TAM.TXT']
ILK = f'baslat duz365 {V}ORTA.TXT'


def komutlar(arm):
    xs = [
        ILK,
        f'baslat masa365 cop {V}BUYUK.TXT /ev/cop.txt', f'baslat masa365 tasi /ev/cop.txt {V}yeni.txt',
        f'tasi {V}yeni.txt {V}son.txt', f'kopyala {V}son.txt {V}kopya.txt',
        f'kopyala {V}son.txt {V}VAR.TXT', f'baslat masa365 tasi {V}son.txt {V}VAR.TXT',
        f'baslat masa365 cop {V}KUCUK.TXT /ev/k.txt',
        f'baslat masa365 iki {V}IKI.TXT', f'baslat masa365 ez {V}EZ.TXT',
        f'baslat masa365 belge {V}kopya.txt', f'baslat masa365 belge {V}DEV.TXT',
    ]
    ayg = 'virtio0p' if arm else 'usb1p'
    ilk = 3 if arm else 1
    return xs + [f'bagla ext2-rw {ayg}{ilk} /mnt/e', f'bagla ext2-rw {ayg}{ilk+1} /mnt/f'] + EXT_KOMUT + BETIK_KOMUT + TABLO_KOMUT + ['baslat imlec', f'{M} not x']


def denetle(arm, sonuc, veri, ext, tam_sonuc, tam_veri, _):
    """Her madde ayrı ad taşır. Dönen küme düşen maddelerdir."""
    c = dict(sonuc)
    dusen = set()

    def bak(ad, kosul, *kanit):
        if not kosul:
            dusen.add(ad)
            print('DUSTU', 'ARM64' if arm else 'x86_64', ad, *(repr(x)[:300] for x in kanit), flush=True)

    def oku(yol):
        try:
            return veri.get(yol)
        except KeyError:
            return None

    def var(yol):
        return oku(yol) is not None

    d = dict(tam_sonuc)
    bak('M16', d[dolu_komut[0]] == 'KAYIT -28\n' and tam_veri.get('/VERI/TAM.TXT') == TAM, d[dolu_komut[0]],
        len(tam_veri.get('/VERI/TAM.TXT')))
    bak('M16-masa', 'Yer açıp' in d[dolu_komut[1]], d[dolu_komut[1]])
    bak('M17', c[ILK] == 'KAYIT 0\n' and oku('/VERI/ORTA.TXT') == b'X' + DOSYA['ORTA.TXT'], c[ILK])
    k = komutlar(arm)
    bak('M8-cop', c[k[1]] == '0\n', c[k[1]])
    bak('M8-tasi', c[k[2]] == '0\n' and c[k[3]] == '' and not var('/VERI/BUYUK.TXT') and not var('/VERI/yeni.txt')
        and oku('/VERI/son.txt') == BUYUK, c[k[2]], c[k[3]])
    bak('M8-var', c[k[5]] == 'HATA var\n' and c[k[6]] == '-17\n' and oku('/VERI/VAR.TXT') == b'var\n', c[k[5]], c[k[6]])
    bak('M8-kucuk', c[k[7]] == '0\n' and oku('/k.txt') == b'k\n' and not var('/VERI/KUCUK.TXT'), c[k[7]])
    uyari = 'Dosya dışarıda değişti. Ctrl+S ezer\n'
    bak('M9-uyar', c[k[8]] == 'Kaydedildi\nKaydedildi\n' + uyari and oku('/VERI/IKI.TXT') == b'bir iki ilk\n',
        c[k[8]], oku('/VERI/IKI.TXT'))
    bak('M9-ez', c[k[9]] == 'Kaydedildi\nKaydedildi\n' + uyari + 'Kaydedildi\n' and oku('/VERI/EZ.TXT') == b'b ilk\n',
        c[k[9]], oku('/VERI/EZ.TXT'))
    bak('M7-alt', c[k[10]] == 'boy 100001\nKaydedildi\n' and oku('/VERI/kopya.txt') == b'X' + BUYUK, c[k[10]])
    if arm:
        # Çekirdek 1 MiB üstünü yazamaz: değişiklik baştan alınmaz, dosya aynı kalır.
        bak('M7', c[k[11]].startswith(f'boy {len(DEV)}\n') and oku('/VERI/DEV.TXT') == DEV, c[k[11]])
    else:
        bak('M7', c[k[11]] == f'boy {len(DEV)+1}\nKaydedildi\n' and oku('/VERI/DEV.TXT') == b'X' + DEV, c[k[11]])
    e, f = ext
    bagla = [v for k, v in sonuc if k.startswith('bagla ')]
    bak('ext2-bag', not any(bagla), bagla)
    x = [c[a] for a in EXT_KOMUT]
    bak('M8-ext2', x[0] == '0\n' and e.get('yeni.bin') == DEV and e.get('DEV.BIN') is None, x[0])
    bak('V1-kip', x[1] == '' and (e.nitelik('ad') or ())[1:] == ('0600', 1000, 1000) and e.nitelik('gizli') is None,
        x[1], e.nitelik('ad'))
    bak('V1-dizin', x[2] == '' and e.get('dizin2/ic.txt') == b'ic\n' and e.nitelik('dizin') is None, x[2])
    bak('V1-bag', x[3] == '' and f.get('gizli2') == EXT['gizli2'] and f.nitelik('gizli2')[1:] == ('0600', 1000, 1000)
        and e.nitelik('gizli2') is None, x[3], f.nitelik('gizli2'))
    bak('T9', x[4] == 'HATA var\n' and x[5] == '-17\n' and x[6] == 'HATA var\n' and e.get('a.txt') == b'eski\n', *x[4:7])
    bak('T4', x[7] == '-17\n' and e.get('b.txt') == b'kullanici\n' and e.get('y1/veri') == b'eski\n', x[7], e.get('b.txt'))
    bak('T5', x[8] == '-17\n' and e.get('b2.txt') == b'yeni\n' and e.get('y2/veri') == BUYUK, x[8], e.get('b2.txt'))
    bak('T5-bos', x[9] == '0\n' and e.get('geldi.txt') == BUYUK and e.nitelik('y3') is None, x[9])
    bak('T9-bos', x[10] == '' and e.get('c.txt') == b'eski\n', x[10])
    bak('M16-ext2', x[11] == 'KAYIT 0\n' and e.get('duz.txt') == b'X' + EXT['duz.txt'] and x[14] == 'KAYIT 0\n'
        and e.get('olustu.txt') == b'X', x[11], x[14])
    bak('M16-bos', x[12] == 'BOS 0\n' and e.get('bos.txt') == b'' and x[13] == 'BOS 0\n' and oku('/VERI/SIL.TXT') == b'',
        x[12], x[13])
    bak('M7-ext2', x[15] == 'boy 100001\nKaydedildi\n' and e.get('belge.txt') == b'X' + EXT['belge.txt'], x[15])
    for k, satir in zip(BETIK_KOMUT, (2, 1, 1, 1, 1, 1)):
        bak('M14', c[k] == f'Satır {satir}: zincir, boru, yönlendirme veya tırnak burada çalışmaz\n2\n', k, c[k])
    bak('M14', oku('/VERI/CIKTI.TXT') is None, 'dosya')
    bak('M14-duz', c[BETIK_KOMUT[-1]] == 'a > b ; c $1 bir iki son\na b\nc\n0\n' and oku('/VERI/DUZ.TXT') == b'x  y',
        c[BETIK_KOMUT[-1]], oku('/VERI/DUZ.TXT'))
    t = [c[a] for a in TABLO_KOMUT]

    def sutun(b, i):
        return [a.split('|')[i].strip() for a in b.splitlines()[1:]]
    bak('T1', sutun(t[0], 1) == ['-5', '-1', '2.5', '9', '10', '3000000000', ''], t[0])
    bak('T1-harf', sutun(t[1], 0) == ['Ali', 'Cem', 'Çınar', 'çınar', 'Işık', 'irem', 'Zeki'], t[1])
    bak('T2', t[2].endswith('TOPLAM 2 6000000000.000\n') and t[3] == '40 120 200\n', t[2], t[3])
    bak('T3', oku('/VERI/L2.CSV') == b'ad,x\nA\xfeB,=B3\nc,1', t[4], oku('/VERI/L2.CSV'))
    bak('T8', t[5] == '120 40 200\n', t[5])
    g = oku('/.hesap-gecmis') or b''
    bak('T7', t[7] == '2\n0\n' and 30000 < len(g) <= 65536 and g.startswith(b'1 = 1\n') and g.endswith(b'1 = 1\n1+1 = 2\n'),
        t[6], t[7], len(g), g[-30:])
    bak('T6', c[f'{M} not x'] == '0\n260 1 Not en çok 255 bayt olabilir\n0 0 Not kaydedildi\n0 0 Boş not kaydedilmedi\n250\n', c[f'{M} not x'])
    bak('V3', c['baslat imlec'] == '16,16,16,0,\n', c['baslat imlec'])
    bak('hesap-hata', t[8].startswith('HATA ') and t[8].endswith('\n2\n'), t[8])
    return dusen


def main(derleyici, hedefler):
    dusen = {}
    with TemporaryDirectory(dir='build', prefix='k365-') as td:
        kok = Path(td).resolve()
        for arm in hedefler:
            w = kok / ('a' if arm else 'x')
            w.mkdir()
            if not arm:
                cekirdek_derle(w, derleyici, CEKIRDEK)
            programlar = elfler(w, derleyici, arm)
            tam = kos(w / 'dolu' if arm else w, programlar, arm, True)
            bol = kos(w / 'bol' if arm else w, programlar, arm, False)
            dusen[arm] = denetle(arm, *bol, *tam)
    return dusen


if __name__ == '__main__':
    hedef = sys.argv[2:] or ['arm', 'x86']
    dusen = main(sys.argv[1], [h == 'arm' for h in hedef])
    for arm, xs in dusen.items():
        print('ARM64' if arm else 'x86_64', 'düşen:', sorted(xs) or 'yok', flush=True)
    assert not any(dusen.values())
