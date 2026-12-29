"""Paketin seri uçlarını sırayla aç, komut yanıtını ve kapanışı bekle."""
import os
import selectors
import subprocess
from time import monotonic


def konuk(komut, dizin, ortam, satirlar):
    arm = komut[-1] == "aarch64"
    istem = b"kemgu> " if arm else b"KABUK_HAZIR\n"
    with subprocess.Popen(komut, cwd=dizin, env=ortam, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as p, \
            selectors.DefaultSelector() as sec:
        sec.register(p.stdout, selectors.EVENT_READ)

        def bekle():
            son = monotonic() + 150
            veri = bytearray()
            while sec.select(max(0, son - monotonic())):
                parca = os.read(p.stdout.fileno(), 65536)
                if not parca or monotonic() > son:
                    break
                veri.extend(parca)
                if veri.endswith(istem):
                    return bytes(veri).replace(b"\r\n", b"\n")
            raise RuntimeError(f"{komut}: seri uç durdu {veri[-500:]!r}")

        try:
            acilis = bekle()
            if acilis.count(istem) != 1 or (not arm and acilis.count(b"KEMGU EFI GIRIS") != 1):
                raise ValueError(f"Açılış yinelendi: {acilis[-500:]!r}")
            p.stdin.write(satirlar[0] + b"\n")
            p.stdin.flush()
            yanit = bekle()
            if yanit.count(b"\npaket143\n") != 1:
                raise ValueError(f"Yanlış kabuk yanıtı: {yanit!r}")
            p.stdin.write(satirlar[1] + b"\n")
            p.stdin.flush()
            son = p.communicate(timeout=30)[0]
            if p.returncode or b"KEMGU EFI GIRIS" in son or istem in son:
                raise ValueError(f"Kapanış hatası: {son[-300:]!r}")
            print(komut[-1], "tek açılış, paket143, kapanış OK", flush=True)
        finally:
            if p.poll() is None:
                p.kill()
