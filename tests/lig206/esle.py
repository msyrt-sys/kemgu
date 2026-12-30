"""Sabit tohumla taban ve güncel kitaplığı aynı süreçte, ayrı bölgelerde sına."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

from olcum import KOK, lig
# lig198 ve lig202 aynı adlı dosyayı içerir. Tabanı olcum belirledi.
sys.path.insert(0, str(KOK.parent / 'lig202'))
import eslik as once

KOD = {
    'sinir': '''
işlev bir206(a: Dizi<kesirli64>, b: Dizi<kesirli64>) -> Dizi<kesirli64> {
    ver birlestir_sirali(a, b);
}
işlev obek206(a: Dizi<kesirli64>) -> Dizi<kesirli64> { ver obek_kur(a); }
işlev kars206(a: Dizi<kesirli64>, b: Dizi<kesirli64>) -> tam32 {
    değişken c = dizi_karsilastir(a,b);
    eğer dizi_esit_mi(a,b) { ver c + 10; }
    ver c;
}
''',
    'arama': '''
işlev ara206(s: metin, p: metin) -> Dizi<tam32> {
    değişken d = bul_tum(s,p);
    eşleş indeks(s,p) { değer(i) => { dizi_ekle(d,i); } hiç => { dizi_ekle(d,-1); } }
    eşleş son_indeks(s,p) { değer(i) => { dizi_ekle(d,i); } hiç => { dizi_ekle(d,-1); } }
    ver d;
}
''',
    'json': '''
işlev agac206(s: metin, x: tam64, y: kesirli64, z: tam32) -> metin {
    değişken a: Dizi<metin> = [s, "b", "fazla"];
    değişken d: Dizi<JsonDeger> = [JsonDeger::Sayi(x), JsonDeger::Ondalik(y),
        JsonDeger::Mantik(z > 0), JsonDeger::Bos, JsonDeger::Metin(s)];
    değişken v: Dizi<JsonDeger> = [JsonDeger::Dizi(d), JsonDeger::Sayi(-1)];
    eğer z < 0 { dizi_ekle(v, JsonDeger::Bos); dizi_ekle(v, JsonDeger::Metin("fazla")); }
    ver yaz(JsonDeger::Nesne(a,v));
}
işlev dizgi206(s: metin) -> metin { ver yaz(JsonDeger::Metin(s)); }
''',
}


def kur(d, grup, boz=None):
    ek = []
    for eski in (True, False):
        moduller = {'sinir': ['sirali','obek','temel/karsilastir'], 'arama': ['metin']}
        kod = '\n'.join(lig.kaynak(ad, eski) for ad in moduller.get(grup,[grup]))
        kod += '\n' + KOD[grup]
        if boz and not eski:
            a,b = boz
            if kod.count(a) != 1:
                raise ValueError(a)
            kod = kod.replace(a,b)
        ll = lig.derle(d, grup + str(int(eski)), kod)
        if eski:
            lig.ayir(ll)
        ek.append(ll)
    return lig.bagla(*ek, '-D'+grup.upper(), KOK/'eslik.c').resolve()


GRUPLAR = ['json', 'sinir', 'arama', 'metin', 'dizi', 'sayi']


def dene(d, adet, gruplar=GRUPLAR):
    for grup in gruplar:
        if grup in KOD:
            sp.run([kur(d, grup), str(adet)], cwd=d, timeout=240, check=True)
        else:
            once.dene(d, adet, [grup])


if __name__ == '__main__':
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build', prefix='eslik206-') as td:
        dene(Path(td), 100000, sys.argv[1:] or GRUPLAR)
