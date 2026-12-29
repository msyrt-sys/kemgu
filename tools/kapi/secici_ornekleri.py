"""Sabit değişiklik örnekleri, gerçek kaynak kâhinleri ve bildirim tazeliği."""

import os
import stat
import sys
from pathlib import Path
from unittest.mock import patch

from kapi_haritasi import (
    BELGE_KAPILARI,
    DIZIN_HARITA,
    KOK,
    SURUCU_TABLOSU,
    harita_oku,
)
from kapi_secici import TAM, calistir, degisenler, genis_graf, genis_sec, git, kurallari_oku, sec
from make_tarifleri import onkosul_agaci, tarifleri_oku

sys.path.insert(0, str(KOK / "tests/qemu"))
from calisma_dizini import calisma_dizini


def dogrula(kosul, hata):
    if not kosul:
        raise ValueError(hata)


def git_ornegi():
    with calisma_dizini("secici-git-", soket=False) as dizin:
        kok = Path(dizin)
        git(kok, "init", "-q")
        for ad in ("eski.md", "sil.kem", "dokunma.md"):
            (kok / ad).write_text(ad, encoding="utf-8")
        git(kok, "add", "--", ".")
        taban = git(kok, "write-tree").decode("ascii").strip()
        dogrula(not degisenler(kok, taban), "Temiz ağaçta kapı seçildi")
        git(kok, "mv", "--", "eski.md", "Türkçe belge.md")
        (kok / "sil.kem").unlink()
        (kok / "yeni dosya.xyz").write_text("yeni", encoding="utf-8")
        beklenen = {"Türkçe belge.md", "eski.md", "sil.kem", "yeni dosya.xyz"}
        dogrula(
            set(degisenler(kok, taban)) == beklenen,
            "Git ekleme, silme veya yeniden adlandırma eksik",
        )
        # [D-784] Windows'ta git nesneleri salt okunurdur ve bu dizinin temizliği WinError 5 ile
        # düşüyordu (calisma_dizini.guvenli_sil). POSIX'te aynı yolu tetiklemek için bir nesne
        # dizinini salt okunur yap; temizlik yine de dizini SİLMELİ.
        nesne = sorted(p for p in (kok / ".git" / "objects").iterdir() if p.is_dir() and len(p.name) == 2)
        dogrula(nesne, "Git nesne dizini oluşmadı")
        os.chmod(nesne[0], stat.S_IREAD | stat.S_IEXEC)
    dogrula(not Path(dizin).exists(), "Salt okunur nesneli geçici git deposu silinmedi")


