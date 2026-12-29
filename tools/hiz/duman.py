"""Küçük çiftleri depo doğrulayıcısıyla da çalıştır (Clang varsayılanı)."""
import tempfile
from pathlib import Path

from kahin import beklenen
from olc import IS, KOK, isler, komut, oku, ozet


def main():
    with tempfile.TemporaryDirectory(dir=KOK/'build', prefix='duman172-') as d:
        w = Path(d)
        dosya = w / 'veri.txt'
        dosya.write_bytes(bytes(32 + i % 95 for i in range(8192)))
        yollar = []
        for ad, (_, n) in isler().items():
            kaynak = oku(IS / (ad+'.kem.in'))
            if ad == 'dosya':
                sol, ayrac, sag = kaynak.partition('"veri.txt"')
                if not ayrac or ayrac in sag:
                    raise ValueError(ad)
                kaynak = f'{sol}"{dosya.relative_to(KOK)}"{sag}'
            kaynak += 'işlev main() -> tam32 {\n'
            for t in (11, 24):
                hedef = ozet(n, t) if ad == 'sha256' else beklenen(ad, n, t)
                kaynak += f'    eğer iş({n}, {t}) != ({hedef} olarak tam64) {{ ver 1; }}\n'
            p = w / (ad + '.kem')
            p.write_text(kaynak + '    ver 0;\n}\n', encoding='utf-8', newline='')
            yollar.append(p)
        komut('bash', 'otomasyon/chatgpt/dogrula.sh', *yollar)


if __name__ == '__main__':
    main()
