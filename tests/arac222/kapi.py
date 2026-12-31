"""Gerçek istemci, derleyici ve proje araçlarıyla kısa sınamalar."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def editor():
    komut = ["node", "tests/arac222/gecikme.js"]
    subprocess.run(komut, check=True, timeout=60)
    kod = Path("editor/vscode-kemgu/istemci.js").read_bytes().decode()
    with tempfile.TemporaryDirectory(dir="build") as td:
        yol = Path(td) / "istemci.js"
        tekrar = "değişiklik veya tamamlama yinelendi"
        for eski, yeni, ileti in [
            ("const etkin = v.window.activeTextEditor?.document;", "const etkin = null;", tekrar),
            ("onceki.tur === tur", "false", tekrar),
            ("kayit.yer !== yer", "true", tekrar),
            ("son && !/", "false && son && !/", "artımlı sürüm veya aralık yanlış"),
            ("gecikenSurum ?? d.version", "d.version", "ara sürüm kayboldu"),
        ]:
            if kod.count(eski) != 1:
                raise ValueError(eski)
            yol.write_bytes(kod.replace(eski, yeni).encode())
            r = subprocess.run(komut, env=dict(os.environ, ISTEMCI222=str(yol)),
                               timeout=30, capture_output=True, encoding="utf-8")
            if r.returncode != 1 or ileti not in r.stderr:
                raise ValueError((eski, r))
            print("İstemci bozması yakalandı", eski, flush=True)


if __name__ == "__main__":
    if not shutil.which("node"):
        print("ATLANDI (node yok): arac222 editör")
        raise SystemExit(0)
    editor()
