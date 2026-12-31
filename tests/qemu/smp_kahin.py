"""OVMF SMP kapılarında MADT'yi, QEMU CPU kimliklerini ve fiziksel belleği okur."""

import argparse
import os
import re
import shutil
import struct
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

from bekle import BeklemeAsimi, bekle, qmp_baglan, seri_oku, konuk_izle, tik_bekle
from cpu_cekisme import yuk_taramasi
from dalga12_imaj import images
from dalga12_kahin import Console, Qmp, boot


@contextmanager
def acilis(w, imaj, adet, topoloji=None):
    w.mkdir(parents=True, exist_ok=True)
    qmp = w / "qmp.sock"
    seri = w / "seri.log"
    for dosya in (qmp, seri):
        dosya.unlink(missing_ok=True)
    firmware = Path("/usr/share/OVMF")
    degisken = w / "vars.fd"
    shutil.copyfile(firmware / "OVMF_VARS_4M.fd", degisken)
    komut = [
        "qemu-system-x86_64",
        "-M",
        "q35",
        "-accel",
        "tcg,thread=multi",
        "-smp",
        topoloji or str(adet),
        "-m",
        "256M",
        "-display",
        "none",
        "-no-reboot",
        "-nic",
        "none",
        "-drive",
        f"if=pflash,format=raw,readonly=on,file={firmware}/OVMF_CODE_4M.fd",
        "-drive",
        f"if=pflash,format=raw,file={degisken}",
        "-drive",
        f"if=none,id=esp,format=raw,snapshot=on,file={imaj}",
        "-device",
        "nvme,drive=esp,serial=kemgu-smp,bootindex=1",
        "-device",
        "isa-debug-exit,iobase=0xf4,iosize=0x04",
        "-serial",
        f"file:{seri}",
        "-qmp",
        f"unix:{qmp},server=on,wait=off",
    ]
    with (w / "qemu.log").open("w", encoding="utf-8") as gunluk:
        p = subprocess.Popen(komut, stdout=gunluk, stderr=subprocess.STDOUT)
        try:
            with (
                qmp_baglan(qmp, p, sure=20) as sock,
                sock.makefile("wb", buffering=0) as yaz,
                sock.makefile("rb") as oku,
            ):
                q = Qmp(yaz, oku)
                konuk_izle(p, q.call, seri)
                yield q, p, seri
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()


def cpu_listesi(q, adet):
    cpular = sorted(q.call("query-cpus-fast"), key=lambda c: c["cpu-index"])
    assert [c["cpu-index"] for c in cpular] == list(range(adet)), cpular
    tid = [c["thread-id"] for c in cpular]
    assert len(set(tid)) == adet and min(tid) > 0, tid
    ids = [q.call("qom-get", {"path": c["qom-path"], "property": "apic-id"}) for c in cpular]
    assert len(set(ids)) == adet, ids
    return ids, tid


def bellek(q, dizin, adres, boy):
    dosya = (dizin / "bellek.bin").resolve()
    q.call("pmemsave", {"val": adres, "size": boy, "filename": str(dosya)})
    veri = dosya.read_bytes()
    assert len(veri) == boy, (adres, boy, len(veri))
    return veri


def semboller(elf):
    tablo = subprocess.check_output(["nm", "-n", str(elf)], text=True)
    return {t[2]: int(t[0], 16) for s in tablo.splitlines() if len(t := s.split()) == 3}


def sayac(q, dizin, adres, boy=8):
    return int.from_bytes(bellek(q, dizin, adres, boy), "little")


def arm_sabit(ad):
    """Çekirdek düzeni kaynaktan okunur: elle yazılan yuva boyu değişince sayaçlar sessizce 0 okuyordu."""
    metin = "".join((Path("runtime/mimari/arm64") / f).read_text(encoding="utf-8")
                    for f in ("kem_surec_hw.kem", "kem_fd_hw.kem", "kem_vfs_hw.kem"))
    deger, = re.findall(rf"^sabit {ad}: tam64 ?= ?(-?\d+);", metin, re.M)
    return int(deger)


def arm_fdler(q, w, r):
    """Süreç kaydının PID'i ve açık 3..15 tanıtıcılarının türleri."""
    adim = arm_sabit("AFD_YUVA")
    tablo = bellek(q, w, r + arm_sabit("KAP_BOY"), 8 + 16 * adim)
    alan = [struct.unpack_from("<Qq", tablo, 16 + fd * adim) for fd in range(3, 16)]
    assert all(acik in (0, 1) for acik, _ in alan), alan
    return int.from_bytes(tablo[:8], "little"), [tur for acik, tur in alan if acik]


