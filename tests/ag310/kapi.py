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
        ('vade', 'eğer tcp_geri_hazir(s) veya ', 'eğer ', 22),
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


def sifir():
    kod = oku('drivers/ag/tcp.kem')+oku(D/'sifir.kem.in')
    return boz('sifir', kod, [
        ('sayma', 's.yokla_adet=s.yokla_adet+1; ', '', 50),
        ('ustel', '(1000 olarak tam64)<<s.yokla_adet', '(1000 olarak tam64)', 51),
        ('yanit', 's.yokla_adet=0; eğer s.yokla_ms>', 'eğer s.yokla_ms>', 52),
        ('aralik', ' eğer s.yokla_ms>ms+1000 { s.yokla_ms=ms+1000; }', '', 57),
        ('uygulama', 'eğer değil s.kapat veya s.yari { ver yanlış; }', '', 52),
        ('sure', 'ver ms>=s.sifir_son;', 'ver yanlış;', 54),
        ('ilerleme', '            s.sifir_son=0;\n', '', 55),
        ('daralma', 'eğer s.pencere==0 { s.deneme=0; }', '', 60),
    ])


def yari():
    kod = oku('drivers/ag/tcp.kem')+oku(D/'yari.kem.in')
    return boz('yari', kod, [
        ('eski', 's.son_ms==0 ve değil s.yari { s', 's.son_ms==0 { s', 2),
        ('birak', 's.kapat=doğru; s.yari=yanlış; }', 's.kapat=doğru; }', 6),
        ('vade', ' veya (s.durum==TCP_FIN_2 ve s.son_ms==0 ve değil s.yari)', '', 6),
        ('sure', 's.son_ms==0 ve değil s.yari { s.son_ms=ms+15000; }', 's.son_ms==0 ve değil s.yari { }', 7),
        ('pencere', 'değil s.kapat veya s.yari', 'değil s.kapat', 11),
    ])


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    i = s.rindex('\n', 0, i)+1
    return s[i:s.index('\n}', i)+2]+'\n'


def kapanis():
    k = oku('test/ornekler/kem_os_x86_kabuk.kem')
    kod = oku(D/'kapanis.kem.in')
    for ad in ('ag_tcp_uyandir', 'ag_tcp_plan', 'ag_tcp_sil', 'ag_tcp_indis', 'ag_tcp_vade', 'ag_tcp_adim', 'sk_tcp_sonlandi'):
        kod += govde(k, ad)
    kod += govde(oku('test/ornekler/kem_os_vfs_ortak.kem'), 'sk_tcp_bagli')
    kod += govde(oku('test/ornekler/kem_os_x86_vfs_ortak.kem'), 'sk_veri')
    return boz('kapanis', kod, [
        ('eski', 'eğer uyg!=4 veya sahip==0 veya s.rx_boy==0 {', 'eğer doğru {', 73),
        ('birakma', 'uyg!=4 veya sahip==0 veya s.rx_boy==0', 's.rx_boy==0', 105),
        ('dortlu', '                    ag_tcp_sil(k);\n', '', 74),
    ])


def birlesik(modul, sinama):
    # Sınamanın modülü içe aktardığı satır düşer, böylece bozma modül metnine uygulanır.
    satirlar = oku(f'tests/drivers/ag/{sinama}_test.kem').splitlines(True)
    return oku(f'drivers/ag/{modul}.kem')+''.join(s for s in satirlar if f'::{modul}::' not in s)


def dns():
    yield from boz('dns', birlesik('dns', 'udp_dns'), [
        ('bitti', 'sonuc== -11 ve ', '', 22),
        ('kapi0', 'kapi!=0 ve ', '', 21),
        ('kapi', 'dp==kapi ve ', '', 23),
        ('sunucu', ' ve kaynak==sunucu;', ';', 23),
    ])
    yield from boz('udp', birlesik('udp', 'udp_dns'), [
        ('kapi0', '    eğer ag_be16(b,ofs+2)==0 { ver -1; }\n', '', 24),
    ])


def slaac():
    return boz('slaac', birlesik('slaac', 'slaac'), [
        ('ilk', 'slaac_sira(gecerli,tercih)>sira ve', 'sira==0 ve', 7),
        ('tercih', 'eğer tercih>0 { ver 3; } ', '', 8),
        ('gecerli', 'eğer gecerli>0 { ver 2; } ', '', 9),
        ('son', '(gecerli,tercih)>sira', '(gecerli,tercih)>=sira', 10),
        ('sifir', '} ver 1;', '} ver 0;', 11),
    ])


def dhcp_s():
    return boz('dhcp_s', birlesik('dhcp_sunucu', 'dhcp_sunucu'), [
        ('red', ' ve tur!=4 ve', ' ve', 17),
        ('istemci', 'eğer sid==s.adres ve yuva>=0 ve ip==s.ilk', 'eğer yuva>=0 ve ip==s.ilk', 15),
        ('adres', ' ve ip==s.ilk+(yuva olarak tam64) {\n            dizi_yaz(s.kiralar,yuva*3,0', ' {\n            dizi_yaz(s.kiralar,yuva*3,0', 15),
        ('sure', 'ms+DHCP_CAKISMA_MS', 'ms+1000', 18),
        ('teklif', 'eğer dizi_al(s.kiralar,yuva*3+1)<ms+DHCP_TEKLIF_MS {', 'eğer dizi_al(s.kiralar,yuva*3+1)<=ms {', 21),
        ('kisalt', 'eğer dizi_al(s.kiralar,yuva*3+1)<ms+DHCP_TEKLIF_MS {', 'eğer doğru {', 22),
    ])


def arp():
    kod = oku('drivers/ag/arp.kem')+oku('drivers/ag/l3.kem').split('\n', 3)[3]+oku(D/'arp.kem.in')
    kod = 'kullan drivers::ag::bayt::{ ag_be32, ag_kopyala };\nkullan drivers::ag::eth::{ eth_tur };\n'+kod
    return boz('arp', kod, [
        ('tahliye', 'eğer değil yer ve kurban>=0 {', 'eğer yanlış {', 2),
        ('eski', 'dizi_al(t,i+2)<dizi_al(t,kurban+2)', 'dizi_al(t,i+2)>dizi_al(t,kurban+2)', 3),
        ('bulma', 'dizi_yaz(t,i+1,m|ARP_KULLANILAN);', '', 5),
        ('yanit', 'eğer istendi { im=ARP_KULLANILAN; }', '', 5),
        ('yenileme', 'eğer k { im=ARP_KULLANILAN; }', '', 6),
        ('istek', '(istendi veya değil k)', 'doğru', 7),
        ('gecit', 'dizi_al(t,i)!=gecit ve ', '', 8),
        ('maske', 'ver dizi_al(t,i*3+1)&(ARP_KULLANILAN-1);', 'ver dizi_al(t,i*3+1);', 10),
    ])


def igb():
    return boz('igb', oku('drivers/ag/e1000.kem')+oku(D/'igb.kem.in'), [
        ('eski', 'eğer s.model==3 { s.bekleme=0; s.sira=33; } ', '', 2),
        ('yoklama', 's.sira=33; ver GcIstek::Bekle(100);', 's.sira=34; ver GcIstek::Bekle(100);', 3),
    ])


PARCALAR = [igb, rto, sifir, yari, kapanis, arp, dns, slaac, dhcp_s]

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='ag310-') as td, ThreadPoolExecutor(4) as havuz:
        isler = [x for p in PARCALAR for x in p()]
        for s in havuz.map(lambda x: dene(Path(td), *x), isler):
            print(s)
    print('AG310 OK', len(isler))
