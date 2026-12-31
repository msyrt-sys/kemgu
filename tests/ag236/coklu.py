"""Gerçek x86 kabuğuna özel Unix soketinden 1, 8 ve 32 TCP akışı."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/cekirdek207')
import olc207 as q
from ag_es import EthernetEs, TcpEs
from ag_tcp_kahin import MAC, MASKE, MSS
from yas115 import Sayac


def olc(w, pc, adet=256):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    say = Sayac(w, pc/'k.elf')
    sonuc = {}
    with EthernetEs(dizin=w) as hat:
        ag = ['-netdev', hat.qemu_netdev(), '-device', f'e1000,netdev=n0,mac={MAC.hex(":")}']
        with q.pc_ac(w/'q', pc, {}, 1, say.ek, ag) as (m, p, seri), seri.open('rb') as f:
            c = q.Console(w/'q', m, p, seri)
            assert len(m.call('query-cpus-fast')) == 1 and not m.call('query-kvm')['enabled']
            f.seek(0, 2)
            uart = q.SeriAkis(p, f)
            assert b'AG AYAR OK' in q.seri_komut(uart, 'ag ayarla 192.0.2.2/24 192.0.2.1')
            assert b'TCP dinle 9001 32' in q.seri_komut(uart, 'ag tcp dinle 32')
            es = TcpEs(hat, MAC)
            akis = {}

            def oku(ad, n=8):
                return int.from_bytes(c.mem(c.symbols[ad], n), 'little')

            def tur(port, i):
                seq, ack = akis[port]
                b = port.to_bytes(2, 'big') + i.to_bytes(2, 'big') + bytes(range(60))
                es.yolla(port, 9001, seq, ack, 24, b)
                r, veri = es.al()
                assert (r.hedef_port, r.kaynak_port, r.bayrak, r.sira, r.onay, veri) == (
                    port, 9001, 24, ack & MASKE, (seq+len(b)) & MASKE, b), (port, i, r, veri)
                akis[port] = seq+len(b), ack+len(b)

            for n in (1, 8, 32):
                for j in range(len(akis), n):
                    port = 17001+j
                    seq = 0xfffff060+j
                    es.yolla(port, 9001, seq, 0, 2, sec=MSS)
                    r, b = es.al()
                    assert r.hedef_port == port and r.bayrak == 18 and r.onay == seq+1 and not b
                    akis[port] = seq+1, r.sira+1
                    tur(port, 0)
                assert oku('ag_tcp_etkin', 4) == n
                # Her eş bir önceki yankıyı sonraki veriyle onaylar.
                # İlk turda da eşit sayıda onaysız kesit bulunur.
                for port in akis:
                    tur(port, 1)
                rx = oku('ag_rx_sayi')
                once = say.oku()
                for i in range(adet):
                    tur(17001+i%n, i+2)
                fark = say.fark(once)
                assert oku('ag_rx_sayi')-rx == adet and oku('ag_tcp_etkin', 4) == n
                def bedel(onek):
                    return sum(v for a, v in fark.items() if a.startswith('k/'+onek))/adet
                giris = bedel('ag_tcp_girdi')
                adim = bedel('ag_tcp_adim')
                toplam = bedel('ag_tcp_')+bedel('drivers.ag.tcp.')
                print(n, 'bağ', adet, 'yankı', giris, adim, toplam, flush=True)
                assert min(giris, adim) > 0 and toplam >= giris+adim
                sonuc[n] = toplam
            assert oku('ag_atilan') == oku('ag_tcp_tekrar') == 0
            for port, (seq, ack) in akis.items():
                es.yolla(port, 9001, seq, ack, 17)
                r, b = es.al()
                assert r.hedef_port == port and r.bayrak == 17 and not b
                assert r.onay == (seq+1) & MASKE and r.sira == ack & MASKE
                es.yolla(port, 9001, seq+1, ack+1, 16)
            from bekle import bekle
            bekle('TCP yuvaları', lambda: oku('ag_tcp_etkin', 4), lambda v: v == 0, sure=5, surec=p)
            c.expected = c.output()
            c.shutdown()
    return sonuc


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='c236-') as td:
        olc(Path(td).resolve(), Path(sys.argv[1]))
