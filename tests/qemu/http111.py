"""ARM64 kabuğunun `sunucu http` komutu art arda ve aynı anda gelen bağlantıları yeniden iletim beklemeden kabul eder.

Ölçü süre değil, QEMU'nun kaydettiği TCP kesitleridir: hiçbir SYN, veri ya da FIN yinelenmez.
"""
from collections import defaultdict
from contextlib import ExitStack, closing
from pathlib import Path
import re
import shutil
import socket
import struct
from tempfile import TemporaryDirectory

from bekle import bekle, vcpu_saati
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac

VERI = bytes(range(256))*12
PORT = 8080
FIN, SYN = 1, 2


def kesitler(yol):
    """(istemci portu, konuktan mı, bayraklar, sıra, onay, veri boyu)"""
    b = yol.read_bytes()
    if len(b) < 24:
        return None
    ofs, sonuc = 24, []
    while ofs+16 <= len(b):
        n = struct.unpack_from('<I', b, ofs+8)[0]
        # QEMU kaydı yazarken başlık gövdeden önce görünebilir.
        if ofs+16+n > len(b):
            return None
        f = b[ofs+16:ofs+16+n]
        ofs += 16+n
        if f[12:14] != b'\x08\0' or f[23] != 6:
            continue
        h = 14+(f[14] & 15)*4
        kaynak, hedef, sira, onay, boy, bayrak = struct.unpack_from('>HHIIBB', f, h)
        if PORT in (kaynak, hedef):
            veri = struct.unpack_from('>H', f, 16)[0]-(h-14)-(boy >> 4)*4
            sonuc.append((hedef if kaynak == PORT else kaynak, kaynak == PORT, bayrak, sira, onay, veri))
    return sonuc if ofs == len(b) else None


def iste(s):
    s.sendall(b'GET /A.BIN HTTP/1.1\r\nHost: a\r\n\r\n')


def yanit(s, kapanana_dek=True):
    d = b''
    while True:
        bas, _, govde = d.partition(b'\r\n\r\n')
        if not kapanana_dek and len(govde) >= len(VERI):
            break
        x = s.recv(65536)
        if not x:
            break
        d += x
    assert bas.startswith(b'HTTP/1.1 200 ') and govde == VERI, (bas, len(govde))


def denetle(tel, n, surec=None, saat=None):
    bag = defaultdict(list)
    son_syn = {}
    if surec is None:
        kayit = kesitler(tel)
        assert kayit is not None, 'son PCAP kaydı eksik'
    else:
        # Tam kayıtların sayısını veya içeriğini yeniden deneme.
        kayit = bekle('PCAP yazımı', lambda: kesitler(tel), lambda v: v is not None,
                      surec=surec, saat=saat, bildirim=tel)
    for port, *kesit in kayit:
        konuk, bayrak, sira = kesit[:3]
        # Konak kapanan bağlantının portunu yeniden verebilir: yeni sıra numaralı SYN yeni bağlantıdır.
        if not konuk and bayrak & SYN:
            son_syn[port] = sira
        bag[port, son_syn.get(port)].append(kesit)
    assert len(bag) == n, (len(bag), n)
    kesisen = 0
    for port, ks in bag.items():
        # İstemci, konuğun FIN'i kendisininkiyle kesişince FIN'ini yeni onayla yineler. Onay da aynıysa süresi dolmuştur.
        dolu = [(konuk, sira, veri, bayrak & (SYN | FIN), 0 if konuk else onay)
                for konuk, bayrak, sira, onay, veri in ks if veri or bayrak & (SYN | FIN)]
        assert len(set(dolu)) == len(dolu), (port, 'kesit yinelendi', dolu)
        kesisen += sum(not konuk and bayrak & FIN for konuk, bayrak, *_ in ks)//FIN > 1
    print(f'{n} bağlantı, {sum(map(len, bag.values()))} kesit, yineleme 0; kesişen kapanış {kesisen}', flush=True)


def kos(w, img):
    tel = w/'tel.pcap'
    net = ('-netdev', f'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:{PORT}', '-device', 'virtio-net-device,netdev=n0',
           '-object', f'filter-dump,id=f0,netdev=n0,file={tel}')
    n = 0
    with kabuk_ac(w/'vm', img, dosyalar={'VERI': {'A.BIN': VERI}}, ag=net) as (s, q, _):
        yon = q.call('human-monitor-command', {'command-line': 'info usernet'})
        adres = '127.0.0.1', int(re.search(r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)', yon)[1])

        def baglan():
            nonlocal n
            n += 1
            return closing(socket.create_connection(adres, timeout=60))

        saat = vcpu_saati(q)
        s.yaz(b'sunucu http /ev/VERI\n')
        s.bekle(b'HTTP dinliyor 8080\n')
        # İstemci ya konuğun FIN'ini bekler ya da gövde tamamlanınca kendi FIN'ini yollar.
        # İkincisinde iki FIN yolda kesişebilir. İki yolda da yeni SYN eski bağlantının son kesitlerine yapışır.
        for kapanana_dek, adet in ((True, 3), (True, 57), (False, 60)):
            for _ in range(adet):
                with baglan() as c:
                    iste(c)
                    yanit(c, kapanana_dek)
            denetle(tel, n, s.surec, saat)
        # Altı istek birden. İstemciler yanıttan sonra da açık kalır, yuva FIN'lerini beklemeden sıradakine geçer.
        for _ in range(5):
            with ExitStack() as acik:
                hepsi = []
                for _ in range(6):
                    hepsi.append(acik.enter_context(baglan()))
                    iste(hepsi[-1])
                for c in hepsi:
                    yanit(c)
            denetle(tel, n, s.surec, saat)
        # İstek yollamadan duran bağlantı sıradakileri kilitleyemez.
        with baglan(), baglan() as c:
            iste(c)
            yanit(c)
        denetle(tel, n, s.surec, saat)
        s.yaz(b'\x03')
        s.bekle(ISTEM)
        q.call('quit')
        assert s.surec.wait(timeout=15) == 0
    # Son FIN'den sonra gelen kesitler de aynı yineleme denetiminden geçer.
    denetle(tel, n)


if __name__ == '__main__':
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): ARM64 HTTP sunucusunun ardışık bağlantıları')
    else:
        with TemporaryDirectory(dir='build', prefix='h111-') as tmp:
            kos(Path(tmp).resolve(), Path('build/kem_os.img').resolve())
