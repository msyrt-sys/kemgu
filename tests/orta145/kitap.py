"""Kitap kapısının argümansız çalıştırdığı örnekleri gerçek girdilerle de sına."""
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path("tools/belge").resolve()))
from ornek_denetle import kaynaklari_yaz, oku


def dizini_dene():
    # Çapaların varlığını calistir_belge_baglari denetler.
    kitap = Path("belgeler/kitap/01-baslangic.md").read_text(encoding="utf-8")
    dizin = kitap.split("## Nasıl yaparım?\n", 1)[1].split("\n## ", 1)[0]
    satirlar = [s for s in dizin.splitlines() if s.startswith("| ")]
    isler = set()
    for s in satirlar[1:]:
        m = re.fullmatch(r"\| (.+?) \| \[(\d\d) · .+?\]\(\2-[^#]+[.]md#[^ )]+\) \|", s)
        if not m or m[1] in isler:
            raise SystemExit(f"Dizin satırı bozuk veya yinelenmiş {s}")
        isler.add(m[1])
    if len(isler) < 40:
        raise SystemExit("Nasıl yaparım dizininde 40 iş olmalı")
    print(f"Kitap dizini OK, {len(isler)} iş")


def dersleri_dene(derle, kos):
    dizini_dene()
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
    ders = Path("belgeler/kitap/18-rota.md")
    adimlar = oku(ders)
    if len(adimlar) < 4 or any(o.tur != "kos" for o in adimlar):
        raise SystemExit("Rota dersi en az dört çalışır adım gerektiriyor")
    son = adimlar[-1]
    if son.kaynak != Path("examples/orta/rota/ana.kem").read_text(encoding="utf-8"):
        raise SystemExit("18. dersin son adımı ile rota farklı")
    # Komut satırından verilen örnek için kitaptaki çizimi de karşılaştır.
    harita, beklenen = re.findall(r"```text\n(.*?)\n```", ders.read_text(encoding="utf-8"), re.S)
    with tempfile.TemporaryDirectory(dir=Path("build").resolve()) as td:
        yer = Path(td)
        ikili, _ = derle(kaynaklari_yaz(son.kaynak, yer), yer)
        gelen = kos([ikili, harita], yer)[0]
        if gelen != (beklenen + "\n").encode():
            raise SystemExit(f"Rota çizimi farklı {gelen!r}")
    print(f"Kitap 18 OK, {len(adimlar)} adım ve örnek harita")
