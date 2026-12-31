"""Seyrek kurallar için yürütülebilen tanıklar. Numaralar turdan bağımsızdır."""
from uretec import BOY, Program

KURALLAR = ('serit', 'maske', 'tur', 'kalan', 'secim', 'ilerle', 'kopya', 'uyum', 'adim')


def hedef(kural, z):
    no = BOY + 10*z + KURALLAR.index(kural)
    v = z + 2
    ilk = 'değişken i = 0;\n'
    if kural == 'serit':
        # İlk sekiz öğe birlikte, sonuncu tek başına. Şeritler farklı anlarda durur.
        kod = f'''değişken t: tam64 = 0;
iken i < n {{
    değişken x: kesirli64 = (i olarak kesirli64) * 0.25;
    değişken j: tam32 = 0;
    iken j < {20+v} ve x < {v}.0 {{ x = x * 1.5 + 0.125; j = j + 1; }}
    t = t + (j olarak tam64) * ((i % 7 + 1) olarak tam64);
    i = i + 1;
}}
ver t;'''
        bek = 0
        for i in range(9):
            x, j = i/4, 0
            while j < 20+v and x < v:
                x, j = x*1.5+0.125, j+1
            bek += j * (i % 7 + 1)
    elif kural == 'maske':
        a, b = v % 8 + 1, 8 - v % 7
        op = '|' if z % 2 == 0 else '&'
        kod = f'''değişken x: vektör<tam32, 8> = vektor_yukle(d, 0);
değişken a: vektör<tam32, 8> = vektor_doldur({a});
değişken b: vektör<tam32, 8> = vektor_doldur({b});
değişken r: vektör<tam32, 4> = vektor_yukle(d, 0);
değişken s: vektör<tam32, 4> = vektor_yukle(d, 4);
değişken m = vektor_sec(vektor_alt(vektor_kucuk(x, a)) {op} vektor_ust(vektor_buyuk(x, b)), r, s);
değişken t: tam64 = {v};
iken i < 4 {{
    t = t * 11 + (vektor_eleman(m, i) olarak tam64);
    i = i + 1;
}}
ver t;'''
        bek = v
        for i in range(1, 5):
            sec = (i < a or i+4 > b) if op == '|' else (i < a and i+4 > b)
            bek = bek * 11 + (i if sec else i+4)
    elif kural == 'tur':
        kod = f'''değişken t = 0;
iken i < n {{
    değişken a: Dizi<tam32> = [i, {v}];
    t = t + a[0] + a[1];
    i = i + 1;
}}
ver t olarak tam64;'''
        bek = sum(range(9)) + 9*v
    elif kural == 'kalan':
        kod = f'''değişken s: tam32 = {v};
iken i < n {{
    s = (s * {17+v} + 11) % 9973;
    d[i] = s % 100;
    i = i + 1;
}}
ver s olarak tam64;'''
        bek = v
        for _ in range(9):
            bek = (bek * (17+v) + 11) % 9973
    elif kural == 'secim':
        kod = f'''değişken v = {v};
iken i < n {{
    eğer v < d[i] {{ d[i] = v; }}
    i = i + 1;
}}
ver d[n-1] olarak tam64;'''
        bek = min(v, 9)
    elif kural == 'ilerle':
        kod = f'''değişken t = {v};
iken i < n {{
    değişken x = d[i];
    i = i + 1;
    eşleş x & 3 {{
        0 => {{ t = t + x; }}
        1 => {{ eğer t > 9 {{ i = i + 1; }} }}
        _ => {{ t = t ^ x; }}
    }}
}}
ver t olarak tam64;'''
        bek, i = v, 0
        while i < 9:
            i += 1
            if i % 4 == 0:
                bek += i
            elif i % 4 == 1:
                i += int(bek > 9)
            else:
                bek ^= i
    elif kural == 'kopya':
        kod = f'''değişken r = n - 1;
iken i < r {{ d[i] = d[i+1]; i = i + 1; }}
ver (d[{z%8}] + {v}) olarak tam64;'''
        bek = z % 8 + 2 + v
    elif kural == 'uyum':
        yer = 1 + z % 2
        kod = f'''değişken j = 0;
değişken k = 4;
d[4] = 1;
d[5] = {2 if yer == 2 else v+1};
iken i < {v+3} ve k+i < n ve d[j+i] == d[k+i] {{ i = i + 1; }}
ver i olarak tam64;'''
        bek = yer
    else:
        kod = f'''değişken t = {v};
iken i + 1 < n {{
    eğer i % 5 != 2 ve d[i] < d[i+1] {{ t = t + 1; }}
    i = i + 1;
}}
ver t olarak tam64;'''
        bek = v + sum(i % 5 != 2 for i in range(8))
    return Program(no, ilk + kod, kural, bek)


def panikler():
    return [Program(BOY + 10*z + 9, kod, panik=True) for z, kod in enumerate((
        'ver d[n] olarak tam64;', 'ver (n / (n - 9)) olarak tam64;',
        'ver (n << (n + 23)) olarak tam64;'))]
