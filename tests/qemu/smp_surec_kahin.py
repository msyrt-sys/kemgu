"""Gerçek ELF çocukları için seri sonuç ve donmuş makinedeki işlemci kanıtı."""

import os
import re
import struct
import sys
from pathlib import Path
from time import monotonic

from bekle import bekle
from dalga12_kahin import boot
from smp_kahin import bellek, cpu_listesi, sayac, tablo_taban, yazmac
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from yuk170 import olcum_elfi


def eszamanli(q, w, cpu_adresleri, tablo):
    q.call("stop")
    try:
        kosan = []
        tssler = set()
        for no, adres in enumerate(cpu_adresleri):
            durum = q.call(
                "human-monitor-command",
                {"command-line": "info registers", "cpu-index": no},
            )
            if yazmac(durum, "CPL") != 3:
                continue
            kok = yazmac(durum, "CR3")
            assert tablo_taban(durum, "GS", True) == 0
            ham = bellek(q, w, adres, 144)
            alt, ust, tss = struct.unpack_from("<3Q", ham, 32)
            assert tablo_taban(durum, "TR", True) == tss and tss not in tssler
            rsp0 = sayac(q, w, tss + 4)
            assert alt < rsp0 <= ust and rsp0 % 16 == 0, (no, alt, rsp0, ust)
            tssler.add(tss)
            (pid,) = struct.unpack_from("<Q", ham, 24)
            (yerel_kok,) = struct.unpack_from("<Q", ham, 88)
            (baglam,) = struct.unpack_from("<Q", ham, 136)
            assert (
                kok == yerel_kok
                and 0 <= baglam - tablo < 8 * 272
                and (baglam - tablo) % 272 == 0
            )
            kayit = bellek(q, w, baglam + 168, 32)
            assert (
                struct.unpack_from("<Q", kayit)[0] == pid
                and struct.unpack_from("<Q", kayit, 24)[0] == kok
            )
            if 2 <= pid <= 5:
                kosan.append((no, pid, hex(kok)))
        assert len({k[1] for k in kosan}) == len({k[2] for k in kosan}) == len(kosan), (
            kosan
        )
        return kosan
    finally:
        q.call("cont")


def dilim_adaleti(q, w, c, kuyruk, cpu_adedi):
    cocuklar = set(range(2, 6))
    tablo = c.symbols["kdl_dilim_tablo"]

    def ornekle():
        assert b"SMP SONUC " not in kuyruk(), "canlı dilim örneğinden önce çocuk tamamlandı"
        q.call("stop")
        try:
            ham = bellek(q, w, tablo, 8 * 272)
            sayilar = {}
            for ofset in range(160, len(ham), 272):
                durum, pid, dilim = struct.unpack_from("<QQ8xQ", ham, ofset)
                sure, = struct.unpack_from("<Q", ham, ofset + 104)
                if pid in cocuklar and durum in (1, 2):
                    sayilar[pid] = dilim, sure
            return sayilar if sayilar.keys() == cocuklar else None
        finally:
            q.call("cont")

    once = bekle("dört çalışabilir çocuk", ornekle, sure=10, aralik=.04, surec=c.p)

    def yeterli_dilim():
        sonra = ornekle()
        if sonra is None:
            return None
        fark = {pid: tuple(b - a for a, b in zip(once[pid], sonra[pid], strict=True)) for pid in sorted(cocuklar)}
        assert all(min(x) >= 0 for x in fark.values()), (once, sonra)
        return fark if sum(x[0] for x in fark.values()) >= 64 else None

    fark = bekle("64 canlı zaman dilimi", yeterli_dilim, sure=10, aralik=.04, surec=c.p)
    # Çok çekirdekte BSP'nin dilimi başka kesmelerle de bölünür: aynı sürede daha çok ama daha kısa dilim sayar.
    # Orada ölçüt dilimin sayısı değil süresidir.
    dilimler, sureler = ([x[i] for x in fark.values()] for i in (0, 1))
    jain = [sum(x)**2 / (len(x) * sum(v**2 for v in x)) if any(x) else 0 for x in (dilimler, sureler)]
    print(f"SMP {cpu_adedi} vCPU canlı dilim/PID {dict(zip(fark, dilimler))}, Jain={jain[0]:.4f};"
          f" süre payı {[round(x / (sum(sureler) or 1), 3) for x in sureler]}, Jain={jain[1]:.4f}", flush=True)
    assert min(dilimler) > 0 and jain[cpu_adedi > 1] >= .95, (cpu_adedi, fark, jain)