def arm_soket_bos(q, w, sim, surec=None):
    """Biten sürecin soketi hemen sahipsiz kalır, kaydı FIN ve TIME_WAIT (4 sn) bitince kalkar. Kalan kayıt sızıntıdır."""
    adres, adim, sahip = sayac(q, w, sim["sk_alan"]), arm_sabit("SK_ADIM"), arm_sabit("AV_FD")
    assert adres

    def dolu():
        t = bellek(q, w, adres, 32 * adim)
        return [i for i in range(32) if any(t[i*adim:i*adim+8])], [i for i in range(32) if any(t[i*adim:i*adim+8]) and any(t[i*adim+sahip:i*adim+sahip+8])]

    kalan, sahipli = dolu()
    assert not sahipli, ("sahibi biten süreç olan soket", sahipli)
    if kalan:
        bekle("Soket kayıtlarının iadesi", dolu, lambda x: not x[0], sure=12, aralik=.1, surec=surec)


def madt_kimlikleri(q, w, seri):
    es = re.search(rb"^ACPI_TABLO APIC (\d+) (\d+)$", seri, re.MULTILINE)
    assert es, seri[-800:]
    ham = bellek(q, w, int(es[1]), int(es[2]))
    assert ham[:4] == b"APIC" and len(ham) >= 44 and sum(ham) % 256 == 0
    assert int.from_bytes(ham[4:8], "little") == len(ham)
    kimlikler = {}
    i = 44
    while i < len(ham):
        tur, boy = struct.unpack_from("BB", ham, i)
        assert 2 <= boy <= len(ham) - i, (i, boy)
        if tur == 0:
            assert boy >= 8
            id_, bayrak = struct.unpack_from("<BI", ham, i + 3)
            assert id_ not in kimlikler
            kimlikler[id_] = bayrak
        i += boy
    return kimlikler


def kesif(q, p, seri, w, sim, adet):
    ids, tid = cpu_listesi(q, adet)
    veri = bekle(
        "SMP keşif sonucu",
        lambda: seri_oku(seri),
        lambda s: b"APIC_HAZIR\n" in s or b"AP cevrimici zaman asimi" in s or b"AP yigin siniri" in s,
        sure=45,
        surec=p,
    )
    assert b"APIC_HAZIR\n" in veri, veri[-1200:]
    madt = madt_kimlikleri(q, w, veri)
    etkin = {id_ for id_, bayrak in madt.items() if bayrak & 3}
    satirlar = [
        (int(i), int(id_), int(bsp))
        for i, id_, bsp in re.findall(rb"^SMP_CPU (\d+) (\d+) (\d+)$", veri, re.MULTILINE)
    ]
    if adet == 1:
        # Tek BSP için firmware çekirdeği mevcut APIC satırını ve sabit kayıt yuvasını kullanır.
        lapic = re.search(rb"^APIC_LAPIC \d+ (\d+) \d+$", veri, re.MULTILINE)
        assert lapic and not satirlar
        satirlar = [(0, int(lapic[1]), int(lapic[1]))]
    assert [i for i, _, _ in satirlar] == list(range(adet)), satirlar
    gercek = [id_ for _, id_, _ in satirlar]
    assert gercek[0] == ids[0] and {bsp for _, _, bsp in satirlar} == {ids[0]}
    assert set(ids) == set(gercek) == etkin, (ids, gercek, madt)
    assert sayac(q, w, sim["smp_cekirdek_sayisi"], 4) == adet
    adr = sayac(q, w, sim["smp_kimlik_sayfasi"])
    assert adr > 0 and (adet == 1 or adr % 4096 == 0)
    assert list(struct.unpack(f"<{adet}Q", bellek(q, w, adr, 8 * adet))) == gercek
    print(f"SMP keşif {adet}: APIC={gercek}, MADT={madt}, TCG thread-id={tid}", flush=True)


def yazmac(durum, ad):
    m = re.search(rf"\b{ad}\s*=\s*([a-fA-F0-9]+)", durum)
    assert m, (ad, durum)
    return int(m[1], 16)


