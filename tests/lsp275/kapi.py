"""Kurulum paketinin gerçek sunucusunu ve VSIX içindeki istemciyi çalıştır."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = ["tests/lsp275", "tests/lsp255"]
from tani import ornekler
from paket import kur


BOZMALAR = [
    ("bildirimEkle(v, d, tani);", "", "bildirim sayısı"),
    ("satir.toString('utf8', 0, bayt).length", "bayt", "bildirim sütunu"),
    ("aralik(t.range), t.message,", "aralik(t.range), t.message.split('  Yardım:')[0],", "ileti ve yardım"),
    ("aralik(t.range), t.message,", "new v.Range(0,0,0,0), t.message,", "birinci konum"),
]


def boz(komut, istemci):
    kaynak = istemci.read_bytes().decode()
    yol = istemci.with_name("bozuk.js")
    for eski, yeni, hedef in BOZMALAR:
        if kaynak.count(eski) != 1:
            raise ValueError(f"Bozma noktası tek değil {eski}")
        yol.write_bytes(kaynak.replace(eski, yeni).encode())
        r = subprocess.run([yol if a == istemci else a for a in komut],
                           capture_output=True, timeout=12, encoding="utf-8")
        if r.returncode != 1 or "AssertionError" not in r.stderr or hedef not in r.stderr:
            raise ValueError((hedef, r.returncode, r.stderr))
        print("Kırmızı", hedef, flush=True)


def ana():
    with TemporaryDirectory(dir="build", prefix="lsp275-") as td:
        kok = Path(td).resolve()
        giris = kur(kok)
        istemci = kok / "istemci.js"
        ornek = kok / "veri.json"
        ornek.write_bytes(json.dumps(ornekler(kok), ensure_ascii=False).encode())
        komut = ["node", "tests/lsp275/editor.js", istemci, giris, ornek]
        subprocess.run(komut, check=True, timeout=20)
        boz(komut, istemci)


if __name__ == "__main__":
    ana()
