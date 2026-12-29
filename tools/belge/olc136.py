"""Tanı dökümlerini tüm izlenen programlar için karşılaştır. Depo kökünde çalışır."""
from pathlib import Path
import json
import re
import subprocess
import sys
import time


def bellek():
    while True:
        bilgi = Path('/proc/meminfo').read_text(encoding='utf-8')
        if int(re.search(r'MemAvailable:\s+(\d+)', bilgi)[1]) >= 10 * 1024**2:
            return
        time.sleep(5)


def programlar():
    veri = subprocess.check_output(['git', 'ls-files', '-z', '*.kem'])
    return veri.decode().rstrip('\0').split('\0')


def insan(hata):
    metin = hata.decode(errors='replace')
    iletiler = re.findall(r'^hata\[(\w+)\]: (.*(?:\n  [`][^\n]* mi demek istediniz[?])?)', metin, re.M)
    if len(iletiler) != len(re.findall(r'^hata\[', metin, re.M)):
        raise ValueError('Tanı başlığı ayrıştırılamadı')
    return iletiler


def olc(ikili, dosya, taban=None):
    eski = json.loads(Path(taban).read_text(encoding='utf-8')) if taban else None
    sonuc = {}
    bas = time.monotonic()
    for i, yol in enumerate(programlar()):
        if i % 100 == 0:
            print(i, yol, round(time.monotonic()-bas, 2), flush=True)
        bellek()
        p = subprocess.run([ikili, '--checkdump', yol], capture_output=True, timeout=240)
        veri = p.stdout.decode()
        yan = p.stderr.decode(errors='replace').splitlines()
        if p.returncode or not re.fullmatch(r'OK\n|(?:[A-Z]+\d+[a-z]?\t\d+\t\d+\n)+', veri):
            raise ValueError((yol, p.returncode, veri[:200], p.stderr[:200]))
        iletiler = []
        if veri != 'OK\n':
            p = subprocess.run([ikili, '--check', yol], capture_output=True, timeout=240)
            iletiler = insan(p.stderr)
            if p.returncode != 1 or not iletiler:
                raise ValueError((yol, p.returncode, p.stderr[:200]))
        sonuc[yol] = [veri, iletiler, yan]
        if eski and (eski[yol][0] != veri or [k for k, _ in eski[yol][1]] != [k for k, _ in iletiler]
                     or [v.partition(':')[0] for v in eski[yol][2]] != [v.partition(':')[0] for v in yan]):
            raise ValueError((yol, eski[yol][0][:500], veri[:500]))
    if eski and sonuc.keys() != eski.keys():
        raise ValueError('Dosya kümesi değişti')
    Path(dosya).write_text(json.dumps(sonuc, ensure_ascii=False), encoding='utf-8')
    print(ikili, len(sonuc), 'dosya', sum(v.count('\n') for v, _, _ in sonuc.values() if v != 'OK\n'),
          'tanı', len({k for _, ms, _ in sonuc.values() for k, _ in ms}), 'insan çıktısında kod')


if __name__ == '__main__':
    olc(*sys.argv[1:])