def ap_baslatma(q, seri, w, sim, adet):
    veri = seri_oku(seri)
    es = re.search(rb"^SMP_SAYFA (\d+) (\d+) (\d+)$", veri, re.MULTILINE)
    assert es, veri[-800:]
    alcak, bilgi, cr3 = map(int, es.groups())
    assert 4096 <= alcak <= 1048576 - 8192 and alcak % 4096 == 0
    alan = struct.unpack("<24Q", bellek(q, w, bilgi, 192))
    harita = bellek(q, w, alan[9], alan[10])
    tanimlar = [struct.unpack_from("<IIQQQQ", harita, i) for i in range(0, len(harita), alan[11])]
    assert any(t == 7 and bas <= alcak and alcak + 8192 <= bas + n * 4096 for t, _, bas, _, n, _ in tanimlar)
    assert sayac(q, w, sim["smp_cevrimici"], 4) == adet
    kayit = sayac(q, w, sim["smp_ap_kayitlari"])
    ids, _ = cpu_listesi(q, adet)
    yiginlar = []
    zamanlar = {}
    for no, id_, us in re.findall(rb"^SMP_AP (\d+) (\d+) (\d+)$", veri, re.MULTILINE):
        no, id_, us = int(no), int(id_), int(us)
        assert no not in zamanlar and ids[no] == id_ and us > 0
        zamanlar[no] = us
    assert set(zamanlar) == set(range(1, adet))
    for no, id_ in enumerate(ids):
        durum = q.call("human-monitor-command", {"command-line": "info registers", "cpu-index": no})
        assert yazmac(durum, "CR0") & 0x80000001 == 0x80000001 and yazmac(durum, "EFER") & 0x400, (no, durum)
        assert yazmac(durum, "CR3") == cr3 and "CS64" in durum, (no, durum)
        if no == 0:
            bsp_rsp = yazmac(durum, "RSP")
            continue
        onay, alt, ust, rsp, ap_cr3, ap_id = struct.unpack("<6Q", bellek(q, w, kayit + no * 64, 48))
        assert onay == 1 and ap_id == id_ and ap_cr3 == cr3
        assert (
            alt % 4096 == 0 and ust - alt == 16384 and alt <= rsp < ust and alt <= yazmac(durum, "RSP") < ust
        )
        assert not alt <= bsp_rsp < ust
        assert ust <= sim["__stack_top"] - 524288 or alt >= sim["__stack_top"]
        assert all(ust <= a or b <= alt for a, b in yiginlar)
        yiginlar.append((alt, ust))
    print(
        f"SMP AP {adet}: sayfa={alcak:#x}, CR3={cr3:#x}, uzun kip={adet}, "
        f"ayrı AP yığını={len(yiginlar)}, başlatma us={list(zamanlar.values())}",
        flush=True,
    )


def tablo_taban(durum, ad, secici=False):
    sec = r"[0-9a-fA-F]+\s+" if secici else ""
    es = re.search(rf"^{ad}\s*=\s*{sec}([0-9a-fA-F]+)", durum, re.MULTILINE)
    assert es, (ad, durum)
    return int(es[1], 16)


def tik_kayitlari(q, w, sim, adet):
    ids, _ = cpu_listesi(q, adet)
    kayit = sayac(q, w, sim["smp_ap_kayitlari"])
    adresler = []
    gdtler, tssler, araliklar = set(), set(), []
    for no, id_ in enumerate(ids):
        durum = q.call(
            "human-monitor-command", {"command-line": "info registers", "cpu-index": no}
        )
        gs = tablo_taban(durum, "GS", True)
        adr = sayac(q, w, kayit + no * 64 + 48) if adet > 1 else sim["kdl_cekirdek_bsp"]
        assert gs == adr and adr not in adresler, (no, gs, adr, adresler)
        adresler.append(adr)
        n, kimlik, _, _, alt, ust, tss, gdt, *kalan = struct.unpack(
            "<12Q", bellek(q, w, adr, 96)
        )
        istler, cr3 = kalan[:3], kalan[3]
        assert (n, kimlik, cr3) == (no, id_, yazmac(durum, "CR3"))
        assert tablo_taban(durum, "IDT") == sim["kdl_idt"]
        assert tablo_taban(durum, "GDT") == gdt and gdt not in gdtler
        assert tablo_taban(durum, "TR", True) == tss and tss not in tssler
        assert tablo_taban(durum, "TR") == 0x28
        gdtler.add(gdt)
        tssler.add(tss)
        tanim, yuksek = struct.unpack("<QQ", bellek(q, w, gdt + 40, 16))
        gercek = (tanim >> 16 & 0xFFFFFF) | (tanim >> 32 & 0xFF000000) | (yuksek << 32)
        assert gercek == tss and tanim & 0xFFFF == 103
        assert (tanim >> 40 & 0x8F) == 0x8B
        ham = bellek(q, w, tss, 104)
        assert struct.unpack_from("<3Q", ham, 36) == tuple(istler)
        assert struct.unpack_from("<H", ham, 102)[0] == 104
        if no:
            assert struct.unpack_from("<Q", ham, 4)[0] == ust
        for ilk, son in [(alt, ust)] + [(son - 16384, son) for son in istler]:
            assert ilk < son and all(son <= a or b <= ilk for a, b in araliklar), (
                no,
                ilk,
                son,
                araliklar,
            )
            araliklar.append((ilk, son))
        for son in istler:
            assert sayac(q, w, son - 16384) == 0x4B454D4755495354
    return adresler


