"""Tek vCPU TCG üzerinde gerçek FAT masaüstünün ilk olay isteğine kadar say."""
from argparse import ArgumentParser
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory

from boyut import rapor
from bekle import bekle
from arm_ramfb_kahin import kabuk_ac
from dalga43_arm import EK
from dalga43_surec import CEKIRDEK, cekirdek_derle
from masa100 import ODAK, hucre
from masa103 import Masa
from gorunum139 import baslik
from dalga12_kahin import boot
from smp_kahin import sayac
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole

ARM = '_start kdl_mmu_kur main ko_virtio_kur ab_acilis kgic_kur ko_fat_kabuk av_oturum_baslat av_kabuk av_elf_baslat'
PC = ('uefi_entry main uefi_bellek_kur_ic uefi_acpi_dok ps2_kesme_kur ke_kur bd_xsur_ortak '
      'bd_baglanti_bekle bd_usb_diskleri kd_bagla_bas kabuk kd_acilis_kaydi '
      'kd_esp_donanim ke_kabuk_hazir ks_masa_baslat kxs_hazirla')
MASA = 'elf._start elf.kullanici_main elf.masa_yurut'
BEKLE = {'bm_pit_olc', 'kem_bekle_us', 'bm_gc_olay_bekle', 'dma_soluklan', 'kap_pit_bekle',
         'bd_zil_bekle', 'smp_gecik_us', 'ag_i219_bekle', 'kbk_bekle', 'ps2_kesme_bekle'}
SES = ('-audiodev', 'none,id=s', '-device', 'intel-hda', '-device', 'hda-duplex,audiodev=s')
AG = ('-nic', 'user,model=e1000,restrict=on,ipv6=off')


def eklenti(w):
    subprocess.run(['cc', '-O2', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC',
                    Path(__file__).with_name('say.c'), '-o', w/'say.so'], check=True)


