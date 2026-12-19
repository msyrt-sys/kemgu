"""Tek vCPU kabuk açılışı için bağımsız UEFI ve çerçeve hesabı."""
import re
import struct

SAYFA = 4096
UST = 2**32
# kd_gecici_kur, ag_l3_kur, ag_l5_kur, ag_parca_kur, ag_tcp_kur, sk_kur.
KABUK = {"ag_l3_alan": 7, "ag_l5": 3, "ag_parca_alan": 77, "ag_tcp_alan": 2060, "sk_alan": 208}
RAM = 8


def kullanilabilir(ham, adim, korunan):
    assert 40 <= adim <= 65536 and 0 < len(ham) <= 65536 and len(ham) % adim == 0
    uygun, yasak = set(), set()
    for i in range(0, len(ham), adim):
        tur, _, bas, _, n, bayrak = struct.unpack_from("<IIQQQQ", ham, i)
        assert bas % SAYFA == 0 and n > 0 and bas + n*SAYFA < 2**63
        sayfalar = range(max(256, bas//SAYFA), min(UST//SAYFA, bas//SAYFA + n))
        if tur in (3, 4, 7) and not bayrak & (1 << 63):
            uygun.update(sayfalar)
        else:
            yasak.update(sayfalar)
    for bas, son in korunan:
        assert 0 <= bas < son
        yasak.update(range(bas//SAYFA, min(UST, son+SAYFA-1)//SAYFA))
    return uygun - yasak


def tablo_sayfalari(c):
    # TABLO satırları tek başına kanıt sayılmaz. Sayfa, etkin CR3 altında erişilir olmalı.
    durum = c.q.call("human-monitor-command", {"command-line": "info registers"})
    kok = int(re.search(r"CR3=([a-fA-F0-9]+)", durum)[1], 16)
    maske = (1 << 52) - SAYFA
    kat = {kok & maske}
    gorulen = set()
    for _ in range(3):
        alt = set()
        for adres in kat:
            for (girdi,) in struct.iter_unpack("<Q", c.mem(adres, SAYFA)):
                if girdi & 1 and not girdi & 128:
                    alt.add(girdi & maske)
        gorulen.update(alt)
        kat = alt
    return gorulen


def esle(uygun, bitler, beklenen, bos):
    assert len(bitler) == (len(uygun)+7)//8
    dolu = {p for i, p in enumerate(sorted(uygun)) if bitler[i//8] & (1 << (i % 8))}
    assert dolu == beklenen, ("fazla", sorted(dolu-beklenen)[:8], "eksik", sorted(beklenen-dolu)[:8])
    assert bos == len(uygun)-len(beklenen), (bos, len(uygun), len(beklenen))


def sayfa_denetle(c, alanlar, nic, efi_sayfa, bitler, bos):
    seri = c.ser.read_bytes()
    bilgi = int(re.search(rb"BILGI_ADRES (\d+)", seri)[1])
    a = struct.unpack("<24Q", c.mem(bilgi, 192))
    assert a[:3] == (int.from_bytes(b"KEMUEFI1", "little"), 192, 1) and a[12] == 1
    assert (a[14], a[15]) == (min(x for x, _ in alanlar)*SAYFA, max(y for _, y in alanlar)*SAYFA)
    assert a[21] - a[20] == efi_sayfa*SAYFA
    assert 0 < a[10] <= a[16] and a[10] <= 65536
    korunan = [(a[14], a[15]), (bilgi, bilgi+SAYFA), (a[9], a[9]+a[16]),
               (a[13], a[13]+SAYFA), (a[20], a[21])]
    if a[3] or a[4]:
        korunan.append((a[3], a[3]+a[4]))
    uygun = kullanilabilir(c.mem(a[9], a[10]), a[11], korunan)
    toplam, = struct.unpack("<I", c.mem(c.sayi("uefi_surec_ayirici")+24, 4))
    assert toplam == len(uygun), (toplam, len(uygun))
    tahsis = [(ad, int(t), int(b)) for ad, t, b in re.findall(rb"TAHSIS (\w+) (\d+) (\d+)", seri)]
    sabit = [(b"AYNA", 16), (b"PANIK", 8), (b"DMA", 8207), (b"VIRTIO", 32)]
    assert [(ad, boy) for ad, _, boy in tahsis[:4]] == [(ad, n*SAYFA) for ad, n in sabit]
    tablolar = tablo_sayfalari(c)
    beklenen = set()

    def ayir(adres, n):
        assert adres % SAYFA == 0
        aralik = range(adres//SAYFA, adres//SAYFA+n)
        assert all(p in uygun and p not in beklenen for p in aralik), (adres, n)
        beklenen.update(aralik)

    for i, (ad, adres, boy) in enumerate(tahsis):
        if i >= 4:
            assert ad == b"TABLO" and boy == SAYFA and adres in tablolar
        ayir(adres, boy//SAYFA)
    acilis = len(beklenen)
    # /ram ilk uygun bitişik aralığa, ağ havuzlarından önce yerleşir.
    ram = next(p for p in sorted(uygun-beklenen)
               if all(i in uygun and i not in beklenen for i in range(p, p+RAM)))
    ayir(ram*SAYFA, RAM)
    for ad, n in KABUK.items():
        ayir(c.sayi(ad), n)
    assert len(nic) == 43 and nic <= uygun and not nic & beklenen
    beklenen.update(nic)
    esle(uygun, bitler, beklenen, bos)
    print(f"QMP sayfa dengesi: UEFI={len(uygun)} açılış={acilis} kabuk={RAM+sum(KABUK.values())} "
          f"NIC={len(nic)} boş={bos}", flush=True)
