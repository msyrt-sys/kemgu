"""PCI seçimi ile I219 yazmaç ve MDIO sözcüklerini Python'dan üretir."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory


def kaynak():
    cikti = [
        'kullan drivers::ag::i219::{ I219Yazac, i219_guc_cevrimi, i219_sifirlama_hazirligi,'
        ' i219_sifirla_sozcugu, i219_me_ulp_iste, i219_me_ulp_bitir, i219_mdic_emir, i219_mdic_emir_adr, i219_phy_adres, i219_sifirlama, i219_phy_us, i219_ulp_tur, i219_nvm_maske };',
        'kullan drivers::pci::surucu::{ pci_i219_deneysel, pci_i219_kusak, pci_surucu };',
        'kullan drivers::pci::donanim::{ pci_donanim_adi };',
        'işlev main() -> tam32 {',
    ]

    def denetle(esitlik, hata):
        cikti.append(f'    eğer değil ({esitlik}) {{ ver {hata}; }}')

    for aygit, deneysel in ((0x156f, True), (0x15b7, True), (0x0d4e, True), (0x0d4c, True),
                            (0x0d53, True), (0x0d54, False), (0x10d3, False)):
        kimlik = (aygit << 16) | 0x8086
        denetle(f'pci_i219_deneysel({kimlik})=={"doğru" if deneysel else "yanlış"}', 10)
        kusak = (1 if aygit in (0x156f, 0x15b7) else 2) if deneysel else 0
        denetle(f'pci_i219_kusak({kimlik})=={kusak}', 14)
        if aygit == 0x0d54:
            denetle(f'pci_surucu({kimlik},0x020000)==0', 15)
        if deneysel:
            denetle(f'pci_surucu({kimlik},0x020000)==2', 11)
            denetle(f'metin_esit(pci_donanim_adi({kimlik},0x020000),"Ethernet Intel I219-LM (deneysel)")', 12)
    # Linux e1000e aygıt tablosundaki kart numaraları: 12 pch_spt, 13 pch_cnp; 11 ve 14-17 bu hazırlığı görmez.
    for kusak, kimlikler in ((1, '1570 15b8 15b9 15d6 15d7 15d8 15e3 0d55'),
                             (2, '15bb 15bc 15bd 15be 15df 15e0 15e1 15e2 0d4d 0d4f'),
                             (0, '153a 15a3 15fb 15f9 15f4 0dc5 1a1c 10d3')):
        for aygit in kimlikler.split():
            kimlik = (int(aygit, 16) << 16) | 0x8086
            denetle(f'pci_i219_kusak({kimlik})=={kusak}', 16)
            denetle(f'pci_i219_deneysel({kimlik})==yanlış', 17)
            denetle(f'pci_i219_kusak({kimlik + 1})==0', 18)
    denetle(f'pci_i219_deneysel({(0x15b7 << 16) | 0x10ec})==yanlış', 13)

    cikti.append('    değişken xs: Dizi<I219Yazac> = i219_sifirlama_hazirligi();')
    durdur = [(0x00d8, 2**32 - 1), (0x0100, 0), (0x0400, 2**3)]
    denetle(f'dizi_boyut(xs)=={len(durdur)}', 20)
    for i, (ofset, deger) in enumerate(durdur):
        denetle(f'dizi_al(xs,{i}).ofset=={ofset} ve dizi_al(xs,{i}).deger=={deger}', 21)
    denetle('dizi_boyut(i219_sifirlama(0,0,64))==0', 22)
    for nesil, ulp_ms, phy_ms, nvm in ((1, 2500, 20, 0), (2, 5000, 50, 1 << 9)):
        denetle(f'i219_ulp_tur({nesil})=={ulp_ms//10} ve i219_phy_us({nesil})=={phy_ms*1000}', 23)
        denetle(f'i219_nvm_maske({nesil})=={nvm}', 24)
        for me in (0, 1):
            for izin in (0, 1):
                fw = (me << 15) | (izin << 6)
                phy = int(izin and (nesil == 1 or not me))
                plan = [(0, (phy << 31) | (1 << 26) | 8)]
                cikti.append(f'    xs=i219_sifirlama({nesil},{(1 << 31)+8},{fw});')
                denetle(f'dizi_boyut(xs)=={len(plan)}', 25)
                for i, (ofset, veri) in enumerate(plan):
                    denetle(f'dizi_al(xs,{i}).ofset=={ofset} ve dizi_al(xs,{i}).deger=={veri}', 26)
    ctrl_koru = 0xffffffff ^ (2**16 | 2**17)
    for ctrl in (0, 0x0400, 0x8003002a, 0xffffffff):
        cikti.append(f'    xs=i219_guc_cevrimi({ctrl});')
        denetle('dizi_boyut(xs)==2', 30)
        for i, deger in enumerate(((ctrl & ctrl_koru) + 2**16, ctrl & ctrl_koru)):
            denetle(f'dizi_al(xs,{i}).ofset==0 ve dizi_al(xs,{i}).deger=={deger}', 31)
        for izin in (False, True):
            hedef = (ctrl & 0x7fffffff) | 2**26 | (2**31 if izin else 0)
            denetle(f'i219_sifirla_sozcugu({ctrl},{2**15 + 64 * izin})=={hedef}', 32)
    for once in (0, 0x880, 0x1082, 0x12345678):
        denetle(f'i219_me_ulp_iste({once})=={(once & ~(2**11)) | 2**12}', 40)
        denetle(f'i219_me_ulp_bitir({once})=={once & ~(2**12)}', 41)
    for yaz, kayit, deger in ((True, 31, 779*32), (False, 16, 0), (True, 31, 0), (False, 2, 0)):
        op = 1 if yaz else 2
        sozcuk = int.from_bytes(bytes([op * 4, 32 + kayit]) + deger.to_bytes(2, 'big'), 'big')
        denetle(f'i219_mdic_emir({"doğru" if yaz else "yanlış"},{kayit},{deger})=={sozcuk}', 42)
        for adr in (1, 2, 31):
            sozcuk = (op << 26) | (adr << 21) | (kayit << 16) | deger
            denetle(f'i219_mdic_emir_adr({"doğru" if yaz else "yanlış"},{adr},{kayit},{deger})=={sozcuk}', 43)
    for sayfa in (0, 1, 767, 768, 779, 1023):
        denetle(f'i219_phy_adres({sayfa})=={1 if sayfa >= 768 else 2}', 44)
    cikti += ['    ver 0;', '}']
    return '\n'.join(cikti) + '\n'


if __name__ == '__main__':
    with TemporaryDirectory(prefix='i219-kahin-', dir='build') as w:
        yol = Path(w) / 'i219_kahin.kem'
        yol.write_text(kaynak(), encoding='utf-8')
        run(['bash', 'otomasyon/chatgpt/dogrula.sh', str(yol)], check=True)
