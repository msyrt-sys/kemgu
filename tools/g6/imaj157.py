"""M120 kabul imajına yalnız geçici derleme ağacında ölçüm ekle."""
import argparse
from ipaddress import IPv4Address
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def degistir(kod, eski, yeni):
    if kod.count(eski) != 1:
        raise ValueError(f'Kabul kancası tekil değil {eski}')
    return kod.replace(eski, yeni)


def kaynak(commit, dakika):
    from kabul120 import olaylar

    def oku(yol):
        return Path(yol).read_text(encoding='utf-8')

    # Ürünle aynı ortak birimler. Fiziksel yazma isteğini say, DMA öncesi reddet.
    ortak, = [s.split('RT="$RT ')[1].split('"')[0]
              for s in oku('test/bm_x86_uefi_harness.sh').splitlines()
              if s.strip().startswith('kem_os_x86_kabuk.kem)')]
    kod = '\n'.join(oku(y) for y in [*ortak.split(), 'test/ornekler/kem_os_x86_kabuk.kem'])
    for sayac in ('bd_ic_yazma', 'bd_usb_yazma'):
        artis = f'{sayac}={sayac}+1;'
        kod = degistir(kod, artis, artis+' ver hata("kabul salt okunur");')
    for ad in ('MASA ISLENDI', 'MASA KUYRUK'):
        kod = kod.replace(f'bm_yaz("{ad}");', '')

    # Seri PCI yolu hazır olunca, disk taramasından önce ilk örnek.
    yer = '   kap_damga("bellek");'
    kod = degistir(kod, yer, f'''   bm_yaz("G157 IMAJ {commit}");
   güvensiz {{ bm_yaz(kd_tamsayi(kd_tamsayi("G157 ONCE",bd_ic_yazma),bd_usb_yazma)); }}
{yer}''')
    yer = '    değişken masa_yuva: tam64=-1;'
    kod = degistir(kod, yer, '''    eşleş ag_komut("dhcp") { hata(e)=>{bm_yaz("G157 DHCP YOK");} tamam(v)=>{} }
    eşleş ag_komut("tcp dinle") { hata(e)=>{bm_yaz("G157 TCP YOK");} tamam(v)=>{} }
'''+yer)
    yer = '        kd_dayanim_yokla();'
    kod = degistir(kod, yer, yer+'\n        m120_adim_at(&değişken p,masa_yuva,ke.e);')
    adimlar = []
    for i, olay in enumerate(olaylar()):
        if isinstance(olay, str):
            islem = f'komut="{olay}";'
        else:
            ad, x, y, n = olay
            islem = f'm120_olc(e,"{ad}",{x},{y},{8*n});'
        adimlar.append(f'            {i}=>{{{islem}}}')
    ek = degistir(oku('tests/qemu/masa120.kem.in'), '@OLAYLAR@', '\n'.join(adimlar))
    ek = degistir(ek, '@SURE@', str(dakika*60000))
    yer = 'm120_yaz("SON",s);'
    ek = degistir(ek, yer, yer+'''
                    eğer ag_pci_secili!=0 ve pci_i219_deneysel(kem_pci_oku32(ag_pci_secili-1,0)) {
                        bm_yaz("G157 I219");
                    }
                    eşleş ag_komut("durum") { hata(e)=>{bm_yaz("G157 AG YOK");} tamam(v)=>{} }
                    bm_yaz(kd_tamsayi(kd_tamsayi("G157 SONRA",bd_ic_yazma),bd_usb_yazma));''')
    return kod+'\n'+ek


def kur(cikti, sunucu, dakika):
    from kabul120 import desen, elf, uret

    if not cikti.resolve().is_relative_to(Path('build').resolve()):
        raise ValueError('Yeni bir build alt dizini gerekli')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no']):
        raise ValueError('İmaj damgası için izlenen kaynaklar temiz olmalı')
    cikti.mkdir()
    with TemporaryDirectory(dir='build', prefix='imaj157-') as td:
        w = Path(td).resolve()
        k = w/'kabul157.kem'
        k.write_text(kaynak(commit, dakika), encoding='utf-8', newline='')
        rd = w/'rd'
        (rd/'BIN').mkdir(parents=True)
        (rd/'BIN/RENK.PNG').write_bytes(desen())
        (rd/'KEMGU').mkdir()
        (rd/'KEMGU/MASA.CFG').write_bytes(b'ac\n')
        elf('build/codegen', Path('test/kullanici/masaustu.kem'), rd/'KEMGU/MASAUSTU.ELF')
        subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
            os.environ, KEMGU_TAHLIYE='1', UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
            UEFI_DERLEYICI='build/codegen', UEFI_KAYNAK=str(k)))
        anahtar = w/'test.key'
        anahtar.write_bytes(os.urandom(32))
        uret(w/'k.elf', cikti, anahtar, 3, str(sunucu), 'codegen', ramdisk=rd)
    print('İmaj', commit, dakika, 'dk')
    return commit


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cikti', type=Path)
    p.add_argument('--sunucu', type=IPv4Address, required=True)
    p.add_argument('--dakika', type=int, default=5, choices=(5, 480))
    kur(**vars(p.parse_args()))
