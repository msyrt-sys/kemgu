"""ARM64 TCP istemci kapıları telde öngörülemez ve açık bağlantılarda tektir (RFC 6056).

Eski çekirdek 49153'ten başlayıp birer artırıyordu. Kapılar pcap'teki SYN'lerden okunur.
"""
from pathlib import Path
from socketserver import BaseRequestHandler, ThreadingTCPServer
from tempfile import TemporaryDirectory
from threading import Thread

from arm_ramfb_kahin import kabuk_ac
from pcap_oku import pcap_kayitlari
from surec_elf import derle

IMAJ = Path('build/kem_os.img').resolve()


class Uc(BaseRequestHandler):
    def handle(self):
        self.request.settimeout(60)
        self.request.recv(1)


def calistir(w):
    k = w/'kapi301.kem'
    k.write_bytes(Path('tests/kapi301/kapi301.kem.in').read_bytes())
    derle('build/codegen', k, w/'kapi301.elf', arm=True)
    pcap = w/'tel.pcap'
    with ThreadingTCPServer(('127.0.0.1', 0), Uc) as srv:
        srv.daemon_threads = True
        Thread(target=srv.serve_forever, daemon=True).start()
        uc = srv.server_address[1]
        ag = ('-netdev', 'user,id=n0', '-device', 'virtio-net-device,netdev=n0',
              '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with kabuk_ac(w/'vm', IMAJ, dosyalar={'bin': {'kapi301.elf': (w/'kapi301.elf').read_bytes()}}, ag=ag) as (s, _, _):
            b = s.komut(f'baslat kapi301 {uc}', sure=60)
            assert b.startswith(b'KAPI301 tamam\n'), b
        srv.shutdown()
    kapi = {}
    with pcap.open('rb') as f:
        for p in pcap_kayitlari(f):
            if p.protokol == 6 and p.hedef_port == uc and p.bayrak & 18 == 2:
                kapi.setdefault((p.kaynak_port, p.sira))
    xs = [k for k, _ in kapi]
    assert len(xs) == 18 and min(xs) >= 49152, xs
    for i in range(0, 18, 6):
        assert len(set(xs[i:i+6])) == 6, xs
    ardisik = sum(b-a == 1 for a, b in zip(xs, xs[1:]))
    # 17 komşu çiftin rastgele seçimde ikisinin birden ardışık olma olasılığı 10^-6'dan küçüktür.
    assert ardisik <= 1 and max(xs)-min(xs) > 4096, xs
    print('KAPI301 OK', len(xs), 'bağlantı, aralık', min(xs), max(xs), 'ardışık', ardisik)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='kapi301-') as td:
        calistir(Path(td).resolve())
