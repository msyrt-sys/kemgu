"""Kullanım ve maliyet belgesini gerçek komut ve seri biçimiyle karşılaştırır."""
from pathlib import Path
from kahin import sar

metin = Path('belgeler/KEMGU_Drone_Baglantisi.md').read_text(encoding='utf-8')
kilavuz = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md').read_text(encoding='utf-8')
for komut in ('mavlink kopru 1 2 --kip psk', 'mavlink izle', 'mavlink komut 512 30', 'mavlink komut param'):
    assert komut in metin and komut in kilavuz, komut
for sozcuk in ('SHGM', 'Pi Zero 2 W', 'Pi 3', 'Pi 4', 'GIZLI_HAT KOPUK', 'pervaneler',
               'A.kgd', 'B.kgd', '57600', 'tehdit modeli'):
    assert sozcuk in metin, sozcuk
tablo = Path('belgeler/MAVLink_Seri.md').read_text(encoding='utf-8')
for n in [21, 40, 66, 58, 27, 280]:
    boy = len(sar(bytes([1])*(n+56)))
    assert f'| {n} | {boy-n} | {boy} | {boy*10000/57600:.2f} | {n+32} |' in tablo
print('MAVLink belge ve seri maliyeti OK')
