"""Kullanıcı kılavuzundaki her komut örneğini QEMU kapısının girdisiyle eşleştir."""
import ast
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KILAVUZ = KOK/'belgeler/KEMGU_OS_Kullanici_Kilavuzu.md'
BLOK = r'^```text\n(?P<ornek>.*?)\n^```$'
ISARET = re.compile(r'^<!-- dalga(?P<dalga>27|28|29|30|31|32|33|34|35|36|37|39|41|42|43|44|52|53)-kapi: '
                    r'(?P<yol>tests/[\w/]+\.py) -->\n'+BLOK, re.S|re.M)
ORNEK = re.compile(BLOK, re.S|re.M)


def pid_sablonu(n):
    # Dağıtım kâhininde PID açılan süreçten alınır. Kılavuz ilk PID'yi örnekler.
    parcalar = []
    for deger in n.values:
        if isinstance(deger, ast.Constant) and isinstance(deger.value, str):
            parcalar.append(re.escape(deger.value))
        elif (isinstance(deger, ast.FormattedValue) and isinstance(deger.value, ast.Name)
              and deger.value.id == 'pid' and deger.conversion == -1 and deger.format_spec is None):
            parcalar.append(r'[1-9][0-9]*')
        else:
            return None
    return re.compile(''.join(parcalar))


def girdiler(yol):
    agac = ast.parse((KOK/yol).read_text(encoding='utf-8'))
    metinler, sablonlar = [], []
    for n in ast.walk(agac):
        if isinstance(n,ast.Constant) and isinstance(n.value,(str,bytes)):
            metinler.append(n.value.decode(errors='replace') if isinstance(n.value,bytes) else n.value)
        elif isinstance(n,ast.JoinedStr):
            desen = pid_sablonu(n)
            if desen:
                sablonlar.append(desen)
    return metinler, sablonlar


def dogrula(metin):
    bloklar = list(ISARET.finditer(metin))
    konumlar = {m.start('ornek') for m in bloklar}
    eksik = [metin.count('\n',0,m.start())+1 for m in ORNEK.finditer(metin)
             if m.start('ornek') not in konumlar]
    assert bloklar and not eksik, ('Kâhini olmayan örnek satırları', eksik)
    assert len(bloklar)==len(re.findall(r'^<!-- dalga[0-9]+-kapi:',metin,re.M))
    for blok in bloklar:
        dalga,yol,ornek=blok.group('dalga','yol','ornek')
        metinler,sablonlar=girdiler(yol)
        satirlar={s for girdi in metinler for s in girdi.splitlines()}
        if int(dalga)<31 and any(ornek in s for s in metinler):
            continue
        eksik=[s for s in ornek.splitlines()
               if s not in satirlar and not any(desen.fullmatch(s) for desen in sablonlar)]
        assert not eksik, (yol, eksik)
    satir = sum(len(m['ornek'].splitlines()) for m in bloklar)
    return len(bloklar), satir, len({m['yol'] for m in bloklar})


def main():
    ornek, satir, kahin = dogrula(KILAVUZ.read_text(encoding='utf-8'))
    print(f'Kılavuz doğrulandı, {ornek} örnek, {satir} komut satırı ve {kahin} kâhin')


if __name__ == '__main__':
    main()
