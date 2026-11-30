"""Host arayüzüne bağlanmayan bir QEMU hub'ında tek çerçeveyi ölçer."""
from pathlib import Path
import socket
import struct

from arm_deney_derle import deney_derle
from arm_blok_kahin import kos, hizlandirici
from calisma_dizini import calisma_dizini


def dene(dizin, imaj, hiz):
    pcap = dizin / 'kapali.pcap'
    seri = dizin / 'seri'
    mac = '52:54:00:20:00:01'
    # İkinci hub ucu yalnız yerel Unix soketine yazar. Alıcı bu 60 baytı saklar.
    yol = dizin / 'alici.sock'
    donanim = ['-display', 'none', '-kernel', str(imaj), '-global', 'virtio-mmio.force-legacy=false',
               '-netdev', 'hubport,id=kapali,hubid=20',
               '-netdev', f'stream,id=alici,server=off,addr.type=unix,addr.path={yol}',
               '-netdev', 'hubport,id=alici-port,hubid=20,netdev=alici',
               '-device', f'virtio-net-device,netdev=kapali,mac={mac}',
               '-object', f'filter-dump,id=yakala,netdev=kapali,file={pcap}']
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as soket:
        soket.bind(str(yol))
        soket.listen(1)
        soket.settimeout(3)
        kos(donanim, seri, 'ARM YALITIM (?:SON|HATA)', 15, hiz=hiz)
        bag, _ = soket.accept()
        with bag, bag.makefile('rb') as akim:
            bag.settimeout(3)
            boy, = struct.unpack('!I', akim.read(4))
            assert boy == 60
            yerel = akim.read(boy)

    assert b'ARM YALITIM SON' in seri.read_bytes()
    b = pcap.read_bytes()
    sira = {bytes.fromhex('d4c3b2a1'): '<', bytes.fromhex('a1b2c3d4'): '>'}[b[:4]]
    assert struct.unpack_from(sira+'I', b, 20)[0] == 1  # Ethernet
    assert struct.unpack_from(sira+'II', b, 32) == (60, 60)
    beklenen = bytes.fromhex('020000000002') + bytes.fromhex(mac.replace(':','')) + bytes.fromhex('88b5')
    assert yerel == b[40:] == beklenen + bytes(range(21, 67))
    print(f'{hiz} QEMU hub 20, bir NIC, dış bağlantı 0, pcap içinde 1 × 60 bayt')


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-ag-yal-') as klasor:
        imaj=deney_derle(Path(klasor), 'arm_ag_yalitim_konuk.kem')
        for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
            with calisma_dizini(prefix='arm-ag-yak-') as td:
                dene(Path(td), imaj, hiz)
