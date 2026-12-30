"""ARM64 kabuğu uzun oturumda sınırlı bellekle çalışır mı? (H4, D-1070)

Kabuk döngüsü bitmez; tahliye yoksa her komutun geçici metinleri çekirdek yığınında birikir. Kâhin seriye komut turları
yazar, `kem_bump`ı (yığının hiç inmeyen tepesi) QMP ile okur: ilk yarı ısınma, ikinci yarıda büyüme TAVAN'ı aşamaz ve en az
bir tahliye olmuş olmalı. Aynı kaynaktan tahliyesiz kurulan çekirdek aynı yükte belleği bitirir ve PANİK ile durur
(D-1071): hem ölçümün ayırt ettiğinin, hem de bellek bitince sessizce yanlış sürülmediğinin kanıtı."""
import argparse
from pathlib import Path
import subprocess

from ag_arm_derle import derle
from arm_blok_kahin import disk_yap
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac
from smp_kahin import sayac, semboller

TAVAN = 256 * 1024
DUZ_KAT = 4   # tahliyesiz koşu panikle erken biter; bu yalnız üst sınırdır
KOMUT = ('pwd', 'ls', 'yaz T.TXT tahliye deneyi satiri', 'cat T.TXT', 'cp T.TXT K.TXT', 'sil K.TXT', 'sil T.TXT')


def olc(w, elf, tur):
    w.mkdir()
    sim = semboller(elf)
    disk = disk_yap(w, 'gpt')
    seri, qmp = w/'seri', w/'qmp'
    argv = komut(['-m', '512M', '-smp', '2', '-no-reboot', '-nic', 'none', '-display', 'none', '-monitor', 'none',
                  '-serial', 'stdio', '-qmp', f'unix:{qmp},server=on,wait=off', '-kernel', str(elf.with_suffix('.img')),
                  '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0', '-device', 'virtio-blk-device,drive=d0'])
    with seri.open('wb') as log, (w/'qemu.log').open('wb') as err, qemu_ac(
            argv, stdin=subprocess.PIPE, stdout=log, stderr=err) as p:
        def gor(bayt, sure):
            def oldu(veri):
                assert b'PANIK:' not in veri and b'HATA ' not in veri, veri[-300:]
                return bayt in veri
            return bekle(repr(bayt), seri.read_bytes, oldu, sure=sure, surec=p)

        def yaz(s):
            p.stdin.write(s.encode() + b'\n')
            p.stdin.flush()

        gor(b'kemgu> ', 40)
        with qmp_baglan(qmp, p) as s, s.makefile('rwb', buffering=0) as f:
            q = Qmp(f, f)

            def tepe():
                return sayac(q, w, sim['kem_bump'])
            ornek = [tepe()]
            for i in range(tur):
                # Komut komut beklenir: UART tamponu küçük, toplu yazılan komut kaybolur.
                for j, k in enumerate((*KOMUT, f'yaz S.TXT tur{i}son', 'cat S.TXT', 'sil S.TXT')):
                    once = seri.read_bytes().count(b'kemgu> ')
                    yaz(k)
                    bekle(f'tur {i} komut {j}', seri.read_bytes, lambda v: v.count(b'kemgu> ') > once, sure=20, surec=p)
                gor(f'tur{i}son'.encode(), 5)
                if i + 1 in (tur // 2, tur):
                    ornek.append(tepe())
            sayi = sayac(q, w, sim['kem_tahliye_sayisi']) if 'kem_tahliye_sayisi' in sim else 0
            q.call('quit')
    return ornek, sayi


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--elf', type=Path, default=Path('build/kem_os.elf'))
    a.add_argument('--comb', type=Path, default=Path('build/kem_os_comb.kem'))
    a.add_argument('--tur', type=int, default=120)
    sec = a.parse_args()
    with calisma_dizini(prefix='arm-tah-') as d:
        w = Path(d)
        (bas, orta, son), sayi = olc(w/'tahliye', sec.elf.resolve(), sec.tur)
        print(f'tahliye: {sec.tur} tur × {len(KOMUT)+3} komut · ısınma {orta-bas} · ikinci yarı {son-orta} bayt · tahliye {sayi}', flush=True)
        assert sayi > 0, 'hiç tahliye olmadı'
        assert son - orta <= TAVAN, f'yığın büyüyor: {son-orta} > {TAVAN}'
        duz = derle(w/'duz', Path('build/kemgu').resolve(), sec.comb.resolve(), tahliye=False)
        try:
            # Çekirdek tur başına ~90 KB biriktirir (dalga 212 öncesi iki katıydı): bellek ancak daha çok turda biter.
            ornek, _ = olc(w/'duz-kosum', duz.with_suffix('.elf'), sec.tur*DUZ_KAT)
        except AssertionError as e:
            ileti = str(e)
            assert 'PANIK: bellek bitti' in ileti or 'PANIK: dizi buyutulemedi' in ileti, f'bellek bitince panik yerine: {ileti}'
        else:
            raise AssertionError(f'tahliyesiz çekirdek de yetti: ölçüm ayırt etmiyor {ornek}')
        print('düz: yığın doldu, çekirdek panikle durdu')
    print('ARM kabuk tahliye GEÇTİ')


if __name__ == '__main__':
    main()