def tik(q, p, seri, w, sim, adet):
    bekle(
        "UEFI ana döngüsü",
        lambda: seri_oku(seri),
        lambda s: b"UEFI_HAZIR\n" in s,
        sure=30,
        surec=p,
    )
    adr = tik_kayitlari(q, w, sim, adet)

    def ornek():
        # Saat ve CPU'lar dururken bütün çekirdekler aynı anda örneklenir.
        q.call("stop")
        try:
            return [sayac(q, w, a + 16) for a in adr]
        finally:
            q.call("cont")

    ilk = ornek()
    son = ilk

    def bsp_tiki():
        # Diğer çekirdeklerin farklarını aynı durdurma anından hesapla.
        nonlocal son
        son = ornek()
        return son[0]

    tik_bekle(bsp_tiki, 150, ilk=ilk[0], ad="BSP'de 150 LAPIC tıkı",
              sure=15, aralik=0.1, surec=p)
    fark = [b - a for a, b in zip(ilk, son)]
    assert all(abs(x - fark[0]) * 5 <= fark[0] for x in fark), (
        "çekirdek tık farkları",
        fark,
    )
    print(
        f"SMP tık {adet}: GS={list(map(hex, adr))}, tık farkları={fark}, oran={[round(n / fark[0], 3) for n in fark]}",
        flush=True,
    )


def kilit(q, p, seri, w, sim, adet, tekrar, sure):
    bas = time.monotonic()
    son_toplam, son_ilerleme = -1, bas

    def durum():
        nonlocal son_toplam, son_ilerleme
        seri_sonu = seri_oku(seri)[-800:]
        adr = sayac(q, w, sim["smp_kilit_alan"])
        if not adr:
            return seri_sonu, None
        h = bellek(q, w, adr, 160)
        bilet = struct.unpack_from("<II", h)
        durum = struct.unpack_from("<4Q", h, 128)
        if durum[2] and not durum[3]:
            if durum[0] != son_toplam:
                son_toplam, son_ilerleme = durum[0], time.monotonic()
            elif time.monotonic() - son_ilerleme > 35:
                raise AssertionError(("35 sn boyunca kilit sayacı ilerlemedi", bilet, durum))
        return seri_sonu, (bilet, durum)

    try:
        veri, _ = bekle("bütün çekirdeklerin bilet stresi", durum,
                        lambda v: kilit_ozeti(v[0]) or b"KILIT TERS SIRA" in v[0] or b"\nPANIK " in v[0] or b"\nISTISNA tip=" in v[0],
                        sure=sure, aralik=.5, surec=p,
                        # Bilet dağıtımı tek başına kritik bölümün bittiğini göstermez.
                        ilerleme=lambda v: v[1][1][0] if v[1] else -1)
    except BeklemeAsimi as hata:
        if not yuk_taramasi() or hata.kod is not None:
            raise
        q.call("stop")
        adr = sayac(q, w, sim["smp_kilit_alan"])
        assert adr and time.monotonic() - son_ilerleme <= 35
        assert not smp_hata(seri)
        ham = bellek(q, w, adr, 256 + adet * 64)
        kilit_kismi_dogrula(ham, adet, tekrar)
        print("YUK_ILERLEME sure-siniri", flush=True)
        return
    ozet = kilit_ozeti(veri)
    assert ozet, veri[-800:]
    adr, n, toplam = ozet
    assert sayac(q, w, sim["smp_kilit_alan"]) == adr
    ham = bellek(q, w, adr, 256 + adet * 64)
    sonraki, sunulan = struct.unpack_from("<II", ham)
    biten = [struct.unpack_from("<3Q", ham, 256 + i * 64) for i in range(adet)]
    gercek = struct.unpack_from("<Q", ham, 128)[0]
    assert n == adet and toplam == gercek == adet * tekrar, (n, toplam, gercek, adet, tekrar)
    assert biten == [(1, tekrar, 8192)] * adet, biten
    assert sonraki == sunulan == toplam + 3 and struct.unpack_from("<Q", ham, 16)[0] == 0
    kayit = sayac(q, w, sim["smp_ap_kayitlari"])
    beklemeler = [sayac(q, w, sayac(q, w, kayit + 64*i + 48) + 120) for i in range(adet)]
    assert sum(beklemeler) > 0, beklemeler
    print(f"SMP kilit {adet}: toplam={gercek}, bilet={sunulan}, çekirdek başı bekleme={beklemeler}, "
          f"host süre={time.monotonic()-bas:.3f} sn", flush=True)
    if yuk_taramasi():
        print("YUK_ILERLEME tamam", flush=True)


