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
        tso = kod[:kod.index('işlev iade(')]
        tso += kes(v, 'kullan drivers::ag::bayt::{ ag_saglama };', 'çıplak işlev av_rx_yayinla(')
        tso += Path('tests/ag199/tso.kem.in').read_text(encoding='utf-8')
        boz(w, 'tso', tso, [
            ('ozellik', '(sunulan&2049)==2049', '(sunulan&2048)==2048', 20),
            ('onek', 't: tam32=6+h+n', 't: tam32=6+h', 24),
            ('mss', 'vblk_y16(p+4,mss olarak', 'vblk_y16(p+4,(mss-1) olarak', 24),
            ('izin', 'g!=1 veya (oz&128)==0', 'g!=1', 25),
            ('kismi', 'ag_y16(b,bas+yer,ag_saglama(b,bas,n-bas,0) olarak tam64)', 'ag_y16(b,bas+yer,0)', 28),
        ])
        dma = Path('tests/ag196/dma.kem.in').read_text(encoding='utf-8')
        omur = kod[:kod.index('işlev main()')]
        omur += kes(dma, 'kullan drivers::ag::bayt', 'işlev vblk_dsb()')
        omur += kes(v, 'kullan drivers::ag::bayt::{ ag_saglama };', 'çıplak işlev av_rx_yayinla(')
        omur += kes(v, 'işlev av_rx_oku(', '// RX zinciri')
        omur += kes(v, 'işlev av_tx_grup(', 'işlev av_ag_toplu(')
        for ad in ('NO_TXDESC', 'NO_TXAVAIL', 'NO_TXBUF'):
            alan, = [l for l in v.splitlines() if l.startswith('sabit '+ad+':')]
            omur += alan+'\n'
        omur += kes(v, 'kullan drivers::ag::tcp::{ tcp_ayrik_cikar', 'işlev av_elf_tcp(')
        omur += kes(v, 'çıplak işlev av_tcp_birak(', '// Bellek yoksa kaydı')
        omur += Path('tests/ag199/omur.kem.in').read_text(encoding='utf-8')
        boz(w, 'omur199', omur, [
            ('sar', '\n                    veri=tx; ilk=n-ilk; d=d+16; son=son+1;', '\n                    veri=tx+1; ilk=n-ilk; d=d+16; son=son+1;', 42),
            ('tso_yok', 'tcp_ayrik_tso(b,buf,34,simdi,(av_tx_oz&2049)==2049)', 'tcp_ayrik_tso(b,buf,34,simdi,yanlış)', 41),
            ('ayni', 'av_tx_tanim(d,p,46+h,id+1);\n                değişken son',
             'av_tx_tanim(d,p,45+h,id+1);\n                değişken son', 50),
            ('kayip', 'h=tcp_cikar(b,buf,34,simdi);', 'h=0;', 44),
            ('rst', 'eğer kg_oku64(k+AV_DMA_ADET)!=0 { ver; }', '', 47),
            ('son_bayt', 'kg_oku64(p+56)+boy', 'kg_oku64(p+56)', 53),
            ('rx_sifirla', 'veya av_rx_tutulan!=0 { ver yanlış; }', '{ ver yanlış; }', 51),
            ('rx_kapat', 'iken kg_oku64(k+AV_RX_ILK)!=0', 'iken yanlış', 54),
        ])
        tcp = Path('drivers/ag/tcp.kem').read_text(encoding='utf-8')
        tcp += Path('tests/ag199/odunc.kem.in').read_text(encoding='utf-8')
        boz(w, 'odunc', tcp, [
            ('ikinci', 'eğer değil odunc { tcp_halkaya', 'eğer doğru { tcp_halkaya', 61),
            ('atla', 'v.seq==s.beklenen ve değil s.sira_disi ve v.n>0', 'v.n>0', 62),
            ('sinir', 'ver s.rx_boy-once;', 'ver v.n;', 63),
        ])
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
