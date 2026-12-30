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
    ip = Path('drivers/ag/ipv4.kem').read_text(encoding='utf-8')
    boz(w, 'ip', ip+'\n'+(D/'ip.kem.in').read_text(encoding='utf-8'), [
        ('kimlik', 'kim&65535', 'kim&32767', 71),
        ('protokol', '0x40000000', '0x41000000', 72),
        ('saglama', 'ag_saglama(b,14,h,0)!=0', 'yanlış', 78),
    ])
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
    kod = (D/'dolu.kem.in').read_text(encoding='utf-8')
    for ad, islev in [('vfs_ortak', 'sk_tcp_bagli'), ('x86_vfs_ortak', 'sk_veri')]:
        kod += govde(Path('test/ornekler/kem_os_'+ad+'.kem').read_text(encoding='utf-8'), islev)
    boz(w, 'dolu', kod, [
        ('tx', 'akis.tx_boy==dizi_boyut(akis.tx)', 'yanlış', 82),
        ('rx', 'akis.rx_boy==0', 'yanlış', 83),
        ('kapat', 'değil akis.kapat', 'doğru', 84),
        ('uyandir', 'ag_tcp_uyandir(s.tcp);', '', 85),
        ('eof', 'akis.durum==TCP_BAGLI ve akis.hata_kodu', 'doğru ve akis.hata_kodu', 86),
    ])
    s = KABUK.read_text(encoding='utf-8')
    kod = (D/'kova.kem.in').read_text(encoding='utf-8')
    for ad in ('ag_tcp_uyandir', 'ag_tcp_indis', 'ag_tcp_kova', 'ag_tcp_ekle', 'ag_tcp_bul', 'ag_tcp_sil'):
        kod += govde(s, ad)
    boz(w, 'kova', kod, [
        ('bit', 'i=16; m=m>>16;', 'i=15; m=m>>16;', 60),
        ('ust', 'kxm_y64(k+680,a);\n    kxm_y64(a,kxm_o64(a)|', 'kxm_y64(k+680,a);\n    kxm_y64(a,', 62),
        ('uzak', 'aday.es_port==ep', 'doğru', 63),
        ('yerel', 'aday.port==port', 'doğru', 64),
        ('ip', 'aday.ip==ip', 'doğru', 64),
        ('es', 'aday.es==es', 'doğru', 64),
        ('sil', 'kxm_o64(a)&(4294967295^kxm_o64(k+672))', '0', 65),
    ])
    kod = (D/'ret.kem.in').read_text(encoding='utf-8')
    for ad in ('ag_tcp_uyandir', 'ag_tcp_plan', 'ag_tcp_sil', 'ag_tcp_indis',
               'ag_tcp_yankila', 'ag_tcp_uygulama', 'ag_tcp_vade', 'ag_tcp_adim'):
        kod += govde(s, ad)
    boz(w, 'ret', kod, [
        ('redde_yaz', 'gonderim>=0 ve değil yerel', 'değil yerel', 51),
        ('uygulama', '(*p).tx_boy=s.tx_boy;', '', 52),
        ('yeniden', 't==0 { ag_tcp_uyandir(k);', 't==0 {', 53),
        ('sinir', 'saat<=ms', 'saat<ms', 54),
        ('vadesiz', 'kxm_y64(a,t);', 'kxm_y64(a,0);', 56),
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
