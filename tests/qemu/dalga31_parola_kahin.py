"""Gizli parola değiştirme, hesap başına kilit ve süre sonunu QEMU'da ölç."""
from hashlib import sha256
from pathlib import Path
import sys
from bekle import tik_bekle

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from dalga31_kullanici_kahin import parola_komut
from surec_imaj import imajlar


def sifir_kayit(ad, uid, parola):
    tuz = sha256(ad.encode()).hexdigest()[:32].encode()
    return f'{ad}:{uid}:100:/ev:'.encode() + tuz + b':' + sha256(tuz + parola.encode()).hexdigest().encode()


def degistir(c, eski, yeni, tekrar, sonuc):
    c.input('parola')
    for etiket, deger in ((b'PAROLA', eski), (b'YENI PAROLA', yeni), (b'YENI PAROLA TEKRAR', tekrar)):
        c.expected += etiket + b'\nOKU HAZIR\n'
        wait_for(c.p, lambda: c.output() == c.expected)
        c.input(deger)
    c.expected += sonuc + b'KABUK_HAZIR\n'
    wait_for(c.p, lambda: c.output() == c.expected)


def kos(w):
    eski, yeni, obur = 'eskiyerel', 'yeniyerel', 'boraeski'
    ada = sifir_kayit('ada', 1000, eski)
    bora = sifir_kayit('bora', 1001, obur)
    u, n, s = imajlar(w, {}, ek_dizinler={'sistem': {'kullanicilar': ada + b'\n' + bora + b'\n'}})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')
        c.run('parola degistir', b'HATA giris gerekli\n')
        parola_komut(c, 'giris ada', eski, b'GIRIS ada\n')
        assert parola_komut(c, 'parola', 'yanlisyerel', b'HATA parola yanlis\n') > .40
        degistir(c, eski, yeni, 'baskayerel', b'HATA parolalar farkli\n')
        assert Fat(u[1].read()).get('/SISTEM/kullanicilar').splitlines()[0] == ada
        degistir(c, eski, yeni, yeni, b'PAROLA DEGISTI\n')
        c.run('kimlik', b'ada 1000 100\n')
        c.run('cikis', b'GIRIS HAZIR\n')
        for parola in (eski, 'yanlisyerel', 'yanlisyerel', 'yanlisyerel', 'yanlisyerel'):
            assert parola_komut(c, 'giris ada', parola, b'HATA giris basarisiz\n') > .40
        # kd_giris_ms = kem_tik * 10. Son ret geldikten sonra en az 30000 ms.
        kilit = c.sayi('kem_tik')
        assert parola_komut(c, 'giris ada', yeni, b'HATA giris basarisiz\n') > .40
        parola_komut(c, 'giris bora', obur, b'GIRIS bora\n')
        c.run('cikis', b'GIRIS HAZIR\n')
        tik_bekle(lambda: c.sayi('kem_tik'), 30000//10, ilk=kilit,
                  ad='Hesap kilidi sonu', sure=60, aralik=.1, surec=p)
        parola_komut(c, 'giris ada', yeni, b'GIRIS ada\n')
        assert all(x.encode() not in c.output() for x in (eski, yeni, obur, 'yanlisyerel', 'baskayerel'))
    ilk, ikinci = Fat(u[1].read()).get('/SISTEM/kullanicilar').splitlines()
    be = ilk.split(b':')
    assert be[:4] == ada.split(b':')[:4] and ikinci == bora
    assert be[4] != ada.split(b':')[4] and be[5] == sha256(be[4] + yeni.encode()).hexdigest().encode()
    print('Parola değiştirme, beş hata ile hesap kilidi, bağımsız hesap ve kilit süresi doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
