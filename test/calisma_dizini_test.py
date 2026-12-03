#!/usr/bin/env python3
"""[D-888] G30: kâhin çalışma dizini UNIX soket yolu sınırını AÇIK tanıyla reddeder."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tests' / 'qemu'))
import calisma_dizini as cd


def main():
    asil = cd.BUILD
    with tempfile.TemporaryDirectory(prefix='cd-') as kok:
        uzun = Path(kok) / ('u' * 90) / 'build'
        uzun.mkdir(parents=True)
        cd.BUILD = uzun
        try:
            with cd.calisma_dizini(prefix='soket-'):
                raise SystemExit('🔴 uzun yol KABUL edildi — sun_path denetimi yok')
        except RuntimeError as e:
            if 'sun_path' not in str(e):
                raise SystemExit(f'🔴 beklenmeyen tanı: {e}')
        if list(uzun.iterdir()):
            raise SystemExit('🔴 reddedilen dizin silinmedi: ' + str(list(uzun.iterdir())))
        # [D-901] POZİTİF: soket açmayan çağıran (`soket=False`) aynı uzun yolda KABUL edilmeli
        # (#366 CI: `surec_elf.py` 112 baytlık iç içe dizinde sahte RuntimeError ile düşüyordu).
        with cd.calisma_dizini(prefix='elf-', soket=False) as yol:
            assert Path(yol).is_dir()
        if list(uzun.iterdir()):
            raise SystemExit('🔴 soket=False dizini silinmedi: ' + str(list(uzun.iterdir())))
        kisa = Path(kok) / 'build'
        kisa.mkdir()
        cd.BUILD = kisa
        with cd.calisma_dizini(prefix='soket-') as yol:   # POZİTİF: kısa yol geçer
            assert Path(yol).is_dir()
        cd.BUILD = asil
    print('✓ calisma_dizini: uzun yol sun_path tanısıyla reddedildi, soket=False ve kısa yol kabul edildi')


if __name__ == '__main__':
    main()
