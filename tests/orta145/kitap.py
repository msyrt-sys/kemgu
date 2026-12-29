"""Kitap kapısının argümansız çalıştırdığı örnekleri gerçek girdilerle de sına."""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path("tools/belge").resolve()))
from ornek_denetle import kaynaklari_yaz, oku


def dersleri_dene(derle, kos):
    ornekler = oku(Path("belgeler/kitap/16-programlar.md"))
    vakalar = {
        "yazdir_metin(arg_al(1))": [
            (["Ali Can"], "Ali Can"),
            (["ilk", "son"], "Bir ad ver."),
        ],
        "handle_gecerli_mi": [
            (["yok"], "okunamadı"),
            (["boş"], "boş dosya"),
            (["dolu"], "çay"),
        ],
    }
    for isaret, girdiler in vakalar.items():
        ornek, = (o for o in ornekler if isaret in o.kaynak)
        with tempfile.TemporaryDirectory(dir=Path("build").resolve()) as td:
            yer = Path(td)
            (yer / "boş").touch()
            (yer / "dolu").write_bytes("çay".encode())
            ikili, _ = derle(kaynaklari_yaz(ornek.kaynak, yer), yer)
            for args, beklenen in girdiler:
                gelen = kos([ikili, *args], yer)[0]
                if gelen != (beklenen + "\n").encode():
                    raise SystemExit(f"{ornek.yer} {args} beklenen {beklenen!r}, gelen {gelen!r}")
    print("Kitap 16 OK, 5 ek çağrı")

    # Son kutu, ayrı bir gösterim sürümüne dönüşmesin.
    son = oku(Path("belgeler/kitap/18-rota.md"))[-1]
    if son.kaynak != Path("examples/orta/rota/ana.kem").read_text(encoding="utf-8"):
        raise SystemExit("18. dersin son adımı ile rota farklı")
