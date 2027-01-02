"""Yalnız çalışma anında doğru işlevin çıktı farkını kabul et."""
from pathlib import Path
import subprocess as sp
import tempfile

from esle import kur, lig
from olcum import olc

BOZ = [
    ('sinir','kars206','ve dizi_esit_mi(a, b) { ver 0; }','ve dizi_esit_mi(a, b) { ver 1; }'),
    ('sinir','bir206','eğer sol <= sağ { x = sol;', 'eğer sol < sağ { x = sol;'),
    ('json','dizgi206','vektor_sakla(b, i + 49, f);','vektor_sakla(b, i + 49, a);'),
    ('json','agac206','(48 + iki % 10) olarak tam8','48'),
    ('json','dizgi206','vektor_esit(v & maske, sıfır)','vektor_esit(v, sıfır)'),
]


LIG = {
    'metin.indeks': ('(m & 1) == 0 { i = i + 1; }', '(m & 1) == 0 { i = i + 2; }'),
    'metin.son_indeks': ('değil metin_icerir(s, alt) { ver hiç; }',
                         'değil metin_icerir(s, alt) { ver değer(0); }'),
    'regex.derle': ('dizi_ekle(x, bayt[j] olarak tam32);', 'dizi_ekle(x, bayt[0] olarak tam32);'),
    'istatistik.ist_en_sik': ('sayılar[x - alt] == en { ver değer(x);',
                              'sayılar[x - alt] == en { ver değer(üst);'),
    'sirali.birlestir_sirali': ('eğer sol <= sağ { x = sol;', 'eğer sol <= sağ { x = başlangıç;'),
    'obek.obek_kur': ('o[i] = x; o[en] = kök;', 'o[i] = x; o[en] = x;'),
    'metin.cift': ('d[i + 1] == orta', 'd[i + 1] == a'),
}


def dene(d):
    for grup,ad,a,b in BOZ:
        exe = kur(d,grup,(a,b))
        p = sp.run([exe,'256'],cwd=d,capture_output=True,encoding='utf-8',timeout=15)
        if p.returncode != 3 or not p.stderr.startswith('FARK '+ad+' tur='):
            raise ValueError((a,p.returncode,p.stdout,p.stderr))
        print('KIRMIZI',a,p.stderr.strip(),flush=True)

    for ad,boz in LIG.items():
        grup, = [g for g in lig.GRUP if ad in lig.sec(g,'.')]
        exe = olc.kur(d,grup,[ad],boz=boz)
        p = sp.run([exe.resolve(),'prova'],cwd=d,capture_output=True,encoding='utf-8',timeout=10)
        if p.returncode != 3 or not p.stderr.startswith(f'FARK {ad} 8192 kol=1 '):
            raise ValueError((ad,p.returncode,p.stdout,p.stderr))
        print('KIRMIZI',ad,flush=True)


if __name__ == '__main__':
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='boz206-') as td:
        dene(Path(td))
