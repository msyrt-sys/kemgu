"""GOP seri özetlerini aynı çözünürlükteki gerçek RAMFB kareleriyle karşılaştır."""
from hashlib import sha256
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga43_arm import EK, git, sol
from masa100 import hucre, ODAK
from unittest.mock import patch
from yuk import masa108
from masa108 import Masa139, liste_hedef, seri
from masa_ozet import ozetler
from masa_model139 import PID
from masa_temel import alan
from gorunum139 import ALT, baslik
from oturum104 import Tablet
from psf_kahin import screendump
from pxe107 import konuk, DATA
from g6.ramdisk import olustur
from surec_elf import derle
from uefi_kabuk_kahin import keys
from yuk.masa108 import tur, GOREV
from yuk.pxe107 import desen

BOY = (1280, 800)


def bolge(rgb, satir):
    _, _, ad, *alan, _ = satir.split()
    x, y, g, h = map(int, alan)
    gen, yuk = BOY
    if not (0 <= x < x+g <= gen and 0 <= y < y+h <= yuk and len(rgb) == gen*yuk*3):
        raise ValueError((x, y, g, h))
    karma = sha256()
    for j in range(y, y+h):
        i = (j*gen+x)*3
        karma.update(rgb[i:i+g*3])
    return satir.rsplit(b' ', 1)[0]+b' '+karma.hexdigest().encode()


class ArmMasa(Masa139):
    def __init__(self, s, c):
        super().__init__(s, *BOY)
        self.c = c
        self.okumalar = []

    def baslat(self):
        self.fareli = False
        self.secim = 0
        self.s.yaz(b'baslat masaustu oturum\n')
        hucre(self.c, *baslik(), 'Terminal 1', arka=ODAK, sure=45)
        self.c.hazir()

    def bitir(self):
        self.c.vurus('esc')
        assert self.s.bekle(ISTEM, sure=30) == b'baslat masaustu oturum\n'+ISTEM
        self.s.komut('sonuc', b'0\n')
        for ad, veri in self.okumalar:
            self.s.komut(ad, veri.removeprefix(b'\n'))
        self.okumalar.clear()

    def icerik(self, komut_adi, veri):
        # Ön planda seri kabuk askıda. Dosyayı ilk istemde, silmeden önce oku.
        self.okumalar.append((komut_adi, veri))

    def kare(self, ad, p, liste, hedef, veri):
        # ARM seri kabuğu ön plandaki masaüstü sırasında askıda. Aynı
        # dikdörtgenleri doğrudan RAMFB çıktısından, aynı karede ölç.
        son = None

        def al():
            nonlocal son
            g, y, son = screendump(self.c.q.f, self.c.w/'kare.ppm', self.c.q.response)
            assert (g, y) == BOY
            sablon = liste_hedef(hedef, son, BOY, p) if liste else hedef
            # Başlık ve araç çubuğu, PNG'nin son satırından önce çizilebilir.
            if ad == 'Resim aç' and not self.resim_hazir(son, p):
                return None
            if liste:
                # Sayaç satırı PID başlığından önce görünür olabilir.
                _, x, y, _, _ = p
                yer = (x+8, y+96, len(PID)*8, 16, g)
                if alan(son, *yer) != alan(hedef, *yer):
                    return None
            if sablon is None:
                return None
            kesitler = ozetler(sablon, *BOY, p, liste=liste)
            gelen = [bolge(son, satir) for satir in kesitler]
            return gelen if gelen == kesitler else None

        gelen = bekle(ad, al, surec=self.c.p, sure=15)
        return son, gelen

    def yaz(self, yazi):
        for ch in yazi:
            ad, buyuk = keys(ch)
            self.c.vurus(ad, *(['shift'] if buyuk else []))

    def tus(self, kod, mod=0, harf=0):
        ad = {15:'tab', 28:'ret', 31:'s', 59:'f1', 61:'f3', 62:'f4', 63:'f5',
              328:'up', 331:'left', 333:'right', 336:'down', 339:'delete'}[kod]
        self.c.vurus(ad, *{0:(), 2:('ctrl',), 4:('alt',)}[mod])

    def birlesik(self, tus, kod, mod):
        self.c.vurus({15:'tab', 331:'left', 333:'right'}[kod], {347:'meta_l', 56:'alt'}[tus])

    def fare(self, x, y, a=None, b=None):
        git(self.c.q, x, y, *BOY)
        sol(self.c.q, True)
        if a is not None:
            git(self.c.q, a, b, *BOY)
        sol(self.c.q, False)
        git(self.c.q, 500, 450, *BOY)

    def gorev(self):
        # İlk terminalin içeriğini değiştirmeden ikinci işi ayrı pencerede başlat.
        self.ac(6)
        self.denetle('Görev yöneticisi', GOREV, 'Görev yöneticisi')
        self.ac(0)
        hucre(self.c, *baslik(3), 'Terminal 3', arka=ODAK)
        self.c.input('calistir /ev/bin/yuk.elf')
        hucre(self.c, 136, 208, 'Gorev yuku hazir', satirlar=5, sure=20)
        self.c.vurus('tab', 'alt')
        hucre(self.c, 272, 224, '/ev/bin/yuk.elf', sure=20)
        # Tablet.tikla imleci duvar örneğinin üstüne koyar. GOP ile aynı
        # boş noktaya dön ve son imleç dahil tüm pikselleri karşılaştır.
        self.fare(152, 229)
        hucre(self.c, 160, 224, '>', sure=20)
        self.c.vurus('delete')
        self.c.vurus('ret')
        hucre(self.c, 120, 608, 'Sonlandırma istendi', arka=ALT, sure=20)
        hucre(self.c, 272, 224, '       ', sure=20)
        self.denetle('Durdur', GOREV, 'Görev yöneticisi')
        self.c.vurus('f4', 'alt')
        hucre(self.c, *baslik(3), 'Terminal 3', arka=ODAK)
        self.kapat('Görev yöneticisi')


