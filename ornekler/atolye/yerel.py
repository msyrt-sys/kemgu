"""Standart kitaplıkta TCP dinleyicisi olmadığı için yalnız taşıma burada."""
import argparse
import socket
import subprocess
import sys

ADRES = "127.0.0.1"


def ilet(ikili, kip, veri):
    p = subprocess.run([ikili, kip, "--dosya", "-"], input=veri,
                       stdout=subprocess.PIPE, check=True, timeout=4)
    # Komut satırı aracının eklediği tek LF'yi ayır, gövdeye dokunma.
    return p.stdout.removesuffix(b"\n")


def oku(bag, istek):
    bag.settimeout(4)
    veri = bytearray()
    while len(veri) <= 65536:
        parca = bag.recv(4096)
        if not parca:
            break
        veri.extend(parca)
        if istek and b"\r\n\r\n" in veri:
            break
    if len(veri) > 65536:
        raise ValueError("ileti büyük")
    return bytes(veri)


def sun(ikili, dinleyici):
    dinleyici.settimeout(30)
    bag, _ = dinleyici.accept()
    with bag:
        bag.sendall(ilet(ikili, "sun", oku(bag, True)))


def al(ikili, port, yol):
    istek = ilet(ikili, "istek", yol.encode())
    with socket.create_connection((ADRES, port), timeout=4) as bag:
        bag.sendall(istek)
        return ilet(ikili, "yanit", oku(bag, False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ikili")
    p.add_argument("kip", choices=["sun", "al"])
    p.add_argument("port", type=int)
    p.add_argument("yol", nargs="?", default="/")
    a = p.parse_args()
    if a.kip == "sun":
        with socket.socket() as dinleyici:
            dinleyici.bind((ADRES, a.port))
            dinleyici.listen(1)
            print(dinleyici.getsockname()[1], flush=True)
            sun(a.ikili, dinleyici)
    else:
        sys.stdout.buffer.write(al(a.ikili, a.port, a.yol) + b"\n")
