"""ARM64 masaüstü. Gerçek EL0 terminalini virtio tuşlarıyla aç ve kapat."""
import gorunum139 as gor
from contextlib import contextmanager
from pathlib import Path
from tempfile import mkdtemp
import os
import sys

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, tus
from masa100 import hucre, ODAK
from oturum104 import Tablet
from smp_kahin import bellek, sayac
from surec_elf import derle
from yas115 import Sayac, bellek_bekle, olc, esle
from bekle import bekle


class Arm(Tablet):
    def oku(self, adres, boy):
        return bellek(self.q, self.w, adres, boy)

    def sayi(self, ad):
        return sayac(self.q, self.w, self.adres[ad])

    def pencere(self, ac):
        # Başlıkların yalnız birinde etkin pencere rengi bulunur.
        x, y = 100, 70
        def piksel():
            return int.from_bytes(self.oku(0x43100000+4*(1280*y+x), 4), 'little') & 0xffffff
        bekle('Terminal odak', piksel, lambda renk: renk == (gor.PASIF if ac else ODAK), surec=self.p, aralik=.002)
        self.hazir()

    def tur(self):
        tus(self.q, 'f1', 'alt')
        tus(self.q, 'ret')
        self.pencere(True)
        tus(self.q, 'f4', 'alt')
        self.pencere(False)
        return dict(cerceve=self.bos(), etkin=self.sayi('ael_dolu'))


@contextmanager
def ac(w, elf):
    w.mkdir()
    img = Path('build/kem_os.img').resolve()
    veri = {'bin': {'masaustu.elf': elf.read_bytes()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
    say = Sayac(w, img.with_suffix('.elf'), elf)
    bellek_bekle()
    with kabuk_ac(w/'vm', img, True, dosyalar=veri, ek=(*EK, '-no-reboot', *say.ek)) as (s, q, _):
        assert len(q.call('query-cpus-fast')) == 1
        c = Arm(w, s, q, img)
        c.say, c.m, c.adres, c.kopma, c.no = say, c, c.sim, 0, 0
        s.yaz(b'baslat masaustu oturum\n')
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK, sure=45)
        c.hazir()
        yield c
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
        tus(q, 'esc')
        assert s.bekle(ISTEM, sure=30) == b'baslat masaustu oturum\n'+ISTEM
        s.komut('sonuc', b'0\n')
        assert c.bos() == 3584 and not c.sayi('ael_dolu')


def onlu(c, ek=False):
    # İki kolda aynı terminal işlemini onar kez, deney kolunda bir kez daha yap.
    def islem():
        for _ in range(10+int(ek)):
            r = c.tur()
            assert r['etkin'] == 1
        return r
    c.no += 1
    return olc(c, islem, c.no)


def tur(c, ek=False):
    assert not ek
    c.no += 1
    return olc(c, c.tur, c.no)


def kos(w, kip):
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    elf = w/'masa.elf'
    bellek_bekle()
    derle('build/codegen', Path('test/kullanici/masaustu.kem'), elf, arm=True)
    with ac(w/'ana', elf) as c:
        if kip == 'kontrol':
            with ac(w/'sifir', elf) as t:
                for _ in range(2):
                    tur(c)
                    tur(t)
                esle('sifir', c, t, tur)
                esle('arti', c, t, onlu)
            return
        for _ in range({'kisa': 12, 'tek': 1000, 'uzun': 480}[kip]):
            tur(c)
        if kip == 'uzun':
            with ac(w/'taze', elf) as t:
                for _ in range(2):
                    tur(t)
                esle('yas', c, t, tur)


if __name__ == '__main__':
    w = Path(mkdtemp(dir='build', prefix='arm115-')).resolve()
    print('Kayıt', w)
    kos(w, sys.argv[1])
