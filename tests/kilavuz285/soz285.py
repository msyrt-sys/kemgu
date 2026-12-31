"""Belgedeki girdilerin sırasını çalışan oturumla karşılaştır."""
from xml.etree import ElementTree as ET

from yardim285 import denetle

BASLAT = 'make -j1 -f Makefile -f tests/drivers/mk/285-kilavuz.mk kilavuz285'
TERMINAL = ['yardim', 'pwd', 'echo merhaba']
SERI = [('yardim pwd', 'pwd çalışma dizinini gösterir.'), ('pwd', '/ev'),
        ('ag durum', 'DHCP 0 ip 0.0.0.0 dns 0.0.0.0'), ('yaz not ilk', ''),
        ('cat not', 'ilk'), ('yaz not son', 'HATA var'), ('cat not', 'ilk'),
        ('cat yok', 'HATA bulunamadi'), ('cat not', 'ilk')]
TUS = ('Enter Super+F1 Esc PgDn Alt+D F1 Esc F7 F1 Esc F7 Aşağı Enter Tab Enter Alt+Sol '
       'Ctrl+F Enter F3 Alt+F4 Ctrl+C Ctrl+V Esc Alt+F4 Alt+A F1 Alt+F4 Esc').split()
KOMUT = [BASLAT, 'giris yon', 'deneme43', *TERMINAL, 'yardim pwd', *(k for k, _ in SERI), 'kapat']


def dogrula(html, kaynak):
    sayfa = ET.fromstring(html)
    for ad, beklenen in [('kbd', TUS), ('code', KOMUT)]:
        gelen = [x.text for x in sayfa.iter(ad)]
        if gelen != beklenen:
            raise ValueError(f'{ad} sırası farklı {gelen}')
    bolumler = [h.get('id') for h in sayfa.iter('h2')]
    hedefler = [a.get('href') for a in sayfa.iter('a')]
    if any(h not in ['#'+b for b in bolumler] for h in hedefler):
        raise ValueError('Başlığı olmayan bağlantı')
    if [x.text for x in sayfa.iter('samp')][1:] != [v for _, v in SERI[:-1] if v]:
        raise ValueError('Seri yanıt farklı')
    if sayfa.findtext('body/p/samp') != 'pusula':
        raise ValueError('Arama girdisi farklı')
    denetle(html, kaynak)
