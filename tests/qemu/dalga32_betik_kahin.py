"""10.000 satırlık gerçek kabuk döngüsünü zamanla ve RIP profilini çöz."""

from collections import Counter
import os
from pathlib import Path
import re
from statistics import median
import sys

from bekle import bekle
from dalga12_kahin import boot
from surec_imaj import imajlar


SATIRLAR=10_000
BETIK=(b'icin D icinde bir iki {\n'+b'ayarla B=$D\n'*(SATIRLAR-3)+b'}\necho D32-BETIK:$D:$B\n')
DOSYALAR={'dongu32.ks':BETIK,
          'bozuk32.ks':b'iken ayarla B=yanlis\n'+b'ayarla B=$D\n'*(SATIRLAR-1)}
assert all(b.count(b'\n')==SATIRLAR for b in DOSYALAR.values())


def uzun_betik_kos(c,*,ornek=0):
    c.run('ayarla S=bir; ayarla S=iki')
    c.run('echo $S',b'iki\n')
    c.run('calistir -e bozuk32.ks',b'HATA betik satir 1: betik son eksik\n')
    c.run('echo $B',b'\n')
    komut='zaman calistir -e dongu32.ks'
    if ornek:
        komut=f'profil baslat; {komut}; profil durdur; profil oku'
    c.input(komut)

    def tamamlandi():
        ham=c.output()[len(c.expected):]
        return ham if ham.endswith(b'KABUK_HAZIR\n') else None

    ham=bekle('10.000 satırlık betik',tamamlandi,sure=60,surec=c.p)
    desen=rb'D32-BETIK:iki:iki\nZAMAN GERCEK_US (\d+) KULLANICI_US 0\n'
    if ornek:
        desen+=rb'PROFIL \d+\n(?:PROFIL_PC \d+\n)+'
    m=re.fullmatch(desen+rb'KABUK_HAZIR\n',ham)
    assert m, ham[:1200]
    c.expected+=ham
    us=int(m[1])
    assert us>0
    if not ornek:
        print(f'BETIK32 OK {SATIRLAR} satır, {us} µs',flush=True)
        return us,Counter()
    from kapi.profil_rapor import rapor_oku, say

    adresler=rapor_oku(ham)
    profil=say(c.w/'k.elf',adresler)
    (c.w/f'profil-betik-{ornek}.seri').write_bytes(ham)
    print(f'BETIK32 ÖLÇÜM {ornek}: {us} µs, {len(adresler)} örnek',flush=True)
    return us,profil


def kos(w):
    from boru_kahin import BoruConsole

    kip=os.environ.get('DALGA32_BETIK_KIP','olcum')
    assert kip in ('eski','olcum')
    tekrar=1 if kip=='eski' else int(os.environ.get('DALGA32_BETIK_TEKRAR','3'))
    assert tekrar>0
    sureler=[]
    profil=Counter()
    for tur in range(1,tekrar+1):
        usb,nvme,sata=imajlar(w,DOSYALAR)
        with boot(w,usb[0],nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,seri):
            c=BoruConsole(w,q,p,seri)
            c.run('cd /diskler/usb0p2/bin')
            if kip=='eski':
                c.run('calistir -e dongu32.ks',b'HATA dosya siniri\n')
                c.run('echo $?',b'1\n')
                print('BETIK32 ESKI sınır 10.000 satırı reddetti',flush=True)
            else:
                us,sayim=uzun_betik_kos(c,ornek=tur)
                sureler.append(us)
                profil.update(sayim)
            c.shutdown()
    if kip=='olcum':
        print(f'BETIK32 MEDYAN {median(sureler)} µs',flush=True)
        for ad,adet in profil.most_common(12):
            print(f'BETIK32 PROFIL {adet}\t{adet/profil.total():.1%}\t{ad}',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
