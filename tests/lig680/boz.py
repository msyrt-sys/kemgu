"""Kural başına bozma: korumalar tek tek kaldırılır, rastgele eşlik her birini yakalamalı.
Kullanım: boz.py [kurucu derleyici] [koşu başına program]. Kaynak ağaca yazılmaz: bozuk kaynak build/ altındaki kopyadan derlenir."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from rastgele import ASAN, KOK, RUNTIME, cc, dene, yaz

BOZ = [
    ('elle', 'üst sınır', '        srt_ve(p, s, "icmp slt i64", hi, onl_genis(p, p.gk_n[gk_sira(p, tb)], 1));\n', ''),
    ('serit', 'alt sınır', '        srt_ve(p, s, "icmp sge i64", lo, "0");\n', ''),
    ('serit', 'ayrıklık', '    srt_ayrik(p, &değişken s);\n', ''),
    ('elle', 'döngü kimliği', '    iken i < dizi_boyut(s.rn) { a =', '    iken i < 0 { a ='),
    ('elle', 'değişen başlangıç', '    eğer srt_dizili(p, n) ve (srt_kat(p, s, ilk) != 0) { ver yanlış; }\n', ''),
    ('elle', 'önceki sayaç değeri', 'eğer s.yer < s.rb[r] { ver yanlış; }', ''),
    ('elle', 'maskeli iç döngü', '{ s.ret = doğru; }', '{ s.ret = yanlış; }'),
    ('serit', 'duran şerit', 'yaz_str(", "); yaz_str(t); yaz_str(" "); ysat(adlar[i]);', 'yaz_str(", "); yaz_str(t); yaz_str(" "); ysat(v);'),
    ('elle', 'iç içe dondurma', 'eğer maskeli ve ((s.derin > 0) veya ', 'eğer maskeli ve ('),
    ('serit', 'birikim sırası', '        eğer u == yanlış { e = srt_oge(p, s, v, t, l); }', '        eğer u == yanlış { e = srt_oge(p, s, v, t, s.w - 1 - l); }'),
    ('serit', 'biriken gözeye erişim', 'eğer (tur == 2) veya (s.ek[i] == 2) { ver yanlış; }', ''),
    ('yazma', 'seçim yönü', 'yaz_str(" "); yaz_str(v); yaz_str(", "); yaz_str(et); yaz_str(" "); ysat(o);', 'yaz_str(" "); yaz_str(o); yaz_str(", "); yaz_str(et); yaz_str(" "); ysat(v);'),
    ('kalan', 'başlangıç aralığı', 'q.ok = onl_is(p, "icmp ult i64", s0, tam64_str(q.c));', 'q.ok = onl_is(p, "icmp ne i64", s0, "-77");'),
    ('kalan', 'taşma', ' ve ((ust - q.b) / q.a >= q.c - 1)', ''),
    ('kalan', 'adres', '\n                    ve (kal_adresli(p, p.cg_fn, q.ad) == yanlış)', ''),
    ('kalan', 'yöntem alıcısı', '    eğer (k == TK_ERISIM) ve (p.a_tk[p.cocuk[p.a_cb[n]]] == TK_TANIMLAYICI) ve metin_esit(p.a_deg[p.cocuk[p.a_cb[n]]], ad) { ver doğru; }\n', ''),
    ('kalan', 'çarpan sınırı', 'eğer q.c >= 2642245 {', 'eğer q.c >= 26422450 {'),
    ('ilerle', 'uzaklık', '            k = onl_ve(p, k, "icmp sle i64", v, e0);\n', ''),
    ('ilerle', 'alt uç', '            k = onl_ve(p, k, "icmp sge i64", v, "0");\n', ''),
    ('ilerle', 'sarmış sınır', '    k = onl_ve(p, k, "icmp sge i64", l0, "0");\n', ''),
    ('ilerle', 'sarmış koşul', '    k = onl_ve(p, k, "icmp sle i64", e0, "2147483647");\n', ''),
    ('ilerle', 'saran sayaç', '    k = onl_ve(p, k, "icmp sle i64", onl_is(p, "add i64", l0, onl_is(p, "sub i64", s0, e0)), "2147483647");\n', ''),
    ('ilerle', 'boy', '            k = onl_ve(p, k, "icmp sle i64", l0, onl_genis(p, p.gk_n[y], 1));\n', ''),
    ('ilerle', 'ilk atamadan sonrası', '        eğer mon_artis(p, n, s, yanlış) != 0 {', '        eğer mon_artis(p, n, s, yanlış) < 0 {'),
    ('kopya', 'örtüşme', 'değişken k = onl_is(p, "icmp uge i64", onl_is(p, "sub i64", da, sa), boy);', 'değişken k = onl_is(p, "icmp uge i64", boy, "0");'),
    ('kopya', 'boy tavanı', '"icmp ult i64", onl_is(p, "sub i64", boy, "1"), "64");', '"icmp ult i64", onl_is(p, "sub i64", boy, "1"), "96");'),
    ('uyum', 'kaç tur', '    srt_dal(p, onl_is(p, "icmp sle i64", n1, m), Lblk, Lbit);', '    srt_dal(p, onl_is(p, "icmp sle i64", n0, m), Lblk, Lbit);'),
    ('uyum', 'en küçük uzaklık', '            değişken az = onl_is(p, "icmp slt i64", f, m);', '            değişken az = onl_is(p, "icmp sgt i64", f, m);'),
    ('uyum', 'boş aralık', '    k = onl_ve(p, k, "icmp sge i64", m, "1");\n', ''),
    ('uyum', 'sarmış sol yan', '        k = onl_ve(p, k, "icmp sge i64", a, "-2147483648");\n', ''),
    ('uyum', 'sarmış sağ yan', '        k = onl_ve(p, k, "icmp sge i64", b, "-2147483648");\n        k = onl_ve(p, k, "icmp sle i64", b, "2147483647");\n', ''),
    ('uyum', 'öğe genişliği', '    eğer metin_esit(t, "i16") { bol = 4; }\n', ''),
    ('uyum', 'değişen bağlaç', 've (mon_kat(p, son_cocuk(p, c), s, yad) == 0) ve (gk_dug', 've (gk_dug'),
    ('uyum', 'adım', ' veya (mon_artis(p, g, s, yanlış) != 1) { ver 0; }\n    değişken yad', ' { ver 0; }\n    değişken yad'),
    ('uyum', 'eşitlik', 'eğer (metin_esit(p.a_deg[e], "==") == yanlış) veya (x < bas)', 'eğer (x < bas)'),
    ('uyum', 'bulunan yer', '"lshr i64", z, tam64_str(bol olarak tam64)', '"lshr i64", z, "3"'),
    ('adim', 'yön', '    eğer metin_esit(p.a_deg[son_cocuk(p, a)], "+") { is = "add "; }', '    is = "add ";'),
    ('adim', 'adım boyu', ' veya (lit_deger(p.a_deg[e]) != 1) { ver yanlış; }\n    değişken k = c;', ' { ver yanlış; }\n    değişken k = c;'),
    ('adim', 'tek deyim', 'veya (p.a_cs[g] != 1) veya (p.a_tk[c] != TK_IKILI) { ver yanlış; }\n    değişken a', 'veya (p.a_tk[c] != TK_IKILI) { ver yanlış; }\n    değişken a'),
    ('adim', 'önceki bağlaç', '        kosul_dallan(p, p.cocuk[p.a_cb[c]], ara, Lson);\n        etiket_yaz(p, ara);\n        sbn', '        br_to(p, ara);\n        etiket_yaz(p, ara);\n        sbn'),
    ('golge', 'kanıtlı yazma', '    glg_yaz(p, v, g);\n', ''),
    ('golge', 'denetimli yazma', '                glg_yaz(p, vy2, ga);\n', ''),
    ('golge', 'adres', 'onl_is(p, "icmp eq ptr", a, p.glg_a)', 'onl_is(p, "icmp ne ptr", a, "null")'),
    ('golge', 'öğe tipi', '            eğer metin_esit(ll_eleman_tip(p, alici_soy(p, alici_tn(p, b))), t) == yanlış { ver 100; }\n', ''),
    ('golge', 'hangi göze', 'ver (lit_deger(p.a_deg[i]) == p.glg_k) ve metin_esit(gk_yol', 'ver metin_esit(gk_yol'),
    ('golge', 'hangi dizi', ' == p.glg_k) ve metin_esit(gk_yol(p, p.cocuk[p.a_cb[n]]), p.glg_ad);', ' == p.glg_k);'),
    ('golge', 'dizi_yaz', '        eğer metin_esit(p.a_deg[p.cocuk[cb]], "dizi_yaz") veya metin_esit(p.a_deg[p.cocuk[cb]], "dizi_ekle") { ver 100; }\n', ''),
    ('golge', 'sayılı iç döngü', 'eğer dar veya (gk_sira(p, b) < 0) { ver 100; }', 'eğer gk_sira(p, b) < 0 { ver 100; }'),
    ('golge', 'koşullu yazma', ' veya (dizi_boyut(p.onl_n) == 0) veya (metin_uzunluk(p.glg_ad) > 0) { ver yanlış; }', ' veya (dizi_boyut(p.onl_n) == 0) { ver yanlış; }'),
    ('golge', 'ilk okuma', 'srt_dal(p, onl_is(p, "icmp ugt i32", p.gk_n[s], tam64_str(k)), Lvar, Lson);', 'srt_dal(p, onl_is(p, "icmp ne i32", p.gk_n[s], "-7"), Lvar, Lson);'),
    ('golge', 'kapanış', '    eğer glg { p.glg_ad = ""; }\n', ''),
    ('ikiuc', 'alt uç', 'değişken k: metin = onl_ve(p, once, "icmp sge i64", onl_sayac(p, a, 0), "0");', 'değişken k: metin = once;'),
    ('ikiuc', 'üst uç', '            k = onl_ve(p, k, "icmp slt i64", j0, onl_genis(p, p.gk_n[y], 1));\n', ''),
    ('ikiuc', 'her dizinin boyu', '        eğer gk_var(boylar, p.gk_n[y]) == yanlış {', '        eğer dizi_boyut(boylar) == 0 {'),
    ('ikiuc', 'artan bir kez', '(iki_ata(p, g, a, "+", yanlış) != 1) veya ', '(iki_ata(p, g, a, "+", yanlış) < 1) veya '),
    ('ikiuc', 'azalan bir kez', ' veya (iki_ata(p, g, b, "-", yanlış) != 1) { ver once; }', ' veya (iki_ata(p, g, b, "-", yanlış) < 1) { ver once; }'),
    ('ikiuc', 'adım', ' veya (lit_deger(p.a_deg[r]) != 1) { ver 100; }\n        ver 1;', ' { ver 100; }\n        ver 1;'),
    ('ikiuc', 'yön', 'eğer (metin_esit(p.a_deg[e], op) == yanlış) veya (p.a_tk[l]', 'eğer (p.a_tk[l]'),
    ('ikiuc', 'iç döngüde atama', 'eğer ic veya (p.a_tk[e] != TK_IKILI) { ver 100; }', 'eğer p.a_tk[e] != TK_IKILI { ver 100; }'),
    ('ikiuc', 'koşul', '    değilse eğer metin_esit(p.a_deg[c], "<") == yanlış { ver once; }\n    eğer (p.a_tk[l] != TK_TANIMLAYICI) veya (p.a_tk[r]', '    eğer (p.a_tk[l] != TK_TANIMLAYICI) veya (p.a_tk[r]'),
    ('bas', 'geçen dizi', '        eğer (p.a_tk[a] != TK_TANIMLAYICI) veya (metin_esit(p.a_deg[a], ad) == yanlış) { ver 0 - 1000000; }\n        i = 1;', '        i = 1;'),
    ('bas', 'yeniden atama', '    eğer t == TK_TANIMLAYICI { eğer metin_esit(p.a_deg[n], ad) veya metin_esit(p.a_deg[n], f) { ver 0 - 1000000; } ver 0; }', '    eğer t == TK_TANIMLAYICI { ver 0; }'),
    ('bas', 'başka çağrı', '        değilse eğer (metin_esit(p.a_deg[c], "dizi_al") veya metin_esit(p.a_deg[c], "dizi_boyut")) == yanlış { ver 0 - 1000000; }', '        değilse eğer (metin_esit(p.a_deg[c], "dizi_al") veya metin_esit(p.a_deg[c], "dizi_ekle") veya metin_esit(p.a_deg[c], "dizi_boyut")) == yanlış { ver 0 - 1000000; }'),
    ('ekle', 'iki ad', '            için b: p.ekl_hd { k = onl_ve(p, k, "icmp ne ptr", hd, b); }\n', ''),
    ('ekle', 'yer', 'tur, tam64_str(kez olarak tam64)));', 'tur, "1"));'),
]


def hepsi(kurucu, adet, sec=()):
    kaynak = Path('selfhost/codegen.kem').read_text(encoding='utf-8')
    kacan = []
    with tempfile.TemporaryDirectory(dir='build', prefix='boz680-') as td:
        d = Path(td)
        cc(*ASAN, '-c', 'runtime/kdl_runtime.c', '-o', d/'rt.o')
        cc('-O2', '-c', KOK/'kosucu.c', '-o', d/'kosucu.o')
        for no, (tur, ad, a, b) in enumerate(BOZ):
            if sec and str(no) not in sec:
                continue
            if kaynak.count(a) != 1:
                raise ValueError((ad, kaynak.count(a)))
            yaz(d/'boz.kem', kaynak.replace(a, b))
            p = sp.run([kurucu, '--llvm', d/'boz.kem'], capture_output=True, encoding='utf-8', timeout=120)
            if p.returncode:
                raise ValueError((ad, p.stderr[:500]))
            yaz(d/'boz.ll', p.stdout)
            cc('-O0', d/'boz.ll', RUNTIME, '-lm', '-o', d/'bozuk')
            for t in range(adet):
                try:
                    if dene(d, t, tur, d/'bozuk', d/'rt.o', d/'kosucu.o') is None and tur in ('golge', 'ikiuc', 'ekle', 'bas'):
                        raise ValueError('derleyici düştü')   # sağlam derleyici bu türlerin bütün programlarını derler
                except (ValueError, sp.TimeoutExpired) as h:
                    print(no, tur, ad, 'KIRMIZI, tohum', t, str(h).replace('\n', ' ')[:110], flush=True)
                    break
            else:
                print(no, tur, ad, 'KAÇTI', flush=True)
                kacan.append(ad)
    if kacan:
        raise ValueError(('Yakalanmayan bozma', kacan))


if __name__ == '__main__':
    a = sys.argv[1:]
    hepsi(a[0] if a else 'build/kurucu', int(a[1]) if len(a) > 1 else 25, a[2:])
