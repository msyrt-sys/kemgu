"""Hatalı komuta verilen yanıtı ve süreç çıkışını seri hattan oku."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import re

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from dalga58_pxe import derle
from surec_elf import derle as elf
from surec_imaj import imajlar

KABUK = {"isler x": "isler arguman almaz", "kimlik x": "kimlik arguman almaz",
         "ortam x": "ortam arguman almaz", "echo $()": "komut ikame bos"}
PROGRAM = {
    "alanla -f": "HATA alanla ifade dosyasi", "alanla x": "HATA alanla ifade",
    "alanla x a b": "HATA alanla arguman sayisi", "cevir a": "HATA cevir kaynak hedef",
    "cevir z-a x": "HATA cevir ters aralik", "degistir -f": "HATA degistir ifade dosyasi",
    "degistir x a b": "HATA degistir arguman sayisi", "grep x yok": "HATA grep dosya",
    "kes -f": "HATA kes secenek degeri", "kes -f 1 yok": "HATA kes dosya",
    "kes -f 1 a b": "HATA kes bir dosya bekliyor", "say yok": "HATA say dosya",
    "say a b": "HATA say bir dosya bekliyor", "sort a b": "HATA sort bir dosya bekliyor",
    "sort -t a -t b": "HATA sort bir ayrac bekliyor",
}


DOSYALAR = {
    "zson.txt": b"ilk\nson\n",
    "zveri.txt": b"10,armut\n2,elma\n2,elma\n",
    "zyaz.txt": b"{print $2}\n",
    "zdeg.txt": b"s/son/bitti/\n",
}
OLUMLU = {
    "tail -n 1 zson.txt": "son\n",
    "grep son zson.txt": "son\n",
    "grep -niv SON zson.txt": "1:ilk\n",
    "say -lwc zson.txt": "2 2 8 zson.txt\n",
    "sort -r zson.txt": "son\nilk\n",
    "sort -nu -t , -k 1 zveri.txt": "2,elma\n10,armut\n",
    "kes -d , -f 2 zveri.txt": "armut\nelma\nelma\n",
    "alanla -F , -f zyaz.txt zveri.txt": "armut\nelma\nelma\n",
    "degistir -f zdeg.txt zson.txt": "ilk\nbitti\n",
}


def araclar(w):
    sonuc = {}
    for ad in sorted({s.split()[0] for s in PROGRAM | OLUMLU}):
        hedef = w / (ad + ".elf")
        elf("build/kemgu", Path("test/kullanici", ad + ".kem"), hedef)
        sonuc[hedef.name] = hedef.read_bytes()
    return sonuc


def cikis(komut, ileti, kod):
    ad = komut.split()[0]
    desen = re.escape(ileti.encode()) + rf"\[{ad}\.elf pid=[1-9][0-9]* cikis={kod}\]\n".encode()

    def dogrula(veri):
        if not re.fullmatch(desen, veri):
            raise ValueError((komut, veri, desen))
    return dogrula


def dene(c):
    satirlar = Path("tests/belge97/ileti.tsv").read_text(encoding="utf-8").splitlines()[1:]
    iletiler = {eski: yeni for _, eski, yeni in (s.split("\t") for s in satirlar)}
    for komut, eski in KABUK.items():
        c.run(komut, ("HATA " + iletiler[eski] + "\n").encode())
    for komut, eski in PROGRAM.items():
        c.run("baslat " + komut, cikis(komut, iletiler[eski] + "\n", 2))
    c.run("cd /diskler/usb0p2/veri")
    for komut, beklenen in OLUMLU.items():
        c.run("baslat " + komut, cikis(komut, beklenen, 0))
    print(f"İletiler: {len(KABUK)} kabuk, {len(PROGRAM)} program hatası, {len(OLUMLU)} başarılı çağrı")


if __name__ == "__main__":
    bas = monotonic()
    with TemporaryDirectory(dir="build", prefix="ileti-") as td, ThreadPoolExecutor(2) as havuz:
        w = Path(td).resolve()
        cekirdek = havuz.submit(derle, w, "kemgu")
        dosyalar = araclar(w)
        cekirdek.result()
        usb, nvme, sata = imajlar(w, dosyalar, dosyalar=DOSYALAR)
        with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, s):
            kabuk = BoruConsole(w, q, p, s)
            dene(kabuk)
            kabuk.shutdown()
    print(f"İletiler {monotonic()-bas:.1f} sn")
