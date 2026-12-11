"""Kılavuz tablosunun kâhinlerde paylaşılan okuyucusu."""
from pathlib import Path
import re


def yardim_satirlari():
    metin = Path('belgeler/KEMGU_OS_Kullanici_Kilavuzu.md').read_text(encoding='utf-8')
    tablo = metin.split('## Kabuk komut başvurusu\n',1)[1].split('\n## ',1)[0]
    return re.findall(r'^\| `([\w-]+)\x60 \| ([^|]+) \|$', tablo, re.M)
