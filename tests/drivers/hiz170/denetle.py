"""Sınırlı hesap işinin sonlandırılana dek yaşayacağını varsayan doğrudan komutları bul."""
import ast
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[3]
BASLAT = re.compile(r'(?:(?:baslat|calistir|oncelik \d+) )?(?:/[^ ]*/)?hesap(?:\.elf)?'
                    r'(?: uzun(?: yerel)?)?( ?&)?')
PID = r'(\d+|@\w*)'
CANLI = re.compile(r'(?:sonlandir|oldur -(?:DURDUR|SONLANDIR)|onplan|on|arka) %?'+PID)
BITIS = re.compile(r'bekle %?'+PID)
SATIR = re.compile(r'(?:^|\n)'+PID+r' (?:hazir|kosuyor) (?:/[^ ]*/)?hesap(?:\.elf)?(?: |$)')


def metin(x):
    if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr == 'encode':
        return metin(x.func.value)
    if isinstance(x, ast.JoinedStr):
        return ''.join(metin(n) for n in x.values)
    if isinstance(x, ast.FormattedValue):
        # Ayrı sayaçları tek PID sayma. Örneğin {arka} ile {on} farklıdır.
        return '@'+x.value.id if isinstance(x.value, ast.Name) else '@'
    if isinstance(x, ast.Constant):
        if isinstance(x.value, bytes):
            return x.value.decode('utf-8', errors='replace')
        if isinstance(x.value, str):
            return x.value
    return ''


def komutlar(kapsam):
    # Kod sırasını koru. Başka işlevin sonlandir komutu bu işin kanıtı olamaz.
    for x in ast.iter_child_nodes(kapsam):
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(x, ast.Call):
            ad = getattr(x.func, 'attr', getattr(x.func, 'id', ''))
            if ad in ('input', 'run', 'komut', 'cevap', 'seri_komut', 'tus', 'vurus', 'yaz'):
                args = [metin(a) for a in x.args]
                if any(k.arg == 'ctrl' and isinstance(k.value, ast.Constant) and k.value.value is True
                       for k in x.keywords):
                    args.append('ctrl')
                yield x.lineno, ad, args
        elif isinstance(x, ast.Tuple) and len(x.elts) == 2 and metin(x.elts[0]):
            yield x.lineno, 'tablo', [metin(a) for a in x.elts]
        yield from komutlar(x)


def olcum_ciftleri(kapsam):
    # İçteki ölçüm işlevi komut çiftini dolaşıp her PID'yi sonlandırıyorsa
    # çağrı yerindeki iki komutu da denetle (Dalga 32 öncelik ölçümü).
    olcumler = {}
    for tanim in kapsam.body:
        if not isinstance(tanim, ast.FunctionDef) or len(tanim.args.args) != 1:
            continue
        for no, ad, args in komutlar(tanim):
            if ad == 'run' and args and args[0].startswith('sonlandir @'):
                olcumler[tanim.name] = no
    if olcumler:
        for x in ast.walk(kapsam):
            if not isinstance(x, ast.Call) or not isinstance(x.func, ast.Name):
                continue
            no = olcumler.get(x.func.id)
            if no and len(x.args) == 1 and isinstance(x.args[0], (ast.Tuple, ast.List)):
                for a in x.args[0].elts:
                    komut = metin(a)
                    if komut.endswith('&') and BASLAT.fullmatch(komut):
                        yield a.lineno, no


def bul(kod):
    agac = ast.parse(kod)
    for kapsam in ast.walk(agac):
        if not isinstance(kapsam, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        yield from olcum_ciftleri(kapsam)
        bekleyen = {}
        for no, ad, args in komutlar(kapsam):
            if ad in ('tus', 'vurus') and 'c' in args and 'ctrl' in args:
                if 'ön' in bekleyen:
                    yield bekleyen.pop('ön'), no
            if args and args[0] in ('ps', 'isler', 'top'):
                for yanit in args[1:]:
                    for m in SATIR.finditer(yanit):
                        if m[1] in bekleyen:
                            yield bekleyen.pop(m[1]), no
            for i, ham in enumerate(args):
                s = ' '.join(ham.split())
                m = BASLAT.fullmatch(s)
                if m:
                    pid = re.search('pid='+PID, ' '.join(args[i+1:]))
                    kim = (pid[1] if pid else '?') if m[1] else 'ön'
                    if 'cikis=' not in ''.join(args[i+1:]):
                        bekleyen[kim] = no
                elif (m := BITIS.fullmatch(s)):
                    bekleyen.pop(m[1], None)
                    bekleyen.pop('?', None)
                elif (m := CANLI.fullmatch(s)):
                    kim = m[1] if m[1] in bekleyen else '?'
                    if kim in bekleyen:
                        yield bekleyen.pop(kim), no


def main():
    sayi = 0
    hatalar = []
    for dizin in ('qemu', 'drivers'):
        for yol in sorted((KOK/'tests'/dizin).rglob('*.py')):
            sayi += 1
            for ilk, son in bul(yol.read_text(encoding='utf-8')):
                hatalar.append(f'{yol.relative_to(KOK)}:{ilk} sınırlı hesap, {son}. satırda canlı bekleniyor')
    if hatalar:
        print(*hatalar, sep='\n', file=sys.stderr)
        return 1
    if not sayi:
        raise ValueError('Kâhin kaynağı bulunamadı')
    print(f'HIZ170 {sayi} Python dosyası, sınırlı hesap denetimi OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
