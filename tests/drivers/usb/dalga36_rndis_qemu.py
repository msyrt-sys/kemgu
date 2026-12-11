"""usb-net RNDIS yapılandırmasıyla DHCP ve ICMP'yi gerçek xHCI üzerinden ölç."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from ag_arac_kahin import komut
from dalga12_kahin import boot, wait_for
from pcap_oku import pcap_kayitlari
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole

QEMU_MAC = '52:54:00:36:00:01'


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = Path('test/ornekler/kem_os_x86_kabuk.kem').read_text()
    nokta = 'değişken x: XhciDurum = v;'
    assert kaynak.count(nokta) == 1
    kaynak = kaynak.replace(nokta, nokta + ' x.rndis_oncelik=doğru;')
    if sabotaj:
        once = 'kem_mmio_yaz32(hedef+8,(RNDIS_PAKET_BASLIK-8) olarak tam64)'
        assert kaynak.count(once) == 1
        kaynak = kaynak.replace(once, once.replace('BASLIK-8', 'BASLIK-9'))
    kopya = w / 'kem_os_x86_kabuk.kem'
    kopya.write_text(kaynak)
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'], check=True, env={**os.environ,
        'UEFI_CALISMA_DIZINI':str(w), 'UEFI_DERLEYICI':derleyici,
        'UEFI_YALNIZ_DERLE':'1', 'UEFI_KAYNAK':str(kopya)})
    ping = w / 'ping.elf'
    derle(derleyici, Path('test/kullanici/ping.kem'), ping)
    usb,nvme,sata = imajlar(w,{'ping.elf':ping.read_bytes()})
    pcap = w / 'rndis.pcap'
    aygitlar = ('-netdev','user,id=n0,restrict=on', '-device',
        f'usb-net,id=rndis,bus=x.0,port=4,netdev=n0,mac={QEMU_MAC}',
        '-object',f'filter-dump,id=f0,netdev=n0,file={pcap}')
    with boot(w,usb[0],nvme,sata,ag_aygitlari=aygitlar) as (q,p,seri):
        c = SurecConsole(w,q,p,seri)
        tani = komut(c,'donanim')
        mac_kaydi = next((l for l in tani.splitlines() if l.startswith(b'NIC rndis ')), None)
        assert mac_kaydi is not None and mac_kaydi.split()[3:5] == [b'link',b'1'], tani
        mac = bytes.fromhex(mac_kaydi.split()[2].decode().replace(':',''))
        assert mac == bytes.fromhex(QEMU_MAC.replace(':','')), mac_kaydi
        wait_for(p,lambda:int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3,seconds=18)
        assert b'PING alinan 2 / 2' in komut(c,'ping 10.0.2.2 2 0 1000')
        c.expected = c.output()
        c.shutdown()
    with pcap.open('rb') as f:
        paketler = list(pcap_kayitlari(f))
    assert len([k for k in paketler if k.kaynak==mac and k.hedef_port==67]) >= 2
    assert len([k for k in paketler if k.kaynak==mac and k.icmp_tur==8]) == 2
    print(f'RNDIS QEMU OK {mac.hex(":")} DHCP ve iki ICMP isteği')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
