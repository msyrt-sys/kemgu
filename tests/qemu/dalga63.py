"""G6 için gerçek Q35 aygıtlarını, BAR yapraklarını ve sürücüleri karşılaştır."""
from pathlib import Path
import sys

from calisma_dizini import calisma_dizini
from dalga12_kahin import Console, boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga54_model import tani_disk
from dalga12_fat import Fat
from acilis_kaydi import icerik
from dalga63_disk import buyuk, durum
from pci16_kahin import dugumler, yaprak


def karsilastir(w, belge):
    import json
    import subprocess

    ilk, ikinci = w / 'once.json', w / 'sonra.json'
    ilk.write_text(json.dumps(belge), encoding='utf-8')

    def dene(kod=0):
        ikinci.write_text(json.dumps(belge), encoding='utf-8')
        r = subprocess.run([sys.executable, 'tools/g6/rapor_karsilastir.py', ilk, ikinci],
                           capture_output=True, encoding='utf-8')
        assert r.returncode == kod, r.stderr
        return r.stdout.splitlines()

    belge['NVMe'].reverse()
    assert dene() == ['Fark yok']
    ses, = belge['HDA']
    ses['durum'] = 'kapalı'
    belge['I219'].append(dict(ses, bdf=254, kimlik='8086:0d4c'))
    assert dene() == [f"HDA BDF {ses['bdf']} durum bağlı → kapalı", '+ I219 BDF 254 8086:0d4c']
    belge['I219'].append(belge['I219'][0])
    dene(2)


def pci(w):
    usb, nvme, sata = tani_disk(w)
    # OVMF köprüdeki non-prefetchable pencereyi 32 bitle sınırlar.
    # Kök NVMe yüksek, köprüdeki ikinci NVMe düşük, virtio BAR4 yüksek.
    ek = ('-nic', 'none', '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h',
          '-device', 'hda-duplex,audiodev=s', '-device', 'pcie-root-port,id=r,chassis=1',
          '-device', 'nvme,id=n,serial=ikincil,bus=r',
          '-device', 'pcie-root-port,id=r2,chassis=2',
          '-device', 'virtio-rng-pci,bus=r2,id=v,disable-legacy=on')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        agac = list(dugumler(q.call('query-pci')[0]['devices']))
        yuksek = set()
        for a in agac:
            for r in a['regions']:
                adr = r['address']
                if adr >= 2**32:
                    assert r['mem_type_64']
                    for u in (adr, adr + r['size'] - 1):
                        g = yaprak(c, u)
                        assert g & 155 == 155 and g >> 21 == u >> 21, (a, r, g)
                    yuksek.add((a['class_info']['class'], r['prefetch'], bool(a['bus'])))
        print('QMP yüksek BAR', yuksek, flush=True)
        assert (0x108, False, False) in yuksek
        assert any(pref and kopru for _, pref, kopru in yuksek)
        ses, = [a for a in agac if a.get('qdev_id') == 'h']
        bar = ses['regions'][0]['address']
        def oku(ofs, boy):
            # Fiziksel yazmaçları QMP üzerinden konuktan bağımsız oku.
            s = q.call('human-monitor-command', {'command-line': f'xp /1{boy}x {bar+ofs:#x}'})
            return int(s.rsplit(':', 1)[1], 16)
        assert oku(8, 'w') & 1 and oku(14, 'h') & 1
        assert not (oku(76, 'b') | oku(92, 'b')) & 2
        assert 0 < oku(72, 'h') == oku(88, 'h') & 255
        from ag_arac_kahin import komut
        import json
        cikti = komut(c, 'donanim rapor --json')
        c.expected += cikti
        belge = json.loads(cikti.removesuffix(b'KABUK_HAZIR\n'))
        assert set(belge) == {'surum', 'NVMe', 'AHCI', 'I219', 'HDA'}
        assert belge['surum'] == 1 and belge['I219'] == []
        for tur, sinif, no in [('NVMe', 0x108, 0), ('AHCI', 0x106, 5), ('HDA', 0x403, 0)]:
            gercek = [a for a in agac if a['class_info']['class'] == sinif]
            assert len(belge[tur]) == len(gercek) > 0
            for a in gercek:
                bdf = a['bus']*256 + a['slot']*8 + a['function']
                veri, = [v for v in belge[tur] if v['bdf'] == bdf]
                adres, = [r['address'] for r in a['regions'] if r['bar'] == no]
                assert veri['kimlik'] == f"{a['id']['vendor']:04x}:{a['id']['device']:04x}"
                assert veri['adres'] == adres and veri['bar'] == no
                assert veri['yuksek'] == (adres >= 2**32) and veri['eslendi_uc']
                if tur == 'HDA' or (tur == 'NVMe' and not a['bus']):
                    assert veri['durum'] == 'bağlı', veri
        karsilastir(w, belge)
        c.shutdown()
    satirlar = icerik(Fat(usb[0].read()), 'efi/kemgu/donanim.txt').decode().splitlines()
    for a in agac:
        bdf = a['bus']*256 + a['slot']*8 + a['function']
        for r in a['regions']:
            adr = r['address']
            if adr <= 0:
                continue
            bas = f"PCI_BAR {bdf} {r['bar']} 0x{adr:016x} {r['size']} "
            son = ' G/Ç' if r['type'] == 'io' else (' yüksek' if adr >= 2**32 else '') + ' eşlendi UC'
            assert sum(s.startswith(bas) and s.endswith(son) for s in satirlar) == 1, (bas, son)
        if a.get('qdev_id') == 'h' or (not a['bus'] and a['class_info']['class'] == 0x108):
            assert f'PCI_BAG {bdf} bağlı' in satirlar, [s for s in satirlar if 'BAG' in s]
    assert any(s.startswith('HDA_CODEC ') for s in satirlar)


