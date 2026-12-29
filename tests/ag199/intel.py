"""E1000 ve I219'un ortak TCP yayım yolunu modelde sınar."""
from pathlib import Path
from tempfile import TemporaryDirectory

from boz import boz
from model import kes


def kos():
    v = Path('test/ornekler/kem_os_x86_kabuk.kem').read_text(encoding='utf-8')
    kod = kes(v, 'küresel değişken ag_model:', 'çıplak işlev ag_kuyruk_hazirla(')
    kod += kes(v, 'çıplak işlev ag_tx_yayim(', 'çıplak işlev ag_tx_kopyala(')
    kod += kes(v, 'işlev ag_donanim_gonder(', 'işlev ag_al()')
    kod += Path('tests/ag199/intel.kem.in').read_text(encoding='utf-8')
    tcp = kes(v, 'işlev ag_tcp_adim()', '\n}')
    assert tcp.index('ag_tx_toplu=doğru;') < tcp.index('ag_tcp_paket(') < tcp.index('ag_tx_yayim(); ag_tx_toplu=yanlış;')
    with TemporaryDirectory(dir='build', prefix='intel199-') as d:
        boz(Path(d), 'intel', kod, [
            ('tek', 'değil ag_tx_toplu veya', 'doğru veya', 71),
            ('bosluk', 'E1K_ADET-1;', 'E1K_ADET;', 72),
            ('bariyer', 'kem_dma_bariyeri();\n    eğer ag_model', 'eğer ag_model', 72),
            ('tdt', 'ag_bar+14360', 'ag_bar+14356', 72),
            ('dd', 'eğer (kem_fiz_oku8(t+12)&1)==0 { ver -11;', 'eğer yanlış { ver -11;', 74),
        ])


if __name__ == '__main__':
    kos()
