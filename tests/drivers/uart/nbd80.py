"""Tek yerel QEMU için yazma geri önbelleği. FLUSH yanıtını kâhin serbest bırakır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
import os
import socket
import stat
import struct
from threading import Event
from time import monotonic


class Depo:
    def __init__(self, p, al, bildir):
        assert p.resolve().is_relative_to(Path('build').resolve()) and stat.S_ISREG(p.lstat().st_mode)
        self.p = p
        self.n = p.stat().st_size
        self.iz = []
        self.araliklar = []
        self.dur = -1
        self.al, self.bildir = al, bildir
        self.devam = Event()
        self.kesildi = False

    def sun(self, dinle):
        with dinle.accept()[0] as s, s.makefile('rb') as f, self.p.open('r+b', buffering=0) as disk:
            s.settimeout(45)
            # NBD fixed newstyle, NO_ZEROES. Yapılandırılmış yanıt yerine yalın yanıt.
            s.sendall(b'NBDMAGICIHAVEOPT'+struct.pack('>H', 3))
            kip, = struct.unpack('>I', f.read(4))
            while True:
                imza, tur, n = struct.unpack('>8sII', f.read(16))
                assert imza == b'IHAVEOPT' and n <= 65536
                if len(f.read(n)) != n:
                    raise EOFError("Eksik seçenek")
                if tur == 1:
                    s.sendall(struct.pack('>QH', self.n, 5)+bytes(0 if kip & 2 else 124))
                    break
                # NBD_REP_ERR_UNSUP, istemci EXPORT_NAME ile döner.
                s.sendall(struct.pack('>QIII', 0x3e889045565a9, tur, 0x80000001, 0))
            kirli = {}
            while True:
                h = f.read(28)
                if not h:
                    return
                imza, bayrak, istek, no, ofs, n = struct.unpack('>IHHQQI', h)
                assert imza == 0x25609513 and not bayrak and ofs+n <= self.n and n%512 == ofs%512 == 0
                yanit = b''
                if istek == 2:
                    return
                if istek == 0:
                    yanit = b''.join(kirli.get(i, os.pread(disk.fileno(), 512, i)) for i in range(ofs, ofs+n, 512))
                    assert len(yanit) == n
                else:
                    assert istek in (1, 3), istek
                    if istek == 1:
                        self.araliklar.append((ofs//512, (ofs+n)//512-1))
                    self.iz.append(ofs//512 if istek == 1 else -1)
                    if len(self.iz) == self.dur:
                        # Zaman damgasını yanıtı bekletmeden hemen önce gönder.
                        self.bildir.sendall(struct.pack('<d', monotonic()))
                        if not self.devam.wait(15):
                            raise TimeoutError("Yanıt kilidi")
                        if self.kesildi:
                            return
                    if istek == 1:
                        b = f.read(n)
                        assert len(b) == n
                        for i in range(0, n, 512):
                            kirli[ofs+i] = b[i:i+512]
                    else:
                        for i, b in kirli.items():
                            if os.pwrite(disk.fileno(), b, i) != 512:
                                raise OSError("Eksik sektör yazımı")
                        os.fsync(disk.fileno())
                        kirli.clear()
                s.sendall(struct.pack('>IIQ', 0x67446698, 0, no)+yanit)


@contextmanager
def aygit(d, p):
    yol = d/'nbd.sock'
    al, bildir = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
    with al, bildir, socket.socket(socket.AF_UNIX) as soket, ThreadPoolExecutor(1) as havuz:
        depo = Depo(p, al, bildir)
        soket.bind(str(yol))
        soket.listen(1)
        soket.settimeout(10)
        islem = havuz.submit(depo.sun, soket)
        try:
            yield depo, ('if=none,id=d,cache=writeback,driver=blkdebug,image.driver=nbd,'
                         f'image.server.type=unix,image.server.path={yol}')
        finally:
            depo.devam.set()
            islem.result(timeout=50)
