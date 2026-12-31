"""Boşta masaüstünde HLT, konak CPU süresi ve tuştan piksele gecikme ölç."""

import gorunum139
import argparse
import json
import os
from pathlib import Path
import re
from statistics import median
from time import monotonic

from bekle import gozle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import tus_bekle, uygulama_hucre
from smp_kahin import sayac, semboller
from surec_imaj import imajlar


def cpu_saniye(pid, tid=None):
    kok = Path("/proc") / str(pid)
    if tid is not None:
        kok = kok / "task" / str(tid)
    alanlar = (kok / "stat").read_text(encoding="utf-8").rsplit(") ", 1)[1].split()
    return (int(alanlar[11]) + int(alanlar[12])) / os.sysconf("SC_CLK_TCK")


def dene(w, cekirdek, masaustu, sure, klavye, smp, tik_kipi, *, kesme=False):
    w.mkdir()
    (w / "k.elf").symlink_to(cekirdek / "k.elf")
    (w / "esp").symlink_to(cekirdek / "esp", target_is_directory=True)
    usb, nvme, sata = imajlar(w, {}, masaustu=masaustu.read_bytes())
    iz = w/"kesme.log"
    ek = ("-D", str(iz)) if kesme else ()
    with boot(w, usb[0], nvme, sata, klavye=klavye, smp=smp, fare="usb" if klavye=="usb" else "ps2",
              gop_coz=(1280, 800), qemu_ek=ek, ag_aygitlari=("-nic", "none")) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        cpular = sorted(q.call("query-cpus-fast"), key=lambda cpu: cpu["cpu-index"])
        assert [cpu["cpu-index"] for cpu in cpular] == list(range(smp))
        tidler = [cpu["thread-id"] for cpu in cpular]
        assert len(set(tidler)) == smp
        hlt = [0] * smp
        ornekler = 0

        def ornekle():
            nonlocal ornekler
            kayit = q.call("human-monitor-command", {"command-line": "info registers -a"})
            degerler = re.findall(r"\bHLT=([01])\b", kayit)
            assert len(degerler) == smp, "QMP HLT sayısı işlemci sayısıyla uyuşmuyor"
            for i, h in enumerate(degerler):
                hlt[i] += int(h)
            ornekler += 1

        bas = monotonic()
        ilk = [cpu_saniye(p.pid), *(cpu_saniye(p.pid, tid) for tid in tidler)]
        sim = semboller(w / "k.elf")
        ap = sayac(q, w, sim["smp_ap_kayitlari"]) if smp > 1 else 0
        tik_adresleri = [sim["kdl_cekirdek_bsp"] + 16]
        tik_adresleri += [sayac(q, w, ap + no * 64 + 48) + 16 for no in range(1, smp)]
        tik_ilk = [sayac(q, w, a) for a in tik_adresleri]
        if kesme:
            assert not q.call("human-monitor-command", {"command-line": "log int"})
        # 15 saniyede 14 örnekte iki uyanış bile %90 eşiğini aşıyordu.
        # Aynı pencerede yaklaşık 100 örnek al, 10 ms'lik tike kilitlenme.
        gozle("Boşta masaüstü", sure, ornekle, surec=p, aralik=.137 if tik_kipi else 1.19)
        if kesme:
            assert not q.call("human-monitor-command", {"command-line": "log none"})
            from collections import Counter
            sayim = Counter(re.findall(rb"Servicing hardware INT=(0x[0-9a-fA-F]+)", iz.read_bytes()))
            print("Boşta donanım kesmeleri", sayim, flush=True)
        tik_son = [sayac(q, w, a) for a in tik_adresleri]
        if kesme:
            # kem_apic_hw.kem, kesme_kaydet(48,3). QMP çağrıları sınırda
            # farklı tike rastlayabilir. Başka bir donanım vektörü kabul etme.
            assert smp == 1 and set(sayim) == {b'0x30'}, sayim
            tik = tik_son[0]-tik_ilk[0]
            assert tik > 0 and abs(sayim[b'0x30']-tik) <= max(2, tik//100), (sayim, tik)
        son = [cpu_saniye(p.pid), *(cpu_saniye(p.pid, tid) for tid in tidler)]
        gecen = monotonic() - bas
        yuzde = [round(100 * (b-a) / gecen, 3) for a, b in zip(ilk, son, strict=True)]
        from piksel139 import istem
        satir = ""
        ms = []
        for harf in "kemgu":
            bas = monotonic()
            c.tus_gonder(harf, True)
            satir += harf
            istem(c, satir)
            ms.append(round((monotonic()-bas)*1000, 3))
            c.tus_gonder(harf, False)
        if klavye=="ps2":
            tus_bekle(c, "esc", True)
            tus_bekle(c, "esc", False)
        sonuc = dict(klavye=klavye, smp=smp, sure=round(gecen, 3), konak=yuzde[0],
                     cekirdek=yuzde[1:], hlt=hlt, ornekler=ornekler,
                     tik_hz=[round((b-a)/gecen, 2) for a, b in zip(tik_ilk, tik_son, strict=True)],
                     girdi_ms=ms, girdi_medyan=median(ms))
        (w / "olcum.json").write_text(json.dumps(sonuc)+"\n", encoding="utf-8")
        print(json.dumps(sonuc), flush=True)
        # Yük ölçümünü ve kısa tık kapısındaki örnek payını C52 ilerleme kaydı açıklar.
        assert ornekler > 0 and all(n * 10 >= ornekler * 9 for n in hlt), (
            f"Boşta bir vCPU %90 HLT altında: {hlt} / {ornekler}"
        )
        if tik_kipi:
            bsp, *aplar = sonuc["tik_hz"]
            assert 60 < bsp < 135 and aplar, sonuc
            aralik = (0.12, 0.5) if tik_kipi == "seyrek" else (0.7, 1.4)
            assert all(aralik[0] < hz/bsp < aralik[1] for hz in aplar), sonuc


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("cekirdek", type=Path)
    p.add_argument("masaustu", type=Path)
    p.add_argument("--sure", type=float, default=60)
    p.add_argument("--klavye", choices=("ps2", "usb"), default="ps2")
    p.add_argument("--smp", type=int, default=4)
    p.add_argument("--tik", choices=("once", "seyrek"))
    args = p.parse_args()
    dene(args.dizin.resolve(), args.cekirdek.resolve(), args.masaustu.resolve(), args.sure,
         args.klavye, args.smp, args.tik)
