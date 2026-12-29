"""Gerçek KEMGU gövdelerini sayaçlı uçlara bağla. Geçici ürünler yalnız build altında."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

DIZIN = Path(__file__).parent
MASA = Path('test/kullanici/masaustu.kem')


def oku(p):
    return p.read_text(encoding='utf-8')


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    j = s.index('\n}', i)
    return s[i:j+2]+'\n'


def dene(w, ad, kod):
    yol = w/(ad+'.kem')
    yol.write_text(kod, encoding='utf-8', newline='')
    subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', yol], check=True, timeout=60)


def terminal(w, s):
    assert 'r=term_olay_bekle(olay,borular,beklenen,ms)' in s
    assert 'term_sayi_koy(borular,beklenen*3,t.cikti)' in s
    kaynak = oku(DIZIN/'terminal.kem.in')
    for ad in ('masa_alt', 'masa_ust', 'term_is_bak', 'term_girdi_yaz', 'term_olay_bekle'):
        kaynak += govde(s, ad)
    dene(w, 'terminal', kaynak)
    print('Terminal 1 MiB + EOF 257 okuma, 128 bayt 1 yazma, 500 kuyruk örneği')


def yuzey(w, s):
    test = oku(Path('tests/drivers/ekran/yuzey_test.kem'))
    i = s.index('{', s.index('işlev yuzey_satir('))+1
    s = s[:i]+' güvensiz { baglama=baglama+1; }'+s[i:]
    dene(w, 'yuzey', s.replace('genel ', '')+oku(DIZIN/'yuzey.kem.in')+test[test.index('yapı Bellek'):])
    print('Yüzey 1000 kırpma ve örtüşme, satır başına en çok iki adres')


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='hiz176-') as tmp:
        w = Path(tmp)
        terminal(w, oku(MASA))
        yuzey(w, oku(Path('drivers/ekran/yuzey.kem')))


if __name__ == '__main__':
    main()
