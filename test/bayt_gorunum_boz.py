#!/usr/bin/env python3
"""[D-1650] Bayt görünümü kurallarının ayırt edildiğini gösterir: her kural derleyici kaynağında tek tek kaldırılır, derleyici
yeniden kurulur ve `cg_bayt_gorunum.kem` sayımı ya da koşumu kırmızı olmalıdır. Kapı değildir (kural başına bir derleme sürer)."""
import argparse, os, subprocess as sp, sys, tempfile
from pathlib import Path
import bayt_gorunum as bg

KURAL = [
    ('öge yazımı', 'eğer gr_ad_mi(p, dizi_al(p.cocuk, dizi_al(p.a_cb, y)), ad) != 0 { ver yanlış; }', ''),
    ('okuma dışı kullanım', 'eğer (k != TK_CAGRI) veya (i < 1) { ver yanlış; }', 'eğer (k != TK_CAGRI) veya (i < 1) { ver doğru; }'),
    ('çağrılan parametre', 'eğer t == 1 { ver gr_sor(p, cagri_hedef_coz(p, h), i - 1, ref); }', 'eğer t == 1 { ver doğru; }'),
    ('yerleşik okuyucu', 'ver metin_esit(a, "dizi_al") veya metin_esit(a, "dizi_boyut") veya metin_esit(a, "vektor_yukle") veya metin_esit(a, "metin_baytlardan");', 'ver doğru;'),
    ('güvensiz', 'eğer (k == TK_GUVENSIZ) veya (k == TK_SATIRICI_ASM) veya ((bolgesiz_yapi', 'eğer (k == TK_SATIRICI_ASM) veya ((bolgesiz_yapi'),
    ('kapsamdaki çağrı', 'eğer t == 1 { eğer gr_sor(p, cagri_hedef_coz(p, h), 0 - 1, yanlış) == yanlış { ver yanlış; } }', ''),
    ('bilinmeyen çağrı', 'eğer dizi_al(p.a_tk, h) != TK_YOL { ver yanlış; }', 'eğer dizi_al(p.a_tk, h) != TK_YOL { ver doğru; }'),
    ('çevrim', 'son: tam32 = 0;\n    eğer r { son = 1; }', 'son: tam32 = 1;'),
    ('çevrim sonucu', 'eğer r == yanlış { bel_koy(&değişken p.gr_s, dg, 0, 2); }\n    p.gr_yn = pos;\n    ver r;', 'p.gr_yn = pos;\n    ver r veya (pos > 0);'),
    ('kapanış', 'eğer k == TK_LAMBDA { ver ky_var_gecer(p, n, ad) == yanlış; }', 'eğer k == TK_LAMBDA { ver doğru; }'),
    ('kardeş argüman', 'eğer j != i { olur = gr_uygun(', 'eğer j > cs { olur = gr_uygun('),
    ('yerleşik listesi', 'eğer t == 2 { eğer gr_yerlesik(dizi_al(p.a_deg, h)) == yanlış { ver yanlış; } }', ''),
]


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--derleyici', default='build/codegen')
    a.add_argument('--sec', default='', help='adı bunu içeren kurallar')
    a.add_argument('--bas', type=int, default=0, help='ilk kuralın sırası')
    a = a.parse_args()
    kaynak = Path('selfhost/codegen.kem').read_text(encoding='utf-8')
    kacan = 0
    with tempfile.TemporaryDirectory(dir='build', prefix='gorunum-boz-') as td:
        d = Path(td)
        for ad, eski, yeni in KURAL[a.bas:]:
            if a.sec not in ad:
                continue
            if kaynak.count(eski) != 1:
                sys.exit(f'🔴 {ad}: kalıp kaynakta {kaynak.count(eski)} kez')
            kem, cg = d / 'codegen.kem', d / 'cg'
            kem.write_text(kaynak.replace(eski, yeni), encoding='utf-8', newline='')
            (d / 'cg.ll').write_text(bg.uret(a.derleyici, kem), encoding='utf-8', newline='')
            sp.run(['clang', '-O1', '-w', d / 'cg.ll', 'build/kdl_runtime.o', '-lm', '-lpthread', '-o', cg], check=True, timeout=900)
            try:
                kotu, _ = bg.olc(cg, [], d)
            except (SystemExit, sp.SubprocessError) as e:
                kotu = [str(e)]
            print(('✓' if kotu else '🔴 YAKALANMADI'), ad, '|', ' ; '.join(kotu)[:300].replace('\n', ' '), flush=True)
            kacan += not kotu
    sys.exit(kacan != 0)


if __name__ == '__main__':
    main()
