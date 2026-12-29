"""Beklenti panik.md'den, stderr ve SIGABRT ayrı ayrı zorunlu."""
from pathlib import Path
import re
import subprocess

from ornek129 import Ornek, ana, kos

KAYNAK = {
    "tasma": "dizi kapasitesi tasti (buyume int32 sinirini asti)",
    "buyut": "dizi buyutulemedi (tahsis basarisiz)",
    "bellek": "bellek bitti",
    "boy": "metin cok uzun (2^31 bayt siniri)",
    "gecersiz": "gecersiz tutamac",
    "tur": "tutamacin turu uymuyor",
    "tutulan": "tutulan kilit yok edildi",
    "birak": "alinmamis kilit birakildi",
    "semafor": "beklenen semafor yok edildi",
    "bariyer": "beklenen bariyer yok edildi",
    "kullaniliyor": "islem surerken tutamac kapatildi",
    "gorev": "gorev_birlestir: gecersiz (NULL) gorev tutamagi — "
             "gorev_baslat bellek yetersizliginden basarisiz olmus olabilir (D-296).",
    "ac": "os_rastgele: /dev/urandom acilamadi",
    "kisa": "os_rastgele: /dev/urandom kisa okuma",
    "tasi-metin": "tahliye: metin kopyalanamadi",
    "tasi-baslik": "tahliye: dizi basligi kopyalanamadi",
    "tasi-tampon": "tahliye: dizi tamponu kopyalanamadi",
    "tasi-is": "tahliye: is listesi buyutulemedi",
    "tasi-yukselt": "tahliye: yukseltme baslatilamadi",
    **{ad + "-kur": ad + " kurulamadi" for ad in ("kilit","semafor","bariyer","kanal")},
}


def kaynak(kok):
    ikili = kok / "kaynak"
    subprocess.run(["clang", "-O0", "-Wall", "-Wextra", "-Werror", "-pthread",
                    "test/dilkural129/kaynak.c", "test/dilkural129/panik.c",
                    "-Wl,--wrap=malloc,--wrap=fopen,--wrap=pthread_mutex_init",
                    "-o", ikili], check=True, timeout=15)
    for ad, ileti in KAYNAK.items():
        r = kos([ikili, ad], cwd=kok)
        if (r.returncode, r.stdout, r.stderr) != (-6, b"", f"PANIK: {ileti}\n".encode()):
            raise ValueError(f"{ad} beklenen {ileti}, gelen {r.returncode}/{r.stderr!r}")
    print(f"{len(KAYNAK)} çalışma zamanı paniği")


def panik():
    yield Ornek("dizi-panik", "CAL.2.3.5", ana("değişken d: Dizi<tam32> = [4]; yazdir_tam(d[1]);"),
                hata="PANIK: dizi sınır ihlali (i=1, boyut=1)\n")
    # panik.md, [4] için dinamik iletiyi KEMGU'ya, “stack” biçimini eski C'ye bağlıyor.
    yield Ornek("yigin-panik", "CAL.2.3.4.5", ana("değişken d = [4]; yazdir_tam(d[1]);"),
                hata="PANIK: dizi sınır ihlali (i=1, boyut=1)\n")
    yield Ornek("kapali", "YER.3.5.6", ana("""değişken f = dosya_ac("deneme","yazma");
değişken g = f; dosya_kapat(f); dosya_kapat(g);"""), hata="PANIK: kapatilmis tutamac kullanildi\n")
    for ad, ifade, ileti in [
        ("serit-dis", "vektor_eleman(v,2);", "vektor lane indeksi gecersiz"),
        ("serit-eksi", "vektor_eleman_yerlestir(v,-1,1);", "vektor lane indeksi gecersiz"),
        ("yukle-dis", "v = vektor_yukle(d,1);", "vektor dizi siniri asildi"),
        ("sakla-eksi", "vektor_sakla(d,-1,v);", "vektor dizi siniri asildi")]:
        yield Ornek(ad, "TIP.8.15.17", ana("""değişken d: Dizi<tam32> = [1,2];
değişken v: vektör<tam32,2> = vektor_doldur(1);
""" + ifade), hata=f"PANIK: {ileti}\n", kip=(0,2))


