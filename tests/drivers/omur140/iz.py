#!/usr/bin/env python3
"""Yalnız geçici x86 imajının IR'sinde kabuk turuna yapılan istekleri say."""
import re
import subprocess
import sys


def izle(ir):
    # Çalışma zamanı dışındaki çağrı yerini, çağrı dönünce geri yükle.
    # Sadece kabuk turu sahibinin ayırdığı bellek sayılır. Tablolar BSS'de.
    yerler = ['diğer']
    satirlar = []
    ad = ''
    for i, s in enumerate(ir.splitlines(), 1):
        if s.startswith('define '):
            ad = s.split('@')[1].split('(')[0]
        m = re.search(r'call \w+ @(kdl_(?:dizi_|metin_|kod_metin|tam_metin|bolge_ayir)\w*)\(', s)
        if m and not ad.startswith(('kdl_', 'kem_')):
            no = len(yerler)
            yerler.append(f'{ad} → {m[1]} (ham.ll {i})')
            satirlar.extend([f'  %eski{i} = load volatile i64, ptr @yer140',
                             f'  store volatile i64 {no}, ptr @yer140', s,
                             f'  store volatile i64 %eski{i}, ptr @yer140'])
        else:
            satirlar.append(s)
    n = len(yerler)
    assert 1 < n < 65536
    bas = 'define ptr @kdl_bolge_ayir_dene(ptr %a0, i64 %a1) noredzone {\nentry:'
    kod = '\n'.join(satirlar)
    assert kod.count(bas) == 1
    ilk = kod.index(bas)
    son = kod.index('\n}', ilk)
    govde, sayi = re.subn(r'(?m)^  (%\d+) = call ptr @kem_blok_olustur\(i64 %\d+\)$',
                         r'\g<0>\n  call void @blok140(ptr %a0, ptr \1)', kod[ilk:son])
    assert sayi == 1
    kod = kod[:ilk]+govde+kod[son:]
    return kod.replace(bas, bas+'\n  call void @iz140(ptr %a0, i64 %a1)')+f"""
@yer140 = internal global i64 0
@izler140 = global [{n} x i64] zeroinitializer
@bloklar140 = global [256 x i64] zeroinitializer
@sira140 = global i64 0
define internal void @blok140(ptr %p, ptr %blok) noredzone {{
  %r = load i64, ptr @kabuk_tur_bolge
  %a = ptrtoint ptr %p to i64
  %ayni = icmp eq i64 %r, %a
  br i1 %ayni, label %ekle, label %son
ekle:
  %i = load i64, ptr @sira140
  %j = and i64 %i, 254
  %q = getelementptr i64, ptr @bloklar140, i64 %j
  store ptr %blok, ptr %q
  %h = getelementptr i64, ptr %q, i64 1
  %yer = load volatile i64, ptr @yer140
  store i64 %yer, ptr %h
  %k = add i64 %i, 2
  store i64 %k, ptr @sira140
  br label %son
son:
  ret void
}}
define internal void @iz140(ptr %p, i64 %boy) noredzone {{
  %r = load i64, ptr @kabuk_tur_bolge
  %a = ptrtoint ptr %p to i64
  %ayni = icmp eq i64 %r, %a
  br i1 %ayni, label %say, label %son
say:
  %i = load volatile i64, ptr @yer140
  %q = getelementptr i64, ptr @izler140, i64 %i
  %v = load i64, ptr %q
  %t = add i64 %v, %boy
  store i64 %t, ptr %q
  br label %son
son:
  ret void
}}
""", yerler


if __name__ == '__main__':
    ir = subprocess.check_output(['build/codegen', *sys.argv[1:]]).decode()
    sys.stdout.write(izle(ir)[0])
