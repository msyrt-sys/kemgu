"""ARM top tablosunu ve virtio/lo sayaçlarını seri konsol ve pcap ile doğrula."""
import argparse
from pathlib import Path
import re
import subprocess
import threading

from ag_arm_derle import derle
from ag_es import ES_MAC, EthernetEs
from arm_kabuk_parite import ArmKabuk, ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, gpt
from pcap_oku import pcap_kayitlari
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat

MAC = bytes.fromhex('525400123456')
BASLIK = b'AG ISTATISTIK arayuz rx tx rx_bayt tx_bayt rx_hata\n'
BOS = b'AG ISTATISTIK lo 0 0 0 0 0\n'


def kos(w, imaj):
    w.mkdir()
    fat, disk, seri, pcap = (w/ad for ad in ('fat.img', 'disk.img', 'seri', 'tel.pcap'))
    dosyali_fat(fat, {})
    gpt(disk, [(fat, 0, DATA)])
    dur = threading.Event()
    hatalar = []
    with EthernetEs(dizin=w) as es, seri.open('wb') as f:
        def tel():
            try:
                while not dur.is_set():
                    try:
                        ham = es.al(.05)
                    except TimeoutError:
                        continue
                    if cevap := es.yanit(ham):
                        es.gonder(cevap)
            except Exception as e:
                hatalar.append(e)

        argv = komut(['-display','none','-monitor','none','-kernel',str(imaj),'-serial','stdio',
                      '-global','virtio-mmio.force-legacy=false',
                      '-drive',f'file={disk},format=raw,if=none,id=d0',
                      '-device','virtio-blk-device,drive=d0','-netdev',es.qemu_netdev(),
                      '-device','virtio-net-device,netdev=n0,mac=52:54:00:12:34:56',
                      '-object',f'filter-dump,id=tel,netdev=n0,file={pcap}'])
        with qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
            t = threading.Thread(target=tel)
            t.start()
            try:
                c = ArmKabuk(seri,p)
                c.bekle(ISTEM)
                c.komut('top fazladan',b'HATA top arguman almaz\n')
                c.komut('echo sayac &',b'IS %1\n')
                top = c.komut('top')
                m = re.fullmatch(rb'TOP PENCERE (\d+)\nTOP is cpu_yuzde cikti_bayt durum komut\n'
                                 rb'TOP 1 (\d+) 6 bitti echo sayac\n',top)
                assert m and 100000 <= int(m[1]) and 0 <= int(m[2]) <= 100, top
                c.komut('onplan %1',b'sayac\n')
                c.komut('ag istatistik',BASLIK+BOS+b'AG ISTATISTIK eth0 0 0 0 0 0\n')
                for adres in ('127.0.0.1','192.0.2.1'):
                    cikti = c.komut(f'ping {adres} 2 0 1000')
                    assert b'PING alinan 2 / 2\n' in cikti,cikti
                ag = c.komut('ag istatistik')
                assert ag.startswith(BASLIK+b'AG ISTATISTIK lo 4 4 296 296 0\n'),ag
                m = re.search(rb'^AG ISTATISTIK eth0 (\d+) (\d+) (\d+) (\d+) 0$',ag,re.M)
                assert m,ag
                olculen = tuple(map(int,m.groups()))
            finally:
                dur.set()
                t.join()
    assert not hatalar,hatalar
    with pcap.open('rb') as f:
        paketler = list(pcap_kayitlari(f))
    alinan = [p for p in paketler if p.kaynak==ES_MAC]
    giden = [p for p in paketler if p.kaynak==MAC]
    assert len([p for p in alinan if p.protokol==1 and p.icmp_tur==0])==2
    tel = (len(alinan),len(giden),sum(len(x.ham) for x in alinan),sum(len(x.ham) for x in giden))
    assert olculen == tel, (olculen,tel)
    print('ARM TOP, lo ve virtio pcap sayaçları', tel, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sadece', choices=('kemgu', 'codegen'))
    p.add_argument('--kaynak', type=Path, default=Path('build/kem_os_comb.kem'))
    a = p.parse_args()
    with calisma_dizini(prefix='d28-arm-izleme-') as td:
        w = Path(td)
        for ad in ((a.sadece,) if a.sadece else ('kemgu','codegen')):
            imaj = derle(w/ad,Path('build')/ad,a.kaynak)
            with kabuk_ac(w/(ad+'-nicsiz'),imaj) as (c,q,_):
                assert q.call('query-status')['running']
                c.komut('ag istatistik',BASLIK+BOS)
            kos(w/(ad+'-ag'),imaj)


if __name__ == '__main__':
    main()
