"""python3 tests/drivers/tarayici/blok.py > tests/drivers/tarayici/blok.tsv"""
from itertools import product

for w, (m, left, right), p, b in product(
        ['auto','50%','62px','400px'],
        [('8px auto',None,None), ('8px 3px 2px 4px',4,3), ('8px 5px 2px auto',None,5)],
        [0,7,13], [0,2]):
    css = f'p{{width:{w};margin:{m};padding:{p}px;border:{b}px solid}}'
    space = 201 - (left or 0) - (right or 0) - 2*(p+b)
    width = min(space, {'auto':space,'50%':100,'62px':62,'400px':400}[w])
    x = 6 + (left if left is not None else (space-width)//(2 if right is None else 1))
    y = 20 + max(8,11)
    print('<p>', css, f'{x},{y},{width+2*(p+b)},{17+2*(p+b)}|{x+p+b},{y+p+b},{width},17', sep='\t')
