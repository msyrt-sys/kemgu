"""Her bağlantıda farklı bir istek, tam yankı ve düzenli kapanış bekle."""
import socket


def baglan(adres, port, no):
    veri = f'kemgu-dayanim-{no:016d}\n'.encode()
    with socket.create_connection((adres, port), timeout=8) as c:
        c.sendall(veri)
        alinan = bytearray()
        while len(alinan) < len(veri):
            parca = c.recv(len(veri)-len(alinan))
            if not parca:
                break
            alinan.extend(parca)
        if alinan != veri:
            raise ValueError(f'TCP {no}: eksik veya yanlış yankı')
        c.shutdown(socket.SHUT_WR)
        if c.recv(1):
            raise ValueError(f'TCP {no}: fazladan veri')


def istemci(adres, port, dur):
    adet = 0
    while not dur.is_set():
        baglan(adres, port, adet+1)
        adet += 1
        dur.wait(.2)
    return adet
