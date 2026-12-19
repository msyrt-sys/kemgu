"""python3 tests/drivers/tarayici/satir.py > tests/drivers/tarayici/satir.tsv"""
from itertools import product
from textwrap import wrap

for mode, hiz, boy, agir in product(['normal', 'nowrap', 'pre'],
                                    ['left','center','right'], [12,16,22], ['normal','bold']):
    g = boy//2
    h = boy + (agir == 'bold')
    css = f'p{{white-space:{mode};text-align:{hiz};font-size:{boy}px;font-weight:{agir}}}'
    metin = 'ab  cde fg hi'
    n = 73//g
    if mode == 'normal':
        satirlar = wrap(' '.join(metin.split()), n)
    elif mode == 'pre':
        satirlar = [metin[:n], 'XY']
    else:
        satirlar = [' '.join(metin.split())[:n]]
    alanlar = []
    for i, satir in enumerate(satirlar):
        w = len(satir)*g
        x = {'left':0,'center':(73-w)//2,'right':73-w}[hiz]
        alanlar.append(f'{x},{h*i},{w},{h}')
    print('<p>'+metin+('&#10;XY' if mode == 'pre' else ''),css,'|'.join(alanlar),sep='\t')
