"""QEMU açmadan gerçek kapıların kararlarını hem temiz hem bozuk veriyle sına."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import Mock, patch

import masa100
from butce139 import butce
from cizim135 import kaynak
from dalga43_profil import piksel_yapragi


class Piksel(TestCase):
    satir = 'drivers.ekran.pencere.pnc_satir'
    yaz = '  10: 89 04 99  movl %eax, (%rcx,%rbx,4)\n'
    bolge = '  13: e8 00 00 00 00  callq 0x20 <kdl_bolge_ayir>\n'

    def test_yaprak(self):
        bas = '0000 <masa_piksel>:\n'+self.yaz
        diger = '0020 <baska>:\n'+self.bolge
        self.assertEqual(piksel_yapragi(bas+diger), 'masa_piksel')
        with self.assertRaises(AssertionError):
            piksel_yapragi(bas+self.bolge+f'0030 <{self.satir}>:\n'+self.yaz)

    def test_satir_ici(self):
        bas = f'0000 <{self.satir}>:\n'
        self.assertEqual(piksel_yapragi(bas+self.yaz), self.satir)
        for ham in (bas, bas+self.yaz+self.bolge, bas+' 10: movl (%rcx,%rbx,4), %eax\n',
                    bas+self.yaz.replace(',4)', ',8)'), '0010 <baska>:\n'+self.yaz):
            with self.subTest(ham=ham), self.assertRaises(AssertionError):
                piksel_yapragi(ham)


class Terminal(TestCase):
    # QMP ile ölçülen ilk tur. Adet, blok alındıktan sonra da aynı kalır.
    masa = (1, 7, 100331520)
    cocuk = (3, 2, 115052544)

    def dene(self, *, adet=3594, taban=115052544, cocuk=cocuk, sizinti=0,
             etkin=36099, tutuldu=False, kaldi=False):
        c = Mock()
        c.symbols = {'uefi_hazir_adet': 1}
        c.mem.return_value = adet.to_bytes(4, 'little')
        c.bos_cerceve.side_effect = [36099]+[etkin, 36099-sizinti]*4
        hazir = iter([taban]+[taban if tutuldu else 0, taban]*4)

        def oku(ad):
            if ad == 'uefi_hazir_taban':
                return next(hazir)
            return {'ksv_ekran_sahibi': 1, 'kxs_pid_son': 3}[ad]

        c.sayi.side_effect = oku
        bos = [self.masa]
        dolu = [self.masa, cocuk]
        iz = [bos]+[dolu, dolu if kaldi else bos]*4
        with patch('dalga43_profil.surec_sayfalari', side_effect=iz), patch.object(masa100, 'hucre'):
            masa100.yuk_turlari(c, 'x86')
        self.assertEqual(c.vurus.call_count, 4)

    def test_sicak_ve_soguk(self):
        self.dene()
        self.dene(taban=0, etkin=36099-3594)

    def test_blok_ve_yuva(self):
        for hata in (dict(adet=3593), dict(taban=1), dict(tutuldu=True), dict(kaldi=True),
                     dict(etkin=36100), dict(taban=0), dict(cocuk=(4, 1, self.cocuk[2])),
                     dict(cocuk=(3, 3, self.cocuk[2])), dict(cocuk=(3, 2, self.masa[2]))):
            with self.subTest(hata=hata), self.assertRaises(AssertionError):
                self.dene(**hata)

    def test_iade(self):
        with self.assertRaises(AssertionError):
            self.dene(sizinti=2)
        c = Mock()
        c.bos_cerceve.side_effect = [100, 70, 99, 70, 98, 70, 98, 70, 98]
        with patch.object(masa100, 'hucre'), self.assertRaises(AssertionError):
            masa100.yuk_turlari(c, 'ARM64')
        self.assertEqual(c.vurus.call_count, 2)


class Glif(TestCase):
    def test_olcum_kaynaklari(self):
        s = kaynak(True)
        say = 'term_sayi_koy(ic.say135,1,sis_alan(ic.say135,1)+1);'
        self.assertEqual(s.count('eğer glif_y==0 { '+say+' }'), 1)
        self.assertEqual(s.count('eğer glif!=0 { '+say+' masa_renkli_harf(ilk,'), 1)

    def test_olay_ve_tavan(self):
        yol = Path('tests/drivers/masa139/taban.tsv')
        satirlar = yol.read_text(encoding='utf-8').splitlines()[1:]
        eski = {ad: (int(p), int(g)) for ad, p, g in (s.split('\t') for s in satirlar)}
        butce(eski, eski)
        for ad in ('terminal', 'menü aç', 'menü seç', 'dosya seç', 'belge imleci'):
            with self.subTest(ad=ad), self.assertRaisesRegex(AssertionError, ad):
                butce(eski, {**eski, ad: (eski[ad][0], 0)})
        for i, ad in enumerate(('piksel', 'glif')):
            yeni = list(eski['terminal'])
            yeni[i] += sum(v[i] for v in eski.values())//20+1
            with self.subTest(ad=ad), self.assertRaisesRegex(AssertionError, ad):
                butce(eski, {**eski, 'terminal': yeni})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with redirect_stdout(StringIO()):
        main(verbosity=2)
