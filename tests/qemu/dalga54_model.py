"""SMBIOS ile tanınan ilk açılışı, konukta komut vermeden ESP'den denetle."""
from pathlib import Path
import subprocess
import sys

from acilis_kaydi import icerik
from ag_iki_konuk import hazir
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Console, boot
from fat_yazici import seyrek_yaz
from surec_imaj import imajlar
from tani_esp import tani_esp


G6 = 'HP EliteDesk 800 G6 Desktop Mini'
M900 = 'Lenovo ThinkCentre M900 Tiny (10FL)'


def tani_disk(w, ayar=None, **ek):
    usb, nvme, sata = imajlar(w, {}, **ek)
    ham = w / 'tani.fat'
    seyrek_yaz(ham, tani_esp(usb[0].read(), ayar=ayar))
    usb = gpt(w / 'tani.img', [(ham, 0, ESP), (usb[1].disk, usb[1].start, DATA)])
    return usb, nvme, sata


def denetle(usb, model, eksik):
    fat = Fat(usb[0].read())
    rapor = icerik(fat, 'efi/kemgu/donanim.txt')
    assert rapor == icerik(Fat(usb[1].read()), 'donanim.txt')
    satirlar = rapor.decode().splitlines()
    assert [s[7:] for s in satirlar if s.startswith('MAKINE ')] == ([model] if model else [])
    assert [s[6:] for s in satirlar if s.startswith('EKSIK ')] == eksik
    ozet = subprocess.check_output([sys.executable, 'tools/donanim/rapor_oku.py', usb[0].disk],
                                   encoding='utf-8')
    riskler = [s[5:] for s in satirlar if s.startswith("RİSK ")]
    assert len(riskler) == 4 and riskler[-1] == "Ekran UEFI GOP", riskler
    assert riskler[1] == "USB xHCI" and ozet.count("İlk açılış için risk özeti") == 1
    for satir in riskler:
        assert "  " + satir.replace(" ", " — ", 1) in ozet.splitlines()
    assert ('Makine ' in ozet) == bool(model), ozet
    if model:
        assert 'Makine ' + model in ozet and 'Beklenip bulunamayan aygıtlar ' + ', '.join(eksik) in ozet, ozet
    else:
        assert 'Beklenip bulunamayan' not in ozet
    print('DALGA54 ESP', model or 'bilinmeyen', eksik, flush=True)
    return satirlar


if __name__ == '__main__':
    for firma, urun, model in [('HP', G6 + ' PC', G6), ('LENOVO', '10FL0001US', M900), ('QEMU', G6 + ' PC', None)]:
        w = hazir(Path(sys.argv[1]).resolve(), firma)
        usb, nvme, sata = tani_disk(w)
        aygit = ('-nic', 'none', '-smbios', f'type=1,manufacturer={firma},product={urun}')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=aygit, nvme_takili=False) as (q, p, ser):
            Console(w, q, p, ser).shutdown()
        eksik = ['HDA', 'I219-LM'] if model else []
        if model == G6:
            eksik.append('NVMe')
        denetle(usb, model, eksik)
