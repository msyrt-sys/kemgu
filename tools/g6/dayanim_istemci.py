"""H5 TCP hizmetine belirtilen süre boyunca bağlan, her yankıyı doğrula."""
import argparse
from threading import Event, Timer

from dayanim_ag import istemci


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hedef', required=True, help='test sunucusunun adresi')
    p.add_argument('--port', type=int, required=True)
    p.add_argument('--sure', type=int, required=True, help='saniye')
    a = p.parse_args()
    if not a.hedef.strip() or not 1 <= a.port <= 65535 or a.sure <= 0:
        p.error('hedef, 1–65535 arası port ve pozitif süre gerekli')
    dur = Event()
    zaman = Timer(a.sure, dur.set)
    zaman.start()
    try:
        adet = istemci(a.hedef, a.port, dur)
        if not adet:
            raise ValueError('bağlantı kurulmadı')
    except (ValueError, OSError) as hata:
        print('TCP RED', hata)
        return 1
    finally:
        zaman.cancel()
        zaman.join()
    print(f'TCP OK doğrulanan={adet}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
