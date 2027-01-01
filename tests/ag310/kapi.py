"""Ağ onarımları: üretim gövdesi sanal hatta koşar, onarımı geri alan her bozma kırmızı olmalı."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

D = Path(__file__).parent


def oku(yol):
    return Path(yol).read_text(encoding='utf-8')


def dene(w, ad, kod, cikis=0):
    yol = w/(ad+'.kem')
    yol.write_text(kod, encoding='utf-8', newline='')
    p = subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', yol], capture_output=True, text=True, timeout=200)
    beklenen = f'HATA[çalıştır] {yol} exit={cikis}' if cikis else f'CHATGPT_DOGRULA OK {yol}'
    assert p.returncode == int(bool(cikis)) and beklenen in p.stdout.splitlines(), (ad, p.stdout[-800:], p.stderr[-400:])
    return f'{ad} çıkış {cikis}'


def boz(ad, kod, kurallar):
    """Sağlam gövde ve her kuralın tek değişiklikle bozulmuş kopyası."""
    yield ad, kod, 0
    for k, eski, yeni, rc in kurallar:
        assert kod.count(eski) == 1 and eski != yeni, (ad, k, kod.count(eski))
        yield ad+'_'+k, kod.replace(eski, yeni), rc


def rto():
    kod = oku('drivers/ag/tcp.kem')+oku(D/'hat.kem.in')+oku(D/'rto.kem.in')
    return boz('rto', kod, [
        ('eski', 's.geri=s.durum>=TCP_BAGLI;', 's.geri=yanlış;', 22),
        ('vade', '    eğer tcp_geri_hazir(s) { ver 0; }\n', '', 22),
        ('ayrik', '        (s.geri ve tcp_once(s.geri_sira,s.kurtar_son)) veya\n', '', 34),
        ('cwnd', 'yolda<(s.cwnd olarak tam64) ve', '', 21),
        ('pencere', ' ve yolda<(s.pencere olarak tam64)', '', 30),
        ('konum', 's.tx_ilk+uzak,n)', 's.tx_ilk,n)', 41),
        ('sack', 's.geri_sira=s.sack_sag;', '', 25),
        ('bitis', 'eğer değil tcp_once(ack,s.kurtar_son) { s.geri=yanlış; }', 'eğer yanlış { }', 27),
        ('kopya', ' ve değil s.geri {', ' {', 31),
        ('olcum', '(s.damgali veya (değil s.geri ve değil s.kurtar))', 'yanlış', 29),
        ('damga', '(s.olcum_ms!=0 veya s.geri)', 's.olcum_ms!=0', 36),
    ])


PARCALAR = [rto]

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='ag310-') as td, ThreadPoolExecutor(4) as havuz:
        isler = [x for p in PARCALAR for x in p()]
        for s in havuz.map(lambda x: dene(Path(td), *x), isler):
            print(s)
    print('AG310 OK', len(isler))