def kutuphane():
    # Birleştirilen her dal ayrı süreçte, işlev adını da kapsayan iki satırla sınanır.
    liste = [
        ("m::mutlak::<tam32>(-2147483648)", "sonuc donus tipine sigmiyor (mutlak)"),
        ("m::kuvvet(2,-1)", "eksi us (kuvvet)"),
        ("s::us(2,-1)", "eksi us (us)"),
        ("m::us_mod(2,-1,5)", "eksi us (us_mod)"),
        ("a::mat_olustur(-1,1,0)", "matris boyutu gecersiz (mat_olustur)"),
        ("a::mat_birim(46341)", "matris boyutu gecersiz (mat_birim)"),
        ("a::mat_carp(d,d,2,1,1)", "matris boyutu diziye uymuyor (mat_carp)"),
        ("a::mat_transpoze(d,2,1)", "matris boyutu diziye uymuyor (mat_transpoze)"),
        ("a::mat_iz(d,2)", "matris boyutu diziye uymuyor (mat_iz)"),
        ("a::mat_al(d,2,0,0)", "matris boyutu diziye uymuyor (mat_al, mat_yaz)"),
        ("a::mat_yaz(d,2,0,0,1)", "matris boyutu diziye uymuyor (mat_al, mat_yaz)"),
        ("a::mat_topla(d,b)", "matris boylari farkli (mat_topla)"),
        ("t::tablo_olustur(715827883)", "tablo kapasitesi cok buyuk (tablo_olustur)")]
    kod = """değişken i = metin_tam(arg_al(1));
değişken d: Dizi<tam32> = [1]; değişken b: Dizi<tam32> = [];
"""
    turlar = []
    for i, (cagri, ileti) in enumerate(liste):
        kod += f"eğer i == {i} {{ {cagri}; }}\n"
        turlar.append(((str(i),), "", f"PANIK: {ileti}\nPANIK: sifira bolme\n"))
    yield Ornek("kitaplik", "CAL.2.5", ana(kod, """kullan stdlib::temel::matematik olarak m;
kullan stdlib::temel::sayisal olarak s;
kullan stdlib::matris olarak a;
kullan stdlib::tablo olarak t;
"""), turlar=tuple(turlar))


def windows_dali(kok):
    """Windows yükleyicisinin başarısız dönüşü. Asıl ileti çalışma zamanından."""
    kaynak = Path("runtime/kdl_runtime.c").read_text(encoding="utf-8")
    govde = re.search(r"^static void kdl_os_rastgele_doldur\([^}]+.*?^}", kaynak, re.S | re.M)
    if not govde or "#ifdef _WIN32" not in govde[0]:
        raise ValueError("Windows hata dalı bulunamadı")
    c = kok / "yukleyici.c"
    c.write_text("""#include <stddef.h>
#include <stdint.h>
#define _WIN32 1
typedef void *HMODULE;
typedef long (*KdlFnBCryptGenRandom)(void *, unsigned char *, unsigned long, unsigned long);
#define LoadLibraryA(ad) NULL
#define GetProcAddress(m, ad) NULL
void kdl_panik(const char *);
""" + govde[0] + """
int main(void) {
    unsigned char b[8];
    kdl_os_rastgele_doldur(b, 8);
    return 1;
}
""", encoding="utf-8")
    ikili = kok / "yukleyici"
    subprocess.run(["clang", c, "test/dilkural129/panik.c", "build/kdl_runtime.o",
                    "-o", ikili], check=True, timeout=15)
    r = kos([ikili], cwd=kok)
    if (r.returncode, r.stdout, r.stderr) != (-6, b"", b"PANIK: os_rastgele: BCryptGenRandom basarisiz\n"):
        raise ValueError(f"Windows yükleme hatası {r.returncode}/{r.stderr!r}")
    print("Windows hata dalı geçti (yükleyici benzetimi)")
