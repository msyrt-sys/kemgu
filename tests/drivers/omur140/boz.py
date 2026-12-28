"""Yalnız geçici ELF'leri, kaynak kopyalarını ve QMP örneklerini boz."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from adres import denetle
from hazirla import UYG, degis, derle, kaynak, surec_elf
from olc import kos
from sinir import sinirla


def kirmizi(ad, neden, islem):
    try:
        islem()
    except (AssertionError, ValueError) as e:
        if neden not in str(e):
            raise
        print('KIRMIZI140', ad, str(e)[:160], flush=True)
        return
    raise AssertionError('Sessiz sabotaj '+ad)


def adres_boz():
    s = (UYG/'sunucu.kem').read_text(encoding='utf-8')
    liste = surec_elf.TAHLIYELI
    denetle(liste, s)
    kirmizi('listeden çıkarma', 'listesinden', lambda: denetle(liste-{'sunucu'}, s))
    baslik = degis(s, 's.ust=h; s.veri=0;', 's.ust=h; s.veri=sis_metin_adres(h);')
    log = degis(s, 'sis_yaz(2,sis_metin_adres(log),', 's.veri=sis_metin_adres(log); sis_yaz(2,s.veri,')
    eski = degis(s, 'veri=sis_metin_adres(s.ust);', 's.veri=sis_metin_adres(s.ust); veri=s.veri;')
    for ad, neden, kod in (
        ('başlığı turda sakla', 'ham adres', baslik),
        ('günlük adresini sakla', 'çağrı içinde', log),
        ('kısa yazıda adresi sakla', 'çağrı içinde', eski),
    ):
        # Derlenemeyen bir kaynak kopyası başarılı sabotaj sayılmasın.
        with TemporaryDirectory(dir='build', prefix='a140-') as tmp:
            w = Path(tmp).resolve()
            yol = w/'sunucu.kem'
            yol.write_text(kod, encoding='utf-8', newline='')
            with patch('hazirla.kaynak', return_value=(yol, {})):
                derle(w, True, 'sunucu', 1000, 100, True)
        kirmizi(ad, neden, lambda: denetle(liste, kod))


def boz():
    adres_boz()

    def calistir():
        with TemporaryDirectory(dir='build', prefix='b140-') as tmp:
            return kos(Path(tmp).resolve(), True, ['nc'], 1000, 100, 'bugun')['nc', 'yalin']

    def dene():
        sinirla('nc', 'yalin', calistir())

    ornek = calistir()
    sinirla('nc', 'yalin', ornek)
    # Gerçek konukta ölçülen tek bir sayacı değiştir. Diğer sütunlar aynı kalır.
    for i, ad, delta in [(1, 'elf', 16), (2, 'cerceve', 4096), (3, 'cekirdek', 1024),
                         (4, 'genel', 8), (5, 'etkin', 16)]:
        seri = [list(x) for x in ornek]
        for x in seri:
            x[i] += x[0]*delta
        kirmizi(ad+' artışı', ad, lambda: sinirla('nc', 'yalin', seri))
    kirmizi('eksik iş', 'iş sayacı', lambda: sinirla('nc', 'yalin', ornek[:-1]))
    kirmizi('devri olmayan sunucu', 'tahliye devri', lambda: sinirla('sunucu', 'tahliye', ornek))

    for ad, eski, yeni, neden in (
        ('tutulan tampon', 'i=i+1;', 'eğer kag_ayir(64)==0 { ver 9; } i=i+1;', 'elf'),
        ('duran sayaç', 'olcu_rakam(n);', 'olcu_rakam(0);', 'iş sayacı'),
    ):
        def konuk(w, ad, adet, adim):
            yol, ek = kaynak(w, ad, adet, adim)
            s = yol.read_text(encoding='utf-8')
            once, giris = s.rsplit('işlev kullanici_main(', 1)
            yol.write_text(once+'işlev kullanici_main('+degis(giris, eski, yeni),
                           encoding='utf-8', newline='')
            return yol, ek
        with patch('hazirla.kaynak', konuk):
            kirmizi(ad, neden, dene)


if __name__ == '__main__':
    boz()
