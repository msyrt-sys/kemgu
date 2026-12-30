"""İşlev adı benzer olsa bile konak, konuk ve yerel çağrıları ayır."""
import unittest

from say import sayi, tara


class Envanter(unittest.TestCase):
    def test_kaynak(self):
        kod = """from bekle import bekle as olay, tik_bekle
from dalga12_kahin import wait_for
# sleep(2)
olay("a", oku, surec=p)
olay("b", oku, sure=70, surec=p)
tik_bekle(tik)
wait_for(p, fn, 12)
bekle(rapor)
s.bekle(son, sure=20)
time.sleep(.05)
"""
        self.assertEqual([(sayi(t), k) for _, _, t, k in tara(kod)], [
            (15, 'süreç izliyse'), (70, 'konak'), (5, 'tik'), (12, 'süreç izliyse'),
            (None, 'uygulamaya bağlı'), (20, 'uygulamaya bağlı'), (.05, 'konak')])

    def test_sarmalayici(self):
        kod = """from bekle import hlt_bekle, tam_seri, gozle
" ".join(kelimeler)
select.select([fd], [], [], 0)
signal.alarm(0)
t.join(3)
c.komut("a", sure=16)
hlt_bekle(q, p)
tam_seri("b", oku, son, p, 8)
gozle("c", 2, denetle)
"""
        self.assertEqual([(ad, sayi(t), k) for _, ad, t, k in tara(kod)], [
            ('join', 3, 'konak'), ('komut', 16, 'uygulamaya bağlı'),
            ('hlt_bekle', 5, 'süreç izliyse'), ('tam_seri', 8, 'süreç izliyse'),
            ('gozle', 2, 'konak')])