def kilit_ozeti(veri):
    # `$` tamponun sonunda da eşleşir. Satır sonu gelmeden sayılar yarım olabilir.
    es = re.search(rb"^SMP_KILIT ([a-fA-F0-9]+) ([a-fA-F0-9]+) ([a-fA-F0-9]+)\n", veri, re.MULTILINE)
    return es and tuple(int(x, 16) for x in es.groups())


def ipi_ozeti(veri):
    ozet = re.findall(rb"^SMP_IPI ([0-9a-fA-F]+) ([0-9a-fA-F]+)\n", veri, re.MULTILINE)
    return [tuple(int(x, 16) for x in es) for es in ozet]


def kilit_kismi_dogrula(ham, adet, tekrar):
    sonraki, sunulan, _, sahip = struct.unpack_from("<IIQQ", ham)
    toplam, deneme, basladi, bitti = struct.unpack_from("<4Q", ham, 128)
    assert (deneme, basladi, bitti) == (1, 1, 0) and 0 < toplam < adet * tekrar
    # Ön sınamalar üç bilet tüketir. Duran görüntüde mevcut sahip henüz
    # bırakmadıysa sayacı sunulan biletten bir iş ileride olabilir.
    assert sunulan in (toplam + 2, toplam + 3), ("bilet/sayaç", sunulan, toplam)
    assert 0 <= sonraki - sunulan <= adet and 0 <= sahip <= adet
    yerel_biten = 0
    for i in range(adet):
        hazir, biten, ortak = struct.unpack_from("<3Q", ham, 256 + i * 64)
        assert hazir == 1 and biten in (0, tekrar) and ortak in (0, 8192)
        assert not biten or ortak == 8192
        yerel_biten += biten
    assert yerel_biten <= toplam
    print(f"SMP kilit örneği {adet}: sayaç={toplam}, bilet={sunulan}/{sonraki}", flush=True)


