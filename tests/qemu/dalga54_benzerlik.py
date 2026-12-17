"""Model saptamadan PCI benzerliği. Aynı aygıt iki kez puan kazandırmaz."""
from donanim.rapor_oku import ozet


def dene(aygitlar, g6, m900):
    satirlar = [
        f'PCI_AYGIT 0000:00:{i:02x}.0 {kim} {sinif} IRQ/MSI/MSI-X 0 0 0 deneme'
        for i, (kim, sinif) in enumerate(aygitlar)
    ]
    sonuc = ozet({'DONANIM.TXT': '\n'.join(satirlar).encode()}, [])
    assert 'Makine ' not in sonuc
    if not aygitlar:
        assert 'PCI benzerliği' not in sonuc
        return
    for ad, beklenen in (('G6 Mini', g6), ('M900 Tiny', m900)):
        assert f'  {ad} {beklenen}/4 — ' in sonuc, sonuc


if __name__ == '__main__':
    dene([], 0, 0)
    dene([('8086:0687', '060100'), ('8086:9bc5', '030000'), ('8086:0d4e', '020000'),
          ('1234:1234', '010802'), ('8086:0d53', '020000')], 4, 0)
    dene([('8086:a146', '060100'), ('8086:1912', '030000'), ('8086:156f', '020000'),
          ('8086:a106', '010400')], 0, 4)
    dene([('8086:0d4c', '020000'), ('8086:15b7', '020000')], 1, 1)
    dene([('1234:0687', '060100'), ('8086:0d4c', '040300'), ('8086:0d54', '020000')], 0, 0)
    print('DALGA54 PCI benzerliği beş şekil geçti')
