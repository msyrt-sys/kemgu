"""Konak paketini çöz ve C/self testleri için imzalı şekiller üret."""

from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def dizi(veri):
    return "[" + ",".join(f"{b} olarak dtam8" for b in veri) + "]"


def dene(w):
    anahtar = w / "test.key"
    acik = w / "test.pub"
    subprocess.run([sys.executable, "-B", "tools/codex/dalga41_paket.py", "anahtar",
                    anahtar, acik], check=True)
    cekirdek, uygulama = w / "k.elf", w / "ornek.elf"
    elf = struct.pack("<16sHHIQQQIHHHHHH", b"\x7fELF\x02\x01\x01", 2, 62, 1,
                      0, 0, 0, 0, 64, 56, 0, 0, 0, 0)
    cekirdek.write_bytes(elf + b"cekirdek")
    uygulama.write_bytes(elf + b"ornek")
    paket = w / "ornek.kgu"
    komut = [sys.executable, "-B", "tools/guncelleme/paketle.py", "--anahtar", anahtar,
             "--mimari", "x86_64", "--surum", "3", "--cekirdek", cekirdek,
             "--uygulama", uygulama]
    subprocess.run([*komut, paket], check=True)
    veri = paket.read_bytes()
    baslik, imaj = veri[:128], veri[128:]
    assert baslik[:32] == struct.pack("<8sHHIQQ", b"KEMUPD2\0", 1, 62, 0, 3, len(imaj))
    assert baslik[32:64] == sha256(imaj).digest()
    ozel = Ed25519PrivateKey.from_private_bytes(anahtar.read_bytes())
    ozel.public_key().verify(baslik[64:], baslik[:64])
    assert int.from_bytes(imaj[:4], "little") == 2
    konum = 108
    for i, (ad, yol) in enumerate(((b"CEKIRDEK.ELF", cekirdek), (b"ORNEK.ELF", uygulama))):
        dosya = yol.read_bytes()
        alan = imaj[4 + 52*i:56 + 52*i]
        assert alan == ad.ljust(16, b"\0") + struct.pack("<I", len(dosya)) + sha256(dosya).digest()
        assert imaj[konum:konum + len(dosya)] == dosya
        konum += len(dosya)
    assert konum == len(imaj)
    red = subprocess.run([*komut, "--uygulama", uygulama, w / "yinelenen.kgu"],
                         capture_output=True, text=True)
    assert red.returncode == 2 and "yinelenen" in red.stderr

    def imzala(govde):
        h = baslik[:24] + struct.pack("<Q", len(govde)) + sha256(govde).digest()
        return h + ozel.sign(h)

    ozet_bozuk = imaj[:76] + bytes([imaj[76] ^ 1]) + imaj[77:]
    ad_bozuk = imaj[:56] + b"/" + imaj[57:]
    imza_bozuk = baslik[:64] + bytes([baslik[64] ^ 1]) + baslik[65:]
    sekiller = [(baslik, imaj, ""),
                (baslik, imaj[:-1], "guncelle: paket imaji uzunlugu uyusmuyor"),
                (imzala(ozet_bozuk), ozet_bozuk, "guncelle: dosya SHA-256 ozeti gecersiz"),
                (imzala(ad_bozuk), ad_bozuk, "guncelle: paket dosya adi"),
                (imza_bozuk, imaj, "guncelle: Ed25519 imzasi gecersiz")]
    kaynak = '''kullan drivers::disk::guncelleme::{guncel_esp_bildirim,guncel_esp_dosyalari,GuncelDosya};
işlev dene(b: Dizi<dtam8>,i: Dizi<dtam8>,k: Dizi<dtam8>,beklenen: metin) -> mantıksal {
    eşleş guncel_esp_bildirim(b,k,62,1 olarak tam64) {
        hata(e)=>{ver e==beklenen;}
        tamam(v)=>{eşleş guncel_esp_dosyalari(v,i) {
            hata(e)=>{ver e==beklenen;}
            tamam(ds)=>{
                eğer beklenen!="" veya dizi_boyut(ds)!=2 { ver yanlış; }
                değişken a: GuncelDosya=dizi_al(ds,0);
                değişken u: GuncelDosya=dizi_al(ds,1);
                ver a.ad=="CEKIRDEK.ELF" ve u.ad=="ORNEK.ELF" ve a.bas==108 ve a.boy==72 ve u.bas==180 ve u.boy==69;
            }
        }}
    }
}
işlev main() -> tam32 {
'''
    kaynak += f"    değişken k: Dizi<dtam8> = {dizi(acik.read_bytes())};\n"
    for i, (h, g, hata) in enumerate(sekiller, 1):
        kaynak += f'    eğer değil dene({dizi(h)},{dizi(g)},k,"{hata}") {{ ver {i}; }}\n'
    (w / "paket.kem").write_text(kaynak + "    ver 0;\n}\n", encoding="utf-8")
    print("DALGA51 PAKET Python liste, ELF, SHA-256 ve Ed25519 OK", flush=True)


if __name__ == "__main__":
    dene(Path(sys.argv[1]))
