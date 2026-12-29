"""Birleşik üretim kodunun kuyruk gövdelerini yerel DMA dizisinde çalıştır."""
from pathlib import Path
from tempfile import TemporaryDirectory

from boz import boz


def kes(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def temel(v):
    b = Path('drivers/ag/bayt.kem').read_text(encoding='utf-8')
    kod = kes(b, 'çıplak işlev ag_dizi_adres(', '\n}')+'\n}\n'
    for ad in ('kg_oku64', 'kg_yaz64', 'kis_buf_oku8', 'kis_buf_yaz8',
               'vblk_y64', 'vblk_y32', 'vblk_y16', 'vblk_y8', 'vblk_o8', 'vblk_o16', 'vblk_o32'):
        satir, = [l for l in v.splitlines() if l.startswith('çıplak işlev '+ad+'(')]
        kod += satir+'\n'
    kod += kes(v, 'sabit SK_ADIM:', 'yapı AvElfAg')
    kod += kes(v, 'küresel değişken av_genis:', 'sabit AV_HALKA_BLOK:')
    kod += kes(v, 'sabit AV_RX_SAYI:', 'çıplak işlev av_tx_yay(')
    kod += kes(v, 'çıplak işlev av_tx_don(', 'çıplak işlev av_tx_ac(')
    return kod


def kos():
    v = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    with TemporaryDirectory(dir='build', prefix='model199-') as d:
        w = Path(d)
        kod = temel(v)+'kullan drivers::ortak::bayt::{ bayt_sifir };\nçıplak işlev vblk_dsb() {}\n'
        kod += Path('tests/ag199/kuyruk.kem.in').read_text(encoding='utf-8')
        boz(w, 'kuyruk', kod, [
            ('dolu', '>=av_tx_n/4', '>=av_tx_n/4-1', 10),
            ('erken_ack', 'tut>boy', 'tut<boy', 12),
            ('son_iade', 'av_tx_ariza veya av_tx_son!=av_tx_iade', 'av_tx_ariza', 13),
            ('sira', 'av_tx_iade%av_tx_n', 'av_tx_iade%8', 14),
            ('koru', 'eğer kg_oku64(k+AV_DMA_ADET)==0 { kg_yaz64(k+AV_DMA_BOY,0)', 'eğer doğru { kg_yaz64(k+AV_DMA_BOY,0)', 15),
            ('yabanci', '{ av_tx_ariza=doğru; ver; }\n        kg_yaz64(k+AV_DMA_ADET', '{ ver; }\n        kg_yaz64(k+AV_DMA_ADET', 17),
        ])


if __name__ == '__main__':
    kos()
