"""Üç açılışın her iş için en az komutlu penceresini seç."""
import json
from pathlib import Path
import sys

from olc242 import ADET


def sec(d, ad, mimari):
    v = [json.loads(s) for s in (d/f'{ad}-{mimari}.log').read_text(encoding='utf-8').splitlines()
         if s.startswith('{')]
    assert len(v) >= 3 and all(list(x) == list(ADET) for x in v)
    return {k: min((x[k] for x in v), key=lambda y: sum(y.values())) for k in ADET}


def rapor(d, ad):
    print('mimari\tiş\tadet\tkomut/iş\tLinux/iş\toran\tkullanıcı/pencere\tilk on çekirdek simgesi/pencere')
    for m in ('arm64', 'x86_64'):
        linux = sec(d, 'linux', m)
        v = sec(d, ad, m)
        for islem, n in [*ADET.items(), ('gecis', ADET['boru']*2)]:
            k = 'boru' if islem == 'gecis' else islem
            a, b = sum(v[k].values())/n, sum(linux[k].values())/n
            agir = sorted(((t, f) for f, t in v[k].items() if f != 'kullanici'), reverse=True)
            print(m, islem, n, a, b, round(a/b, 4), v[k]['kullanici'],
                  ' '.join(f'{f}={t}' for t, f in agir[:10]), sep='\t')


def dokum(d):
    print('mimari\tsimge\t'+'\t'.join(f'{ad}_{k}' for ad in ('ilk','son') for k in ADET))
    for m in ('arm64', 'x86_64'):
        sutun = [v for ad in ('ilk', 'son') for v in sec(d, ad, m).values()]
        for f in sorted(set().union(*sutun)):
            print(m, f, *(v.get(f, 0) for v in sutun), sep='\t')


if __name__ == '__main__':
    if sys.argv[2] == 'dokum':
        dokum(Path(sys.argv[1]))
    else:
        rapor(Path(sys.argv[1]), sys.argv[2])
