"""Bağımsız beklenen stil satırları. python3 tests/drivers/tarayici/stil_ornek.py"""
from pathlib import Path

alan = ['display', 'color', 'background-color', 'font-size', 'font-weight', 'font-style',
        'text-align', 'margin', 'padding', 'border-width', 'width', 'white-space', 'list-style-type']
ilk = ['inline', 'black', 'transparent', '16px', 'normal', 'normal', 'start',
       '0', '0', '0', 'auto', 'normal', 'disc']
satirlar = []


def ornek(html, css, cizgi='solid', renk='currentcolor', **bekle):
    stil = ilk.copy()
    for ad, v in bekle.items():
        stil[alan.index(ad.replace('_', '-'))] = v
    if (cizgi, renk) != ('solid', 'currentcolor'):
        stil.extend(['none', cizgi, renk])
    satirlar.append('\t'.join((html, css, '|'.join(stil))))


for ad, degerler in zip(alan, [
    ['none', 'block', 'inline-block', 'list-item', 'table'],
    ['#123', '#abcdef', 'red', 'green', 'blue', 'white'],
    ['#ffe', '#ffeeaa', 'purple', 'teal', 'black'],
    ['0', '1px', '20px', '40px', '16384px'],
    ['bold', '100', '300', '500', '900'],
    ['italic', 'oblique'],
    ['left', 'right', 'center', 'justify', 'end'],
    ['auto', '1px', '-2px 0', '2% auto', '0 1px 2px 3px'],
    ['4px', '50%', '0 2px', '1px 2px 3px'],
    ['thin', 'medium', 'thick', '1px 2px 3px 4px'],
    ['0', '42px', '100%', '50%', '16384px'],
    ['nowrap', 'pre', 'pre-wrap', 'pre-line'],
    ['decimal', 'circle', 'square', 'none', 'lower-roman', 'upper-alpha']
], strict=True):
    for v in degerler:
        ornek('<span>', f'span{{{ad}:{v}}}', **{ad: v})
for ad, hatali in zip(alan, ['hidden', '#ggg', 'blue!', '-1px', '150', 'italics', 'middle',
                             '1 2', '-1px', '5%', '16385px', 'wrap', 'url(x)'], strict=True):
    ornek('<span>', f'*{{{ad}:{hatali}}}')
for etiket in ['div', 'section', 'ol', 'ul', 'p', 'article', 'header', 'footer', 'hr', 'main']:
    ornek('<'+etiket+'>', '', display='block', list_style_type='decimal' if etiket == 'ol' else 'disc')
for etiket in ['i', 'em']:
    ornek('<'+etiket+'>', '', font_style='italic')
for etiket in ['b', 'strong']:
    ornek('<'+etiket+'>', '', font_weight='bold')
for derece, boy in enumerate([32, 24, 19], 1):
    ornek(f'<h{derece}>', '', display='block', font_size=f'{boy}px', font_weight='bold')
for yuzde in (0, 10, 50, 75, 100, 125, 150, 200):
    ornek('<p><span>', f'p{{font-size:21px}}span{{font-size:{yuzde}%}}', font_size=f'{21*yuzde//100}px')
for sec in ['*', 'span', '#a', '.x', '[title]', 'div>span', 'body span', 'body > div .x',
            'div span.x[title]', 'span#a', 'span.x.y', '.z, .x']:
    ornek('<div><span class="x y" id=a title>', sec+'{color:red}', color='red')
for sec in ['#A', '.X', '.xy', '[href]', 'body>span', 'p span', 'div + span', 'span:first-child']:
    ornek('<div><span class="x y" id=a title>', sec+'{color:red}')
ornek('<span id=a>', '#a{color:red}span{color:blue}', color='red')
ornek('<span>', 'span{color:red}span{color:blue}', color='blue')
ornek('<span>', 'span{color:red;color:no}', color='red')
ornek('<span>', 'span{border:solid 2px blue}', border_width='2px', renk='blue')
ornek('<span>', 'span{border-width:3px;border:none}', cizgi='none')
ornek('<span>', 'span{border-color:red!important;border:blue dashed 3px}', border_width='3px',
      cizgi='dashed', renk='red')
ornek('<span>', 'span{border:green solid 2px;border-style:dashed}', border_width='2px',
      cizgi='dashed', renk='green')
ornek('<p><em>', 'p{padding:1px;color:red}', color='red', font_style='italic')
ornek('<p><em>', 'p{padding:1px} em{padding:inherit}', padding='1px', font_style='italic')
ornek('<a href=x>', '', color='blue')
ornek('<a>', '')
ornek('<ol><li>', '', display='list-item', list_style_type='decimal')
ornek('<p hidden>', '', display='none')
ornek('<pre>', '', display='block', white_space='pre')
assert len(set(satirlar)) == len(satirlar) >= 100
Path(__file__).with_name('stil.tsv').write_text('\n'.join(satirlar)+'\n', encoding='utf-8')
