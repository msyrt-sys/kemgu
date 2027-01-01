"""Kapı atlamasının tek biçimi: satır başında `ATLANDI (neden): ne ölçülmedi`.

Yazan her kapı ve okuyan her araç bu desene bağlıdır. Serbest metindeki "atlandı" (konuğun RAM hücresi,
önbellekten alınan birim, üretecin elediği program) atlama SAYILMAZ. Python'un unittest özeti
(`OK (skipped=N)`) aynı bilgiyi kendi sabit biçimiyle verir ve ayrıca okunur.
Kaynaktaki bütün bildirimleri `tests/kabul156/atlama.py` bu desene karşı tarar."""
import re

SATIR = re.compile(r"^[ \t]*ATLANDI \(([^()\n]+)\): (\S.*)$", re.M)
UNITTEST = re.compile(r"^OK \((?:[^()\n]*, )?skipped=[1-9]\d*(?:, [^()\n]*)?\)$", re.M)


def atlamalar(metin):
    """Gerçek atlama satırları, metindeki sırayla değil önce kapılar sonra unittest."""
    return [m[0].strip() for d in (SATIR, UNITTEST) for m in d.finditer(metin)]
