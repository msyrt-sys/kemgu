"""Güncel kitaplığı ve araçları taze ikililerle denetle."""
import time

import aritmetik
import boz
import esler
import gunluk


if __name__ == "__main__":
    bas = time.monotonic()
    aritmetik.denetle()
    esler.denetle()
    gunluk.denetle()
    boz.denetle()
    print(f"TUTAR266 OK {time.monotonic() - bas:.2f} sn")