def arm(w, dosyalar, cpu):
    img = Path('build/kem_os.img').resolve()
    # KEMRAM73 bölümü konukta geçici /ram bağını sağlar.
    (w/'bos').mkdir()
    ram = w/'ram.fat'
    ram.write_bytes(olustur(w/'bos', arm=True))
    with kabuk_ac(w/'vm', img, True, dosyalar=dosyalar, bolumler=((ram, 0, DATA),),
                  ek=(*EK, '-no-reboot', '-smp', str(cpu))) as (s, q, _):
        assert len(q.call('query-cpus-fast')) == cpu
        c = Tablet(w, s, q, img)
        m = ArmMasa(s, c)
        s.komut('cd /ram', b'')
        s.komut('pwd', b'/ram\n')
        s.komut('yaz a dene', b'')
        m.baslat()
        m.denetle('İlk pencere')
        m.terminal()
        m.dosyalar()
        m.duzenle()
        m.bitir()
        for ad in 'abc':
            s.komut('sil '+ad, b'')
        s.komut('cp /ev/bin/renk.png r.png', b'')
        m.baslat()
        m.resim()
        m.ayarlar()
        m.bitir()
        s.komut('sil r.png', b'')
        m.baslat()
        m.gorev()
        m.bitir()
        m.baslat()
        m.pencere(False)
        m.pencere(True)
        m.bitir()
        assert c.bos() == 3584
        return m.kareler


def calistir(w):
    gop = []
    with konuk(w/'gop', kip=BOY, oturum_ac=seri) as (s, _):
        with patch.object(masa108, 'Masa', Masa139):
            tur(s, BOY, gop)
    assert len(gop) == 39
    veri = {'bin': {'renk.png': desen()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    for kaynak, ad in [('test/kullanici/masaustu.kem', 'masaustu.elf'), ('tests/qemu/uygulama/masa170.kem', 'yuk.elf')]:
        derle('build/codegen', Path(kaynak), w/ad, arm=True)
        veri['bin'][ad] = (w/ad).read_bytes()
    for cpu in (1, 4):
        d = w/f'arm{cpu}'
        d.mkdir()
        ramfb = arm(d, veri, cpu)
        for a, b in zip(gop, ramfb, strict=True):
            assert a == b, (a, b)
        print(cpu, 'vCPU, 39 kare ve', sum(len(k) for _, k in ramfb), 'bölge eşit (canlı yüzdeler ayrı doğrulandı)')


if __name__ == '__main__':
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (ARM64 QEMU yok): masa109')
    else:
        with TemporaryDirectory(dir='build', prefix='m109-') as td:
            calistir(Path(td).resolve())
