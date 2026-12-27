"""Uzun USB kapısını tek konukta çalıştır. Eski kısa kapının zaman sınırı değişmez."""
from pathlib import Path
import sys

from usb_cikar_tak import kos

if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
