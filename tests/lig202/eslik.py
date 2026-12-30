"""Kullanıcı girdisini ayrı bölgelerde eski ve yeni modüle ver."""
from pathlib import Path
import resource
import subprocess as sp
import sys
import tempfile

from olc import KOK, lig

KOD = {
    'metin': '''
işlev bul202(s: metin, p: metin) -> Dizi<tam32> {
    değişken d = bul_tum(s,p);
    eşleş indeks(s,p) { değer(i) => { dizi_ekle(d,i); } hiç => { dizi_ekle(d,-1); } }
    eşleş son_indeks(s,p) { değer(i) => { dizi_ekle(d,i); } hiç => { dizi_ekle(d,-1); } }
    dizi_ekle(d,say(s,p));
    ver d;
}
işlev json202(s: metin) -> metin { ver yaz(JsonDeger::Metin(s)); }
''',
    'dizi': '''
işlev esit202(x: Dizi<tam32>, y: Dizi<tam32>) -> tam32 {
    eğer esit_mi(x,y) { ver 1; } ver 0;
}
işlev bir202(x: Dizi<tam32>, y: Dizi<tam32>) -> Dizi<tam32> { ver birlestir_sirali(x,y); }
işlev obek202(x: Dizi<tam32>) -> Dizi<tam32> { ver obek_kur(x); }
''',
    'sayi': '''
işlev kars202(x: Dizi<tam32>, y: Dizi<tam32>) -> tam32 {
    değişken a = dizi_karsilastir(x,y);
    eğer dizi_esit_mi(x,y) { ver a + 10; } ver a;
}
işlev sik202(x: Dizi<tam32>) -> tam64 {
    eşleş ist_en_sik(x) { değer(k) => { ver k olarak tam64; } hiç => { ver 4294967296; } }
    ver -1;
}
''',
    'dosya': '''
işlev hepsi202(p: metin, d: Dizi<metin>) -> metin {
    eşleş oku_satirlar(p) {
        tamam(l) => { için s: l { dizi_ekle(d,s); } ver ""; }
        hata(h) => { ver h; }
    }
    ver "-";
}
işlev tek202(p: metin, d: Dizi<metin>) -> metin {
    eşleş ac(p,"okuma") {
        tamam(f) => {
            eşleş satir_oku(f) {
                tamam(r) => {
                    değişken s = r.satir;
                    değişken g = r.d;
                    imha(r);
                    eşleş kapat(g) {
                        tamam(z) => {
                            eşleş s { değer(m) => { dizi_ekle(d,m); } hiç => { } }
                            ver "";
                        }
                        hata(h) => { ver h; }
                    }
                }
                hata(h) => { ver h; }
            }
        }
        hata(h) => { ver h; }
    }
    ver "-";
}
'''}


def dene(d, adet, gruplar=KOD):
    # panik182.sh ile aynı sınır. Boru kullanan Linux'ta sıfır bile
    # döküm yardımcısını başlatır ve beklenen SIGABRT gecikebilir.
    _, ust = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (1 if ust else 0, ust))
    for grup in gruplar:
        ek = []
        for eski in (True, False):
            kod = lig.govde(grup, [], eski) + '\n' + KOD[grup]
            if grup == 'metin':
                s = lig.oku(lig.KOK/'metin198.kem.in')
                nokta = 'eğer tam_eslesir(&değişken r,s)'
                if s.count(nokta) != 1:
                    raise ValueError(nokta)
                kod += s.replace(nokta, 'eğer eslesir(&değişken r,s) { dizi_ekle(d,1); } '
                                 'değilse { dizi_ekle(d,0); } ' + nokta)
            ll = lig.derle(d, grup+str(int(eski)), kod)
            if eski:
                lig.ayir(ll)
            ek.append(ll)
        exe = lig.bagla(*ek, '-D'+grup.upper(), KOK/'eslik.c').resolve()
        sp.run([exe,str(adet)], cwd=d, timeout=240, check=True)
        if grup == 'dizi' and adet >= 100000:
            for kip in ('topla','skaler_carp','transpoze','boy'):
                sonuc = []
                for kol in ('0','1'):
                    p = sp.run([exe,kip,kol],cwd=d,capture_output=True,timeout=15)
                    ileti = 'mat_'+('topla' if kip=='boy' else kip)
                    if p.returncode != -6 or ileti.encode() not in p.stderr+p.stdout:
                        raise ValueError((kip,p.returncode,p.stderr))
                    sonuc.append((p.returncode,p.stdout,p.stderr))
                if sonuc[0] != sonuc[1]:
                    raise ValueError(sonuc)
                print('Aynı panik ve ileti',kip,flush=True)


if __name__ == '__main__':
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='eslik202-') as td:
        dene(Path(td),100000,sys.argv[1:] or KOD)
