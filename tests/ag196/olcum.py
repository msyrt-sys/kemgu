"""Dalga 186 TCP işini iki boyda ölç. TCG sayımı ile KVM süresini ayır."""
import argparse
from collections import Counter
from contextlib import contextmanager
import os
from pathlib import Path
import socket
import socketserver
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from time import sleep

from arm_ramfb_kahin import kabuk_ac
from olc import AG, KOK, parca
from pcap_oku import pcap_kayitlari
from surec_elf import derle
from yas115 import Sayac

KISA = 32768
UZUN = 4 * 1024 * 1024


def degistir(s, eski, yeni):
    assert s.count(eski) == 1, eski
    return s.replace(eski, yeni)


def kaynak_kodu(uzun):
    # İki ölçüm de aynı 17 yankıdan sonra başlar. Kısa iş 186 ile aynı.
    s = (KOK/'is.kem.in').read_text(encoding='utf-8')
    kod = parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
    kod += parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq')
    kod += s[s.index('işlev bildir'):s.index('işlev oku186')]
    kod += s[s.index('işlev tcp186'):s.index('    değişken i:', s.index('işlev kullanici_main'))]
    kod += '    ver tcp186(p,kag_sayi(ad,65535));\n}\n'
    if uzun:
        kod = degistir(kod, '    ver sis_kapat(fd);', '''
    sis_bayt_koy(p,0);
    i=0; bas=masa_profil_saat();
    iken i<128 {
        eğer kag_hepsini_yaz(fd,p,32768)!=32768 { ver 33; }
        i=i+1;
    }
    eğer sis_al(fd,p,1)!=1 veya sis_bayt_al(p)!=255 { ver 34; }
    bildir("buyuk ",bas);
    ver sis_kapat(fd);''')
    return kod


def program(w, uzun):
    kod = kaynak_kodu(uzun)
    kaynak = w/'akis.kem'
    kaynak.write_text(kod, encoding='utf-8', newline='')
    derle('build/codegen', kaynak, w/'akis.elf', arm=True)
    return {'bin': {'akis.elf': (w/'akis.elf').read_bytes()}}


def linux_derle(w):
    # 186'nın CLOCK_MONOTONIC_RAW, TCP_NODELAY ve CPU seçimini koru.
    s = (KOK/'linux.c').read_text(encoding='utf-8')
    s = degistir(s, '    aktar(fd, fd, 1);', '''    aktar(fd, fd, 1);
    veri[0] = 0;
    bas = simdi();
    for (int i = 0; i < 1024; i++) assert(write(fd, veri, 4096) == 4096);
    assert(read(fd, veri, 1) == 1 && veri[0] == 255);
    bildir("buyuk", bas);''')
    s = s[:s.index('    pid_t kim')]+'    long bas;\n'+s[s.index('    int fd = socket'):]
    subprocess.run(['cc', '-O2', '-std=c11', '-x', 'c', '-', '-o', w/'linux'],
                   input=s, text=True, check=True)