def ipi(q, p, seri, w, sim, adet):
    def durum():
        adres = sayac(q, w, sim["smp_ipi_olcum"])
        if not adres:
            return None
        h = bellek(q, w, adres, 128)
        n, sira, bitti, tsc_ms = struct.unpack_from("<4Q", h)
        hatalar = struct.unpack_from(f"<{adet}q", h, 64)
        assert not any(hatalar), ("IPI teslim", sira, hatalar)
        return adres, n, sira, bitti, tsc_ms

    adres, n, sira, bitti, tsc_ms = bekle(
        "her gönderici ve hedefin bin onayı", durum, lambda a: a and a[3] == 1,
        sure=60, aralik=.05, surec=p)
    assert n == sira == adet and bitti == 1 and tsc_ms > 0
    ozet = bekle("IPI seri özeti", lambda: ipi_ozeti(seri_oku(seri)), sure=3, surec=p)
    assert ozet == [(adres, n)]
    kayit = sayac(q, w, sim["smp_ap_kayitlari"])
    for hedef in range(n):
        kutu = sayac(q, w, kayit + hedef * 64 + 56)
        assert kutu == kayit + n * 64 + hedef * 128
        hucre = struct.unpack("<9Q", bellek(q, w, kutu, 72))
        adet_beklenen = n*1000+1+int(hedef == 1)+int(hedef != 0)
        assert hucre[0] == 0 and hucre[1] == hucre[6] == adet_beklenen, (hedef, hucre)
        if hedef == 1:
            hedef_veri = sayac(q, w, kayit + 64 + 48)
            assert 0 < sayac(q, w, adres + 32) <= sayac(q, w, hedef_veri + 16)
        assert hucre[7:9] == (1, int(hedef != 0)), (hedef, hucre)
        if hedef:
            def durus(cpu=hedef):
                return q.call("human-monitor-command", {"command-line": "info registers", "cpu-index": cpu})
            r = bekle("durdur IPI ardından CLI/HLT", durus, lambda r: "HLT=1" in r, sure=3, surec=p)
            assert not yazmac(r, "RFL") & 512 and hucre[3] == 82
    olcum = bellek(q, w, adres + 256, n*n*16000)
    sureler = []
    for gonderen in range(n):
        for hedef in range(n):
            for i in range(1000):
                sonuc, cevrim = struct.unpack_from("<2Q", olcum, ((gonderen*n+hedef)*1000+i)*16)
                assert sonuc == ((hedef+1)<<48 | gonderen<<32 | i+1), (gonderen, hedef, i, sonuc)
                assert cevrim > 0
                sureler.append(cevrim)
    sureler.sort()
    def yuzdelik(yuzde):
        return sureler[(len(sureler)*yuzde+99)//100-1]*1000/tsc_ms
    print(f"IPI {n} vCPU: {len(sureler)} çağrı, {n*n} sıralı çift, kayıp 0, "
          f"gidiş-dönüş medyan={yuzdelik(50):.3f} µs, p99={yuzdelik(99):.3f} µs, "
          f"TSC/ms={tsc_ms}", flush=True)


def cerceve_haritasi(q, w, sim):
    from surec_kahin import fiziksel_cerceve_haritasi
    return fiziksel_cerceve_haritasi(lambda a, boy: bellek(q, w, a, boy),
                                     sayac(q, w, sim["uefi_surec_ayirici"]))


def smp_hata(seri):
    return re.search(rb"^\s*(?:PANIK |ISTISNA tip=|KILIT TERS SIRA)", seri_oku(seri), re.M)


def bellek_izi_dogrula(iz, n, *, tamam=True):
    sahipler, sayaclar, zirve = {}, [0] * n, 0
    for (veri,) in struct.iter_unpack("<Q", iz):
        sayfa, no = veri >> 8, (veri >> 1) & 127
        assert 0 < sayfa < 65536 and no < n
        if veri & 1:
            assert sayfa not in sahipler, ("iki canlı sahip", sayfa, no)
            sahipler[sayfa] = no
            zirve = max(zirve, len(sahipler))
        else:
            assert sahipler.pop(sayfa, None) == no, ("iade eden sahip", sayfa, no)
            sayaclar[no] += 1
    if tamam:
        assert not sahipler and sayaclar == [10000] * n and zirve == n
    else:
        assert 0 < sum(sayaclar) and max(sayaclar) <= 10000 and zirve == n
    return sayaclar, zirve


def bellek_stresi(q, p, seri, w, sim, n):
    adr = bekle("sahiplik deneyinin fiziksel adresi", lambda: sayac(q, w, sim["smp_bellek_olcum"]),
                sure=20, surec=p)
    once, ilk = cerceve_haritasi(q, w, sim)
    assert sayac(q, w, adr+8) == ilk
    q.call("human-monitor-command", {"command-line": "o /b 0x3ff 0xa1"})
    son_olay, son_ilerleme = 0, time.monotonic()
    bas = son_ilerleme

    def durum():
        nonlocal son_olay, son_ilerleme
        ham = bellek(q, w, adr, 128+64*n)
        durumlar = [struct.unpack_from("<q", ham, 128+j*64)[0] for j in range(n)]
        assert min(durumlar) >= 0, ("çerçeve/heap sahipliği", durumlar)
        # Yalnız sahiplik izinde ayrılmış yeni kayıt ilerlemedir.
        # LAPIC tıkı kilitte takılmış bir çekirdekte de sürebilir.
        olay = struct.unpack_from("<Q", ham)[0]
        assert son_olay <= olay <= n*20000, (son_olay, olay)
        if olay > son_olay:
            son_olay, son_ilerleme = olay, time.monotonic()
        assert time.monotonic() - son_ilerleme <= 35, ("SMP bellek durdu", olay, durumlar)
        return ham

    ham = bekle("çekirdek başına on bin çerçeve", durum,
                lambda h: struct.unpack_from("<Q", h, 32)[0],
                ilerleme=lambda h: struct.unpack_from("<Q", h)[0],
                sure=150, aralik=.1, surec=p)
    print(f"SMP bellek iz süresi={time.monotonic()-bas:.2f} sn olay={son_olay}", flush=True)
    bekle("bellek son işareti", lambda: seri_oku(seri), lambda s: b"\nSMP_BELLEK " in s,
          sure=3, surec=p)
    son, bos = cerceve_haritasi(q, w, sim)
    olay, ilk_konuk, son_konuk, sayi, _, f0, h0, f1, h1 = struct.unpack_from("<9Q", ham)
    assert once == son and ilk == bos == ilk_konuk == son_konuk
    assert sayi == n and olay == n*20000
    assert (f1-f0)&0xffffffff >= olay and (h1-h0)&0xffffffff >= olay, (f0, h0, f1, h1, olay)
    yuvalar = [struct.unpack_from("<4Q", ham, 128+j*64) for j in range(n)]
    assert all((dur, isler) == (1, 10000) for dur, isler, _, _ in yuvalar)
    assert len({sayfa for _, _, sayfa, _ in yuvalar}) == n
    assert len({heap for _, _, _, heap in yuvalar}) == n
    assert not any(bellek(q, w, adr+4096, 524288)), "iade edilmemiş sahiplik"
    iz = bellek(q, w, adr+528384, olay*8)
    sayaclar, zirve = bellek_izi_dogrula(iz, n)
    q.call("human-monitor-command", {"command-line": "o /b 0x3ff 0xa2"})
    print(f"SMP bellek {n}: {sayaclar} ver/iade, canlı zirvesi={zirve}, "
          f"boş çerçeve {ilk}→{bos}, bit eşlemi aynı, kilit edinimi çerçeve={f1-f0} heap={h1-h0}", flush=True)
    if yuk_taramasi():
        print("YUK_ILERLEME tamam", flush=True)


def tlb(q, p, seri, w, sim, n):
    va = 1 << 39
    adres = bekle("TLB deney kaydı", lambda: sayac(q, w, sim["smp_tlb_olcum"]), sure=15, surec=p)
    deger = 1953260081
    bekle("iki vCPU aynı kullanıcı sayfasını okudu", lambda: bellek(q, w, adres+24, 16),
          lambda ham: struct.unpack("<QQ", ham) == (deger, deger), sure=10, surec=p)
    kok, veri, ana = struct.unpack("<3Q", bellek(q, w, adres, 24))
    assert kok != ana and sayac(q, w, veri) == deger
    kayit = sayac(q, w, sim["smp_ap_kayitlari"])

    def yazmaclar(no):
        return q.call("human-monitor-command", {"command-line": "info registers", "cpu-index": no})

    for no in range(n):
        cpu = sayac(q, w, kayit+no*64+48)
        assert sayac(q, w, cpu+88) == yazmac(yazmaclar(no), "CR3") == (kok if no < 2 else ana)
        assert sayac(q, w, cpu+128) % 2 == 0
    tablo = kok
    for kay in (39, 30, 21, 12):
        yuva = tablo + ((va >> kay) & 511) * 8
        girdi = sayac(q, w, yuva)
        assert girdi & 5 == 5 and (kay == 12 or girdi & 128 == 0)
        tablo = girdi & 0x000ffffffffff000
    assert tablo == veri and not girdi & 2
    bit, _ = cerceve_haritasi(q, w, sim)
    ayirici = sayac(q, w, sim["uefi_surec_ayirici"])
    bolgeler = sayac(q, w, ayirici)
    ilk, adet = struct.unpack("<QI", bellek(q, w, bolgeler, 12))
    sayfa = 0
    for bas, boy, tur in struct.iter_unpack("<QQI4x", bellek(q, w, ilk, 24*adet)):
        assert tur == 1 and bas % 4096 == boy % 4096 == 0
        if bas <= veri < bas + boy:
            sayfa += (veri - bas) // 4096
            break
        sayfa += boy // 4096
    else:
        raise AssertionError(f"Fiziksel çerçeve ayırıcı bölgelerinde yok: {veri:#x}")
    indeks, maske = sayfa // 8, 1 << (sayfa % 8)
    assert bit[indeks] & maske
    q.call("human-monitor-command", {"command-line": "o /b 0x3ff 0xa1"})
    durum = bekle("uzak geçersizleme ve çerçeve iadesi", lambda: sayac(q, w, adres+48), sure=10, surec=p)
    sonraki, _ = cerceve_haritasi(q, w, sim)
    assert sayac(q, w, yuva) == 0
    sonuc, = struct.unpack("<q", bellek(q, w, adres+40, 8))
    assert struct.unpack("<q", bellek(q, w, adres+64, 8)) == (-2,)
    kutu = sayac(q, w, kayit+64+56)
    assert sayac(q, w, kutu+88) == 1
    if durum != 1:
        assert sonuc < 0 and sonraki[indeks] & maske
        raise AssertionError(f"TLB onayı eksik, sonuç={sonuc}, çerçeve ayrılmış, yeniden kullanım engellendi")
    assert sonuc == veri and not (sonraki[indeks] & maske)
    for no in range(n):
        kutu = sayac(q, w, kayit+no*64+56)
        assert sayac(q, w, kutu+88) == int(no == 1)
    assert yazmac(yazmaclar(0), "CR3") == ana and yazmac(yazmaclar(1), "CR3") == kok
    q.call("human-monitor-command", {"command-line": "o /b 0x3ff 0xa2"})
    desen = rb"ISTISNA tip=0x0*e a=0x0+ b=0x[0-9a-f]+ adr=0x0*8000000000\r?\n"
    bekle("AP1 donanım sayfa hatası", lambda: seri_oku(seri),
          lambda s: re.search(desen, s, re.IGNORECASE), sure=10, surec=p)
    assert yazmac(yazmaclar(1), "CR2") == va and sayac(q, w, adres+56) == 0
    assert all(yazmac(yazmaclar(i), "CR2") != va for i in range(n) if i != 1)
    print(f"TLB: CPU0/1 CR3={kok:#x}, VA={va:#x}, iki okuma={deger}, uzak INVLPG/onay=1, "
          f"çerçeve={veri:#x} serbest, AP1 #PF CR2={va:#x}", flush=True)


def gs_kabuk(dizin):
    from surec_imaj import imajlar

    exe = "/diskler/usb0p2/bin/merhaba.elf"
    for adet in (1, 4):
        usb, nvme, sata = imajlar(
            dizin, {"merhaba.elf": (dizin / "kullanici/merhaba.elf").read_bytes()}
        )
        with boot(dizin, usb[0], nvme, sata, smp=adet) as (q, p, seri):
            c = Console(dizin, q, p, seri)
            adr = c.symbols["kdl_cekirdek_bsp"]
            adresler = [adr]
            if adet > 1:
                kayit = sayac(q, dizin, c.symbols["smp_ap_kayitlari"])
                adresler.extend(sayac(q, dizin, kayit+i*64+48) for i in range(1, adet))
            ilk = sum(sayac(q, dizin, a + 96) for a in adresler)
            c.run(
                f"calistir {exe} Ağaç",
                f"{exe}\nAğaç\n[merhaba.elf pid=1 cikis=2]\n".encode(),
            )
            veriler = [struct.unpack("<QQ", bellek(q, dizin, a+96, 16)) for a in adresler]
            n = sum(v[0] for v in veriler)
            assert all(v[1] == 0 for v in veriler), veriler
            kullanici_gs = veriler[0][1]
            durum = q.call(
                "human-monitor-command",
                {"command-line": "info registers", "cpu-index": 0},
            )
            assert (
                n > ilk and kullanici_gs == 0 and tablo_taban(durum, "GS", True) == adr
            )
            c.shutdown()
        print(
            f"GS ring3 {adet}: kullanıcı tabanı={kullanici_gs}, sistem çağrısı={n - ilk}, BSP tabanı={adr:#x}",
            flush=True,
        )


def kabuk(dizin):
    usb, nvme, sata = images(dizin, 1)
    with boot(dizin, usb[0], nvme, sata, smp=4) as (q, p, seri):
        c = Console(dizin, q, p, seri)
        ap_baslatma(q, seri, dizin, c.symbols, 4)
        c.shutdown()
    print(
        "SMP UEFI kabuğu: dört işlemci uzun kipte, kabuk hazır ve düzenli kapanış.",
        flush=True,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dizin", type=Path)
    ap.add_argument(
        "kip", nargs="?", default="kabuk", choices=("kesif", "ap", "kabuk", "tik", "kilit", "ipi", "bellek", "tlb")
    )
    ap.add_argument("--adet", nargs="+", type=int, default=None)
    ap.add_argument("--tekrar", type=int, default=1000000)
    ap.add_argument("--sure", type=int, default=480)
    a = ap.parse_args()
    dizin = a.dizin.resolve()
    if a.kip == "kabuk":
        if os.environ.get("SMP_KABUK_GS") == "1":
            gs_kabuk(dizin)
        else:
            kabuk(dizin)
        return
    sim = semboller(dizin / "k.elf")
    for adet in a.adet or {"kesif": [1, 2, 4, 8], "ap": [2, 4, 8], "tik": [4], "kilit": [4, 8], "ipi": [4, 6], "bellek": [4], "tlb": [4]}[a.kip]:
        w = dizin / f"{a.kip}-{adet}"
        topoloji = "6,sockets=2,cores=3,threads=1" if a.kip == "ipi" and adet == 6 else None
        with acilis(w, dizin / "pc.img", adet, topoloji) as (q, p, seri):
            if topoloji:
                ids, _ = cpu_listesi(q, adet)
                assert sorted(ids) != list(range(adet)), ("seyrek APIC kimlikleri", ids)
            kesif(q, p, seri, w, sim, adet)
            if a.kip == "ap":
                ap_baslatma(q, seri, w, sim, adet)
            elif a.kip == "tlb":
                tlb(q, p, seri, w, sim, adet)
            elif a.kip == "tik":
                tik(q, p, seri, w, sim, adet)
            elif a.kip == "bellek":
                bellek_stresi(q, p, seri, w, sim, adet)
            elif a.kip == "ipi":
                ipi(q, p, seri, w, sim, adet)
            elif a.kip == "kilit":
                kilit(q, p, seri, w, sim, adet, a.tekrar, a.sure)


if __name__ == "__main__":
    main()
