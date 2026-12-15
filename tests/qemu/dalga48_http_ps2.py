"""PS/2 klavye yoklamasında ağ halkasının ve TCP kapanışının ilerlemesini sınar."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import shutil
import socket
import subprocess

from ag_http_kahin import ARALIK_DOSYALARI, HttpKonsol, http_es, tcp_kapanis_tani
from bekle import BeklemeAsimi, bekle
from calisma_dizini import calisma_dizini
from dalga12_kahin import boot
from dalga42_masaustu_kahin import seri_komut
from pcap_oku import pcap_kayitlari
from surec_elf import derle
from surec_imaj import imajlar


def kabuk_derle(w, derleyici):
    kaynak = Path(os.environ.get('DALGA48_PS2_KAYNAK', 'test/ornekler/kem_os_x86_kabuk.kem'))
    metin = kaynak.read_text(encoding='utf-8')
    eski = 'değişken fare_kimlik: tam32 = ps2_kesme_kur();'
    assert metin.count(eski) == 1, 'PS/2 init çağrısı bulunamadı'
    hedef = w / 'kem_os_x86_kabuk.kem'
    # Konuk PS/2 donanımını kesmesiz başlatır ve gerçek yoklama yoluna girer.
    hedef.write_text(metin.replace(eski, 'değişken fare_kimlik: tam32 = ps2_kur();'), encoding='utf-8')
    ortam = {**os.environ, 'UEFI_YALNIZ_DERLE': '1', 'UEFI_CALISMA_DIZINI': str(w),
             'UEFI_DERLEYICI': derleyici, 'UEFI_KAYNAK': str(hedef)}
    with (w / 'derle.log').open('wb') as log:
        subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], env=ortam, check=True,
                       stdout=log, stderr=subprocess.STDOUT)


def finleri_denetle(pcap, mac):
    fin = {}
    with pcap.open('rb') as f:
        for cerceve in pcap_kayitlari(f):
            if cerceve.protokol != 6 or not cerceve.bayrak & 1:
                continue
            giden = cerceve.kaynak == mac
            port = cerceve.kaynak_port if giden else cerceve.hedef_port
            fin.setdefault(port, set()).add(giden)
    assert len(fin) == 2 and all(yon == {False, True} for yon in fin.values()), fin


def kos(derleyici):
    with calisma_dizini(prefix='http-ps2-') as dizin:
        w = Path(dizin).resolve()
        kabuk_derle(w, derleyici)
        indir = w / 'indir.elf'
        derle(derleyici, Path('test/kullanici/indir.kem'), indir)
        usb, nvme, sata = imajlar(w, {'indir.elf': indir.read_bytes(), **ARALIK_DOSYALARI})
        pcap = w / 'http-istemci.pcap'
        with http_es() as (port, kayit):
            ag = ('-netdev', f'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.100:80-cmd:nc -N 127.0.0.1 {port}',
                  '-device', 'e1000,netdev=n0', '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
            with boot(w, usb[0], nvme, sata, ag_aygitlari=ag, klavye='ps2', seri_baglanti=True) as (q, p, seri):
                c = HttpKonsol(w, q, p, seri)
                assert c.mem(c.symbols['ps2_irq_acik'], 1) == b'\0'
                assert int.from_bytes(c.mem(c.symbols['kl_hid_indeksi'], 4), 'little', signed=True) < 0
                with socket.socket(socket.AF_UNIX) as bag:
                    bag.connect(str(w / 'dalga12-uart.sock'))
                    seri_komut(c, bag, 'ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK\n')
                    seri_komut(c, bag, 'bagla --yazilabilir usb0p2', b'')
                    seri_komut(c, bag, 'cd /diskler/usb0p2/bin', b'')
                    for yol, dosya in (('devam-yanlis', 'yanlis.bin'), ('son', 'tam.bin')):
                        seri_komut(c, bag, f'indir --devam http://10.0.2.100/{yol} {dosya}',
                                   b'indir hata -74\n', sure=35)
                    try:
                        bekle('PS/2 yoklamasında HTTP kapanışı',
                              lambda: int.from_bytes(c.mem(c.symbols['ag_tcp_etkin'], 4), 'little'),
                              lambda n: n == 0, sure=18, aralik=.05, surec=p)
                    except BeklemeAsimi:
                        if p.poll() is None:
                            tcp_kapanis_tani(c, pcap)
                        raise
                    assert [istek[0] for istek in kayit] == ['/devam-yanlis', '/son'], kayit
                    finleri_denetle(pcap, c.sayi('ag_mac').to_bytes(6, 'little'))
        print(derleyici, 'PS/2 yoklamasında iki HTTP kapanışı geçti', flush=True)


if __name__ == '__main__':
    if not shutil.which('qemu-system-x86_64') or not shutil.which('nc') or not Path('/usr/share/OVMF/OVMF_CODE_4M.fd').is_file():
        print('ATLANDI (QEMU, OVMF veya nc yok): HTTP PS/2 yoklaması')
    else:
        with ThreadPoolExecutor(2) as havuz:
            list(havuz.map(kos, ('build/kemgu', 'build/codegen')))
