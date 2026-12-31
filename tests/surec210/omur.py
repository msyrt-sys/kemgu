"""Aynı açılışta ısınma ve 2000 çocuk. Duran konuğun öbeğini konaktan say."""
import re
from struct import unpack_from

from bekle import bekle
from olc210 import KOK, D, oku, derle207
from surec_kahin import fiziksel_cerceve_haritasi


def program(w, arm):
    s = oku(D/'omur.kem.in')
    if not arm:
        s = s.replace('/ev/', '/diskler/usb0p2/')
    return derle207(w, arm, {'o': s, 'bos': oku(KOK/'bos.kem.in')})


def durum(arm, q, sim, mem):
    def say(ad):
        return int.from_bytes(mem(sim[ad], 8), 'little')
    q.call('stop')
    try:
        if not arm:
            # KABUK_HAZIR, ke_ciz ve ke_girdi öncesinde çıkar. Yalnız iki
            # vCPU da boşta durduğunda aynı anın öbek zincirini say.
            yazmac = q.call('human-monitor-command', {'command-line': 'info registers -a'})
            hlt = re.findall(r'\bHLT=([01])\b', yazmac)
            assert len(hlt) == 2, yazmac
            if '0' in hlt:
                return None
        if arm:
            bos = say('ael_bos')
            assert bos == 3584, 'boş çerçeve'
            assert not any(mem(say('ael_sahip'), bos*8))
            assert not any(mem(say('ael_isler'), 64))
            pid = say('ael_son_pid')
        else:
            _, bos = fiziksel_cerceve_haritasi(mem, say('uefi_surec_ayirici'))
            assert not say('kxs_havuz_dolu') and not say('uefi_hazir_taban')
            pid = say('kxs_pid_son')
        assert not any(mem(say('kg_elf_depo')+i*16, 8) != bytes(8) for i in range(8))
        bas, son = sim['__heap_start'], say('kem_bump')
        assert bas < son <= sim['__heap_end']
        heap = mem(bas, son-bas)
        p = say('kem_bos')
        gorulen = set()
        canli = len(heap)
        while p:
            assert bas <= p <= son-16 and p % 16 == 0 and p not in gorulen
            gorulen.add(p)
            n, ileri = unpack_from('<QQ', heap, p-bas)
            assert 16 <= n <= son-p and n % 16 == 0
            canli -= n
            p = ileri
        assert canli > 0
        return pid, (bos, canli, len(heap))
    finally:
        q.call('cont')


def dene(arm, q, sim, mem, uart):
    def kos(n):
        k = 'baslat o' if arm else 'calistir /diskler/usb0p2/bin/o.elf'
        uart.gonder(f'{k} {n:04d}'.encode()+(b'\n' if arm else b'\r'))
        b = uart.bekle(b'kemgu> ' if arm else b'KABUK_HAZIR\n', 90)
        assert f'OMUR210 {n}\n'.encode() in b, b
        if arm:
            uart.gonder(b'sonuc\n')
            assert uart.bekle(b'kemgu> ') == b'sonuc\n0\nkemgu> '
        else:
            assert re.search(rb'\[o.elf pid=\d+ cikis=0\]', b), b
        if arm:
            p, veri = durum(arm, q, sim, mem)
        else:
            p, veri = bekle('Öbek ölçümünde iki vCPU boşta', lambda: durum(arm, q, sim, mem),
                            sure=5, surec=uart.surec)
        print('OMUR210', arm, n, p, veri, flush=True)
        return p, (*veri, int(re.search(rb'BOS210 (\d+)', b)[1]))
    kos(16)
    p, ilk = kos(16)
    s, son = kos(2000)
    assert s-p == 2001 and ilk == son, (p, s, ilk, son)
