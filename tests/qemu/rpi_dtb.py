"""Donanım yazılımı taşımayan, big-endian FDT v17 sınama ağaçları."""
import struct


def hucre(*deger):
    return struct.pack('>' + 'I' * len(deger), *deger)


def agac(kart=3, *, ceviri=True, bellek=0x3c000000, spin=0xd8, cok=False, kapali=False,
         ek=False, uyum=None, yaz=False, seri=None):
    dort = kart == 4
    taban = 0xfe000000 if dort else 0x3f000000
    yapi = bytearray()
    adlar = bytearray()

    def dize(s):
        return s.encode('ascii') + b'\0'

    def ekle(b):
        yapi.extend(b)
        yapi.extend(bytes(-len(yapi) % 4))

    def basla(ad):
        ekle(hucre(1) + dize(ad))

    def bitir():
        ekle(hucre(2))

    def oz(ad, deger):
        if isinstance(deger, str):
            deger = dize(deger)
        ekle(hucre(3, len(deger), len(adlar)) + deger)
        adlar.extend(dize(ad))

    def aygit(ad, tur, *reg):
        basla(ad)
        oz('compatible', tur)
        if reg:
            oz('reg', hucre(*reg))
        bitir()

    basla('')
    oz('compatible', uyum or f'raspberrypi,{kart}-model-b\0brcm,bcm{2711 if dort else 2837}')
    oz('#address-cells', hucre(2))
    oz('#size-cells', hucre(1))
    if yaz:
        oz('kemgu,qemu-sd-test', hucre(1))
    basla('memory@0')
    oz('device_type', 'memory')
    oz('reg', hucre(0, 0, bellek) + (hucre(1, 0, 8192) if ek else b""))
    bitir()
    if ek:
        aygit('memory@200000000', 'ram', 2, 0, 4096)
    basla('chosen')
    if seri:
        oz('kemgu,ek-uart', hucre(*seri))
    oz('stdout-path', '/soc/serial@7e201000:115200n8')
    bitir()
    basla('cpus')
    oz('#address-cells', hucre(1))
    oz('#size-cells', hucre(0))
    for i in range(4):
        basla(f'cpu@{i}')
        oz('device_type', 'cpu')
        oz('reg', hucre(i))
        oz('enable-method', 'spin-table')
        oz('cpu-release-addr', hucre(0, spin + 8*i))
        bitir()
    bitir()
    aygit('timer', 'arm,armv8-timer')
    if dort:
        aygit('ethernet@fd580000', 'brcm,bcm2711-genet-v5', 0, 0xfd580000, 0x10000)
        aygit('pcie@fd500000', 'brcm,bcm2711-pcie', 0, 0xfd500000, 0x9310)
    basla('soc')
    oz('#address-cells', hucre(1))
    oz('#size-cells', hucre(1))
    if ceviri:
        oz('ranges', hucre(0x7e000000, 0, taban, 0x1800000 if dort else 0x1000000,
                           0x40000000, 0, 0xff800000 if dort else 0x40000000, 0x800000))
    if cok:
        aygit('serial@7e201400', 'arm,pl011', 0x7e201400, 0x200)
    basla('serial@7e201000')
    oz('compatible', 'arm,pl011\0arm,primecell')
    oz('reg', hucre(0x7e201000, 0x200))
    if kapali:
        oz('status', 'disabled')
    bitir()
    aygit('aux@7e215040', 'brcm,bcm2835-aux-uart', 0x7e215040, 0x40)
    if dort:
        aygit('intc@40041000', 'arm,gic-400', 0x40041000, 0x1000, 0x40042000, 0x2000)
        aygit('mmc@7e340000', 'brcm,bcm2711-emmc2', 0x7e340000, 0x100)
    else:
        aygit('usb@7e980000', 'brcm,bcm2835-usb', 0x7e980000, 0x10000)
        aygit('local@40000000', 'brcm,bcm2836-l1-intc', 0x40000000, 0x100)
        aygit('intc@7e00b200', 'brcm,bcm2835-armctrl-ic', 0x7e00b200, 0x200)
        aygit('mmc@7e300000', 'brcm,bcm2835-sdhci', 0x7e300000, 0x100)
    bitir()
    bitir()
    ekle(hucre(9))
    return (hucre(0xd00dfeed, 56+len(yapi)+len(adlar), 56, 56+len(yapi), 40,
                  17, 16, 0, len(adlar), len(yapi)) + bytes(16) + yapi + adlar)