def vcpu_isi(p, tid):
    """Her vCPU iş parçacığının konakta harcadığı işlemci süresi (sn)."""
    sonuc = []
    for t in tid:
        alan = Path(f"/proc/{p.pid}/task/{t}/stat").read_text().rsplit(")", 1)[1].split()
        sonuc.append((int(alan[11]) + int(alan[12])) / os.sysconf("SC_CLK_TCK"))
    return sonuc


def olcum_programi(w):
    # Çocuklar boru okunabilir olana kadar hesap yapar. Ebeveyn, kâhin
    # dört CPL3 kaydı ve adalet örneğini alınca aynı boruyu açar.
    # Sık sistem çağrısı zamanlayıcıya dönüş sayısını çarpıtır.
    # python3 -c 'print(60000000*60000001//2)'
    cocuk = """    kag_bekleme(p+160,0,1);
    iken sis_bekle_coklu(p+160,1,0)==0 {
        eğer od_topla(60000000)!=1800000030000000 { ver 14; }
    }
"""
    ebeveyn = """    değişken olculdu: mantıksal=yanlış;
    iken değil olculdu {
        eğer sis_tus_bekle(p+160)!=0 { ver 15; }
        eğer sis_alan(p+160,0)==30 ve sis_alan(p+160,2)!=0 { olculdu=doğru; }
    }
"""
    ilk = "    eğer i<0 veya i>3"
    son = "    eğer sis_yaz(sis_alan(p,1),p+128,4)"
    return olcum_elfi(w, 'smpden', [(ilk, cocuk+ilk), (son, ebeveyn+son)])


