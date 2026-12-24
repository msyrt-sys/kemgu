"""256 MiB ARM konuğunda aynı EL0 sürecinin 1000 FAT32 turunu ölç."""
import argparse
from pathlib import Path
import subprocess
from time import monotonic

from arm_deney_derle import deney_derle
from arm_fat_kahin import host_fat
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from dalga12_kahin import Qmp, fsck
from qemu_arm import komut, qemu_ac
from smp_kahin import sayac, semboller
from surec_imaj import dosyali_fat


def canli(q, w, sim):
    bas = sim['__heap_start']
    bump = sayac(q, w, sim['kem_bump'])
    yer = sayac(q, w, sim['kem_bos'])
    toplam, gorulen = bump-bas, set()
    assert 0 <= toplam < 256*1024**2, (bas, bump)
    while yer:
        assert bas <= yer <= bump-16 and yer % 16 == 0 and yer not in gorulen, (yer, bas, bump)
        gorulen.add(yer)
        boy = sayac(q, w, yer)
        assert 16 <= boy <= toplam and boy % 16 == 0 and yer+boy <= bump, (boy, toplam)
        toplam -= boy
        yer = sayac(q, w, yer+8)
    return toplam


def kos(w, derleyici, cekirdek):
    w.mkdir()
    imaj = deney_derle(w, 'dalga35_arm_omur_konuk.kem', derleyici=derleyici, cekirdek=cekirdek)
    sim = semboller(imaj.with_suffix('.elf'))
    fat, disk = w/'veri.fat', w/'disk.img'
    dosyali_fat(fat, {})
    bolum, = gpt(disk, [(fat, 0, DATA)])
    seri = w/'seri'
    qmp = w/'qmp'
    argv = komut(['-m', '256M', '-smp', '2', '-no-reboot', '-nic', 'none', '-display', 'none', '-monitor', 'none',
                  '-serial', 'stdio', '-qmp', f'unix:{qmp},server=on,wait=off', '-kernel', str(imaj),
                  '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0', '-device', 'virtio-blk-device,drive=d0'])
    baslama = monotonic()
    kayitlar = []
    with seri.open('wb') as seri_log, (w/'qemu.log').open('wb') as err, qemu_ac(
            argv, stdin=subprocess.PIPE, stdout=seri_log, stderr=err) as p:
        def beklenen(bayt, sure):
            def oldumu(veri):
                assert b'AO HATA ' not in veri and b'PANIK:' not in veri, veri[-300:]
                return bayt in veri
            return bekle(repr(bayt), seri.read_bytes, oldumu, sure=sure, surec=p)

        with qmp_baglan(qmp, p) as s, s.makefile('rwb', buffering=0) as f:
            q = Qmp(f, f)
            assert q.call('query-memory-size-summary')['base-memory'] == 256*1024**2
            for tur in (10, 40):
                beklenen(f'AO ORNEK {tur}\n'.encode(), 35)
                def ornek():
                    q.call('stop')
                    try:
                        grup = sayac(q, w, sim['kap_etkin'])
                        assert grup and sayac(q, w, grup+72) == 1
                        kayit = grup+4224  # KAP_KAYIT
                        pid = sayac(q, w, kayit+64)
                        assert pid == 1
                        # Durum 3'te BSP, UART okumasının geçici bölgesini
                        # henüz bırakmamış olabilir. Yalnız hazır/çalışan EL0'ı ölç.
                        if sayac(q, w, kayit+24) not in (1, 2):
                            return None
                        return grup, pid, canli(q, w, sim)
                    finally:
                        q.call('cont')

                kayitlar.append(bekle('EL0 hizmet dönüşü', ornek, sure=5, surec=p))
                p.stdin.write(b'g')
                p.stdin.flush()
            assert kayitlar[0][:2] == kayitlar[1][:2], kayitlar
            artis = (kayitlar[1][2]-kayitlar[0][2])/30
            print(f'ARM EL0 ARM64 {derleyici.name} PID={kayitlar[0][1]} canlı={kayitlar[0][2]}->{kayitlar[1][2]} B '
                  f'artış={artis:.1f} B/tur (sınır 4096)', flush=True)
            assert artis <= 4096, (artis, kayitlar)
            veri = beklenen(b'AO SON 1000\n', 180)
            assert veri == b'AO ORNEK 10\nAO ORNEK 40\nAO SON 1000\n', veri
            assert sayac(q, w, sim['kap_etkin']) == 0
            q.call('quit')
            assert p.wait(timeout=5) == 0
    bölüm = host_fat(disk, bolum.start)
    assert 'OMUR.BIN' not in bölüm.directory(bölüm.root)
    bölüm.verify_info()
    fsck(w, bolum, 'arm-omur35')
    print(f'ARM EL0 OMUR OK {derleyici.name} 1000 tur 256 MiB {(monotonic()-baslama):.2f} sn', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cekirdek', type=Path, default=Path('build/kem_os_comb.kem'))
    a = p.parse_args()
    with calisma_dizini(prefix='arm-el0-omur35-') as td:
        ad = 'codegen'
        kos(Path(td)/ad, Path('build')/ad, a.cekirdek)
