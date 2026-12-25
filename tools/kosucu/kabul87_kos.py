"""Bir dakika bir tur. İlk saat ısınma, sonraki turlar kaynak eğimi için."""
import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import secrets
import sys
from time import monotonic, sleep, time

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK/'tools/yuk'), str(KOK/'tools/g6')]
from kabul_egilim import karar, sureklilik
from kabul_turu import komut, ornek, yuk
from masaustu_oyna import baglan


def kos(s, f, dakika, ssh, https, es=nullcontext, kaynak=None, *, masa=False):
    kimlik = 'k87'+secrets.token_hex(6)
    komut(s, 'yaz /ram/'+kimlik+' '+kimlik)
    bas = monotonic()
    kayit = []
    for tur in range(1, dakika+1):
        if masa:
            from masaustu_oyna import oyna
            oyna(s)
        else:
            yuk(s, tur, kimlik, ssh, https, es)
        son = bas+tur*60
        # Konuk dayanim sayacının bir saniyelik örneğini her dakika aynı evrede al.
        if monotonic() >= son:
            raise TimeoutError(f'{tur}. tur dakika sınırını geçti')
        sleep(max(0, son-1-monotonic()))
        satir = ornek(s, kimlik, tur)
        if kaynak:
            kaynak(satir)
        sleep(max(0, son-monotonic()))
        satir.update(gecen_sn=round(monotonic()-bas, 3), zaman=time())
        sureklilik(kayit[-1] if kayit else None, satir)
        kayit.append(satir)
        print(json.dumps(satir, ensure_ascii=False), file=f, flush=True)
        os.fsync(f.fileno())
        print('Örnek', tur, satir, flush=True)
    komut(s, 'sil /ram/'+kimlik)
    return karar(kayit, dakika)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dakika', type=int, default=1440)
    p.add_argument('--seri', help='Etkin masaüstünün seri konsolu. Verilmezse QEMU')
    p.add_argument('--ssh', help='Oturum açan konuk komutu')
    p.add_argument('--indir', help='HTTPS ile /ram/indir87.bin dosyasını alan konuk komutu')
    p.add_argument('--dizin', type=Path, default=Path('build/kabul87'))
    a = p.parse_args()
    if a.dakika < 1 or (a.seri and not (a.ssh and a.indir)):
        p.error('Pozitif dakika ve seri kipte iki konuk komutu gerekli')
    a.dizin.mkdir(parents=True, exist_ok=True)
    kayit = a.dizin/(secrets.token_hex(8)+'.jsonl')
    print('BAŞTAN başlıyor, önceki kayıtlar korunuyor', kayit, flush=True)
    try:
        with kayit.open('x', encoding='utf-8') as f:
            if a.seri:
                with kayit.with_suffix('.seri').open('x', encoding='utf-8') as log, baglan(a.seri, log) as s:
                    sonuc = kos(s, f, a.dakika, a.ssh, a.indir)
            else:
                from kabul87 import qemu
                with qemu() as (s, es, kaynak):
                    sonuc = kos(s, f, a.dakika,
                                'baslat /diskler/usb0p2/bin/ssh.elf -i /diskler/usb0p2/veri/client deney@10.0.2.100:2222 cikti',
                                'baslat /diskler/usb0p2/bin/indir.elf https://dalga39.test/olcum /ram/indir87.bin',
                                es, kaynak)
    except Exception:
        print('KIRMIZI koşu tamamlanmadı', kayit, file=sys.stderr)
        raise
    print(json.dumps(sonuc, ensure_ascii=False))
    return int(sonuc['durum'] == 'KIRMIZI')


if __name__ == '__main__':
    sys.exit(main())
