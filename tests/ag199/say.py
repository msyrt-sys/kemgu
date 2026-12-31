"""Gerçek imajın sayaçlarını tek QMP duruşunda oku."""
import subprocess


def oku(w, q, imaj):
    nm = subprocess.check_output(['llvm-nm', '-S', imaj.with_suffix('.elf')], text=True)
    alan = {}
    for satir in nm.splitlines():
        x = satir.split()
        if len(x) == 4 and x[3] in ('av_tx_bildirim', 'av_rx_bildirim', 'av_tx_paket', 'av_tx_n',
                                   'av_tx_ariza', 'av_rx_tek', 'av_rx_tutulan', 'av_tx_oz'):
            alan[x[3]] = (int(x[0], 16), int(x[1], 16))
    assert len(alan) == 8, alan
    bas = min(a for a, n in alan.values())
    son = max(a+n for a, n in alan.values())
    yol = w/'sayac.bin'
    yol.unlink(missing_ok=True)
    q.call('stop')
    try:
        q.call('pmemsave', {'val': bas, 'size': son-bas, 'filename': str(yol.resolve())})
    finally:
        q.call('cont')
    veri = yol.read_bytes()
    assert len(veri) == son-bas
    sonuc = {k: int.from_bytes(veri[a-bas:a-bas+n], 'little') for k, (a, n) in alan.items()}
    print('QMP', sonuc)
    assert sonuc['av_tx_n'] >= 256 and sonuc['av_tx_ariza'] == 0
    return sonuc
