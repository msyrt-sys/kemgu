"""Önyükleme seviyesini ve CNTV tık hızını konuk sayacıyla doğrular."""
import argparse
import os
from pathlib import Path
import re
import sys
from time import monotonic

from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from smp_kahin import sayac, semboller

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from qemu_arm import hizlandirici, komut, qemu_ac


def seviye(q):
    yazmac = q.call('human-monitor-command', {'command-line': 'info registers'})
    es = re.search(r'PSTATE=[^\n]*?\bEL([0-3])[ht]\b', yazmac)
    assert es, yazmac
    return int(es[1])


def kuyruk_ns(q):
    cpu, = q.call('query-cpus-fast')
    yol = Path(f"/proc/{cpu['thread-id']}/schedstat")
    return int(yol.read_text().split()[1]) if yol.exists() else 0


def oran_denetle(hz, sure, tik, durak, kuyruk):
    # Konuktaki yoklama boşluğunu Linux'un ölçtüğü çalıştırma kuyruğu
    # süresiyle sınırla. TCG sanal saatinde veya kanıt yoksa düzeltme sıfır.
    assert 0 <= durak < sure and hz > 0 and tik >= 50, (hz, sure, tik, durak)
    etkin = sure - min(durak, kuyruk * hz // 10**9)
    print(f'CNTV durak={durak} kuyruk_ns={kuyruk} etkin={hz*tik/etkin:.2f} Hz', flush=True)
    assert 75*etkin <= hz*tik <= 125*etkin, (hz, sure, tik, etkin)


def olc(q, p, w, elf, seri, bas_kuyruk):
    sim = semboller(elf)
    satir = bekle('CNTV örneği', seri.read_bytes,
                  lambda s: re.search(rb'^CNTV frekans=[0-9a-f]+ sure=[0-9a-f]+ tik=[0-9a-f]+\r?\n', s, re.M),
                  sure=8, surec=p)
    es = re.search(rb'^CNTV frekans=([0-9a-f]+) sure=([0-9a-f]+) tik=([0-9a-f]+)\r?$', satir, re.M)
    hz, sure, tik = (int(v, 16) for v in es.groups())
    durak = int(re.search(rb'^CNTV durak=([0-9a-f]+)\r?$', satir, re.M)[1], 16)
    kuyruk = kuyruk_ns(q)-bas_kuyruk if bas_kuyruk is not None else 0

    def oku(ad):
        return sayac(q, w, sim[ad])

    assert (hz, sure, tik) == (oku('kz_ornek_hz'), oku('kz_ornek_son')-oku('kz_ornek_ilk'),
                               oku('kz_son_tik')-oku('kz_ilk_tik'))

    def ornek():
        a = monotonic()
        n = oku('kem_tik')
        return n, (a+monotonic())/2

    ilk, bas = ornek()
    son, bit = bekle('QMP 50 zamanlayıcı kesmesi', ornek, lambda s: s[0]-ilk >= 50,
                     sure=5, aralik=.01, surec=p)
    assert hz > 0 and sure > 0 and tik >= 50, (hz, sure, tik)
    konuk = hz*tik/sure
    host = (son-ilk)/(bit-bas)
    print(f'CNTV frekans={hz} aralık={oku("kz_ornek_aralik")} seri/QMP={konuk:.2f} Hz '
          f'host/QMP={host:.2f} Hz ({tik}, {son-ilk} kesme)', flush=True)
    # QMP'den 50 yeni kesme gözlemek canlılık denetimidir. Konak saati
    # duraklatılan VM'de de yürür. Oran yalnız aynı konuk aralığındaki
    # CNTVCT farkı ve CNTFRQ ile, yuvarlama yapılmadan sınanır.
    oran_denetle(hz, sure, tik, durak, kuyruk)
    assert oku('kz_ornek_aralik') == hz // 100


def dene(hiz, gic, el, kernel, elf=None):
    with calisma_dizini(prefix='arm-zaman-') as td:
        w = Path(td)
        seri = w / 'seri'
        seri.touch()
        soket = Path(os.path.relpath(w / "qmp"))
        cmd = komut(['-S', '-display','none','-serial',f'file:{seri}', '-kernel', str(kernel),
                   '-qmp',f'unix:{soket},server=on,wait=off'], hiz=hiz, gic=gic)
        if elf and hiz == 'tcg':
            # Göreli TVAL her IRQ'da yeniden kurulur. Konak vCPU'yu
            # çalıştıramadığında TCG'nin duvar saatine bağlı sayacı ilerler.
            # Sadece oran deneyinde sanal saat komut başına 256 ns ilerlesin.
            # KVM ve aynı başlangıcı sınayan duman imajları değişmez.
            cmd.extend(['-icount', 'shift=8,sleep=off'])
        if el == 2:
            cmd[cmd.index('-M')+1] += ',virtualization=on'
        with (w/'qemu.log').open('wb') as log, qemu_ac(cmd, stdout=log, stderr=log) as p:
            with qmp_baglan(soket, p) as s, s.makefile('rwb',buffering=0) as f:
                q = Qmp(f, f)
                assert seviye(q) == el, (hiz, gic, el)
                bas_kuyruk = kuyruk_ns(q) if elf and hiz == 'kvm' else None
                q.call('cont')
                if elf:
                    olc(q, p, w, elf, seri, bas_kuyruk)
                else:
                    bekle('aynı _start ile ARM duman',seri.read_bytes,
                          lambda b: b'Merhaba KEMGU - Bare Metal' in b and b'42' in b.splitlines(),
                          sure=8, surec=p)
                assert seviye(q) == 1
                print(f'{hiz} GICv{gic} EL{el} giriş, EL1 çalışma doğrulandı',flush=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    for ad in ('elf', 'imaj', 'duman'):
        a.add_argument(ad, type=lambda p: Path(p).resolve())
    v = a.parse_args()
    for hiz, gic in [('tcg', 2), ('tcg', 3)]+([('kvm', 3)] if hizlandirici()=='kvm' else []):
        dene(hiz, gic, 1, v.imaj, v.elf)
        dene(hiz, gic, 1, v.duman)
    dene('tcg', 3, 2, v.duman)