def ahci(w):
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, sata_takili=False, qemu_ek=('-nic', 'none')) as (q, p, ser):
        c = Console(w, q, p, ser)
        a, = [a for a in q.call('query-pci')[0]['devices'] if a['class_info']['class'] == 0x106]
        bar, = [r['address'] for r in a['regions'] if r['bar'] == 5]
        def oku(ofs):
            s = q.call('human-monitor-command', {'command-line': f'xp /1wx {bar+ofs:#x}'})
            return int(s.rsplit(':', 1)[1], 16)
        pi = oku(12)
        bos = [i for i in range(32) if pi >> i & 1 and oku(296+128*i) & 15 in (0, 4)]
        assert bos and len(bos) == pi.bit_count(), (pi, bos)
        s = ser.read_bytes()
        assert b'ahci PxSSTS zaman asimi' not in s
        for no in bos:
            assert s.splitlines().count(f'AHCI port {no} bos'.encode()) == 1
        c.run('echo yasiyor', b'yasiyor\n')
        c.shutdown()


def red(w):
    from ag_arac_kahin import komut
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, sata_takili=False, qemu_ek=('-nic', 'none')) as (q, p, ser):
        c = Console(w, q, p, ser)
        a, = [a for a in q.call('query-pci')[0]['devices'] if a['class_info']['class'] == 0x108]
        s = ser.read_bytes().splitlines()
        assert f"NVMe BAR eslenmedi BDF {a['slot']*8+a['function']}".encode() in s
        assert s.count(b'AHCI port 0 bos') == 1
        assert [x for x in s if b'PxSSTS' in x] == [b'KABUK HATA ahci PxSSTS zaman asimi AHCI port 1']
        cikti = komut(c, 'diskler')
        assert b'/diskler/nvme' not in cikti
        c.expected += cikti
        c.shutdown()


def pencere_yok(kod):
    # Ölçülen BAR'ı düşür. İlk iki port için DET 4 ve kalıcı DET 1 uygula.
    once = 'ag_pci_pencere(bdf,0,0,8192)!=ham'
    assert kod.count(once) == 1
    kod = kod.replace(once, 'ag_pci_pencere(bdf,0,0,1073741824)!=ham')
    okuma = 'kem_mmio_oku32(ssts)&15'
    assert kod.count(okuma) == 2
    return kod.replace(okuma, 'deney_det(port,kem_mmio_oku32(ssts)&15)') + """
işlev deney_det(port: tam32,gercek: tam64) -> tam64 {
    eğer port==0 { ver 4; }
    eğer port==1 { ver 1; }
    ver gercek;
}
"""


