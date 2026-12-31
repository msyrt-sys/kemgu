"""Belgedeki girdilerin sırasını çalışan oturumla karşılaştır."""
from xml.etree import ElementTree as ET

from yardim285 import denetle

BASLAT = 'make -j1 -f Makefile -f tests/drivers/mk/285-kilavuz.mk kilavuz285'
TERMINAL = ['yardim', 'pwd', 'echo merhaba']
SERI = [('yardim pwd', 'pwd çalışma dizinini gösterir.'), ('pwd', '/ev'),
        ('ag durum', 'DHCP 0 ip 0.0.0.0 dns 0.0.0.0'), ('yaz not ilk', ''),
        ('cat not', 'ilk'), ('yaz not son', 'HATA var'), ('cat not', 'ilk'),
        ('cat yok', 'HATA bulunamadi'), ('cat not', 'ilk')]
BAG = [('dosya', 'Dosyalar'), ('ag', 'Ağ'), ('kabuk', 'Seri kabuk'), ('sorun', 'Sorun giderme'),
       ('kur', 'Kurulum ortamı'), ('ilk', 'İlk açılış'), ('masa', 'Masaüstü')]
TUS = ('Enter Super+F1 Esc PgDn Alt+D F1 Esc F7 F1 Esc F7 Aşağı Enter Tab Enter Alt+Sol '
       'Ctrl+F Enter F3 Alt+F4 Ctrl+C Ctrl+V Esc Alt+F4 Alt+A F1 Alt+F4 Esc').split()
KOMUT = [BASLAT, 'giris yon', 'deneme43', *TERMINAL, 'yardim pwd', *(k for k, _ in SERI), 'kapat']


def dogrula(html, kaynak):
    sayfa = ET.fromstring(html)
    for ad, beklenen in [('kbd', TUS), ('code', KOMUT)]:
        gelen = [x.text for x in sayfa.iter(ad)]
        if gelen != beklenen:
            raise ValueError(f'{ad} sırası farklı {gelen}')
    bolumler = [(h.get('id'), h.text) for h in sayfa.iter('h2')]
    if len(bolumler) != len(BAG) or dict(bolumler) != dict(BAG):
        raise ValueError('Bölüm başlığı veya kimliği farklı')
    baglar = [(a.get('href'), a.text) for a in sayfa.iter('a')]
    kisa = {'kur': 'Kurulum', 'kabuk': 'Kabuk'}
    if baglar != [('#'+b, kisa.get(b, ad)) for b, ad in BAG]:
        raise ValueError('Bağlantı adı veya hedefi farklı')
    # Yanıtı başka bir komutun altına taşımak da yanlış.
    satirlar = []
    seri = False
    for satir in sayfa.find('body'):
        if satir.get('id') == 'kabuk':
            seri = True
        if seri and satir.find('code') is not None:
            satirlar.append((satir.findtext('code'), satir.findtext('samp', '')))
    if satirlar != [*SERI[:-1], ('cat not', ''), ('kapat', '')]:
        raise ValueError('Seri yanıt veya komut eşleşmesi farklı')
    if sayfa.findtext('body/p/samp') != 'pusula':
        raise ValueError('Arama girdisi farklı')
    bulunan = [p for p in sayfa.iter('p') if 'pusula' in ''.join(p.itertext()).lower()]
    if (len(bulunan) != 2 or bulunan[0].findtext('samp') != 'pusula'
            or not (bulunan[1].text or '').startswith('Pusula ')):
        raise ValueError('Arama örneği iki ayrı eşleşme gerektirir')
    denetle(html, kaynak)
