"""QEMU ICH9 üzerinde yalnız PCI kimlik ve sınıf okumalarını benzet."""
from pathlib import Path
import sys

from donanim.rapor_oku import ozet
from ag_iki_konuk import hazir
from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, Console, wait_for
from dalga43_surec import cekirdek_derle, CEKIRDEK
from dalga54_model import G6, tani_disk, denetle


def kos(kok, d):
    # Aynı çekirdek. QEMU ses yuvası 12 ise DSP, 13 ise uyum kipi.
    s = CEKIRDEK.read_text(encoding='utf-8')
    for ofs in (0, 8):
        eski = f'kem_pci_oku32(bdf,{ofs})'
        assert s.count(eski) >= 2
        s = s.replace(eski, f'd55_pci(bdf,{ofs})')
    kaynak = kok / CEKIRDEK.name
    kaynak.write_text(s + '''
işlev d55_pci(bdf: tam32,ofs: tam32) -> tam64 {
    eğer kem_pci_oku32(bdf,0)==0x293e8086 {
        eğer ofs==0 { ver 0x06c88086; }
        eğer bdf==96 { ver 0x04010000; }
    }
    ver kem_pci_oku32(bdf,ofs);
}
''', encoding='utf-8')
    cekirdek_derle(kok, d, kaynak)
    for slot, kip in [(12, 'DSP atlandı'), (13, 'HDA uyum')]:
        w = hazir(kok, str(slot))
        usb, nvme, sata = tani_disk(w)
        ek = ('-nic', 'none', '-smbios', f'type=1,manufacturer=HP,product={G6} PC',
              '-audiodev', 'none,id=s', '-device', f'ich9-intel-hda,id=ses,addr={slot:x}',
              '-device', 'hda-output,audiodev=s')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=ek, nvme_takili=False) as (q, p, ser):
            # Uyum kipinin seri tanısını aygıtın gerçek BDF ve BAR değerleriyle karşılaştır.
            wait_for(p, lambda: ser.exists() and b'KABUK_HAZIR' in ser.read_bytes(), seconds=50)
            aygit, = (a for bus in q.call('query-pci') for a in bus['devices'] if a.get('qdev_id') == 'ses')
            assert aygit['slot'] == slot and aygit['id']['device'] == 0x293e
            beklenen = b''
            if slot == 13:
                bar, = (r['address'] for r in aygit['regions'] if r['bar'] == 0)
                beklenen = (f'HDA_ADIM 1 BDF {slot*8}\nHDA_ADIM 2 BAR {bar}\n'
                            'HDA_ADIM 3 CRST STATESTS 1\nHDA_ADIM 4 CORB RIRB\n'
                            'HDA_ADIM 5 codec 0\nHDA_ADIM 6 DMA durdu\nHDA_ADIM 7 bagli\n').encode()
            c = Console(w, q, p, ser, acilis_cikti=beklenen)
            bagli = int.from_bytes(c.mem(c.symbols['ses_hda_pci'], 4), 'little')
            assert bagli == (0 if slot == 12 else slot * 8 + 1), (kip, bagli)
            c.shutdown()
        satirlar = denetle(usb, G6, ['I219-LM', 'NVMe'])
        assert ('RİSK Ses cAVS DSP atlandı' if slot == 12 else 'RİSK Ses HDA') in satirlar
        assert 'RİSK Ağ bağlı sürücü yok' in satirlar
        assert satirlar.count('SES cAVS ' + kip) == 1, [x for x in satirlar if 'SES' in x]
        # Kodek bilgisi seri konsola değil, canlı donanım raporuna yazılır.
        assert any(x.startswith('HDA_CODEC ') for x in satirlar) == (slot == 13)
        assert ('HDA_CIKIS 3 2' in satirlar) == (slot == 13)
        assert any('8086:06c8' in x.lower() for x in satirlar)
        print('DALGA55 cAVS OK', d, kip, flush=True)


def risk_denetle():
    def oku(s):
        return ozet({"DONANIM.TXT": s.encode()}, [])

    s = "RİSK Ses HDA\nRİSK USB xHCI\nRİSK Ağ I219-LM deneysel\nRİSK Ekran UEFI GOP\n"
    assert "Ağ — I219-LM deneysel" in oku(s)
    for bozuk in [s + s, s.split("RİSK Ekran")[0], s.replace("HDA", "HDA\t")]:
        assert "Risk özeti eksik" in oku(bozuk) and "Ağ —" not in oku(bozuk)
    assert "Risk özeti" not in oku("")


if __name__ == '__main__':
    risk_denetle()
    with calisma_dizini(prefix='c55-') as tmp:
        kos(Path(tmp), sys.argv[1])
