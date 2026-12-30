"""Başvuru kapısı, depo kökünden çalışır."""
import time

import kosum
import boz
import iz
import sayfalar


def ana():
    bas = time.monotonic()
    ms = kosum.belge.moduller()
    html = sayfalar.dene(ms)
    kosum.dene(ms)
    iz.dene(ms)
    boz.dene(ms, html)
    print(f"BAŞVURU260 OK {time.monotonic() - bas:.2f} sn")


if __name__ == "__main__":
    ana()
