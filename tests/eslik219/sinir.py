"""Önceki sessiz yanlışların komşuları. Geçersiz indis üretmeden koşulu sar."""
from uretec import Program, YOLLAR


def sinirlar():
    for z, u in enumerate((2147483600, 2147483647, 2147483584)):
        # 60+u ilk iki örnekte sarar. Sayaç taşmadığında hiç tur yapılmaz.
        for j, kosul in enumerate(('s + u < n', 's < n - u - u')):
            kod = f'''değişken s: tam32 = 60;
değişken u: tam32 = {u};
değişken t = 0;
iken {kosul} ve s < 69 {{
    t = t + d[s-60];
    s = s + 1;
}}
ver t olarak tam64;'''
            i = 60
            while i < 69:
                sol, sag = (i+u, 9) if j == 0 else (i, 9-u-u)
                def sar(x):
                    return (x + 2**31) % 2**32 - 2**31
                if sar(sol) >= sar(sag):
                    break
                i += 1
            yield Program(60000+2*z+j, kod, bek=sum(range(1, i-59)))

    # Kalan yinelemesinde atama dışında bir ikinci yazma. Yöntem ve başvuru
    # Lig680'in var olan skaler yardımcılarını kullanır.
    for j, yol in enumerate(YOLLAR):
        bas, s = 'değişken s: tam32 = 3;', 's'
        ek = {
            'atama': 's = s + 2;',
            'başvuru': 'ek32(&değişken s);',
            'yöntem': 's.artir();',
            'kapanış': 'değişken f = |v: tam32| s + v; s = f(2);',
            'alan': 'k.x = k.x + 2;',
            'küresel': 'yaz(s + 2); s = oku();',
            'takma': 'y.x = y.x + 2;',
            'generic': 's = kimlik(s + 2);',
            'varsayılan': 'k.ilerle(k.x + 2);',
            'eşleş': 'değişken a: seçimlik<tam32> = değer(s + 2); eşleş a { değer(v) => { s = v; } hiç => { ver -1; } }',
        }[yol]
        if yol in ('alan', 'takma', 'varsayılan'):
            bas, s = 'değişken k: Kutu<tam32> = Kutu { x: 3 };', 'k.x'
        if yol == 'takma':
            bas += '\ndeğişken y: &değişken Kutu<tam32> = &değişken k;'
        kod = f'''{bas}
değişken i = 0;
iken i < n {{
    {s} = ({s} * 17 + 11) % 9973;
    {ek}
    d[i] = {s};
    i = i + 1;
}}
ver {s} olarak tam64;'''
        bek = 3
        for _ in range(9):
            bek = (bek * 17 + 11) % 9973 + 2
        yield Program(60010+j, kod, bek=bek)
