"""Dört açılış ızgarasını ve sınırın bir satır ötesini gerçek konsolla dene."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def main():
    sablon = Path('tests/drivers/masa135/izgara_test.kem.in').read_text(encoding='utf-8')
    with TemporaryDirectory(dir='build', prefix='izgara135-') as td:
        yollar = []
        for w, h in [(672, 520), (800, 536), (848, 520), (672, 472)]:
            g, y = (w-16)//8, (h-88)//16
            metin = sablon
            for ad, n in dict(GEN=g, YUK=y, ARTI=y+1, SAG=g-1, ADET=g*y, SON=g*y-1).items():
                metin = metin.replace('@'+ad+'@', str(n))
            p = Path(td)/f'konsol_{g}_{y}.kem'
            p.write_text(metin, encoding='utf-8', newline='')
            yollar.append(p)
        # Windows'ta çıplak 'bash' System32'deki WSL'e gider; which PATH sırasına uyar.
        subprocess.run([shutil.which('bash') or 'bash', 'otomasyon/chatgpt/dogrula.sh',
                        *(p.as_posix() for p in yollar)], check=True)


if __name__ == '__main__':
    main()