def tablo(w, arm, cekirdek, masa, *, evreler=None):
    adim = ['firmware', *(evreler or (ARM if arm else PC)).split(), *MASA.split(), 'av_elf_olay' if arm else 'kv_olay']
    sim = {0: 'diger'}
    for onek, elf in [('', cekirdek), ('elf.', masa)]:
        for satir in subprocess.check_output(['llvm-nm', '-n', elf], text=True).splitlines():
            if len(t := satir.split()) == 3 and t[1] in ('t', 'T'):
                sim[int(t[0], 16)] = onek+t[2]
        son = max(a for a, ad in sim.items() if ad.startswith(onek))
        sim[(son // 1048576 + 1) * 1048576] = 'diger'
    liste = [sim[a] for a in sorted(sim)]
    with (w/'sim').open('w', encoding='ascii', newline='') as f:
        for a in sorted(sim):
            ad = sim[a]
            no = -1 if ad == adim[-1] else adim.index(ad) if ad in adim else 0
            print(f'{a:x}', int(ad in BEKLE), no, file=f)
    return adim, liste


def oku(w, adim, liste, *, say=None):
    iz = []
    sicak = []
    for satir in (w/'iz').read_text(encoding='ascii').splitlines():
        if satir.startswith('#'):
            _, i, n = satir.split()
            sicak.append((int(n), liste[int(i)]))
        else:
            i, *deger = map(int, satir.split())
            iz.append((adim[i], deger))
    assert [ad for ad, _ in iz] == adim, (adim, iz)
    assert sum(n for n, _ in sicak) == iz[-1][1][0] and sicak
    if 'uefi_entry' in adim:
        erken = {ad for _, ad in sicak} & {'ag_kur', 'ag_pci_kur', 'ks_ses_kesfet', 'hda_kesfet'}
        assert not erken, ('ilk kareden önce sürücü', erken)
    sonuc = {}
    for (ad, bas), (_, son) in zip(iz, iz[1:]):
        n, ns, b, bs = (s-t for s, t in zip(son, bas))
        assert 0 <= b <= n and n > 0 and 0 <= bs <= ns, (ad, n, ns, b, bs)
        sonuc[ad] = (n, ns/1e6, b, bs/1e6)
    if say is not None:
        for n, ad in sicak:
            say[ad] = say.get(ad, 0)+n
    return sonuc, sorted(sicak, reverse=True)[:20]


def goster(mimari, sonuc, sicak, *, kayit=False, ayrinti=False):
    if kayit:
        print('ACILIS223', mimari, 'ms', *(f'{k}={v[1]:.2f}' for k, v in sonuc.items()))
    if not ayrinti:
        return
    for ad, (n, ms, b, bekle_ms) in sonuc.items():
        print(f'{ad:24} {n:12} {ms:9.3f} ms  bekleme {b:10} {bekle_ms:8.3f} ms')
    print('sıcak', sicak)
    print('aygıt yazılımı hariç', sum(v[0] for k, v in sonuc.items() if k != 'firmware'))
    print('bekleme hariç', sum(v[0]-v[2] for k, v in sonuc.items() if k != 'firmware'))


def olc(w, arm, cekirdek, masa, aygit=AG+SES, *, kayit=False, ayrinti=False,
        evreler=None, sade=False, say=None):
    os.environ.update(KEMGU_HIZLANDIRICI='tcg', KEMGU_ARM_HIZ='tcg')
    adim, liste = tablo(w, arm, cekirdek, masa, evreler=evreler)
    ek = ('-plugin', f'{w}/say.so,sim={w}/sim,iz={w}/iz')
    if arm:
        veri = {'bin': {'masaustu.elf': masa.read_bytes()}, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}}
        # Girdi aygıtları çıkarıldığında da aynı RTC'yi kullan.
        ekler = EK[EK.index('-rtc'):] if sade else EK
        with kabuk_ac(w/'vm', cekirdek.with_suffix('.img'), True, dosyalar=veri,
                      ek=(*ekler, '-no-reboot', *ek)) as (seri, q, _):
            c = Masa(w, seri, q, cekirdek)
            seri.yaz(b'baslat masaustu oturum\n')
            hucre(c, *baslik(), 'Terminal 1', arka=ODAK)
            bekle('ilk olay', (w/'iz').read_bytes, lambda b: b'\n# ' in b, sure=4, surec=c.p)
            q.call('stop')
            heap = sayac(q, w, c.sim['kem_bump']) - c.sim['__heap_start']
            bos = c.bos()
    else:
        usb, nvme, sata = imajlar(w, {}, masaustu=masa.read_bytes())
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, smp=1,
                  gop_coz=(1280, 800), ag_aygitlari=('-nic', 'none') if sade else aygit,
                  nvme_takili=not sade, sata_takili=not sade, qemu_ek=ek) as (q, p, ser):
            c = SurecConsole(w, q, p, ser)
            hucre(c, *baslik(), 'Terminal 1', arka=ODAK)
            bekle('ilk olay', (w/'iz').read_bytes, lambda b: b'\n# ' in b, sure=4, surec=c.p)
            if sade:
                # Ağ kurulumu bitmeden sıfır sayaç okumak aygıtın yokluğunu kanıtlamaz.
                bekle('ağ kartı yok', ser.read_bytes, lambda b: b'Ag karti yok.' in b, sure=8, surec=p)
                diskler = {d.get('device') for d in q.call('query-blockstats')}
                assert 'dusb' in diskler and not diskler.intersection({'dnvme', 'dsata'}), diskler
                siniflar = {d['class_info']['class'] for bus in q.call('query-pci') for d in bus['devices']}
                # PCI sınıfları (sınıf << 8) | alt sınıf, NVMe, Ethernet, HDA.
                assert not siniflar.intersection({0x0108, 0x0200, 0x0403}), siniflar
            else:
                # İlk kareden sonra da iki sürücü bağlanmalı. Donanım tanısı
                # isteyen kâhinler bu yolu kullanmaz.
                bekle('ağ ve ses bağlı', lambda: (sayac(q, w, c.symbols['ag_model'], 4),
                                                   sayac(q, w, c.symbols['ses_hda_pci'], 4)),
                      lambda v: all(v), sure=8, surec=p)
            q.call('stop')
            heap, bos = c.heap(), c.bos_cerceve()
    print('ARM64' if arm else 'x86_64', 'heap', heap, 'boş çerçeve', bos)
    assert heap > 0 and bos > 0
    sonuc, sicak = oku(w, adim, liste, say=say)
    goster('ARM64' if arm else 'x86_64', sonuc, sicak, kayit=kayit, ayrinti=ayrinti)
    return sonuc


def hazirla(w, arm):
    masa = w/'masaustu.elf'
    derle('build/codegen', Path('test/kullanici/masaustu.kem'), masa, arm=arm)
    if arm:
        cekirdek = Path('build/kem_os.elf').resolve()
    else:
        cekirdek_derle(w, 'build/codegen', CEKIRDEK)
        cekirdek = w/'k.elf'
    return cekirdek, masa


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = ArgumentParser(description=__doc__)
    p.add_argument('--kayit', action='store_true', help='Tek satırda adım süreleri')
    p.add_argument('--ayrinti', action='store_true', help='Komut, bekleme ve sıcak simgeler')
    p.add_argument('--simgeler', action='store_true', help='ELF boyutları ve en büyük 20 simge')
    a = p.parse_args()
    for arm in (True, False):
        with TemporaryDirectory(dir='build', prefix='a223-') as td:
            w = Path(td).resolve()
            eklenti(w)
            c, m = hazirla(w, arm)
            if a.simgeler:
                rapor(c)
                rapor(m)
            olc(w, arm, c, m, kayit=a.kayit, ayrinti=a.ayrinti)
