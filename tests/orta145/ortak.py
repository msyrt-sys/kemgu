"""Bağımsız karşılıkların ortak komut satırı."""
import sys
from pathlib import Path


def basla(isle):
    try:
        if len(sys.argv) == 2:
            ham = sys.argv[1].encode()
        elif len(sys.argv) == 3 and sys.argv[1] == "--dosya":
            ham = Path(sys.argv[2]).read_bytes()
            if b"\0" in ham:
                raise ValueError("dosya")
        else:
            raise ValueError("girdi")
        if len(ham) > 16384:
            raise ValueError("boy")
        sonuc = isle(ham.decode())
    except UnicodeError:
        sonuc = "HATA UTF-8"
    except OSError:
        sonuc = "HATA dosya"
    except ValueError as hata:
        sonuc = "HATA " + str(hata)
    sys.stdout.buffer.write((sonuc + "\n").encode())
