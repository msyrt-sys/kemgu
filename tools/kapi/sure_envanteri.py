"""Sabit konuk beklemelerini kök takım tüketicilerine göre listele."""
import ast
from collections import defaultdict
from kapi_haritasi import KOK, kaynak_grafi


def tara():
    graf = kaynak_grafi(KOK)
    satirlar = defaultdict(set)
    for p in sorted((KOK / 'tests').rglob('*.py')):
        yol = p.relative_to(KOK).as_posix()
        for cagri in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if not isinstance(cagri, ast.Call):
                continue
            ad = ast.unparse(cagri.func).split('.')[-1]
            kw = {k.arg: k.value for k in cagri.keywords}
            deger = next((kw[k] for k in ('sure', 'timeout', 'seconds') if k in kw), None)
            if deger is None and ad == 'wait_for':
                deger = cagri.args[2] if len(cagri.args) > 2 else ast.Constant(15)
            if deger is None and isinstance(cagri.func, ast.Name) and ad == 'bekle':
                deger = ast.Constant(15)
            if isinstance(deger, ast.Constant) and type(deger.value) in (float, int):
                for kapi in graf.get(yol) or ['alt takım']:
                    satirlar[kapi, yol].add(deger.value)
    print('kapı\tkaynak\tsabit bekleme (sn)')
    for (kapi, yol), degerler in sorted(satirlar.items()):
        print(kapi, yol, ', '.join(map(str, sorted(degerler))), sep='\t')


if __name__ == '__main__':
    tara()
