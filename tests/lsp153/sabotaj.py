"""Kaynak ağacına dokunmadan, çalışan istemciyi tek kural bozarak sına."""
from pathlib import Path
import shutil
import subprocess
import tempfile

BOZ = [
    ("UTF-16", "character: p.character", "character: p.character - 1", "gerçek sunucuda"),
    ("tanı kaybı", "tanilar.set(d.uri, diagnostics.map", "tanilar.set(d.uri, [].map", "gerçek sunucuda"),
    ("sürüm", "version != null && version !== surum", "false", "sürümsüz"),
    ("gecikmiş tanım", "d.version === surum", "true", "sürümsüz"),
    ("asılı kapanış", "750);\n                await son", "5000);\n                await son", "asılı shutdown"),
    ("yeniden başlatma", "tekrar++ < 2", "tekrar++ < 3", "düşme sonrası"),
    ("tanım", "v.Location(v.Uri.parse(yer.uri), aralik(yer.range))",
     "v.Location(v.Uri.parse(yer.uri), aralik({start:p,end:p}))", "gerçek sunucuda"),
    ("ad", "aralik(e.range), e.newText", "aralik(e.range), 'yanlış'", "gerçek sunucuda"),
    ("komut", "komut('calistir')", "komut('--check')", "komutlar"),
    ("güven", "if (!alan.isTrusted)", "if (false)", "güven,"),
    ("kayıt", "if (diger !== d && uygun(diger))", "if (false)", "sürümsüz"),
    ("kapanış", "gonder('exit');", "gonder('çık');", "sürümsüz"),
    ("parçalı çerçeve", "kalan = kalan.subarray(bitis);", "kalan = Buffer.alloc(0);", "parçalı UTF"),
]


def ana():
    with tempfile.TemporaryDirectory(dir="build") as td:
        yol = Path(td) / "editor/vscode-kemgu/istemci.js"
        test = Path(td) / "tests/lsp153/istemci.test.js"
        yol.parent.mkdir(parents=True)
        test.parent.mkdir(parents=True)
        shutil.copyfile("tests/lsp153/istemci.test.js", test)
        shutil.copyfile("tests/lsp153/duzenleyici.js", test.with_name("duzenleyici.js"))
        kod = Path("editor/vscode-kemgu/istemci.js").read_text(encoding="utf-8")
        for ad, eski, yeni, desen in BOZ:
            if kod.count(eski) != 1:
                raise ValueError(ad)
            yol.write_bytes(kod.replace(eski, yeni).encode())
            subprocess.run(["node", "--check", yol], check=True)
            r = subprocess.run(["node", "--test", "--test-name-pattern=" + desen, test],
                               capture_output=True, timeout=15, encoding="utf-8")
            kirmizi = [s for s in r.stdout.splitlines() if s.startswith("not ok ")]
            if r.returncode != 1 or len(kirmizi) != 1 or desen not in kirmizi[0]:
                raise ValueError((ad, r))
            print(ad, r.returncode, kirmizi[0], flush=True)


if __name__ == "__main__":
    ana()
