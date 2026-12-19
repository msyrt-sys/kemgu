"""G6 yapılandırmasını hiçbir hizmet başlatmadan denetle."""
from pathlib import Path


def denetle(s):
    satirlar = [x.strip() for x in s.splitlines() if x.strip() and not x.startswith('#')]
    for ad, deger in [('interface', 'enP7s7'), ('except-interface', 'lo'), ('port', '0'),
                      ('enable-tftp', 'enP7s7'), ('tftp-root', '/srv/kemgu/g6'),
                      ('dhcp-range', '10.57.0.10,10.57.0.20,255.255.255.0,15m'),
                      ('dhcp-boot', 'tag:efi64,KEMGU.EFI,,10.57.0.1')]:
        assert [x for x in satirlar if x.partition('=')[0] == ad] == [ad+'='+deger], ad
    assert 'bind-interfaces' in satirlar
    assert sorted(x for x in satirlar if x.startswith('dhcp-option=')) == ['dhcp-option=3', 'dhcp-option=6']
    assert len(satirlar) == 12 and all('listen-address' not in x for x in satirlar)


s = Path('tools/g6/g6.dnsmasq.conf.ornek').read_text(encoding='utf-8')
denetle(s)
for bozuk in (s+'interface=eth0\n', s.replace('10.57.0.10,', '10.57.0.2,'), s.replace('bind-interfaces', '')):
    try:
        denetle(bozuk)
    except AssertionError:
        continue
    raise AssertionError('Gevşek ağ ayarı kabul edildi')
print('G6 şablon 1 kabul, 3 ret OK')

for ad, hedef in [('Ag_Acilis', 'G6_Mini_Ilk_Acilis.md'), ('Mini_Ilk_Acilis', 'G6_Ag_Acilis.md')]:
    metin = Path(f'belgeler/G6_{ad}.md').read_text(encoding='utf-8')
    for isaret in ('10.57.0.1', '10.57.0.2', 'enP7s7', '**sudo gerekir', 'KEMGU ACILIS',
                   'KEMGU DONANIM SON', 'KABUK_HAZIR', '](' + hedef):
        assert isaret in metin, (ad, isaret)
    for isaret in ('ME Setup (F6)', 'ABD klavye', 'amtterm 1.4', 'UseSOL', 'SetBootConfigRole'):
        assert isaret in metin, (ad, isaret)
    assert '--parola' not in metin and 'AMT_PASSWORD' not in metin
