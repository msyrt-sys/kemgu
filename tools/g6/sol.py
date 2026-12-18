"""AMT SOL çıktısını zaman damgalı JSONL olarak kaydet."""
import argparse
import base64
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import socket
import select
import threading
import yonlendirme
import time

from guc import G6, parola_oku


@contextmanager
def oturum(parola, hedef=G6, port=16994):
    if hedef not in (G6, '127.0.0.1'):
        raise ValueError('G6 veya yerel sınama adresi gerekli')
    with socket.create_connection((hedef, port), timeout=10) as s:
        yonlendirme.baslat(s, parola_oku(parola))
        s.settimeout(None)
        al, yaz = socket.socketpair()
        with al:
            isci = threading.Thread(target=yonlendirme.aktar, args=(s, yaz))
            isci.start()
            try:
                yield al.fileno()
            finally:
                al.close()
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                isci.join()


def kaydet(fd, yol, sure=180, baslat=None):
    # SeriKosucu ile aynı bayt koruyan biçim. Eski günlüğü ezme.
    son = time.monotonic() + sure
    kalan_satir = b""
    boy = 0
    acildi = False
    with os.fdopen(os.open(yol, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600),
                   'w', encoding='utf-8') as f:
        if baslat:
            baslat()
        while True:
            kalan = son - time.monotonic()
            if kalan <= 0 or not select.select([fd], [], [], kalan)[0]:
                raise TimeoutError('SOL kabuk zaman aşımı')
            parca = os.read(fd, 8192)
            if not parca:
                raise EOFError('SOL kapandı')
            f.write(json.dumps(dict(zaman=datetime.now(timezone.utc).isoformat(timespec='milliseconds'),
                                    yon='al', baytlar=base64.b64encode(parca).decode('ascii')))+'\n')
            f.flush()
            boy += len(parca)
            if boy > 8*1024*1024:
                raise ValueError('SOL sınırı aşıldı')
            *satirlar, kalan_satir = (kalan_satir+parca).split(b'\n')
            if len(kalan_satir) > 65536:
                raise ValueError('SOL satırı uzun')
            for satir in satirlar:
                satir = satir.removesuffix(b'\r')
                if satir == b'KEMGU ACILIS':
                    acildi = True
                if acildi and satir == b'KABUK_HAZIR':
                    return


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parola', type=Path, required=True)
    p.add_argument('gunluk', type=Path)
    a = p.parse_args()
    try:
        with oturum(a.parola) as fd:
            kaydet(fd, a.gunluk)
    except Exception:
        p.exit(1, 'SOL günlüğü tamamlanamadı.\n')
