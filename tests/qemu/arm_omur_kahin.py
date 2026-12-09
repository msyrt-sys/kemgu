"""ARM EL0 ve FAT32 yaşam döngülerinde çerçeve ve canlı heap'i ölç."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
from socketserver import BaseRequestHandler, TCPServer
from threading import Thread

from arm_deney_derle import deney_derle
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from pcap_oku import pcap_kayitlari
from qemu_arm import hizlandirici
from smp_kahin import sayac, semboller
from surec_imaj import dosyali_fat


@contextmanager
def es_ac(tcp):
    if not tcp:
        yield 0, []
        return
    tamamlanan = []

    class Es(BaseRequestHandler):
        def handle(self):
            self.request.settimeout(3)
            assert self.request.recv(1) == b'\x25'
            self.request.sendall(b'Z')
            assert self.request.recv(1) == b''
            tamamlanan.append(self.client_address)

    with TCPServer(('127.0.0.1', 0), Es) as s:
        th = Thread(target=s.serve_forever)
        th.start()
        try:
            yield s.server_address[1], tamamlanan
        finally:
            s.shutdown()
            th.join()


def kos(w, img, dosya, turlar, port, tamamlanan):
    w.mkdir()
    hiz = hizlandirici()
    sim = semboller(img.with_suffix('.elf'))
    disk = None
    if dosya:
        fat, disk = w/'veri.fat', w/'disk.img'
        dosyali_fat(fat, {})
        gpt(disk, [(fat, 0, DATA)])
    pcap = w/'tel.pcap' if port else None
    with makine(w, img, Path('build/kem_user.elf'), 2, hiz, 3 if hiz == 'kvm' else 2,
                disk=disk, netdev='user,id=n0,ipv6=off' if port else None, pcap=pcap) as (q, p, seri):
        kayit = bekle('ARM kaynak sayımları', seri.read_bytes,
                      lambda b: re.search(rb'ARM OMUR (?:SON|HATA) \d+ \d+ \d+ \d+\r?\n|PANIK:[^\n]+\n', b),
                      sure=180, surec=p)
        q.call('stop')
        adet = sayac(q, w, sim['ao_sayac'])
        n = sayac(q, w, sim['kaf_yonetim'])
        bos = sayac(q, w, n+136)
        aktif = sayac(q, w, sim['kap_etkin'])
        tcp_etkin = sayac(q, w, sim['ao_tcp_etkin']) if port else 0
        sayim = [tuple(map(int, r)) for r in re.findall(rb'ARM OMUR (?:BAS|ARA|SON|HATA) (\d+) (\d+) (\d+) (\d+)', kayit)]
        assert len(sayim) >= 2, kayit[-400:]
        once, sonra = sayim[0], sayim[-1]
        print(f'ARM OMUR {hiz} {adet} tur {once} -> {sonra}, QMP çerçeve={bos} süreç={aktif} TCP={tcp_etkin}', flush=True)
        assert sonra[1:] == (bos, aktif, tcp_etkin) and bos > 0 and aktif == 0
    if pcap and b'ARM OMUR SON ' in kayit:
        bekle('yerel TCP eşinde FIN', lambda: len(tamamlanan), lambda n: n == turlar+1, sure=3)
        with pcap.open('rb') as f:
            paketler = [p for p in pcap_kayitlari(f) if p.protokol == 6 and p.hedef_port == port]
        beklenen = set(range(20000, 20001+turlar))
        assert {p.kaynak_port for p in paketler if p.bayrak&18 == 2} == beklenen
        assert {p.kaynak_port for p in paketler if p.bayrak&1} == beklenen
        assert tcp_etkin == 0
        print(f'ARM OMUR TCP {len(beklenen)} gerçek SYN/FIN, 127.0.0.1 eş baytları doğrulandı', flush=True)
    if disk and b'ARM OMUR SON ' in kayit:
        _, lba, _ = host_liste(disk)[0]
        fat = host_fat(disk, lba)
        assert 'OMUR.BIN' not in fat.directory(fat.root)
    assert adet == turlar and b'ARM OMUR SON ' in kayit, kayit[-400:]
    assert once == sonra, (once, sonra)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', choices=('kemgu', 'codegen'))
    p.add_argument('--is-yuku', choices=('surec', 'dosya', 'tcp'), default='surec')
    p.add_argument('--turlar', type=int, default=1000)
    a = p.parse_args()
    if not 1 <= a.turlar <= 1000:
        p.error('--turlar 1–1000 olmalı')
    dosya = a.is_yuku == 'dosya'
    secim = 'doğru' if dosya else 'yanlış'
    with calisma_dizini(prefix='arm-omur-') as tmp:
        w = Path(tmp)
        for ad in (a.derleyici,) if a.derleyici else ('kemgu', 'codegen'):
            kok = w/ad
            kok.mkdir()
            with es_ac(a.is_yuku == 'tcp') as (port, tamamlanan):
                yapilandirma = (f'sabit AO_DOSYA: mantıksal = {secim};\n'
                                 f'sabit AO_TUR: tam64 = {a.turlar};\n'
                                 f'sabit AO_TCP_PORT: tam32 = {port};')
                img = deney_derle(kok, 'arm_omur_konuk.kem', yapilandirma, derleyici=Path('build')/ad)
                kos(kok/'qemu-run', img, dosya, a.turlar, port, tamamlanan)
