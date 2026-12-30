"""İzlenen bekleme noktalarını satır satır çıkar. Çıktı TSV, özet stderr."""
import ast
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys


def sayi(ifade):
    if isinstance(ifade, ast.Constant) and type(ifade.value) in (int, float):
        return ifade.value
    return None


def tara(kod, dosya=""):
    agac = ast.parse(kod)
    # Yerel bekle() işlevleri aynı süre varsayımını taşımıyor.
    ortak = {a.asname or a.name: a.name for i in ast.walk(agac)
             if isinstance(i, ast.ImportFrom) and i.module in
             ('bekle', 'dalga12_kahin', 'dalga37_ssh_qemu', 'dalga36_pty_qemu', 'masa_soket')
             for a in i.names}
    if dosya == 'tests/qemu/dalga12_kahin.py':
        ortak['wait_for'] = 'wait_for'
    if dosya == 'tests/qemu/bekle.py':
        ortak.update({i.name: i.name for i in agac.body if isinstance(i, ast.FunctionDef)})
    for n in ast.walk(agac):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            if isinstance(n.left, ast.Call) and ast.unparse(n.left.func).split('.')[-1] in (
                    'monotonic', 'time', 'perf_counter', 'monotonic_ns', 'perf_counter_ns'):
                yield n.lineno, 'saat+eşik', n.right, 'konak'
        if not isinstance(n, ast.Call):
            continue
        ad = ast.unparse(n.func).split('.')[-1]
        if isinstance(n.func, ast.Name):
            ad = ortak.get(ad, ad)
        kw = {k.arg: k.value for k in n.keywords}
        ilk = n.args[0] if n.args else None
        tur = 'konak'
        if isinstance(n.func, ast.Name) and n.func.id in ortak and ad in ('gozle', 'tam_seri', 'hlt_bekle'):
            i = {'gozle': 1, 'tam_seri': 4, 'hlt_bekle': 2}[ad]
            sure = kw.get('sure', n.args[i] if len(n.args) > i else None)
            if ad == 'hlt_bekle' and sure is None:
                sure = ast.Constant(5)
            if ad != 'gozle' and (sayi(sure) or 0) <= 60:
                tur = 'süreç izliyse'
        elif ad in ('bekle', 'wait_for', 'konak_bekle', 'vcpu_bekle', 'tik_bekle', 'qmp_baglan'):
            if not isinstance(n.func, ast.Name) or n.func.id not in ortak:
                ikinci = n.args[1] if isinstance(n.func, ast.Attribute) and len(n.args) > 1 else None
                yield n.lineno, 'diğer.' + ad, kw.get('sure', ikinci), 'uygulamaya bağlı'
                continue
            sure = kw.get('sure', kw.get('seconds'))
            if ad == 'wait_for' and len(n.args) >= 3:
                sure = n.args[2]
            if sure is None:
                sure = ast.Constant({'tik_bekle': 5, 'qmp_baglan': 10}.get(ad, 15))
            if ad == 'tik_bekle':
                tur = 'tik'
            elif ad == 'vcpu_bekle':
                tur = 'vCPU'
            elif ad in ('bekle', 'wait_for'):
                if 'ilerleme' in kw or 'saat' in kw:
                    tur = 'açık iz'
                elif (ad == 'wait_for' or 'surec' in kw) and (sayi(sure) or 0) <= 60:
                    tur = 'süreç izliyse'
        elif ad in ('sleep', 'settimeout', 'Timer', 'alarm'):
            sure = ilk
        elif 'timeout' in kw:
            ad, sure = 'timeout=', kw['timeout']
        elif 'sure' in kw and sayi(kw['sure']) is not None:
            # komut, hucre vb. sarmalayıcılar. Saat türünü adından çıkarma.
            sure, tur = kw['sure'], 'uygulamaya bağlı'
        elif ad in ('wait', 'poll', 'result') and ilk:
            sure = ilk
        elif ad == 'join' and sayi(ilk) is not None:
            # str, bytes ve yol birleştirmelerini bekleme olarak sayma.
            sure = ilk
        elif ad == 'select' and len(n.args) == 4:
            sure = n.args[3]
        else:
            continue
        # select(..., 0) anlık yoklama, alarm(0) ise iptal.
        if sayi(sure) != 0:
            yield n.lineno, ad, sure, tur


def satirlar():
    yollar = subprocess.check_output(['git', 'ls-files', '-z', 'tests/', 'test/*_harness.sh'])
    for ad in yollar.decode().split('\0'):
        if ad.startswith('tests/bekle257/') or not ad.endswith(('.py', '.sh', '.mk')):
            continue
        kod = Path(ad).read_text(encoding='utf-8-sig')
        if ad.endswith('.py'):
            for no, islem, sure, tur in sorted(tara(kod, ad), key=lambda r: r[0]):
                deger = ast.unparse(sure) if sure else '?'
                yield ad, no, islem, deger, tur, 'sabit' if sayi(sure) is not None else 'dolaylı'
        else:
            for no, satir in enumerate(kod.splitlines(), 1):
                for m in re.finditer(r'(?:^|[\s;@(&|])(sleep|timeout)\s+((?:-[^ ]+\s+)*\d+(?:\.\d+)?[smhd]?)\b',
                                     satir.partition('#')[0]):
                    yield ad, no, m[1], m[2], 'kabuk', 'sabit'


if __name__ == '__main__':
    sayac = Counter()
    print('dosya', 'satır', 'çağrı', 'eşik', 'kaynak', 'tür', sep='\t')
    for satir in satirlar():
        print(*satir, sep='\t')
        sayac[satir[-1], satir[-2]] += 1
    for anahtar, adet in sorted(sayac.items()):
        print(*anahtar, adet, file=sys.stderr)
