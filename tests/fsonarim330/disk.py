"""AHCI süre aşımı, ayna ve kimlik alanları."""
import sys

K = sys.modules.get('kapi') or sys.modules['__main__']
ASIM = 'ahci zaman asimi'


def ahci(w, islem, cr, donme, *sureler):
    kod, c = K.kos(w, 'disk', 'ahci', islem, cr, donme, *sureler)
    *sonuc, sifirlama, ms, det = c.strip().split(';')
    assert kod == 0 and 'CANLI' not in c, ('ahci canlı komut', islem, sureler, c)
    return sonuc, int(sifirlama), int(ms), int(det)


@K.sinama
def ahci_sure(w):
    """F11: saniyeler süren komut beklenir. Süre aşımında port durur, disk açık kalır."""
    sn = 1_000_000
    # Uyanan disk: 3 ve 25 saniye. Sıfırlama yok.
    for islem in ('oku', 'yaz'):
        for s in (sn*9//10, 3*sn, 25*sn):
            r = ahci(w, islem, 0, 0, s)
            assert r[:2] == (['tamam', 'tamam'], 0) and s//1000 <= r[2] <= s//1000+5, ('ahci yavaş', islem, s, r)
    # İlk komut takılır, sıfırlamadan sonraki yineleme biter. Plaka 5 saniyede döner.
    for islem in ('oku', 'yaz'):
        r = ahci(w, islem, 0, 5*sn, 90*sn, 100)
        assert r[:2] == (['tamam', 'tamam'], 1) and 35_000 <= r[2] <= 35_010, ('ahci yineleme', islem, r)
    # Aygıt boşta görünse de süresi dolan komutun bağı sıfırlanır.
    r = ahci(w, 'oku', 3, 0, 90*sn, 100)
    assert r[:2] == (['tamam', 'tamam'], 1), ('ahci kayıp komut', r)
    # Hiç bitmeyen komut: bir yineleme, açık hata, sonraki okuma sağlam.
    r = ahci(w, 'oku', 0, 0, 900*sn, 900*sn)
    assert r[:2] == ([ASIM, 'tamam'], 2) and 60_000 <= r[2] <= 60_010, ('ahci hata sonrası', r)
    # CR ancak COMRESET ile iner.
    r = ahci(w, 'oku', 1, 0, 90*sn, 100)
    assert r[:2] == (['tamam', 'tamam'], 1) and r[3] == 0, ('ahci CR', r)
    # Port hiç durmuyor: hat kapatılır, tampon güvenle geri verilir.
    r = ahci(w, 'oku', 2, 0, 90*sn, 100)
    assert r[0] == [ASIM, 'ahci hazir degil'] and r[3] == 4, ('ahci hat', r)


@K.sinama
def ayna(w):
    """F6: her sektörün sağlam kopyası varken hiçbir okuma aynayı düşürmez."""
    def kos(yazilmaz, etkin):
        kod, c = K.kos(w, 'disk', 'ayna', yazilmaz, etkin)
        assert kod == 0, c
        return c.strip()
    # Üye 0: 3 ve 7. Üye 1: 5 ve 7. Bozuk 3 onarılır, ikinci okuması tek istektir.
    s = kos(0, 3)
    hata = 'ayna okunabilir uye yok'
    assert s == f'43/3 45/3 {hata}/3 49/3 43/3 yazildi 99/3 okuma 9 yazma 3', ('ayna onarım', s)
    # Üye 0 yazılamıyor: bozuk sektörü güncel tutamaz, yalnız o düşer.
    s = kos(1, 3)
    assert s == f'43/2 {hata}/2 {hata}/2 49/2 43/2 yazildi 99/2 okuma 7 yazma 2', ('ayna düşürme', s)
    # Tek üye ve iki yazılamayan üye: hata isteğe döner, üye kalır.
    s = kos(0, 1)
    assert s == f'{hata}/1 45/1 {hata}/1 49/1 {hata}/1 yazildi 99/1 okuma 6 yazma 1', ('ayna son üye', s)
    s = kos(2, 2)
    assert s == f'43/2 {hata}/2 {hata}/2 49/2 43/2 ayna yazilabilir uye yok 49/2 okuma 6 yazma 1', ('ayna son yazma', s)


@K.sinama
def kimlik(w):
    """F7: sıfır dolgulu ve yazdırılamayan baytlı kimlik diski reddettirmez."""
    for dolgu in (32, 0):
        kod, c = K.kos(w, 'disk', 'kimlik', dolgu, 7)
        assert (kod, c) == (0, 'AB?C|12\nA|B?C|D\n') if dolgu == 32 else c == 'AB?C|12\nA|B?C|D\n', ('kimlik', dolgu, c)
    kod, c = K.kos(w, 'disk', 'kimlik', 0, 88)
    assert c == 'ABXC|12\nA|BXC|D\n', ('kimlik', c)


A = 'drivers/ahci/cekirdek.kem'
K.boz('ahci_sure', A, 's.hazir ve (adim == 43 veya adim == 31) { sinir=30000; }', 's.hazir ve adim == 43 ve s.islem >= 3 { sinir=30000; }')
K.boz('ahci_sure', A, 's.asim=s.asim+1; s.sifirla=doğru;\n        ver kurtarma_baslat(s,"ahci zaman asimi");', 'ver hata_ver(s,"ahci zaman asimi");')
K.boz('ahci_sure', A, ' veya s.sifirla {', ' {')
K.boz('ahci_sure', A, 'eğer s.asim > 1 veya ', 'eğer ')
K.boz('ahci_sure', A, 'eğer değil s.cr_takili { ver port_baslat(s); }', 'eğer doğru { ver port_baslat(s); }')
K.boz('ahci_sure', A, '{ s.adim=77; ver GcIstek::Yaz32(p(s,44),s.sctl|4); }', '{ ver hata_ver(s,"ahci zaman asimi"); }')
R = 'drivers/blok/raid1.kem'
K.boz('ayna', R, 'hatali>=0 ve değil raid1_sektor_onar(alan,hatali,lba,b,oku,yaz)', 'hatali>=0')
K.boz('ayna', R, 'hatali>=0 ve değil raid1_sektor_onar(alan,hatali,lba,b,oku,yaz)', 'yanlış')
K.boz('ayna', R, '            hatali=i;\n', '            hatali=i; s.etkin=s.etkin^bit;\n')
K.boz('ayna', R, 'eğer yazilan==0 {', 'eğer yazilan==0 { s.etkin=0;')
K.boz('kimlik', 'drivers/ahci/ata_kimlik.kem', ' veya oku_u8(b,kelime*2+((son-1)^1)) == 0)', ')')
K.boz('kimlik', 'drivers/nvme/kimlik.kem', ' veya oku_u8(b,ofs+son-1) == 0)', ')')
