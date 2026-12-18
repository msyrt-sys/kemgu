"""SOL JSONL içindeki son açılışın tamamlanmış donanım bloğunu oku."""
import base64
import json
from pathlib import Path


def parcalar(yol: Path):
    if yol.stat().st_size > 32*1024*1024:
        raise ValueError('SOL günlüğü çok büyük')
    boy = 0
    with yol.open('rb') as f:
        for satir in f:
            damga = None
            if satir.startswith(b'{'):
                parca = json.loads(satir)
                if parca['yon'] != 'al':
                    continue
                damga = parca.get('zaman')
                satir = base64.b64decode(parca['baytlar'], validate=True)
            boy += len(satir)
            if boy > 8*1024*1024:
                raise ValueError('SOL verisi çok uzun')
            yield damga, satir


def sol_oku(yol: Path):
    return b''.join(veri for _, veri in parcalar(yol)).replace(b'\r\n', b'\n')


def donanim(veri):
    satirlar = veri.split(b'\n')
    bas = b'KEMGU ACILIS'
    if bas not in satirlar:
        raise ValueError('Açılış eksik')
    son = satirlar[len(satirlar)-satirlar[::-1].index(bas):]
    son = son[:son.index(b'KABUK_HAZIR')]
    etiket = b'KEMGU DONANIM 1 '
    yer = [i for i, s in enumerate(son) if s.startswith(etiket)]
    if len(yer) != 1 or son.count(b'KEMGU DONANIM SON') != 1:
        raise ValueError('Donanım bloğu eksik veya yinelenmiş')
    n = son[yer[0]][len(etiket):]
    blok = son[yer[0]+1:son.index(b'KEMGU DONANIM SON')]
    b = b'\n'.join(blok)+b'\n'
    if not blok or len(b) > 65536 or n != str(len(blok)).encode():
        raise ValueError('Donanım bloğu uzunluğu geçersiz')
    b.decode('utf-8')
    return b
