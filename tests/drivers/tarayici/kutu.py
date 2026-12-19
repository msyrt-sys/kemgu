"""python3 -B tests/drivers/tarayici/kutu.py > tests/drivers/tarayici/kutu.tsv"""
from itertools import product

turler = {'inline': 'satır', 'block': 'blok', 'inline-block': 'inline-block',
          'list-item': 'list-item', 'none': None}
for sol, orta, sag in product(turler, repeat=3):
    html = '<b>A</b><i>B</i><u>C</u>'
    stiller = [sol, orta, sag]
    css = ''.join(f'{ad}{{display:{tur}}}' for ad, tur in zip('biu', stiller))
    kutular = ['-1 0 blok auto', '0 2 blok auto']
    karma = any(t in ('block', 'list-item') for t in stiller)
    grup = None
    for no, tur in enumerate(stiller):
        if tur == 'none':
            continue
        if tur in ('block', 'list-item'):
            grup = None
        elif karma and grup is None:
            grup = len(kutular)
            kutular.append('1 -1 anonim auto')
        kaynak = 3 + 2*no
        ust = len(kutular)
        kutular.append(f'{grup or 1} {kaynak} {turler[tur]} auto')
        if tur == 'list-item':
            kutular.append(f'{ust} {kaynak} im auto')
        kutular.append(f'{ust} {kaynak+1} metin auto')
    print(html, css, '|'.join(kutular), sep='\t')
