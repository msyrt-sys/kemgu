"""Üretim işlevi, derlenen tekil değişiklikler ve kesin çıkış kodları."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz

D = Path(__file__).resolve().parent
KABUK = Path('test/ornekler/kem_os_x86_kabuk.kem')


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    return s[s.rfind('\n', 0, i)+1:s.index('\n}', i)+2]+'\n'


def denetle(w):
    tcp = Path('drivers/ag/tcp.kem').read_text(encoding='utf-8')
    boz(w, 'vade', tcp+'\n'+(D/'vade.kem.in').read_text(encoding='utf-8'), [
        ('gecikme', 't=s.ack_ms;', 't=0;', 42),
        ('canli', 'son: tam64=s.canli_son+s.canli_ms;', 'son: tam64=s.canli_son;', 43),
        ('alarm', 't=s.alarm;', 't=0;', 44),
        ('hizli', 's.onay veya s.hizli { ver 0;', 's.onay { ver 0;', 45),
        ('yokla', 't=s.yokla_ms;', 't=0;', 46),
        ('gonder', 's.tx_boy>s.tx_ucus { ver 0;', 'yanlış { ver 0;', 47),
        ('son', 't: tam64=s.son_ms;', 't: tam64=0;', 48),
        ('fin', 's.syn!=0 veya s.onay veya s.hizli', 's.syn!=0 veya s.hizli', 49),
    ])
    s = KABUK.read_text(encoding='utf-8')
    kod = (D/'ret.kem.in').read_text(encoding='utf-8')
    for ad in ('ag_tcp_yankila', 'ag_tcp_uygulama', 'ag_tcp_vade', 'ag_tcp_adim'):
        kod += govde(s, ad)
    boz(w, 'ret', kod, [
        ('redde_yaz', 'gonderim>=0 ve değil yerel', 'değil yerel', 51),
        ('uygulama', '(*p).tx_boy=s.tx_boy;', '', 52),
        ('sayac', 'ag_tcp_tekrar+s.yeniden-tekrar', 'ag_tcp_tekrar', 55),
    ])
    kod = (D/'oku.kem.in').read_text(encoding='utf-8')+govde(s, 'ks_tcp_oku')
    boz(w, 'oku', kod, [
        ('sahip', 'kxm_o64(a+608)!=k', 'yanlış', 30),
        ('erken', '{ ver -14; }', '{ (*p).rx_boy=0; ver -14; }', 32),
        ('sarma', 'adres+ilk', 'adres+ilk+1', 33),
        ('tuket', 't.rx_boy-adet', 't.rx_boy', 34),
        ('ilan', '(*p).onay=doğru', '(*p).onay=yanlış', 35),
    ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='b236-') as td:
        denetle(Path(td))
