"""Üretim gövdesinin ayrı kopyasında derlenen bozmalar. Yalnız beklenen çıkışı kabul et."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def dene(w, ad, kod, cikis=0):
    yol = w/(ad+'.kem')
    yol.write_text(kod, encoding='utf-8', newline='')
    p = subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', yol], capture_output=True,
                       text=True, timeout=30)
    beklenen = f'HATA[çalıştır] {yol} exit={cikis}' if cikis else f'CHATGPT_DOGRULA OK {yol}'
    assert p.returncode == int(bool(cikis)) and beklenen in p.stdout.splitlines(), (p, beklenen)
    print(ad, 'çıkış', cikis)


def boz(w, ad, kod, kurallar):
    dene(w, ad, kod)
    for k, eski, yeni, rc in kurallar:
        assert kod.count(eski) == 1 and eski != yeni, eski
        dene(w, k, kod.replace(eski, yeni), rc)


def dma(w):
    v = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    b = Path('drivers/ag/bayt.kem').read_text(encoding='utf-8')
    i = b.index('çıplak işlev ag_dizi_adres(')
    kod = b[i:b.index('\n}', i)+2]+'\n'
    for ad in ('kg_oku64', 'kg_yaz64', 'kis_buf_oku8', 'kis_buf_yaz8',
               'vblk_y64', 'vblk_y32', 'vblk_y16', 'vblk_y8', 'vblk_o8', 'vblk_o16', 'vblk_o32'):
        satir, = [l for l in v.splitlines() if l.startswith('çıplak işlev '+ad+'(')]
        kod += satir+'\n'
    for ad in ('AV_TCP_HALKA', 'AV_MAC', 'NO_TXDESC', 'NO_TXAVAIL', 'NO_TXBUF'):
        satir, = [l for l in v.splitlines() if l.startswith('sabit '+ad+':')]
        kod += satir+'\n'
    kod += v[v.index('kullan drivers::ag::tcp::{ tcp_ayrik_cikar'):v.index('işlev av_elf_tcp(')]
    kod += Path('tests/ag196/dma.kem.in').read_text(encoding='utf-8')
    boz(w, 'dma', kod, [
        ('kaydir', 'kg_oku64(a+8)<<(64-sag)', 'kg_oku64(a+8)<<(63-sag)', 32),
        ('toplam', 'cift=cift+(x&', 'cift=cift+1+(x&', 33),
        ('tek', 'av_tx_toplam(tx,n-ilk,ilk)', 'av_tx_toplam(tx,n-ilk,0)', 43),
        ('zincir', 'veri=tx; ilk=n-ilk', 'veri=tx+1; ilk=n-ilk', 43),
        ('dolgu', 'vblk_y64(p+120,0)', 'vblk_y64(p+120,1)', 49),
        ('grup', 'iken id<=5 ve adet<4', 'iken id<=5 ve adet<1', 37),
    ])


def omur(w):
    # 181'in ayırıcı modeli, bağlı soketin kapanması sırasında aygıt
    # son tanımlayıcıyı henüz döndürmemişken de iki halkayı izler.
    from runpy import run_path
    from unittest.mock import patch
    model = run_path('tests/drivers/onarim181/kapi.py')
    ornek = {}
    soket = model['soket']
    with patch.dict(soket.__globals__, dene=lambda ad, kod: ornek.update({ad: kod})):
        soket()
    kod = ornek['soket']
    # 181'in kuyruk doluluğu ve kapanış vakalarında iade öncesi ve
    # sonrasında yazılabilirlik ile halka sahipliğini denetle.
    def ekle(nokta, ek):
        nonlocal kod
        assert kod.count(nokta) == 1, nokta
        kod = kod.replace(nokta, ek)

    ekle('v.ag.ar.model=7; vnet_tx_kilitli=doğru;',
         'v.ag.ar.model=7; vnet_tx_kilitli=doğru; av_tx_kayit=k;')
    ekle('        bitti=doğru; av_ag_pompa(&değişken v);', """        eğer av_tx_kayit!=k veya (kg_oku64(k+872)&2)!=0 { ver 52; }
        bitti=doğru; av_ag_pompa(&değişken v);
        eğer av_tx_kayit!=0 veya (kg_oku64(k+872)&2)==0 { ver 53; }""")
    ekle('        saat=saat+480001;', """        av_tx_kayit=k;
        saat=saat+480001;
        tur181(&değişken d);
        eğer kg_oku64(k)==0 veya yigin_iade!=2 { ver 46; }
        bitti=doğru;""")
    boz(w, 'omur', kod, [
        ('erken', 'eğer k==av_tx_kayit { ver; }', '', 46),
        ('yazilabilir', 've k!=av_tx_kayit { bit=bit|2;', '{ bit=bit|2;', 52),
        ('kilit', 'v.ag) { av_tx_kayit=0;', 'v.ag) { av_tx_kayit=av_tx_kayit;', 53),
    ])


def kos():
    with TemporaryDirectory(dir='build', prefix='boz196-') as d:
        w = Path(d)
        dma(w)
        omur(w)
        tcp = Path('drivers/ag/tcp.kem').read_text(encoding='utf-8')
        test = Path('tests/drivers/ag/tcp_akis196_test.kem').read_text(encoding='utf-8')
        dene(w, 'modul', test)
        boz(w, 'akis', tcp+'\n'+test.split('\n', 1)[1], [
            ('tam', 've s.kisa_son>=0 ve n<en_cok', 've n<en_cok', 2),
            ('kisa', 's.kisa_son=tcp_sira(seq+(n olarak tam64))', 's.kisa_son= -1', 3),
            ('onay', 's.onay veya s.sira_disi veya atla>0', 's.sira_disi veya atla>0', 7),
            ('yeniden', '(s.alarm!=0 ve ms>=s.alarm) veya s.tx_boy', 'yanlış veya s.tx_boy', 16),
            ('saglama', 'ag_saglama(b,o,n,toplam)!=0', 'yanlış', 20),
            ('olcek', 'kap-s.rx_boy>=birim', 'kap-s.rx_boy>0', 24),
            ('delik', 's.onay veya s.sira_disi veya atla>0', 's.onay veya atla>0', 9),
        ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kos()
