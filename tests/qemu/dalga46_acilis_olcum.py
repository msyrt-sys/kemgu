"""Eş imajlarda ESP tanısı açık ve kapalı açılışları sırayla ölç."""
import argparse
from pathlib import Path
import re
from statistics import median
from time import monotonic_ns

from bekle import bekle, seri_oku
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Console, boot
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def ornek(w, usb, nvme, sata, tani):
    bas = []
    ilk = None
    with boot(w, usb, nvme, sata, ag_aygitlari=('-nic', 'none'), baslatma=lambda: bas.append(monotonic_ns())) as (q, p, seri):
        def durum():
            nonlocal ilk
            ham = seri_oku(seri)
            simdi = monotonic_ns()
            if ilk is None and b'KEMGU EFI DEVIR' in ham:
                ilk = simdi
            return ham, simdi

        ham, son = bekle('ölçülen kabuk istemi', durum, lambda x: b'KABUK_HAZIR\n' in x[0],
                         sure=45, aralik=.002, surec=p)
        assert len(bas)==1 and ilk is not None
        assert ham.count(b'KABUK_HAZIR\n')==1
        tsc = {ad: int(deger) for ad, deger in re.findall(rb'^ACILIS_TSC (d46_\w+) (\d+)$', ham, re.M)}
        carpan = int(re.search(rb'^ACILIS_CEVRIM_MS (\d+)$', ham, re.M)[1])
        disk = (tsc[b'd46_son'] - tsc[b'd46_once']) / carpan
        assert disk > 0
        satirlar = re.search(rb'KEMGU-OS kabuk v0\nDISK USB\n'
                             rb'((?:ACILIS_TSC d46_\w+ \d+\n){2}(?:D88_\w+ \d+ \d+ \d+\n){3})KABUK_HAZIR\n$', ham)
        assert satirlar, ham[-1500:]
        asamalar = re.search(rb'D88_PLAN (\d+) (\d+) (\d+)\nD88_YAZ (\d+) (\d+) (\d+)\nD88_FLUSH (\d+) (\d+) (\d+)\n', ham)
        assert asamalar
        olcum = list(map(int, asamalar.groups()))
        if tani:
            assert all(n > 0 for n in olcum[:7]), olcum
        else:
            assert not any(olcum), olcum
        assert olcum[7] <= olcum[3] and olcum[8] <= olcum[4], olcum
        print('D93', f'yaz_bekle={olcum[7]/carpan:.3f}ms flush_bekle={olcum[8]/carpan:.3f}ms',
              f'net_yaz={(olcum[3]-olcum[7])/carpan:.3f}ms net_flush={(olcum[4]-olcum[8])/carpan:.3f}ms',
              flush=True)
        print('D88', ' '.join(f'{ad}={n/carpan:.3f}ms' for ad,n in zip(
            ('açma','biriktirme','FAT','yazma','FLUSH'), olcum[:5], strict=True)),
            f'yazma_adedi={olcum[5]} FLUSH_adedi={olcum[6]}', flush=True)
        c = Console(w, q, p, seri, acilis_cikti=satirlar[1])
        c.shutdown()
    return (son-bas[0])/1e6, (son-ilk)/1e6, disk


def acilis_etkisi(kapali, acik):
    # TANI.AC yalnız EFI devrinden sonra çekirdek tarafından okunur.
    # İşaretsiz açılışlardan ortak OVMF süresi alarak önceki aşamanın
    # konak zamanlama farkını, tanı kodunun süresiyle karıştırma.
    firmware = median(toplam - devir for toplam, devir, _ in kapali)
    assert firmware > 0
    ham, tani, gunluk = [], [], []
    for once, sonra in zip(kapali, acik, strict=True):
        toplam, devir, disk = once
        yeni_toplam, yeni_devir, yeni_disk = sonra
        payda = firmware + devir
        ham.append(100 * (yeni_toplam - toplam) / toplam)
        tani.append(100 * (yeni_devir - devir) / payda)
        gunluk.append(100 * (yeni_disk - disk) / payda)
    return firmware, median(ham), median(tani), median(gunluk)


def kos(w, cift, masa=False):
    usb, nvme, sata = imajlar(w, {})
    efi = w / 'esp/EFI/BOOT/BOOTX64.EFI'
    elf = w / 'k.elf'
    esp = {}
    for tani in (False, True):
        esp[tani] = w / f'esp-{int(tani)}.img'
        # Üretici, iki imajdan da aynı EFI ve ELF baytlarını geri okur.
        hazirla_uefi(esp[tani], efi, elf, tani=tani)
    if masa:
        from acilis93 import soguk
        soguk(w)
    degerler = {False: [], True: []}
    for i in range(cift):
        for tani in (bool(i%2), not bool(i%2)):
            bolum, _ = gpt(w/'olcum.img', [(esp[tani], 2048, ESP), (usb[1].disk, usb[1].start, DATA)])
            deger = ornek(w, bolum, nvme, sata, tani)
            fat = Fat(bolum.read())
            for ad in ('GUNLUK.TXT', 'DONANIM.TXT'):
                assert (ad in fat.get('/EFI/KEMGU')) == tani
                if tani:
                    assert fat.get('/EFI/KEMGU/'+ad)
            degerler[tani].append(deger)
            print(f'DALGA46 {i+1} tani={int(tani)} QEMU={deger[0]:.3f} ms '
                  f'devir={deger[1]:.3f} ms ESP günlük={deger[2]:.3f} ms', flush=True)
    once, sonra = [tuple(map(median, zip(*degerler[tani]))) for tani in (False, True)]
    firmware, ham_etki, etki, disk_etkisi = acilis_etkisi(degerler[False], degerler[True])
    print(f'DALGA46 MEDYAN QEMU {once[0]:.3f} → {sonra[0]:.3f} ms, '
          f'EFI devir {once[1]:.3f} → {sonra[1]:.3f} ms, '
          f'ESP günlük yazısı {once[2]:.3f} → {sonra[2]:.3f} ms, '
          f'ortak EFI öncesi {firmware:.3f} ms, ham eş çift etkisi %{ham_etki:.3f}, '
          f'ESP günlük yazısı etkisi %{disk_etkisi:.3f}, '
          f'eş çift QEMU açılış etkisi %{etki:.3f}', flush=True)
    assert etki <= 5.0 and disk_etkisi <= 5.0, (
        f'ESP tanısı açılışı %{etki:.3f}, günlük yazısı %{disk_etkisi:.3f} uzattı'
    )


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--cift', type=int, default=7)
    p.add_argument('--masa', action='store_true')
    a = p.parse_args()
    if a.cift < 3:
        p.error('en az üç ölçüm çifti gerekli')
    # OVMF ve çekirdek bir çift içinde farklı CPU sınıflarına taşınmasın.
    from acilis_suresi import olcum_yerlesimi
    with olcum_yerlesimi():
        kos(a.dizin.resolve(), a.cift, a.masa)
