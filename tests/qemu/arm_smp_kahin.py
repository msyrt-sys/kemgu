"""ARM OS çekirdek kayıtlarını gerçek QEMU topolojisi ve konuk DTB'siyle karşılaştırır."""
import argparse
from cpu_cekisme import ESIK, OlcumDisi, cpu_mesgul, tum_cpular, yuk_taramasi
from contextlib import contextmanager
import os
from pathlib import Path
import re
import struct
import sys
from time import monotonic

from arm_dtb import dugumler
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from smp_kahin import bellek, sayac, semboller

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from qemu_arm import komut, qemu_ac, hizlandirici


@contextmanager
def makine(w, imaj, kullanici, n, hiz, gic, deney_parametresi=b'', *, disk=None, netdev='user,id=n0', pcap=None,
           sanal_saat=False):
    if disk is None:
        disk = w / 'disk.img'
        with disk.open('wb') as f:
            f.truncate(128 * 512)
            if len(deney_parametresi) > 512:
                raise ValueError("Deney parametresi bir sektörü aşıyor")
            f.seek(7 * 512)
            f.write(deney_parametresi)
            f.seek(8 * 512)
            f.write(kullanici.read_bytes())
    seri = w / 'seri'
    seri.touch()
    soket = Path(os.path.relpath(w / 'qmp'))
    sec = ['-smp', str(n), '-display', 'none', '-serial', f'file:{seri}',
           '-qmp', f'unix:{soket},server=on,wait=off', '-no-reboot', '-kernel', str(imaj),
           '-global', 'virtio-mmio.force-legacy=false', '-drive', f'file={disk},format=raw,if=none,id=d0',
           '-device', 'virtio-blk-device,drive=d0']
    if sanal_saat:
        assert hiz == 'tcg' and n > 1
        sec.extend(['-icount', 'shift=8,sleep=off'])
    if netdev:
        sec += ['-netdev', netdev, '-device', 'virtio-net-device,netdev=n0']
    else:
        sec += ['-nic', 'none']
    if pcap:
        sec += ['-object', f'filter-dump,id=tel,netdev=n0,file={pcap}']
    with (w / 'qemu.log').open('wb') as log, qemu_ac(komut(sec, hiz=hiz, gic=gic), stdout=log, stderr=log) as p:
        with qmp_baglan(soket, p) as s, s.makefile('rwb', buffering=0) as f:
            yield Qmp(f, f), p, seri


def cpu_aff(q, w, sim):
    dt = sayac(q, w, sim['kdl_dtb_adres'])
    boy = int.from_bytes(bellek(q, w, dt+4, 4), 'big')
    assert 40 <= boy <= 16 * 1024 * 1024, boy
    agac = dugumler(bellek(q, w, dt, boy))
    cpu = [int.from_bytes(oz['reg'], 'big') for yol, oz in agac.items()
           if yol.startswith('/cpus/') and yol.count('/') == 2 and oz.get('device_type') == b'cpu\0'
           and oz.get('status', b'okay\0') in (b'okay\0', b'ok\0')]
    return cpu


