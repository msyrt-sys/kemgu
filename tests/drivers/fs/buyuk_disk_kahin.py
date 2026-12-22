"""Üç gerçek QEMU depolama aygıtında 64 MiB FAT32 akışı."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from dalga12_fat import Fat
from dalga12_imaj import Parti, gpt, KEMGU
from dalga12_kahin import boot, fsck, wait_for
from fat_yazici import hazirla
from kabuk_gecikme import olc
from surec_imaj import usb_hazirla
from surec_kahin import SurecConsole

BOY = 64 * 1024**2
PARCA = 16 * 1024
DOSYA = 'BUYUK.BIN'
AYGITLAR = (('sata0p1', 'dsata', 1), ('nvme0p1', 'dnvme', 2), ('usb1p1', 'u2', 1))


def buyuk_bolum(yol, yazilabilir=False):
    if yazilabilir:
        n = 96 * 1024**2 // 512
        kaynak = yol.with_suffix('.fat')
        hazirla(kaynak, toplam=n)
        bolum, = gpt(yol, [(kaynak, 0, KEMGU)], bolum_sektor=n)
        kaynak.unlink()
        return bolum
    hazirla(yol, gpt=True, toplam=96 * 1024**2 // 512)
    with yol.open('rb') as disk:
        disk.seek(2 * 512 + 16)
        kimlik, bas, son = struct.unpack('<16sQQ', disk.read(32))
    return Parti(yol, 1, bas, son - bas + 1, kimlik, 2)


def beklenen_ozet(tohum):
    parca = bytearray((i * 31 + i // 251) & 255 for i in range(PARCA))
    ozet = hashlib.sha256()
    for i in range(0, BOY, PARCA):
        struct.pack_into('<QQ', parca, 0, i, tohum)
        ozet.update(parca)
    return ozet.hexdigest()


def komut(c, kip, aygitlar):
    yollar = ' '.join(f'/diskler/{ad}/{DOSYA}' for ad, _, _ in aygitlar)
    ilk = c.ser.stat().st_size
    zamanlar = {}
    bas = time.monotonic()
    c.input(f'calistir /ev/bin/buyuk.elf {kip} {yollar}')

    def sonuc():
        yanit = c.ser.read_bytes()[ilk:]
        simdi = time.monotonic()
        for etiket, sira in re.findall(rb'^BUYUK (AC|HAZIR|YAYIN|TAMAM) ([12])$', yanit, re.M):
            zamanlar.setdefault((etiket, int(sira)), simdi)
        return yanit if yanit.endswith(b'KABUK_HAZIR\n') else None

    yanit = wait_for(c.p, sonuc, seconds=150)
    assert re.search(rb'^\[buyuk\.elf pid=\d+ cikis=0\]$', yanit, re.M), yanit
    beklenen = {
        'sinir': b'BUYUK SINIR OK\n',
        'oku-bozuk': b'BUYUK BOZUK ZINCIR OK\n',
    }.get(kip, b'BUYUK VERI OK\n')
    assert beklenen in yanit, yanit
    c.expected = c.output()
    if kip in ('sinir', 'oku-bozuk'):
        return
    baslik, bitis = (b'YAYIN', b'TAMAM') if kip == 'yaz' else (b'AC', b'HAZIR')
    for sira, (ad, _, _) in enumerate(aygitlar, 1):
        sure = zamanlar[(bitis, sira)] - zamanlar[(baslik, sira)]
        print(f'BÜYÜK DİSK {ad} {kip} 64 MiB {sure:.3f} sn', flush=True)
    if kip == 'yaz' and len(aygitlar) == 2:
        assert zamanlar[(b'HAZIR', 2)] <= zamanlar[(b'YAYIN', 1)], zamanlar
    print(f'BÜYÜK AKIŞ {kip} {len(aygitlar)} aygıt {time.monotonic()-bas:.3f} sn', flush=True)


def sayac(q, alan):
    return {stat['device']: stat['stats'][alan] for stat in q.call('query-blockstats') if 'device' in stat}


def usb_iz_boylari(iz, kip):
    bayrak = '00' if kip == 'yaz' else '80'
    satirlar = iz.read_text(encoding='utf-8')
    boylar = Counter(int(n) for n in re.findall(
        rf'usb_msd_cmd_submit .*flags 0x000000{bayrak}, len 10, data-len (\d+)', satirlar))
    assert sum(boy * adet for boy, adet in boylar.items()) >= BOY, (kip, boylar)
    assert all(0 <= boy <= 65536 for boy in boylar), (kip, boylar)
    print(f'USB BOT {kip} bayt:adet', ' '.join(f'{n}:{boylar[n]}' for n in sorted(boylar)),
          flush=True)


def bozuk_son(part):
    """Dosyanın verisi aynı kalır, fakat son FAT halkası EOC yerine kendini gösterir."""
    veri = part.read()
    fat = Fat(veri)
    ilk, boy, _ = fat.directory(fat.root)[DOSYA]
    assert boy == BOY
    son = ilk
    for _ in range((boy + fat.spc * 512 - 1) // (fat.spc * 512) - 1):
        son = struct.unpack_from('<I', fat.fat, 4 * son)[0] & 0x0fffffff
    eski = struct.unpack_from('<I', fat.fat, 4 * son)[0]
    assert eski & 0x0fffffff >= 0x0ffffff8
    ayr = struct.unpack_from('<H', veri, 14)[0]
    fat_boyu = struct.unpack_from('<I', veri, 36)[0]
    return [(512 * (part.start + ayr + i * fat_boyu) + 4 * son, eski, son) for i in range(2)]


def fat_girdileri(part, degisiklikler, yeni):
    with part.disk.open('r+b') as f:
        for konum, eski, son in degisiklikler:
            f.seek(konum)
            f.write(struct.pack('<I', son if yeni else eski))


def profil_bitis(c, dosya):
    c.run('profil durdur')
    rapor = []
    c.run('profil oku', rapor.append)
    dosya.write_bytes(rapor[0])


def kabuk_kopyala(c, w, beklenen_hata=None):
    kopya = 'cp /diskler/usb1p1/BUYUK.BIN /diskler/sata0p1/KOPYA.BIN'
    _, kaynak, _ = kopya.split()
    # Bu kipte NVMe yabancı, SATA ise ayrılmış KEMGU bölümüdür.
    c.run(kopya.replace('sata0p1', 'nvme0p1'), b'HATA bolum salt okunur\n')
    c.run('bagla --yazilabilir sata0p1')
    c.run(f'cp {kaynak} {kaynak}', b'HATA kaynak ve hedef ayni\n')
    bos = c.bos_cerceve()
    c.run('profil baslat')
    ms = olc(c, kopya, beklenen_hata or b'')
    assert c.bos_cerceve() == bos, 'cp çerçeveleri geri verilmedi'
    profil_bitis(c, w/'fat-cp.seri')
    print(f'FAT32 KABUK cp 64 MiB {ms:.1f} ms', flush=True)
    c.run('sync')


def kos(w, yalniz_usb=False, zincir_kapisi=False, profil=False, cp=False, cp_hata=False):
    usb = usb_hazirla(w, {'buyuk.elf': (w/'buyuk.elf').read_bytes()})
    sata = buyuk_bolum(w/'B16-sata.img', not yalniz_usb or cp or cp_hata)
    nvme = buyuk_bolum(w/'B16-nvme.img', not yalniz_usb)
    usb2 = buyuk_bolum(w/'B16-usb.img')
    aygitlar = AYGITLAR[2:] if yalniz_usb else AYGITLAR
    esp_ozet = hashlib.sha256(usb[0].read()).digest()
    for kip in ('yaz', 'oku'):
        ag = ('-nic', 'none')
        iz = w / f'usb-bot-{kip}.log'
        if yalniz_usb:
            ag += ('-trace', f'enable=usb_msd_cmd_submit,file={iz}')
        with boot(w, usb[0], nvme, sata, usb2=usb2, ram='384M', ag_aygitlari=ag) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            if kip == 'yaz':
                for ad, _, _ in aygitlar:
                    c.run(f'bagla --yazilabilir {ad}')
            alan = 'wr_bytes' if kip == 'yaz' else 'rd_bytes'
            once = sayac(q, alan)
            bos = c.bos_cerceve()
            if not yalniz_usb:
                komut(c, kip, AYGITLAR[:2])
                assert c.bos_cerceve() == bos, (kip, 'iki akışın çerçeveleri')
            if profil and kip == 'oku':
                c.run('profil baslat')
            komut(c, kip, AYGITLAR[2:])
            assert c.bos_cerceve() == bos, (kip, 'USB akışının çerçeveleri')
            sonra = sayac(q, alan)
            for ad, aygit, _ in aygitlar:
                assert sonra[aygit] - once[aygit] >= BOY, (ad, alan, once, sonra)
            if kip == 'yaz':
                komut(c, 'sinir', AYGITLAR[2:])
                c.run('sync')
            elif profil:
                profil_bitis(c, w/'fat-oku.seri')
            if kip == 'oku' and (cp or cp_hata):
                kabuk_kopyala(c, w, b'HATA dosya siniri\n' if cp_hata else None)
            c.shutdown()
        if yalniz_usb:
            usb_iz_boylari(iz, kip)
        if kip == 'yaz' and zincir_kapisi:
            yamalar = bozuk_son(usb2)
            fat_girdileri(usb2, yamalar, True)
            try:
                with boot(w, usb[0], nvme, sata, usb2=usb2, ram='384M',
                          ag_aygitlari=('-nic', 'none')) as (q, p, seri):
                    c = SurecConsole(w, q, p, seri)
                    komut(c, 'oku-bozuk', AYGITLAR[2:])
                    c.shutdown()
                print('BÜYÜK DİSK dosya sonundaki döngü reddedildi', flush=True)
            finally:
                fat_girdileri(usb2, yamalar, False)
    bolumler = (usb2,) if yalniz_usb else (sata, nvme, usb2)
    for part, (ad, _, tohum) in zip(bolumler, aygitlar):
        fat = Fat(part.read())
        icerik = fat.get('/'+DOSYA)
        ozet = hashlib.sha256(icerik).hexdigest()
        assert len(icerik) == BOY and ozet == beklenen_ozet(tohum), (ad, len(icerik), ozet)
        fat.verify_info()
        fsck(w, part, f'buyuk-{ad}')
        print(f'BÜYÜK DİSK SHA-256 {ad} {ozet}', flush=True)
    if cp:
        hedef = Fat(sata.read())
        kopya = hedef.get('/KOPYA.BIN')
        assert len(kopya) == BOY and hashlib.sha256(kopya).hexdigest() == beklenen_ozet(1)
        hedef.verify_info()
        fsck(w, sata, 'buyuk-cp')
    assert hashlib.sha256(usb[0].read()).digest() == esp_ozet


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    parser.add_argument('--yalniz-usb', action='store_true')
    parser.add_argument('--zincir-kapisi', action='store_true')
    parser.add_argument('--profil', action='store_true')
    tur = parser.add_mutually_exclusive_group()
    tur.add_argument('--cp-kapisi', action='store_true')
    tur.add_argument('--cp-taban', action='store_true')
    sec = parser.parse_args()
    if (sec.cp_kapisi or sec.cp_taban) and not sec.yalniz_usb:
        parser.error('cp ölçümü ayrı USB kaynağı ve SATA hedefi gerektirir')
    kos(sec.dizin.resolve(), sec.yalniz_usb, sec.zincir_kapisi, sec.profil, sec.cp_kapisi, sec.cp_taban)
