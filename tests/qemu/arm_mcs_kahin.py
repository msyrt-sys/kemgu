"""MCS deneyinin UART sonucunu iki işlemcinin QMP durumuyla karşılaştırır."""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

from bekle import dosya_bildirimi, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from smp_kahin import sayac, semboller

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from qemu_arm import hizlandirici, komut, qemu_ac


def ornek(q, dizin, sim, kvm):
    q.call('stop')
    try:
        pc = []
        cpular = sorted(q.call('query-cpus-fast'), key=lambda cpu: cpu['cpu-index'])
        assert [cpu['cpu-index'] for cpu in cpular] == [0, 1], cpular
        for cpu in cpular:
            yazmac = q.call('human-monitor-command', {
                'command-line': 'info registers', 'cpu-index': cpu['cpu-index']})
            pc.append(int(re.search(r'\bPC=\s*([0-9a-fA-F]+)', yazmac)[1], 16))
        cikis = None
        if kvm and any(c['name'] == 'query-stats' for c in q.call('query-commands')):
            yanit = q.call('query-stats', {'target': 'vcpu', 'providers': [
                {'provider': 'kvm', 'names': ['wfe_exit_stat']}]})
            deger = {v.get('qom-path'): s['value'] for v in yanit for s in v['stats']
                     if s['name'] == 'wfe_exit_stat'}
            cikis = [deger.get(c['qom-path']) for c in cpular]
        return dict(pc=pc, wfe_kvm=cikis, toplam=sayac(q, dizin, sim['sayac']),
                    isler=[sayac(q, dizin, sim['islenen_cekirdek'+str(i)]) for i in range(2)],
                    kuyruk=sayac(q, dizin, sim['mcs_tail']),
                    dugumler=[[sayac(q, dizin, sim['mcs_node'+str(i)]+ofset)
                               for ofset in (0, 8)] for i in range(2)])
    finally:
        q.call('cont')


def dene(elf, sim, hiz, dizin, sure, ilk_ornek, ilerlemeyi_izle=False):
    seri, soket = dizin/'seri', dizin/'q'
    seri.write_bytes(b'')
    cmd = komut(['-smp', '2', '-display', 'none', '-monitor', 'none', '-serial', f'file:{seri}',
                 '-qmp', f'unix:{soket},server=on,wait=off', '-kernel', str(elf)], hiz=hiz)
    once = time.monotonic()
    iz = []
    with qemu_ac(cmd) as p, qmp_baglan(soket, p) as c, c.makefile('rwb', buffering=0) as f, \
            dosya_bildirimi(seri, p) as degisim:
        q = Qmp(f, f)
        sonraki = ilk_ornek
        bitis = sure
        onceki_sayac = 0
        while True:
            satirlar = seri.read_bytes().splitlines()
            bitti = any(s.startswith((b'SMP MCS OK', b'SMP MCS FAIL')) for s in satirlar)
            sn = time.monotonic() - once
            if bitti or sn >= bitis or sn >= sonraki:
                iz.append(dict(sn=round(sn, 4), **ornek(q, dizin, sim, 'kvm' in cmd)))
                sonraki *= 2
            if bitti:
                break
            if sn >= bitis:
                # Tek host CPU üzerinde KVM ve MTTCG'de tam takım altında kuyruk
                # ilerleyebilir. Yeni süre ancak sayısal ilerlemeyle kazanılır.
                # Donmuş sayaç ilk denetimde reddedilir. Mutlak üst sınır 3 dönem.
                sayac = iz[-1]['toplam']
                if not ilerlemeyi_izle or sayac <= onceki_sayac or bitis >= 3*sure:
                    break
                onceki_sayac = sayac
                bitis += sure
            if p.poll() is not None:
                raise RuntimeError(f'QEMU erken kapandı: {p.returncode}')
            # UART, süreç çıkışı veya sıradaki QMP örnek anı.
            kalan = max(0, once + min(bitis, sonraki) - time.monotonic())
            if degisim:
                degisim(kalan)
            else:
                time.sleep(min(.012, kalan))
    beklenen = {b'SMP MCS OK', b'sayac=10000', b'cekirdek0 isledi=5000', b'cekirdek1 isledi=5000'}
    return dict(ok=beklenen.issubset(satirlar) and iz[-1]['isler'] == [5000, 5000]
                and iz[-1]['toplam'] == 10000, iz=iz,
                son=[s.decode(errors='replace') for s in satirlar[-5:]])


def grup(a, hiz, sim, ilerlemeyi_izle=False):
    with calisma_dizini(prefix='mcs-') as td:
        basari = 0
        for i in range(a.tur):
            sonuc = dene(a.elf.resolve(), sim, hiz, Path(td), a.sure, a.ilk_ornek, ilerlemeyi_izle)
            print(json.dumps(dict(tur=i+1, **sonuc), ensure_ascii=False), flush=True)
            basari += sonuc['ok']
        print(f'MCS {basari}/{a.tur}', flush=True)
        return 0 if basari == a.tur else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('elf', type=Path)
    ap.add_argument('--tur', type=int, default=1)
    ap.add_argument('--sure', type=float, default=20)
    ap.add_argument('--ilk-ornek', type=float, default=2)
    ap.add_argument('--hiz', choices=('kvm', 'tcg', 'auto'))
    ap.add_argument('--matris', action='store_true')
    a = ap.parse_args()
    if a.tur < 1 or min(a.sure, a.ilk_ornek) <= 0:
        ap.error('Tur ve süre pozitif olmalı')
    sim = semboller(a.elf)
    hiz = hizlandirici(a.hiz)
    if not a.matris:
        return grup(a, hiz, sim)
    hata = 0
    for h in ['tcg'] + (['kvm'] if hiz == 'kvm' else []):
        print(f'{h} serbest yerleşim', flush=True)
        hata |= grup(a, h, sim, ilerlemeyi_izle=True)
        if not hasattr(os, 'sched_setaffinity'):
            print('Bu konakta tek host CPU yerleşimi ölçülemiyor.', flush=True)
            continue
        izin = os.sched_getaffinity(0)
        cpu = 8 if 8 in izin else min(izin)
        try:
            os.sched_setaffinity(0, {cpu})
            print(f'{h} iki vCPU host işlemci {cpu} üzerinde', flush=True)
            hata |= grup(a, h, sim, ilerlemeyi_izle=True)
        finally:
            os.sched_setaffinity(0, izin)
    return hata


if __name__ == '__main__':
    sys.exit(main())
