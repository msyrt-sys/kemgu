"""virt alçak ECAM üzerinde PL011 ve PCI 16550 konsollarını karşılaştır."""
from pathlib import Path

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, qmp_baglan, seri_oku
from calisma_dizini import calisma_dizini


def dene(w, imaj, arayuz):
    soket = w / 'pci.sock'
    log = w / 'pci.log'
    ek = ('-machine', 'highmem-ecam=off', '-chardev',
          f'socket,id=uart,path={soket},server=on,wait=off,logfile={log}',
          '-device', f'pci-serial,id=sol,chardev=uart,prog_if={arayuz}')
    with kabuk_ac(w, imaj, ek=ek) as (c, q, _):
        aygit, = [d for b in q.call('query-pci') for d in b['devices'] if d.get('qdev_id') == 'sol']
        bar, = aygit['regions']
        assert bar['size'] == 8 and bar['type'] == 'io'
        if arayuz == 2:
            assert bar['address'] == 4096, bar
            with qmp_baglan(soket, c.surec) as s:
                s.sendall(b'echo arm54\n')
                assert c.bekle(ISTEM) == b'echo arm54\narm54\n' + ISTEM
                c.komut('echo pl011', b'pl011\n')
                ham = bekle('PCI ikinci komut', lambda: seri_oku(log),
                            lambda b: b'\npl011\n' + ISTEM in b, sure=8, surec=c.surec)
                assert b'[1] BOOT OK' in ham and ham == c.seri.read_bytes()
        else:
            c.komut('echo pl011', b'pl011\n')
            assert bar['address'] == -1 and not seri_oku(log), bar
    print('ARM PCI seri', arayuz, 'geçti', flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='a54-') as tmp:
        for d in ('kemgu', 'codegen'):
            kok = Path(tmp) / d
            imaj = derle(kok, Path('build') / d, Path('build/kem_os_comb.kem'))
            for arayuz in (2, 0):
                dene(kok / str(arayuz), imaj, arayuz)