def wav(w):
    from dalga29_ses_kahin import olc
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    yol = w / 'hda.wav'
    ek = ('-nic', 'none', '-audiodev', f'wav,id=s,path={yol},out.frequency=48000,out.channels=2,out.format=s16',
          '-device', 'intel-hda,id=h', '-device', 'hda-duplex,audiodev=s')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        from dalga12_kahin import wait_for
        wait_for(p, lambda: ser.exists() and b'KABUK_HAZIR' in ser.read_bytes(), seconds=50)
        h, = [a for a in q.call('query-pci')[0]['devices'] if a.get('qdev_id') == 'h']
        satir = [s for s in ser.read_text(encoding='utf-8', errors='replace').splitlines()
                 if s.startswith('HDA_ADIM ')]
        assert satir == [f"HDA_ADIM 1 BDF {h['slot']*8}", f"HDA_ADIM 2 BAR {h['regions'][0]['address']}",
                         'HDA_ADIM 3 CRST STATESTS 1', 'HDA_ADIM 4 CORB RIRB', 'HDA_ADIM 5 codec 0',
                         'HDA_ADIM 6 DMA durdu', 'HDA_ADIM 7 bagli'], satir
        c = Console(w, q, p, ser, acilis_cikti=''.join(s+'\n' for s in satir).encode())
        c.run('ses dene', b'HDA PCM OK\n')
        q.call('quit')
        assert p.wait(timeout=10) == 0
    olc(yol, 1000, (3000, 12000))


def akis(w):
    from ag_arac_kahin import komut
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    ek = ('-nic', 'none', '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h',
          '-device', 'hda-duplex,audiodev=s')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        for _ in range(2):
            cikti = komut(c, 'ses dene')
            assert cikti == b'HDA RUN zaman asimi SRST\n'*2 + b'HDA PCM OK\nKABUK_HAZIR\n', cikti
            c.expected += cikti
        c.shutdown()


def kodek(w):
    import re
    from ag_arac_kahin import komut
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    ek = ('-nic', 'none', '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h',
          '-device', 'hda-duplex,audiodev=s')
    with boot(w, usb[0], nvme, sata, qemu_ek=ek) as (q, p, ser):
        c = Console(w, q, p, ser)
        s = komut(c, 'ses rapor')
        print(s.decode(), flush=True)
        kim = int(re.search(rb'HDA_CODEC 0 (\d+) ', s)[1])
        assert f'HDA_ADRES 0 yanıt {kim:08x}\n'.encode() in s
        assert 'HDA_ADRES 2 yanıt yok\n'.encode() in s and b'HDA_CIKIS 3 2\n' in s
        c.expected += s
        c.run('ses dene', b'HDA PCM OK\n')
        c.shutdown()


def hdmi(kod):
    # Kodek 2 bağlantı bildirir, QEMU'da ise yalnız adres 0 bağlıdır.
    a = 'kem_mmio_oku16(h.bar+14)&32767;'
    assert kod.count(a) == 2
    return kod.replace(a, '(kem_mmio_oku16(h.bar+14)&32767)|4;')


def deney(kod):
    # Yalnız ilk RUN onayını geciktir. Sonraki SRST okumaları gerçek aygıttan.
    a = 'eğer (kem_fiz_oku8(sd)&2)==0 { ver doğru; }'
    assert kod.count(a) == 1
    return kod.replace(a, 'eğer (kem_fiz_oku8(sd)&2)==0 ve tur>=1000 { ver doğru; }')


if __name__ == '__main__':
    with calisma_dizini(prefix='g6-') as tmp:
        w = Path(tmp)
        kip = sys.argv[2] if len(sys.argv) > 2 else 'pci'
        kaynak = CEKIRDEK
        if kip == 'wav':
            # Intel HDA üzerinde G6 seri tanısını aç. PCI ve DMA gerçek QEMU.
            kaynak = w / CEKIRDEK.name
            kod = CEKIRDEK.read_text(encoding='utf-8')
            a = 'sol: mantıksal=kem_pci_oku32(bdf,0)==0x06c88086;'
            assert kod.count(a) == 2
            kaynak.write_text(kod.replace(a, 'sol: mantıksal=doğru;'), encoding='utf-8')
        if kip == 'red':
            kaynak = w / CEKIRDEK.name
            kaynak.write_text(pencere_yok(CEKIRDEK.read_text(encoding='utf-8')), encoding='utf-8')
        if kip in ('akis', 'kodek'):
            kaynak = w / CEKIRDEK.name
            kaynak.write_text((deney if kip == 'akis' else hdmi)(CEKIRDEK.read_text(encoding='utf-8')), encoding='utf-8')
        cekirdek_derle(w, sys.argv[1], kaynak)
        {'pci': pci, 'red': red, 'akis': akis, 'kodek': kodek, 'wav': wav, 'ahci': ahci, 'buyuk': buyuk, 'durum': durum}[kip](w)
        print('DALGA63', kip, 'OK', sys.argv[1])
