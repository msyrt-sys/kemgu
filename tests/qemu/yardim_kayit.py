"""Kılavuz tablosunun kâhinlerde paylaşılan okuyucusu."""
from pathlib import Path
import re


def yardim_satirlari():
    metin = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md').read_text(encoding='utf-8')
    tablo = metin.split('## Kabuk komut başvurusu\n',1)[1].split('\n## ',1)[0]
    return re.findall(r'^\| `([\w-]+)\x60 \| ([^|]+) \|$', tablo, re.M)


def program_konulari():
    # Kullanıcı kaynaklarına göre bağımsız envanter. Kabuğun doğrudan
    # işlediği altı komutun ayrıca ELF sürümleri de vardır.
    yerlesik = {'ag', 'cozumle', 'echo', 'saat', 'bicimle', 'bul'}
    kaynak = {p.stem for p in Path('test/kullanici').glob('*.kem')}
    return (kaynak - yerlesik) & dict(yardim_satirlari()).keys()


def imaj_konulari(programlar):
    adlar = {Path(ad).stem.lower() for ad in programlar}
    harici = program_konulari()
    takma = {'sirala': 'sort', 'tekil': 'uniq', 'bas': 'head', 'son': 'tail', 'ara': 'grep'}
    return [ad for ad, _ in yardim_satirlari()
            if ad in adlar or takma.get(ad, ad) not in harici or takma.get(ad) in adlar]