@contextmanager
def sunucu(uzun, say=None, geciktir=False):
    bitti = []
    ornek = bytes(range(256)) * (KISA // 256)

    class Es(socketserver.BaseRequestHandler):
        def handle(self):
            s = self.request
            s.settimeout(15)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            for i in range(17):
                assert s.recv(1) == bytes([i])
                if say and i == 16:
                    self.server.ilk = say.oku()
                s.sendall(bytes([i]))
            for n in ([KISA, UZUN] if uzun else [KISA]):
                b = bytearray()
                while len(b) < n:
                    parca = s.recv(min(n-len(b), KISA))
                    assert parca, len(b)
                    b.extend(parca)
                if say:
                    self.server.fark = say.fark(self.server.ilk)
                    self.server.ilk = say.oku()
                assert b == ornek * (n//KISA)
                if geciktir:
                    # Yalnız iz okuyucusunun olumlu denetiminde kullanılır.
                    sleep(0.04)
                s.sendall(b'\xff')
            bitti.append(1)

    with socketserver.TCPServer(('127.0.0.1', 0), Es) as t:
        t.timeout = 40
        th = Thread(target=t.handle_request, daemon=True)
        th.start()
        yield t
        th.join(2)
        assert bitti == [1]


def sayim(fark, pcap, port, uzun):
    with pcap.open('rb') as f:
        paket = [p for p in pcap_kayitlari(f) if p.protokol == 6 and p.hedef_port == port]
    boy = [len(p.yuk)-4*(p.yuk[12] >> 4) for p in paket]
    sonraki = None
    for p, n in zip(paket, boy, strict=True):
        if n:
            assert sonraki is None or p.sira == sonraki, (p.sira, sonraki)
            sonraki = (p.sira+n) & 0xffffffff
    boy = [n for n in boy if n]
    assert boy[:17] == [1]*17
    boy = boy[17:]
    if uzun:
        # İkinci akış ilk uygulama onayından sonra başlar.
        i = toplam = 0
        while toplam < KISA:
            toplam += boy[i]
            i += 1
        assert toplam == KISA
        boy = boy[i:]
    assert sum(boy) == (UZUN if uzun else KISA), (len(boy), sum(boy))
    adet = len(boy)
    simge = Counter()
    for k, n in fark.items():
        simge[k.split('/')[-1].split('.')[-1]] += n
    print('PCAP', Counter(boy), 'veri', adet, 'TCG', sum(simge.values()))
    print(simge.most_common(30))
    for ad, grup in (
            ('Sağlama ve okuma', ('av_tx_toplam', 'ag_saglama', 'ag_be16')),
            ('Kopya', ('ag_kopyala', 'av_tx_kopya')),
            ('Kuyruk', ('av_tcp_toplu', 'arm_ag_gonder', 'vnet_gonder', 'av_tx_tanim')),
            ('Çağrı', ('av_elf_tcp', 'kv_abi_ag'))):
        print(ad, {k: simge[k] for k in grup}, sum(simge[k] for k in grup))
    ag = sum(n for k, n in simge.items() if k.startswith(
        ('av_ag_', 'av_tcp_', 'av_tx_', 'kv_abi_ag', 'av_elf_tcp', 'arm_ag_', 'vnet_', 'ag_', 'tcp_', 'ip4_', 'eth_')))
    print('Ağ', ag, 'komut/paket', ag/adet)
    return ag, adet


def konuk(w, imaj, dosyalar, cpu, tcg, izle=False, uzun=False, geciktir=False, denetle=None):
    ek = ['-no-reboot']
    say = None
    if tcg:
        say = Sayac(w, imaj.with_suffix('.elf'))
        ek += say.ek + ['-object', f'filter-dump,id=iz,netdev=n0,file={w}/ag.pcap']
    with kabuk_ac(w/'q', imaj, dosyalar=dosyalar, ek=ek, ag=AG) as (c, q, _):
        vcpu, = q.call('query-cpus-fast')
        assert q.call('query-kvm')['enabled'] == (not tcg)
        if not tcg:
            os.sched_setaffinity(vcpu['thread-id'], {cpu})
        with sunucu(uzun or not (tcg or izle), say, geciktir) as t:
            port = t.server_address[1]
            b = c.komut(f'baslat akis {port}', sure=40)
            print(imaj, b)
            c.komut('sonuc', b'0\n')
        if denetle:
            denetle(w, q, imaj)
        if izle:
            from iz import rapor
            rapor(w, q, imaj)
    if tcg:
        return sayim(t.fark, w/'ag.pcap', port, uzun)
    satir = dict((k, int(v)) for k, v in (l.split() for l in b.decode().splitlines()))
    hz = satir.pop('hz')
    return {k: v*1e9/hz for k, v in satir.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--imaj', type=Path, default=Path('build/kem_os.img'))
    p.add_argument('--taban', type=Path)
    p.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    p.add_argument('--tekrar', type=int, default=1)
    p.add_argument('--say', action='store_true')
    p.add_argument('--uzun', action='store_true', help='--say ile 4 MiB say')
    p.add_argument('--iz', action='store_true')
    p.add_argument('--geciktir', action='store_true', help='--iz sırasında sunucu son yanıtı 40 ms tutsun')
    a = p.parse_args()
    assert not a.geciktir or a.iz
    assert a.say or (a.cpu in os.sched_getaffinity(0) and 0 <= a.cpu < 1024)
    assert not a.taban or (not a.iz and not a.say and a.taban.resolve() != a.imaj.resolve())
    assert a.tekrar > 0 and not (a.iz and a.say) and (not a.uzun or a.say)
    os.environ['KEMGU_ARM_HIZ'] = 'tcg' if a.say else 'kvm'
    with TemporaryDirectory(dir='build', prefix='ag196_') as d:
        w = Path(d).resolve()
        dosyalar = program(w, a.uzun or not (a.say or a.iz))
        if a.say:
            return konuk(w, a.imaj, dosyalar, a.cpu, True, uzun=a.uzun)
        if a.iz:
            from iz import hazirla
            return konuk(w, hazirla(w, a.imaj), dosyalar, a.cpu, False, True, geciktir=a.geciktir)
        linux_derle(w)
        sira = [a.imaj] if not a.taban else [a.taban, a.imaj]
        tablo = {k: [] for k in [*sira, 'Linux']}
        for i in range(a.tekrar):
            for j, imaj in enumerate(sira[::1 if i % 2 == 0 else -1]):
                yer = w/f't{i}-{j}'
                yer.mkdir()
                tablo[imaj].append(konuk(yer, imaj, dosyalar, a.cpu, False))
            with sunucu(True) as t:
                b = subprocess.check_output([w/'linux', str(t.server_address[1]), str(a.cpu)],
                                            text=True, timeout=30)
            print('Linux', b.splitlines())
            tablo['Linux'].append({k: int(v) for k, v in (l.split() for l in b.splitlines())})
        for ad in ('tcp', 'tcp_akis', 'buyuk'):
            print(ad, {str(k): median(x[ad] for x in satir)/(16 if ad == 'tcp' else 1)
                       for k, satir in tablo.items()})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