def dogrula(q, w, sim, seri, n):
    cpular = q.call('query-cpus-fast')
    aff = cpu_aff(q, w, sim)
    assert sorted(c['cpu-index'] for c in cpular) == list(range(n))
    assert len(aff) == len(set(aff)) == n
    no = [int(i) for i in re.findall(r'^ÇEKİRDEK (\d+) ÇEVRİMİÇİ\r?$', seri.decode(), re.M)]
    assert no == ([] if n == 1 else list(range(n))), (n, no)
    alan = sayac(q, w, sim['kas_kayitlar'])
    if n == 1:
        assert alan == 0
        return []
    assert alan > 0 and alan % 64 == 0 and sayac(q, w, sim['kas_adet']) == n
    ham = bellek(q, w, alan, n * 512)
    kayit = list(struct.iter_unpack('<64Q', ham))
    assert sorted(row[1] for row in kayit) == sorted(aff)
    yiginlar = [(sim['__stack_top']-16384, sim['__stack_top'])]
    for i, r in enumerate(kayit):
        assert r[0] == i and r[8] == 1 and (r[9] & 0xff00ffffff) == r[1], (i, r[:16])
        assert r[11] == sim['kdl_vektor_tablosu'] and r[12] == alan+i*512
        assert r[13] == r[5] == kayit[0][5] and r[15] & 0x1005 == 0x1005
        assert r[14] & (3 << 20) == 3 << 20 and r[3:5] == kayit[0][3:5]
        assert r[20:22] == r[3:5]
        if i:
            assert r[7] == 1 and r[17] == 0 and 0 < r[18] <= 2*r[19]
            yiginlar.append((r[2]-16384, r[2]))
        alt, ust = yiginlar[i]
        assert alt < r[10] <= ust and r[10] % 16 == 0, (i, r[10], alt, ust)
    sirali = sorted(yiginlar)
    assert all(a[1] <= b[0] for a, b in zip(sirali, sirali[1:]))
    return kayit


def tik_oranlari(q, p, w, sim, n):
    alan = sayac(q, w, sim['kas_kayitlar'])

    def ornek():
        bas = monotonic()
        if n == 1:
            tik = [sayac(q, w, sim['kem_tik'])]
        else:
            veri = bellek(q, w, alan, n * 512)
            tik = [r[16] for r in struct.iter_unpack('<64Q', veri)]
        return tik, (bas + monotonic()) / 2

    ilk, bas = ornek()
    son, bit = bekle('her CPU üzerinde 50 PPI', ornek,
                     lambda v: all(b-a >= 50 for a,b in zip(ilk,v[0])),
                     aralik=.02, sure=5, surec=p, ilerleme=lambda v: min(v[0]))
    return [(b-a)/(bit-bas) for a,b in zip(ilk,son)]


def yerel_tik(q, w, seri, kayit, gic, hiz):
    okunan = re.findall(rb'^ARM TIK ([0-9a-f]+) adet=([0-9a-f]+) sure=([0-9a-f]+)\r?$',
                        seri, re.M)
    assert len(okunan) == len(kayit)
    hizlar = []
    rdler = set()
    for i, (r, metin) in enumerate(zip(kayit, okunan)):
        assert tuple(int(v,16) for v in metin) == (i,r[25],r[26])
        assert r[25] >= 25 and r[23] == r[27] // 100
        hizlar.append(r[25]*r[27]/r[26])
        assert r[30] & (1 << 27), (i, r[30])
        if gic == 3:
            rd = r[22]
            assert rd and rd not in rdler
            rdler.add(rd)
            aff = (r[1] & 0xffffff) | ((r[1] >> 8) & 0xff000000)
            assert r[28] >> 32 == aff and r[29] & 6 == 0, (i, r[28:30])
            if hiz == 'tcg':
                assert sayac(q, w, rd+8) == r[28]
                assert not sayac(q, w, rd+20, 4) & 6
                assert sayac(q, w, rd+65536+256, 4) & (1 << 27)
    return hizlar


def bantta(host, konuk, n, sanal_saat):
    # Tek CPU'da kas_tik_ornekle çağrılmıyor. Bu hücre sanal tekrara giremez.
    assert len(host) == n and len(konuk) == (n if n > 1 else 0)
    assert not sanal_saat or n > 1
    # Komut saatinde konak süresi ile sanal süre aynı hızda ilerlemez.
    oranlar = konuk if sanal_saat else host + konuk
    return all(75 <= v <= 125 for v in oranlar)


