"""Ön plan programı, meşgul çocuğuyla ve kabuğun `&` işiyle işlemciyi süreyle paylaşır (ARM64).

Eski sıralamada her hizmet isteği çocuğa bir dilim (10 ms) kazandırıyordu: 400 istek 400 tik sürüyordu, masaüstü
meşgul bir programın yanında tuşa 12 saniyede yanıt veriyordu. Süre konuk tikiyle, pay çekirdek kaydıyla ölçülür.
"""
from pathlib import Path
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from smp_kahin import sayac, semboller
from surec_elf import derle

IMAJ = Path('build/kem_os.img').resolve()


def kos(w, veri, cpu, arka):
    with kabuk_ac(w/f'vm{cpu}{arka:d}', IMAJ, dosyalar=veri, ek=('-smp', str(cpu), '-no-reboot')) as (s, q, _):
        sim = semboller(IMAJ.with_suffix('.elf'))
        if arka:
            s.yaz(b'baslat yuk &\n')
            s.bekle(b'kemgu> ', sure=60)
            s.yaz(b'baslat adil 1\n')
        else:
            s.yaz(b'baslat adil\n')
        b = s.bekle(b'ADIL hesap\n', sure=60)
        assert b'ADIL istek uygun' in b, (cpu, b)
        tablo = sayac(q, w, sim['ael_isler'])
        kayit = [r for r in (sayac(q, w, tablo+8*i) for i in range(8)) if r]
        assert len(kayit) == 2, kayit

        def olc():
            return sayac(q, w, sim['kem_tik']), [sayac(q, w, r+48) for r in kayit]
        bas, once = olc()
        _, son = bekle('200 tik', olc, lambda x: x[0]-bas >= 200, surec=s.surec, sure=60)
        ana, cocuk = (b-a for a, b in zip(once, son))
        pay = cocuk/(ana+cocuk)
        assert .35 <= pay <= .65, (cpu, ana, cocuk, pay)
        print(f'{cpu} vCPU: 400 istek 100 tikten kısa, {"arka plan işinin" if arka else "çocuğun"} payı {pay:.2f}')


def calistir(w):
    veri = {'bin': {}}
    for kaynak, ad in [('tests/adil300/adil.kem.in', 'adil'), ('tests/qemu/uygulama/masa170.kem', 'yuk')]:
        k = w/(ad+'.kem')
        k.write_bytes(Path(kaynak).read_bytes())
        derle('build/codegen', k, w/(ad+'.elf'), arm=True)
        veri['bin'][ad+'.elf'] = (w/(ad+'.elf')).read_bytes()
    for cpu in (1, 4):
        for arka in (False, True):
            kos(w, veri, cpu, arka)
    print('ADIL300 OK')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='adil300-') as td:
        calistir(Path(td).resolve())