def tur(w, n, program):
    usb, nvme, sata = imajlar(w, {"smpden.elf": program})
    with boot(w, usb[0], nvme, sata, smp=n) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        apic, tid = cpu_listesi(q, n)
        adresler = [c.symbols["kdl_cekirdek_bsp"]]
        if n > 1:
            kayit = sayac(q, w, c.symbols["smp_ap_kayitlari"])
            adresler = [sayac(q, w, kayit + i * 64 + 48) for i in range(n)]

        def bos_kuyruklar():
            kilit = c.sayi("smp_bellek_kilitleri") + 128
            assert sayac(q, w, kilit + 32) == 0, "Kabuk isteminde çalışabilir iş kaldı"
            sayilar = []
            for no in range(n):
                hazir, _, dilim, calinan = struct.unpack(
                    "<4Q", bellek(q, w, kilit + 64 + no * 64, 32)
                )
                assert hazir == 0 and calinan <= dilim, (no, hazir, dilim, calinan)
                sayilar.append((dilim, calinan))
            return sayilar

        def rapor_sina(cocuklar_calisti):
            kilit = sayac(q, w, c.symbols["smp_bellek_kilitleri"])

            def ornek():
                sonuc = []
                for no, adr in enumerate(adresler):
                    g = bellek(q, w, adr + 16, 200)
                    (tik,) = struct.unpack_from("<Q", g)
                    tek, _, bos = struct.unpack_from("<3Q", g, 176)
                    dilim = (
                        sayac(q, w, kilit + 128 + 64 + no * 64 + 16) if n > 1 else tek
                    )
                    # Bu deneyde beş farklı PID ayrı yuvalarda. Fiziksel PID
                    # dizisinden say; aynı çocuğun yüzlerce tıkı tek PID'dir.
                    pidler = struct.unpack("<8Q", bellek(q, w, adr + 232, 64))
                    farkli = len({pid for pid in pidler if pid})
                    assert sayac(q, w, adr + 224) == farkli <= dilim
                    sonuc.append((tik, bos, farkli))
                return sonuc

            once = ornek()
            kayit = []
            c.run("islemci", kayit.append)
            sonra = ornek()
            veri = kayit[0]
            satirlar = [
                list(map(int, s.split()[1:]))
                for s in veri.splitlines()
                if s.startswith(b"ISLEMCI ")
            ]
            assert len(satirlar) == n and [s[1] for s in satirlar] == apic, satirlar
            for i, (no, _, tik, farkli, bosta) in enumerate(satirlar):
                alt, ust = once[i], sonra[i]
                assert no == i and alt[0] <= tik <= ust[0] and alt[2] <= farkli <= ust[2]
                assert (
                    alt[1] * 100 // max(1, ust[0])
                    <= bosta
                    <= min(100, ust[1] * 100 // max(1, alt[0]))
                )
                if cocuklar_calisti:
                    assert 1 <= farkli <= 5
                    if n == 1:
                        assert farkli == 5
            print("QMP ile doğrulanan ISLEMCI satırları", satirlar, flush=True)

        rapor_sina(False)
        ilk_kuyruklar = bos_kuyruklar() if n > 1 else []
        c.input("calistir /diskler/usb0p2/bin/smpden.elf")

        def kuyruk():
            s = c.output()[len(c.expected) :]
            if b"KABUK_HAZIR" in s and b"SMP BITTI\n" not in s:
                raise AssertionError(s)
            return s

        bekle(
            "dört çocuk boru engelinde",
            kuyruk,
            lambda s: b"SMP BAS\n" in s,
            sure=30,
            surec=p,
        )
        ornek = []
        if n > 1:

            def ornekle():
                if b"SMP SONUC " in kuyruk():
                    raise AssertionError(
                        f"Dört kullanıcı süreci ayrı çekirdeklerde görülmedi: {ornek}"
                    )
                ornek[:] = eszamanli(q, w, adresler, c.symbols["kdl_dilim_tablo"])
                return ornek

            bekle(
                "dört ayrı CPL3/PID/CR3",
                ornekle,
                lambda s: len(s) == 4,
                sure=30,
                aralik=0.04,
                surec=p,
            )
        dilim_adaleti(q, w, c, kuyruk, n)
        # Yalnız sabit miktardaki asıl işi karşılaştır.
        bas = monotonic()
        ilk_is = vcpu_isi(p, tid)
        c.vurus("a")
        son = bekle(
            "çocuk sonuçları ve bekle sonrası kabuk",
            kuyruk,
            lambda s: s.endswith(b"KABUK_HAZIR\n"),
            sure=30, ilerleme=len, bildirim=seri,
            surec=p,
        )
        gecen = monotonic() - bas
        en_uzun = max(b - a for a, b in zip(ilk_is, vcpu_isi(p, tid), strict=True))
        beklenen = {}
        for i in range(4):
            adet = 600000000 + i * 1009
            beklenen[i] = adet * (adet + 1) // 2
        satirlar = re.findall(rb"^SMP SONUC (\d+) (\d+) (\d+)$", son, re.MULTILINE)
        assert (
            len(satirlar) == 4 and {int(i): int(t) for i, t, _ in satirlar} == beklenen
        ), son
        assert all(0 <= int(no) < n for _, _, no in satirlar)
        assert b"SMP BITTI\n[smpden.elf pid=1 cikis=0]\n" in son, son
        print(
            f"SMP {n}: {gecen:.3f} sn, en yüklü vCPU {en_uzun:.2f} sn, TCG TID={tid}, CPL3 (no,PID,CR3)={ornek}, sonuçlar={beklenen}",
            flush=True,
        )
        c.expected += son
        rapor_sina(True)
        if n > 1:
            fark = [(d - a, c - b) for (a, b), (d, c) in zip(ilk_kuyruklar, bos_kuyruklar(), strict=True)]
            assert all(0 <= calinan <= dilim and dilim > 0 for dilim, calinan in fark), fark
            print("SMP çekirdek başına kuyruktan alınan ve çalınan işler", fark, flush=True)
        c.shutdown()
        return en_uzun


if __name__ == "__main__":
    w = Path(sys.argv[1]).resolve()
    program = olcum_programi(w)
    bir = tur(w, 1, program)
    dort = tur(w, 4, program)
    # Duvar saati konak yükünü de ölçer (dolu konakta dört vCPU sıra bekler). En yüklü vCPU'nun işi yalnız dağılıma bağlıdır;
    # aynı anda koştuklarını CPL3 örneği ayrıca doğruladı.
    print(f"Dört süreçte en yüklü vCPU'nun işi {bir / dort:.3f}× azaldı", flush=True)
    assert dort < bir, (bir, dort)
