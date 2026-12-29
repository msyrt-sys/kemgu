"""Ters akış. Her bayt konukta karşılaştırılır. Son onay koşumu bitirir."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import socket
import socketserver
from statistics import median
from tempfile import TemporaryDirectory
from threading import Thread

from arm_ramfb_kahin import kabuk_ac
from olcum import AG, KISA, UZUN, kaynak_kodu, degistir
from surec_elf import derle
from say import oku
from yas115 import Sayac


def istemci(w, uzun):
    yol = w/'akis.kem'
    s = kaynak_kodu(False)
    s = s[:s.index('    i=0;\n    iken i<32768')] + '''
    i=0;
    iken i<TUR {
        değişken n: tam64=32768;
        eğer i==1 { n=4194304; }
        değişken j: tam64=0;
        sis_bayt_koy(p,42);
        bas=masa_profil_saat();
        eğer sis_gonder(fd,p,1)!=1 { ver 32; }
        iken j<n {
            değişken hedef: tam64=n-j;
            eğer hedef>1048576 { hedef=1048576; }
            değişken k: tam64=0;
            iken k<hedef {
                değişken boy: tam64=hedef-k;
                eğer boy>16384 { boy=16384; }
                değişken r: tam64=sis_al(fd,p+k,boy);
                eğer r<=0 veya r>boy { ver 33; }
                k=k+r;
            }
            k=0;
            iken k<hedef {
                eğer sis_bayt_al(p+k)!=(((j+k+(j+k)/239)&255) olarak tam32) { ver 34; }
                k=k+1;
            }
            j=j+hedef;
        }
        eğer i==0 { bildir("kisa ",bas); } değilse { bildir("uzun ",bas); }
        sis_bayt_koy(p,255);
        eğer sis_gonder(fd,p,1)!=1 { ver 35; }
        i=i+1;
    }
    ver sis_kapat(fd);
}

''' + s[s.index('işlev kullanici_main'):]
    yol.write_text(degistir(s, 'i<TUR', 'i<2' if uzun else 'i<1'), encoding='utf-8', newline='')
    derle('build/codegen', yol, w/'akis.elf', arm=True)
    return {'bin': {'akis.elf': (w/'akis.elf').read_bytes()}}


@contextmanager
def sunucu(veri, say):
    bitti = []

    class Es(socketserver.BaseRequestHandler):
        def handle(self):
            s = self.request
            s.settimeout(30)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            for i in range(17):
                assert s.recv(1) == bytes([i])
                s.sendall(bytes([i]))
            for n in ([KISA, UZUN] if len(veri) == UZUN else [KISA]):
                assert s.recv(1) == b'*'
                if say:
                    ilk = say.oku()
                s.sendall(veri[:n])
                assert s.recv(1) == b'\xff'
                if say:
                    self.server.komut = sum(say.fark(ilk).values())
            bitti.append(1)

    with socketserver.TCPServer(('127.0.0.1', 0), Es) as t:
        t.timeout = 45
        th = Thread(target=t.handle_request, daemon=True)
        th.start()
        yield t
        th.join(3)
        assert bitti == [1]


def al(w, imaj, girdi, veri, cpu, tcg=False):
    ek = ['-no-reboot']
    say = None
    if tcg:
        say = Sayac(w, imaj.with_suffix('.elf'))
        ek += say.ek
    with kabuk_ac(w/'q', imaj, dosyalar=girdi, ek=ek, ag=AG) as (c, q, _):
        vcpu, = q.call('query-cpus-fast')
        assert q.call('query-kvm')['enabled'] == (not tcg)
        if not tcg:
            os.sched_setaffinity(vcpu['thread-id'], {cpu})
        with sunucu(veri, say) as t:
            b = c.komut(f'baslat akis {t.server_address[1]}', sure=45)
            print(imaj, b)
            c.komut('sonuc', b'0\n')
        if imaj == Path('build/kem_os.img'):
            sayac = oku(w, q, imaj)
            assert sayac['av_rx_tek'] == 17 + len(veri) + (KISA if len(veri) == UZUN else 0)
            assert sayac['av_rx_tutulan'] == 0
            if tcg:
                ust = 3200 if len(veri) == UZUN else 72
                assert 0 < sayac['av_tx_bildirim'] <= sayac['av_tx_paket'] <= ust
                assert 0 <= sayac['av_rx_bildirim'] <= ust
        if say:
            return t.komut
        deger = {k: int(x) for k, x in (s.split() for s in b.decode().splitlines())}
        return [deger[k]*1000/deger['hz'] for k in ('kisa', 'uzun')]


def desen(n):
    return bytes((i+i//239)&255 for i in range(n))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    p.add_argument('--tekrar', type=int, default=1)
    p.add_argument('imaj', nargs='+', type=Path)
    a = p.parse_args()
    os.environ['KEMGU_ARM_HIZ'] = 'kvm'
    with TemporaryDirectory(dir='build', prefix='rx199-') as d:
        w = Path(d).resolve()
        girdi = istemci(w, True)
        veri = desen(UZUN)
        tablo = {k: [] for k in a.imaj}
        for i in range(a.tekrar):
            for j, k in enumerate(a.imaj[::1 if i % 2 == 0 else -1]):
                yer = w/f't{i}-{j}'
                yer.mkdir()
                tablo[k].append(al(yer, k, girdi, veri, a.cpu))
        for k, satir in tablo.items():
            print(k, 'RX ms', list(map(median, zip(*satir))))
