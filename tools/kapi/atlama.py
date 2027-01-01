"""Kapı atlamasının tek biçimi: satır başında `ATLANDI (neden): ne ölçülmedi`.

Kapı koştu ama ölçütlerinden biri bu makinede ölçülemediyse biçim `ÖLÇÜLMEDİ (neden): ne`dir. Atlama gibi kapıyı
reddettirmez, ama sayılır: yeşil kapı o ölçütü ölçmüş görünmez.

Yazan her kapı ve okuyan her araç bu desene bağlıdır. Serbest metindeki "atlandı" (konuğun RAM hücresi,
önbellekten alınan birim, üretecin elediği program) atlama SAYILMAZ. Python'un unittest özeti
(`OK (skipped=N)`) aynı bilgiyi kendi sabit biçimiyle verir ve ayrıca okunur.
Kaynaktaki bütün bildirimleri `tests/kabul156/atlama.py` bu desene karşı tarar."""
import re

SATIR = re.compile(r"^[ \t]*ATLANDI \(([^()\n]+)\): (\S.*)$", re.M)
UNITTEST = re.compile(r"^OK \((?:[^()\n]*, )?skipped=[1-9]\d*(?:, [^()\n]*)?\)$", re.M)
OLCULMEDI = re.compile(r"^[ \t]*ÖLÇÜLMEDİ \(([^()\n]+)\): (\S.*)$", re.M)


def olculmeyenler(metin):
    return [m[0].strip() for m in OLCULMEDI.finditer(metin)]


def atlamalar(metin):
    """Gerçek atlama satırları, metindeki sırayla değil önce kapılar sonra unittest."""
    return [m[0].strip() for d in (SATIR, UNITTEST) for m in d.finditer(metin)]
