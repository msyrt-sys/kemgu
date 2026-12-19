"""Kılavuzdaki sayıları tek kaynaktaki bütçelerle karşılaştır."""
from pathlib import Path
import re

s = Path('test/kullanici/tarayici/sinir.kem').read_text(encoding='utf-8')
b = Path('belgeler/Tarayici_T1.md').read_text(encoding='utf-8')
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', s)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
print('T1 sınır tablosu OK', len(kod))

s = Path('test/kullanici/tarayici/butce.kem').read_text(encoding='utf-8')
b = Path('belgeler/Tarayici_T2.md').read_text(encoding='utf-8')
s, t3 = s.split('// T3.', 1)
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', s)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
print('T2 sınır tablosu OK', len(kod))

t3, t4 = t3.split('// T4.', 1)
b = Path('belgeler/Tarayici_T3.md').read_text(encoding='utf-8')
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', t3)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
print('T3 sınır tablosu OK', len(kod))

# Boru üstbilgisinde iki bayt uzunluk, düğüm alanında bir tür biti var.
sinir = {ad: int(n) for ad, n in re.findall(
    r'genel sabit (\w+): tam32 = (\d+);',
    (Path('test/kullanici/tarayici/sinir.kem').read_text(encoding='utf-8') + s + t3))}
assert sinir['DUGUM'] < 2**15 - 1
adet = sinir['DIS_ADET'] + sinir['RESIM_ADET'] + sinir['CEREZ_ADET']
paket = (sinir['PENCERE_BAYT'] + sinir['DIS_BAYT'] + sinir['RESIM_BAYT']
         + sinir['CEREZ_ADET'] * sinir['CEREZ_BAYT'] + 4 * (1 + adet))
assert paket <= sinir['BAYT'] < 2**16 + 1
assert sinir['CEREZ_KONAK'] * (sinir['CEREZ_BAYT'] + 2) <= sinir['FORM_BAYT']
assert sinir['RESIM_KENAR'] * sinir['RESIM_PIKSEL'] < 2**31
print('T3 boru üst sınırı', paket)

# Belgeyle dağıtılan ekranlar denetim girdisi değildir.
resimler = re.findall(r'!\[[^]]*\]\(([^)]+)\)', b)
assert resimler
for yol in resimler:
    assert (Path('belgeler') / yol).is_file(), yol
print('T3 ekran bağlantıları OK', len(resimler))

b = Path('belgeler/Tarayici_T4.md').read_text(encoding='utf-8')
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', t4)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
for yol in re.findall(r'!\[[^]]*\]\(([^)]+)\)', b):
    assert (Path('belgeler') / yol).is_file(), yol
print('T4 sınır tablosu OK', len(kod))

b = Path('belgeler/Tarayici_T5.md').read_text(encoding='utf-8')
u = Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8')
def sinir_al(yol, ad):
    s = Path('test/kullanici/tarayici', yol).read_text(encoding='utf-8')
    return int(re.search(rf'genel sabit {ad}: tam32 = (\d+);', s)[1])


adres = 1 + sinir_al('sinir.kem', 'URL_BOY')
bayt = sinir_al('sinir.kem', 'BAYT')
gecmis = sinir_al('butce.kem', 'WEB_GECMIS')
sekme = (80 + (gecmis + 1) * adres + bayt + 7) // 8 * 8
yuva = (160 + adres + bayt + 7) // 8 * 8
assert '8*web_sekme_boy()+2*web_onbellek_boy()+136' in u
for sayi in (adres, bayt, sekme, 8*sekme, yuva):
    assert str(sayi) in b, sayi
resimler = re.findall(r'!\[[^]]*\]\(([^)]+)\)', b)
assert len(set(resimler)) >= 5
for yol in resimler:
    assert (Path('belgeler') / yol).is_file(), yol
print('T5 sekme ve önbellek OK', sekme, yuva)