def main():
    git_ornegi()
    metin = harita_oku()
    kurallar = kurallari_oku(metin)
    # Bağımsız dizin taraması, tek bir parçanın sessizce atlanmasını da yakalar.
    dosyalar = sorted((p for p in DIZIN_HARITA.iterdir() if p.suffix == ".tsv"),
                      key=lambda p: p.name)
    beklenen = [s.split("\t", 1)[0] for p in [*dosyalar, SURUCU_TABLOSU]
                for s in p.read_text(encoding="utf-8").splitlines() if s and not s.startswith("#")]
    dogrula(list(kurallar) == beklenen, "Harita parçası eksik veya sıra bozuk")
    with calisma_dizini("secici-cift-", soket=False) as td:
        d = Path(td)
        for ad in ("a.tsv", "b.tsv"):
            (d / ad).write_text("# örnek\nx/*\ttest_tumu\n", encoding="utf-8")
        try:
            harita_oku(d)
        except ValueError as hata:
            dogrula(all(f"{ad}.tsv:2" in str(hata) for ad in "ab"), str(hata))
        else:
            raise ValueError("İki dosyada aynı desen kabul edildi")

    tarifler = tarifleri_oku(KOK)
    takim = onkosul_agaci(tarifler, "test_tumu")
    ek = set(tarifler["kapi_secili_ek"].onkosullar)
    dogrula(not ek & takim, "Seçiciye ayrılan kapı kök takıma bağlanmış")
    gecersiz = set().union(*kurallar.values()) - takim - ek
    dogrula(not gecersiz, f"Tam takım dışında hedef: {sorted(gecersiz)}")

    def dene(dosyalar, beklenen, *, tam_esit=True):
        sonuc, nedenler = sec(kurallar, dosyalar)
        dogrula(
            sonuc == beklenen if tam_esit else sonuc != TAM and beklenen <= sonuc,
            f"{dosyalar}: beklenen {sorted(beklenen)}, seçilen {sorted(sonuc)}, gerekçe {nedenler}",
        )

    dene([], set())
    # tools/yuk/* iki özel kabul kuralıyla da kesişir.
    dene(["tools/yuk/kabul_turu.py"], {"calistir_kabul_10dk", "calistir_yuk_arac"})
    dene(["tools/yuk/kabul_egilim.py"],
         {"calistir_kabul_10dk", "calistir_kabul_egilim", "calistir_yuk_arac"})
    dene(["LOOP.md", "belgeler/KEMGU_OS_Program_Yazma.md"], set(BELGE_KAPILARI))
    dene(
        ["belgeler/KEMGU_OS_Syscall_ABI.md"],
        {"calistir_bm_x86_surec_abi"},
        tam_esit=False,
    )
    for yol in (
        "tohum/SHA256",
        "selfhost/check.kem",
        "runtime/mimari/kesme.c",
        "Makefile",
        "boot/start.S",
        "linker/x.ld",
        "gelecek/yeni.xyz",
    ):
        dene([yol, "LOOP.md"], TAM)
    # Sabit beklenenler gerçek kabuk, qtest, ARM ve host giriş noktalarından gelir.
    dene(["tools/kapi/u045_tavan.py", "test/olcum/u045_taban.tsv"], {"calistir_u045_tavan"})
    dene(["drivers/sim/kabuk.kem"], {"calistir_chatgpt_kopru", "calistir_u045_tavan"})
    for alan, kapilar in {
        "nvme": {"calistir_qtest", "calistir_bm_x86_nvme", "calistir_chatgpt_kopru"},
        "usb": {"calistir_qtest", "calistir_bm_x86_usb", "calistir_bm_x86_usb_ag"},
        "ag": {
            "calistir_kem_os_arm_ag",
            "calistir_bm_x86_ag_iki",
            "calistir_bm_x86_e1000",
        },
        "virtio": {"calistir_surucu_kosum"},
    }.items():
        dene([f"drivers/{alan}/yeni.kem"], kapilar, tam_esit=False)
    dene(
        ["LOOP.md", "drivers/sim/kabuk.kem"],
        {*BELGE_KAPILARI, "calistir_chatgpt_kopru", "calistir_u045_tavan"},
    )
    dene(["drivers/bilinmeyen/yeni.kem"], TAM)
    for yol, onceki in (
        ("runtime/mimari/arm64/kem_vfs_hw.kem", "calistir_arm_kesme111"),
        ("test/ornekler/kem_os_x86_kabuk.kem", "calistir_bm_x86_uefi_pc"),
    ):
        dene([yol], {"calistir_kabuk_eslik116", onceki}, tam_esit=False)
    from kayit_denetimi import SURUCU_MK, genis_hedefleri
    graf = genis_graf(KOK)
    adlar = genis_hedefleri(tarifler, tarifleri_oku(KOK, "Makefile", SURUCU_MK))
    eksik = adlar - set().union(*graf.values())
    dogrula(not eksik, f"Girdisi bulunamayan geniş kapılar: {sorted(eksik)}")
    for yol, kapi in (
        ("test/ornekler/kem_os_x86_kabuk.kem", "dalga39-https-qemu"),
        ("tests/drivers/ag/dalga39_https_qemu.py", "dalga39-https-qemu"),
        ("tests/drivers/ekran/dalga43_surec.sh", "dalga43-kapilari"),
        ("tests/qemu/dalga43_arm.py", "dalga43-kilavuz"),
        ("tests/drivers/uygulama/t1_stil_test.kem", "dalga59-css"),
        ("tests/qemu/dalga62.py", "dalga62-duzen"),
        ("runtime/kdl_runtime_panik.c", "calistir_panik_bare_metal"),
    ):
        dogrula(kapi in genis_sec(graf, [yol]), f"{yol} → {kapi} eksik")
    ornek = "tests/drivers/ag/dalga39_https_qemu.py"
    dogrula(sec({}, [ornek], graf)[0] == set(), "Geniş kâhin bütün kısa takımı seçti")
    dogrula(sec({}, [ornek, "bilinmeyen"], graf)[0] == TAM, "Eşlenmeyen dosya kayboldu")
    with patch("kapi_secici.subprocess.run") as kos:
        kos.return_value.returncode = 0
        kok = "calistir_panik_bare_metal"
        alt = "dalga39-https-qemu"
        dogrula(calistir(set(), {alt, kok}) == 0, "Seçilen kapılar koşulamadı")
        ilk, son = (c.args[0] for c in kos.call_args_list)
        dogrula(ilk[-1] == kok and "-f" not in ilk, "Kök kapısına sürücü tarifi karıştı")
        dogrula(son[-5:] == ["-f", "Makefile", "-f", SURUCU_MK, alt], "Alt tarif eksik")
        kos.reset_mock()
        kos.return_value.returncode = 2
        dogrula(calistir({kok}, {alt}) == 2 and kos.call_count == 1, "İlk hata kayboldu")
    print(f"Geniş takımda {len(adlar)} kapının kaynak bağlantısı doğrulandı.")
    print(
        "Kapı seçici geçti: belgeler, dört korunan dizin, runtime C, Makefile, beş sürücü, karma ve eşlenmeyen yollar."
    )


if __name__ == "__main__":
    main()
