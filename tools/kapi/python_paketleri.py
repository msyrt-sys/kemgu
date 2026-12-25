"""Uzun koşumdan önce aynı Python ile gereken modülleri gerçekten yükle."""
import argparse
from importlib import import_module

PAKETLER = {
    'kabul87': ('paramiko', 'cryptography'),
    'kahin90': ('blake3', 'cryptography', 'nacl.bindings'),
}
AD = {'nacl.bindings': 'PyNaCl'}


def eksikler(kapi):
    for modul in PAKETLER[kapi]:
        try:
            import_module(modul)
        except (ImportError, OSError) as hata:
            yield f'{AD.get(modul, modul)} ({hata})'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kapi', choices=PAKETLER)
    a = p.parse_args()
    eksik = list(eksikler(a.kapi))
    if eksik:
        p.error('Eksik veya yüklenemeyen Python paketi — '+', '.join(eksik))
    print('Python paketleri OK', a.kapi, *PAKETLER[a.kapi])
