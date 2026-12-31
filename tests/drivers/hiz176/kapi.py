"""Gerçek KEMGU gövdelerini sayaçlı uçlara bağla. Geçici ürünler yalnız build altında."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

DIZIN = Path(__file__).parent
MASA = Path('test/kullanici/masaustu.kem')


def oku(p):
    return p.read_text(encoding='utf-8')


def govde(s, ad):
    i = s.index('işlev '+ad+'(')
    j = s.index('\n}', i)
    return s[i:j+2]+'\n'


def dene(w, ad, kod):
    yol = w/(ad+'.kem')
    yol.write_text(kod, encoding='utf-8', newline='')
    subprocess.run([shutil.which("bash") or "bash", 'otomasyon/chatgpt/dogrula.sh', yol], check=True, timeout=60)


def terminal(w, s):
    assert 'r=term_olay_bekle(olay,borular,beklenen,ms)' in s
    assert 'term_sayi_koy(borular,beklenen*3,t.cikti)' in s
    kaynak = oku(DIZIN/'terminal.kem.in')
    for ad in ('masa_alt', 'masa_ust', 'term_is_bak', 'term_girdi_yaz', 'term_olay_bekle'):
        kaynak += govde(s, ad)
    dene(w, 'terminal', kaynak)
    print('Terminal 1 MiB + EOF 257 okuma, 128 bayt 1 yazma, 500 kuyruk örneği')


def yuzey(w, s):
    test = oku(Path('tests/drivers/ekran/yuzey_test.kem'))
    i = s.index('{', s.index('işlev yuzey_satir('))+1
    s = s[:i]+' güvensiz { baglama=baglama+1; }'+s[i:]
    dene(w, 'yuzey', s.replace('genel ', '')+oku(DIZIN/'yuzey.kem.in')+test[test.index('yapı Bellek'):])
    print('Yüzey 1000 kırpma ve örtüşme, satır başına en çok iki adres')


def ag(w, tcp, arm, vfs, vnet):
    # Aynı paketi 1460 bayt için sararak yaz, tel başlığından al ve oku.
    # Modül işleminin bölenini say. Kopyalama ve tüketim de ölçüme dahil.
    tcp = tcp.replace('genel ', '').replace('%kap', '%say(kap)')
    dene(w, 'tcp', tcp+govde(arm, 'arm_ag_tcp_secenek')+oku(DIZIN/'tcp.kem.in'))
    print('TCP 256 sarma ve boy, 1460 baytta 4 modül işlemi, ilk ACK 0 ms')

    http = arm[arm.index('yapı ArmAgAkis'):arm.index('işlev arm_ag_veri_al')]
    yer = 'değişken satir: metin=metin_baytlardan'
    http = http.replace(yer, 'güvensiz { tasinan=tasinan+u.satir_boy; } '+yer)
    dene(w, 'http', http+oku(DIZIN/'http.kem.in'))
    print('HTTP 64 yanıt, 1024 bayt satırdan metne 1024 bayt')

    # Gerçek pompa döngüsünün yalnız MMIO ve IP uçlarını değiştir.
    pompa = govde(vfs, 'av_ag_pompa')
    i = pompa.index('değişken kalan: tam32=', pompa.index('değişken b: TcpBag=*t;'))
    j = pompa.index('*t=b;', i)
    halka = next(l for l in vfs.splitlines() if l.startswith('sabit AV_TCP_HALKA:'))
    soket = oku(DIZIN/'soket.kem.in')+halka+'\n'+govde(vfs, 'av_tcp_oku')+'''
işlev pompa(v: &değişken AvElfAg,b: &değişken TcpBag) -> tam64 {
    değişken simdi: tam64=100;
    değişken k: tam64=0;
    değişken bit: tam64=0;
'''+pompa[i:j].replace('&değişken b,', 'b,')+'ver bit;\n}\n'
    assert 'malloc(32+(AV_TCP_HALKA olarak tam64))' in govde(vfs, 'av_halka_ayir')
    assert 'n=av_tcp_oku(&değişken b,buf,c,n);' in govde(vfs, 'av_elf_tcp')
    dene(w, 'soket', soket)
    print('ARM soket 16 KiB tek okuma, 8 kesit, iletim hatasında durma')

    dene(w, 'vnet', 'çıplak '+govde(vnet, 'vnet_al')+oku(DIZIN/'vnet.kem.in'))
    print('Boş RX zaman sayacını okumadı, sınır ve indeks sarma geçti')


def tablet(w, s):
    kod = '\n'.join(l for l in s.splitlines() if l.startswith('sabit AVT_'))+'\n'
    kod += s[s.index('yapı AvtEksen'):s.index('işlev avt_eksen(')]
    kod += 'çıplak '+govde(s, 'avt_gelen')+govde(s, 'avt_olcekle')
    kod += govde(s, 'avt_yayinla')+govde(s, 'av_elf_fare')
    dene(w, 'tablet', kod+oku(DIZIN/'tablet.kem.in'))
    print('Tablet 4 olay tek bildirim, bölünmüş SYN, bozuk kimlik, 16 bit sarma')


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='hiz176-') as tmp:
        w = Path(tmp)
        vfs = oku(Path('runtime/mimari/arm64/kem_vfs_hw.kem'))
        ag(w, oku(Path('drivers/ag/tcp.kem')), oku(Path('runtime/kem_ag_arm.kem')),
           vfs, oku(Path('runtime/kem_virtio_net.kem')))
        tablet(w, vfs)
        terminal(w, oku(MASA))
        yuzey(w, oku(Path('drivers/ekran/yuzey.kem')))


if __name__ == '__main__':
    main()
