"""İki derleyicinin çıplak keşif kodunu aynı FDT baytlarıyla çağırır."""
import ctypes as c
from pathlib import Path
import subprocess
from rpi_dtb import agac, hucre
from rpi_seri import seri_sahte, seri_dene


def kutuphane(w, derleyici):
    kaynak = w / 'kesif.kem'
    kaynak.write_text('çıplak işlev kdtb_adres() -> tam64 { ver 0; }\n' +
                      '\n'.join(Path(p).read_text(encoding='utf-8') for p in
                                ['runtime/kem_dtb.kem', 'runtime/mimari/arm64/rpi/kesif.kem']) + '\n' + gic_sahte() + seri_sahte(),
                      encoding='utf-8')
    ir = w / 'kesif.ll'
    ham = w/'kesif_ham.ll'
    with ham.open('wb') as f:
        subprocess.run([derleyici, '--llvm', kaynak], stdout=f, check=True)
    with ir.open('wb') as f:
        subprocess.run(['awk', '-f', 'test/strip_defined_declares.awk', ham], stdout=f, check=True)
    so = w / 'kesif.so'
    subprocess.run(['clang', '-fPIC', '-shared', '-Wno-override-module', ir,
                    'runtime/kdl_runtime.c', '-o', so], check=True)
    return c.CDLL(str(so))


def dene(w, derleyici):
    k = kutuphane(w, derleyici)
    for ad in ('rpi_konsol', 'rpi_aygit', 'rpi_stdout', 'rpi_sd', 'rpi_bellek', 'kdtb_ram_boyutu',
               'kdtb_uart_tabani', 'kdtb_uyumlu_ara', 'kdtb_gic_dist', 'kdtb_gic_cpu'):
        getattr(k, ad).restype = c.c_int64
    k.rpi_alan.argtypes = [c.c_void_p]
    alan = c.create_string_buffer(256)
    k.rpi_alan(alan)
    platform(k)
    seri_dene(k)
    iz = (c.c_int64 * 10)()
    assert not k.gic_dene(agac(3), iz) and not any(iz)
    assert k.gic_dene(agac(4), iz) == 1
    assert list(iz) == [0xff841000, 1, 0xff842004, 255, 0xff842000, 1, 0xff841100, 1 << 27, 0, 0]
    assert k.rpi_yuva(agac(), b'cpu@2', 2) == 0xe8
    assert not k.rpi_yuva(agac(spin=0x80000), b'cpu@2', 2)
    for kart, taban in [(3, 0x3f000000), (4, 0xfe000000)]:
        d = agac(kart, ek=True)
        assert k.rpi_gecerli(d, len(d)) == 1
        assert k.rpi_gecerli(d, len(d)-1) == 0
        for bozuk in (bytes(len(d)), d[:8]+hucre(len(d))+d[12:],
                      d.replace(b'arm,pl011\0arm,primecell\0', b'arm,pl011\0arm,primecell!'),
                      d[:16]+hucre(41)+d[20:], d[:48]+hucre(0,1)+d[56:],
                      d[:56]+hucre(2)+d[60:]):
            assert not k.rpi_gecerli(bozuk, len(bozuk))
        b = (c.c_int64 * 6)()
        assert k.rpi_bellek(d, b, 2) == -1
        assert k.rpi_bellek(d, b, 3) == 3
        assert list(b) == [0, 0x3c000000, 1 << 32, 8192, 2 << 32, 4096]
        assert k.kdtb_ram_boyutu(d) == b[1]
        assert c.string_at(k.rpi_stdout(d)) == b'/soc/serial@7e201000:115200n8'
        assert k.kdtb_uart_tabani(d) == taban + 0x201000
        assert k.rpi_konsol(agac(kart, cok=True)) == taban + 0x201000
        assert not k.rpi_konsol(agac(kart, kapali=True))
        assert k.rpi_aygit(d, b'brcm,bcm2835-aux-uart') == taban + 0x215040
        assert k.kdtb_uyumlu_ara(d, b'arm,armv8-timer')
        assert k.rpi_sd(d) == taban + (0x340000 if kart == 4 else 0x300000)
        if kart == 3:
            assert k.rpi_aygit(d, b'brcm,bcm2836-l1-intc') == 0x40000000
            assert k.rpi_aygit(d, b'brcm,bcm2835-armctrl-ic') == taban+0xb200
        else:
            assert k.rpi_aygit(d, b'brcm,bcm2711-pcie') == 0xfd500000
            assert k.rpi_aygit(d, b'brcm,bcm2711-genet-v5') == 0xfd580000
            assert k.kdtb_gic_dist(d) == 0xff841000 and k.kdtb_gic_cpu(d) == 0xff842000
    print(derleyici, 'Pi FDT OK')


def platform(k):
    k.rpi_platform_satiri.restype = c.c_char_p
    for ad in ('raspberrypi,3-model-b-plus', 'raspberrypi,model-zero-2-w'):
        d = agac(uyum=ad)
        assert k.rpi_platform(d, len(d)) == 3
    for d, kod, ad in [(agac(3), 3, b'Pi 3'), (agac(4), 4, b'Pi 4'),
                       (agac(8), 0, b'bilinmeyen kart'), (None, -2, b'DTB yok'),
                       (bytes(64), -1, b'DTB bozuk'),
                       (agac(8, uyum='bilinmiyor\0linux,dummy-virt'), 1, b'virt')]:
        assert k.rpi_platform(d, len(d or b'')) == kod
        assert k.rpi_platform_satiri(kod) == b'PLATFORM ' + ad

def gic_sahte():
    # C ve self-host aynı üretim işlevlerini çağırır. Yalnız veri yolu kayıt tutar.
    s = Path('runtime/mimari/arm64/kem_gic_hw.kem').read_text(encoding='utf-8')
    kod = s[:s.index('çıplak işlev kgic_yaz32(')]
    for ad in ('kgic_ppi_ac', 'kgic_v2_yerel_kur'):
        bas = s.index('çıplak işlev '+ad+'(')
        kod += s[bas:s.index('\n}', bas)+2]+'\n'
    return kod + """
küresel değişken iz: tam64 = 0;
çıplak işlev kgic_yaz32(a: tam64, b: tam32) {
    kdtb_y64(iz,a);
    kdtb_y64(iz+8,b olarak tam64);
    iz = iz+16;
}
çıplak işlev gic_dene(d: tam64, alan: tam64) -> tam32 {
    iz = alan;
    eğer pi_gic_kur(d) { ver 1; }
    ver 0;
}
""" + Path('runtime/mimari/arm64/rpi/gic.kem').read_text(encoding='utf-8')