def dene(elf, imaj, kullanici, n, hiz, gic, *, sanal_saat=False):
    # [D-899] Bant dışı ölçüm `OlcumDisi`si çalışma dizini bağlamı KAPANDIKTAN SONRA fırlatılır: içeride fırlatılınca
    # dizin "Tanı dizini" olarak kalıyor, yeniden ölçüm geçse bile disk denetimi artığı yeni dizin sayıp takımı
    # kırmızıya çeviriyordu (D-898 takımında ölçüldü: 2 `arm-smp-*` artığı). Ölçüm değerleri zaten basılıyor.
    bant_disi = None
    with calisma_dizini(prefix='arm-smp-') as td:
        w = Path(td)
        sim = semboller(elf)
        with makine(w, imaj, kullanici, n, hiz, gic, sanal_saat=sanal_saat) as (q, p, seri):
            kayit = bekle('ARM SMP açılış sonucu', seri.read_bytes,
                          lambda b: b'KEMGU KEM-OS OK' in b.splitlines() or b'ARM SMP BASLATMA HATA' in b or b'ARM SMP TIK HATA' in b,
                          sure=20, surec=p)
            assert b'KEMGU KEM-OS OK' in kayit.splitlines(), kayit[-500:]
            host = tik_oranlari(q, p, w, sim, n)
            q.call('stop')
            sonuc = dogrula(q, w, sim, kayit, n)
            konuk = yerel_tik(q, w, kayit, sonuc, gic, hiz)
            print(f'ARM PPI {hiz} v{gic} n={n} seri/QMP={[round(v, 1) for v in konuk]} '
                  f'host/QMP={[round(v, 1) for v in host]} Hz' + (' icount=8' if sanal_saat else ''), flush=True)
            if not bantta(host, konuk, n, sanal_saat):
                bant_disi = (host, konuk)
            print(f'ARM SMP {hiz} v{gic} n={n} DTB/QMP/seri eşleşti, '
                  f'AP yığınları={[hex(r[10]) for r in sonuc[1:]]} '
                  f'CPU_ON µs={[round(1e6*r[18]/r[19]) for r in sonuc[1:]]}', flush=True)
    if yuk_taramasi():
        print('YUK_ILERLEME', 'bant-disi' if bant_disi is not None else 'tamam', flush=True)
    elif bant_disi is not None:
        raise OlcumDisi(bant_disi)


def ppi_turu(elf, imaj, kullanici, n, hiz, gic):
    def mesgul():
        return cpu_mesgul(tum_cpular())

    def ilk():
        dene(elf, imaj, kullanici, n, hiz, gic)

    # [D-895] İlk tur çok iş parçacıklı TCG'de kalır. Yalnız ölçüm
    # hatasında, çekişme varsa aynı imajın PPI hızını komut saatiyle
    # bir kez daha ölç. Seri, QMP ve her CPU'da 50 yeni PPI yine zorunlu.
    if hiz == 'tcg' and n > 1:
        try:
            ilk()
        except OlcumDisi:
            if yuk_taramasi() or mesgul() < ESIK:
                raise
            print('ARM PPI çekişme altında, konuk saatinde tek tekrar', flush=True)
            dene(elf, imaj, kullanici, n, hiz, gic, sanal_saat=True)
        return

    from sure_takimi import kaydet
    try:
        ilk()
    except OlcumDisi as hata:
        oran = mesgul()
        if oran < ESIK:
            raise
        kaydet('calistir_arm_smp', f'CPU={oran:.2f}', f'{hiz}/{n} Hz={hata}')
    else:
        if not yuk_taramasi():
            kaydet('calistir_arm_smp', '', f'{hiz}/{n} PPI')


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    for ad in ('elf', 'imaj', 'kullanici'):
        a.add_argument(ad, type=lambda s: Path(s).resolve())
    a.add_argument('--smp', type=int, choices=(1,2,4,8), nargs='+', default=(1,2,4,8))
    a.add_argument('--hiz', choices=('kvm','tcg'))
    v = a.parse_args()
    for hiz, gic in [('tcg',2), ('tcg',3)] + ([('kvm',3)] if hizlandirici(v.hiz) == 'kvm' else []):
        if v.hiz and v.hiz != hiz:
            continue
        for n in v.smp:
            ppi_turu(v.elf, v.imaj, v.kullanici, n, hiz, gic)
