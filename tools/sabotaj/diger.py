"""Tablo taşımayan sınamaların çağrılarını hedeflerine bağla.

Burada eski/yeni metin tutulmaz. Bir çağrı eklenmesi veya çıkarılması,
hedef sayısıyla uyuşmazsa hata olur.
"""
import ast
import re

from kalip import Kalip, Sinama, deger, gomulu, oku
from envanter import ARM, KABUK, MASA, RAMFB

VFS = "test/ornekler/kem_os_x86_vfs_ortak.kem"
ORTAK = "test/ornekler/kem_os_vfs_ortak.kem"
TLS = "drivers/ag/tls_istemci.kem"
SSH = "test/kullanici/ssh.kem"
ULASIM = "runtime/kullanici/x86_64/kem_ssh_ulasim.kem"
KANAL = "runtime/kullanici/x86_64/kem_ssh_kanal.kem"
KIMLIK = "runtime/kullanici/x86_64/kem_ssh_kimlik.kem"


def cagrilar(yol, kapi, hedefler, islev="replace", alici=None):
    betikler = gomulu(yol, kapi) if yol.endswith(".sh") else [Sinama(yol, kapi)]
    bulunan = []
    for s in betikler:
        for x in s.cagrilar(islev):
            if alici and ast.unparse(x.func).split(".")[0] not in alici.split():
                continue
            # Yeni değer içindeki yardımcı replace, ayrı bir kaynak yaması değil.
            if any(x in ast.walk(a) for _, once in bulunan for a in once.args):
                continue
            bulunan.append((s, x))
    if len(bulunan) != len(hedefler):
        raise ValueError(f"{yol}: {len(hedefler)} hedef, {len(bulunan)} çağrı")
    for (s, x), hedef in zip(bulunan, hedefler):
        a, b = x.args[:2] if islev == "replace" else x.args[1:3]
        adet = 1
        if isinstance(hedef, tuple):
            hedef, adet = hedef
        yield s.kalip(x, hedef, a, b, adet=adet, sayiyor=".count(" in s.kod)


def diger():
    for ad, kapi, *hedefler in [
        ("ag/dalga36_ssh_qemu", "36_ssh", ULASIM),
        ("ag/dalga37_arm_pty_qemu", "37_ssh_arm", KANAL),
        ("ag/dalga37_kanal_qemu", "37_kanal", KANAL),
        ("ag/dalga37_openssh_qemu", "37_terminal", "test/kullanici/ssh_terminal.kem.in", MASA),
        ("ag/dalga37_p256_qemu", "37_p256", ULASIM),
        ("ag/dalga37_p256_vektor", "37_p256_vektor", "drivers/kripto/p256.kem"),
        ("ag/dalga37_sftp_qemu", "37_sftp", "runtime/kullanici/x86_64/kem_ssh_sftp.kem", SSH),
        ("ag/dalga37_sil_qemu", "37_sil", ULASIM),
        ("ag/dalga37_spark_qemu", "37_spark", "test/kullanici/ssh-anahtar.kem"),
        ("ag/dalga37_ssh_qemu", "37_sifre", ULASIM),
        ("ag/dalga37_tani_qemu", "37_tani", SSH),
        ("ag/dalga37_yeniden_qemu", "37_yeniden", KIMLIK, KIMLIK, SSH),
        ("ag/dalga37_yon_qemu", "37_yon", "runtime/kullanici/x86_64/kem_ssh_yon.kem"),
        ("kripto/dalga36_rastgele_kahin", "36_rastgele", "stdlib/kripto/drbg_chacha20.kem"),
        ("usb/dalga36_rndis_qemu", "36_rndis", KABUK, KABUK),
    ]:
        yield from cagrilar("tests/drivers/"+ad+".py", "calistir_dalga"+kapi, hedefler,
                            alici="ulasim metin s kanal kod kimlik kaynak komut_kodu ulasim_kopya")
    for ad, kapi, alici, *hedefler in [
        ("ag/dalga39_arm_https_qemu", "dalga39-arm-https-qemu", "indir kod", ARM, ARM),
        ("ag/dalga39_https_qemu", "dalga39-https-qemu", "ortak", TLS),
        ("kripto/dalga39_ocsp_kahin", "dalga39-ocsp", "kod", "drivers/kripto/ocsp.kem"),
        ("ekran/dalga36_vt_arm_kahin", "calistir_dalga36_arm", "asil", "drivers/ekran/vt.kem"),
        ("uart/dalga36_seri_dosya_qemu", "calistir_dalga36_seri_dosya", "s", KABUK),
        ("uart/dalga36_donanim_paket", "calistir_dalga36_donanim_paket", "belge",
         "belgeler/Gercek_Donanim_Seri_Dongu.md"),
        ("uart/kur87", "calistir_ortak_kur", "s", KABUK, MASA),
    ]:
        yield from cagrilar("tests/drivers/"+ad+".py", kapi, hedefler, alici=alici)
    s = Sinama("tests/drivers/ag/dalga39_tls_qemu.py")
    for x in s.cagrilar("tasiyici_sabotaji"):
        yield s.kalip(x, TLS, *x.args[1:])
    s = Sinama("tests/drivers/ag/dalga37_arm_qemu.py", "calistir_dalga37_ssh_arm")
    for x in s.dugumler:
        if isinstance(x, ast.Assign) and ast.unparse(x.targets[0]) == "sonra":
            yield s.kalip(x, ULASIM, s.sabitler(x.lineno)["once"], x.value)
    for ad, kapi, hedef in [
        ("dalga27_x86", "calistir_dalga27_acilis", KABUK),
        ("uart/dalga36_guc_harness", "calistir_dalga36_guc", KABUK),
        ("uart/dalga44_donanim", "dalga44-donanim", KABUK),
        ("uart/dalga44_psci", "dalga44-psci", ARM),
        ("uart/dalga44_yeniden", "dalga44-yeniden", KABUK),
        ("fs/dalga47_acilis_olcum", "dalga47-rapor", KABUK),
        ("fs/dalga48_acilis", "dalga48-erken", KABUK),
    ]:
        yield from cagrilar("tests/drivers/"+ad+".sh", kapi, [hedef])
    yield from cagrilar("test/bm_x86_guc_harness.sh", "calistir_bm_x86_guc",
                        ["test/ornekler/kem_os_x86_guc.kem"])
    for s in gomulu("tests/drivers/fs/dalga47_x86.sh", "dalga47-rapor"):
        for x in s.dugumler:
            if isinstance(x, ast.Assign) and ast.unparse(x.targets[0]) == "yeni":
                yield s.kalip(x, KABUK, s.sabitler(x.lineno)["yer"], x.value)
    for ad, kapi, *hedefler in [
        ("ag_arp_sessiz", "calistir_bm_x86_ag_l3", KABUK),
        ("dalga43_arm", "dalga43-arm", RAMFB),
        ("dalga43_etki_olcum", "dalga43-etki-olcum", MASA),
        ("dalga43_profil", "dalga43-profil", MASA, MASA),
        ("dalga43_surec", "dalga43-cokme", KABUK),
        ("dalga43_tarayici", "dalga43-tarayici", "test/kullanici/indir.kem", "test/kullanici/indir.kem"),
        ("dalga46_arm_tani", "dalga46-arm-tani", "boot/start_aarch64.S", ARM, (ARM, 2), ARM),
        ("dalga48_guvenli", "dalga48-guvenli", KABUK, KABUK),
        ("dalga48_http_ps2", "dalga48-http-ps2", KABUK),
        ("dalga56_oz_konuk", "dalga56-oz", "test/kullanici/parcalar/ir_x86_64.kem"),
        ("dalga63", "dalga63-ahci", KABUK, (KABUK, 2), (KABUK, 2), KABUK, (KABUK, 2)),
        ("dalga64_test", "test-dalga64", "test/kullanici/merhaba.kem"),
        ("dalga71_hda", "calistir_bm_x86_hda_acilis", (KABUK, 2)),
        ("ekran139", "calistir_masa139", "tests/qemu/kare135.kem.in"),
        ("masa117", "calistir_masa_eslik117", MASA),
        ("omur105", "calistir_omur105", KABUK, KABUK),
    ]:
        yield from cagrilar("tests/qemu/"+ad+".py", kapi, hedefler)
    s = Sinama("tests/qemu/gecis115.py", "calistir_gecis115")
    for x, (a, b) in s.dongu("ara", "yerine"):
        yield s.kalip(x, KABUK, a, b)
    for x in s.cagrilar("replace"):
        if isinstance(x.args[0], ast.Constant):
            yield s.kalip(x, s.yol, *x.args, bolum="DURAK")


def tablolar():
    from kalip import Kalip

    s = Sinama("tests/qemu/gorev_bellek_kahin.py")
    tablo, = (x.value for x in s.agac.body if isinstance(x, ast.Assign)
              and ast.unparse(x.targets[0]) == "SABOTAJ")
    for ad, satir in zip(tablo.keys, tablo.values):
        for mimari, hedef in [("arm", ARM), ("x86", "build/kem_os_x86_comb.kem")]:
            if "-" in ad.value and not ad.value.endswith("-"+mimari):
                continue
            for x in satir.elts[1].elts:
                yield s.kalip(x, hedef, *x.elts, kapi=f"calistir_bm_{mimari}_gorev_bellek",
                              bolum="tahliye" if satir.elts[0].value == "DONGU" else "")
    s = Sinama("tests/qemu/cekirdek_sinir_kahin.py")
    tablo, = (x.value for x in s.agac.body if isinstance(x, ast.Assign)
              and ast.unparse(x.targets[0]) == "BOZMA")
    for satir in tablo.values:
        for mimari, hedef in [("arm", ARM), ("x86", "build/kem_os_x86_comb.kem")]:
            if mimari in deger(satir.elts[0], {}):
                for x in satir.elts[2].elts:
                    yield s.kalip(x, hedef, *x.elts, kapi=f"calistir_bm_{mimari}_sinir")
    s = Sinama("tests/qemu/arm_vfs_kahin.py", "calistir_arm_boru_ayir")
    tablo, = (x.value for x in s.agac.body if isinstance(x, ast.Assign)
              and ast.unparse(x.targets[0]) == "BOZMA")
    for satir in tablo.values:
        for x in satir.elts[1].elts:
            yield s.kalip(x, ARM, *x.elts)
    s = Sinama("tests/qemu/yigin102.py", "calistir_arm_yigin102")
    yield from s.ciftler(ARM)

    s = Sinama("test/kesirli132/bozma.py")
    for x in s.tablo("KURALLAR"):
        yield s.kalip(x, "runtime/kem_kesirli.kem", *x.elts[1:])
    s = Sinama("tests/belge/bozma150.py", "elle→calistir_gramer150")
    for x in s.tablo("BOZMALAR"):
        yield s.kalip(x, *x.elts)
    s = Sinama("tests/stdlib/ornek.py", "ornek90")
    tablo, = (x.value for x in s.agac.body if isinstance(x, ast.Assign)
              and ast.unparse(x.targets[0]) == "DENEY")
    for ad, x in zip(tablo.keys, tablo.values):
        yield s.kalip(x, f"test/ornekler/{ad.value}90.kem", *x.elts[1:])
    s = Sinama("tests/belge/dil_test.py", "calistir_dil_tanimi")
    for x, (a, b) in s.dongu("once", "sonra"):
        yield s.kalip(x, "belgeler/dil/gramer.md", a, b, adet=2 if s.hesapla(a) == '"işlev"' else 1, sayiyor=False)
    for x in s.cagrilar("replace"):
        if ast.unparse(x.func.value) in ("metin", "kem"):
            hedef = "selfhost/codegen.kem" if x.func.value.id == "kem" else "belgeler/dil/gramer.md"
            yield s.kalip(x, hedef, *x.args, sayiyor=False)
    s = Sinama("tests/drivers/kilavuz137/belge.py", "kilavuz137_belge")
    kilavuz = "belgeler/KEMGU_OS_Kullanici_Kilavuzu.md"
    for x in s.tablo("deneyler"):
        ad, eski, yeni, _ = s.hesapla(x)
        if ad in ("ileti kaynağı", "yineleme"):
            continue  # Biri kümeden çıkarma, diğeri bölüm ekleme.
        hedef = {"eylem kaynağı": MASA, "tablo": kilavuz}.get(ad, "belgeler/kullanici/ilk_gun.md")
        yield s.kalip(x, hedef, eski, yeni, adet={"tuş": 2, "menü": 3, "ileti": 2}.get(ad, 1), sayiyor=False)
    s = Sinama("tests/belge97/sabotaj.py", "belge97")
    yield from s.ciftler("belgeler/KEMGU_OS_Syscall_ABI.md")
    for x in s.cagrilar("degistir"):
        ad, a, b = x.args
        if ad.id == "sis":
            continue
        hedef = {"belge": kilavuz, "dal": ORTAK, "notlar": "belgeler/Surum_Notlari_1.0.md",
                 "ag": "belgeler/KEMGU_OS_Ag.md", "kabuk": "test/ornekler/kem_os_x86_kabuk.kem"}[ad.id]
        if isinstance(a, ast.Name):
            desen, = s.cagrilar("findall")
            a, = re.findall(s.hesapla(desen.args[0]), oku(hedef), re.M)
        yield s.kalip(x, hedef, a, b, bolum="KX_SIS_KAPAT" if ad.id == "dal" else "")
    s = Sinama("tests/drivers/kripto/dalga36_kripto_kahin.py")
    for x in s.cagrilar("replace"):
        dosya = {"sifre": "sifre", "cekirdek": "cekirdek/sifre_cekirdek", "sha512": "sha512", "dosya": "egri25519"}.get(ast.unparse(x.func.value))
        if dosya:
            yield s.kalip(x, f"stdlib/kripto/{dosya}.kem", *x.args)
    yield from cagrilar("test/kullanici_onbellek_test.py", "calistir_kullanici_onbellek147",
                        ["test/kullanici/merhaba.kem"]*2)
    yield from cagrilar("tests/belge/kullanici_test.py", "belge92", [MASA])
    for s in gomulu("test/bm_x86_uefi_harness.sh", "calistir_bm_x86_uefi"):
        for x in s.cagrilar("replace"):
            if ast.unparse(x.func) != "s.replace":
                continue
            a, b = x.args
            if "sys.argv" in ast.unparse(b):
                yield s.kalip(x, "runtime/kem_tahliye.kem", a, ast.unparse(b),
                              neden="Tahliye eşiği çağıranın seçtiği sayıya bağlı")
            else:
                hedef = ("test/ornekler/kem_os_x86_blok_ortak.kem" if a.id == "arama"
                         else "runtime/mimari/x86_64/kem_kilit_hw.kem")
                yield s.kalip(x, hedef, *x.args)
    yol = "test/artimli_harness.sh"
    for no, satir in enumerate(oku(yol).splitlines(), 1):
        if satir.startswith("sed -i "):
            eski, yeni, ad = re.fullmatch(r"""sed -i 's/([^/]+)/([^/]*)/' "\$P/([\w.]+)" """.strip(), satir).groups()
            yield Kalip(yol, no, "test/artimli/"+ad, eski, yeni, "calistir_artimli", sayiyor=False)
    for s in gomulu("test/yigin_geri_harness.sh", "calistir_yigin_geri"):
        for x in s.cagrilar("replace"):
            yield s.kalip(x, "test/cg_korpus/cg_kosul_yigin.kem", *x.args)
    for s in gomulu("test/ag_kosum_harness.sh", "calistir_ag_kosum"):
        for x in s.cagrilar("replace"):
            for yol in re.findall(r'^kosum .*? (test/ag/\S+\.kem)', oku(s.yol), re.M):
                yield s.kalip(x, yol, x.args[0], ast.unparse(x.args[1]),
                              neden="Bağlantı noktası çalışma anında seçiliyor")
    for no, satir in enumerate(oku("Makefile").splitlines(), 1):
        if "sub(/main/" in satir:
            desen, yeni = re.search(r"@awk '/(.*?)/ .*?sub\(/main/, \"(\w+)\"", satir).groups()
            yield Kalip("Makefile", no, ARM, desen, yeni, "calistir_arm_zaman_orani", bolum="desen")

def olcumler():
    s = Sinama("tests/drivers/uart/sira89.py", "calistir_arm_girdi89")
    yield from s.ciftler(ARM, bolum="ramfb")
    s = Sinama("tests/drivers/fs/dalga49_acilis_olcum.py")
    for x in s.cagrilar("replace"):
        yield s.kalip(x, KABUK, *x.args, sayiyor=False)
    s = Sinama("tests/drivers/ag/dalga39_https_olcum.py", "dalga39-https-olcum")
    for x in s.cagrilar("degistir"):
        a, b, c = x.args
        ad = ast.unparse(a)
        if ad.startswith("Path(") or ad == "birlesik":
            hedef = ARM
        elif ad == "indir":
            hedef = "test/kullanici/indir.kem"
        elif ad == "kod":
            hedef = TLS
        else:
            hedef = "runtime/kullanici/x86_64/kem_tls.kem"
        if ast.unparse(c) == "modul":
            yield s.kalip(x, hedef, b, "build::<geçici>::tls_olcum", neden="Modül yolu geçici dizine bağlı")
        else:
            yield s.kalip(x, hedef, b, c)

    s = Sinama("tests/qemu/parca117.py", "calistir_dosya_parca117")
    dongu, = (x for x in s.dugumler if isinstance(x, ast.For) and ast.unparse(x.target) == "no")
    for x in s.cagrilar("replace"):
        hedef = s.sabitler(x.lineno)["sis"]
        if ast.unparse(x.args[0]) == "yer":
            for no in s.hesapla(dongu.iter):
                yer = deger(dongu.body[0].value, {"no": no})
                yield s.kalip(x, hedef, yer, deger(x.args[1], {"yer": yer}))
        else:
            yield s.kalip(x, hedef, *x.args)
    s = Sinama("tests/qemu/kabul120.py", "calistir_masa_kabul120")
    for x in s.cagrilar("replace"):
        ad = ast.unparse(x.func.value)
        if ad == "kod":
            yield s.kalip(x, KABUK, *x.args)
        elif ad == "ek" and not s.hesapla(x.args[0]).startswith("@"):
            yield s.kalip(x, "tests/qemu/masa120.kem.in", *x.args, sayiyor=False)
        elif ad == "metin":
            dongu, = (d for d in s.dugumler if isinstance(d, ast.For)
                      and isinstance(d.iter, ast.Tuple) and x in ast.walk(d))
            for v in s.hesapla(dongu.iter):
                if dongu.target.id == "ad":
                    say = deger(dongu.body[0].value, {"ad": v})
                    yield s.kalip(x, "test/ornekler/kem_os_x86_blok_ortak.kem",
                                  say, deger(x.args[1], {"say": say}))
                else:
                    yield s.kalip(x, VFS, deger(x.args[0], {"s": v}), x.args[1], sayiyor=False)

    s = Sinama("tests/qemu/tus141.py", "calistir_masa141")
    for x in s.cagrilar("ekle"):
        a, b = x.args
        ek = oku("tests/qemu/"+s.hesapla(b.func.value.args[0])) if isinstance(b, ast.Call) else s.hesapla(b)
        yield s.kalip(x, MASA, a, ek+s.hesapla(a))
    s = Sinama("tests/qemu/kesinti93.py", "kesinti93")
    x, = s.cagrilar("replace")
    adimlar, = (d.iter for d in s.dugumler if isinstance(d, ast.For) and ast.unparse(d.target) == "adim")
    ek, = (d.value for d in s.dugumler if isinstance(d, ast.Assign) and ast.unparse(d.targets[0]) == "ek")
    for adim in s.hesapla(adimlar):
        alan = dict(s.sabitler(x.lineno), ek=deger(ek, {"adim": adim}))
        yield s.kalip(x, alan["kaynak"], x.args[0], deger(x.args[1], alan))
    s = Sinama("tests/qemu/rpi_kuyruk_derle.py")
    for x, (a, b) in s.dongu("yer", "ek"):
        yield s.kalip(x, "test/bare_metal/smp_queue_arm.c", a, s.hesapla(a)+" "+s.hesapla(b))
    s = Sinama("tests/qemu/bellek111.py", "calistir_bellek111")
    duz, diger, nc = s.cagrilar("degistir")
    for ad in s.sabitler(duz.lineno)["ADLAR"]:
        x = duz if ad == "duzenle" else diger
        yield s.kalip(x, "test/kullanici/"+ad+".kem", *x.args[1:],
                      kapi="calistir_bellek111_uzun" if ad == "masaustu" else s.kapi)
    yield s.kalip(nc, "tests/qemu/bellek111.kem.in", *nc.args[1:], bolum="nc")

    for s in gomulu("tests/drivers/fs/dalga46_acilis_olcum.sh", "dalga46-acilis-olcum"):
        bas, son, govde, once, imza, yol = s.cagrilar("degistir")
        for x in s.cagrilar("aralik"):
            adlar = dict(zip(("bas", "son", "ad"), map(s.hesapla, x.args)))
            aralik, = (n for n in s.dugumler if isinstance(n, ast.FunctionDef) and n.name == "aralik")
            ek = deger(aralik.body[1].value, adlar)
            if x.keywords:
                ek = deger(aralik.body[2].body[0].value, {"ek": ek})
            for c in (bas, son):
                yield s.kalip(x, KABUK, *(deger(a, dict(adlar, ek=ek)) for a in c.args))
        for x, (ad, cagri) in s.dongu("ad", "cagri"):
            adlar = {"ad": s.hesapla(ad), "cagri": s.hesapla(cagri)}
            dongu, = (d for d in s.dugumler if isinstance(d, ast.For) and x in ast.walk(d))
            yer = deger(dongu.body[0].value, adlar)
            yield s.kalip(x, KABUK, yer, deger(govde.args[1].args[1], adlar),
                          bolum="kd_tani_"+("koy" if adlar["ad"] == "yaz" else "flush"))
        yield s.kalip(once, KABUK, *once.args)
        gc = s.sabitler(imza.lineno)["gc"]
        yield s.kalip(imza, gc, *imza.args)
        yield s.kalip(yol, "test/bm_x86_uefi_harness.sh", gc, ast.unparse(yol.args[1]),
                      neden="Sınama kopyasının geçici yolu koşumda seçiliyor")

    s = Sinama("tests/yuk/uart_tikanma.py", "calistir_yuk_arac")
    yield from s.ciftler(s.sabitler(len(s.kod.splitlines())+1)["KAYNAK"])
    s = Sinama("tests/drivers/d70/olcum.py", "olcum-dalga70")
    for x in s.cagrilar("replace"):
        if ast.unparse(x.func.value) == "s":
            for hedef in (KABUK, ARM):
                yield s.kalip(x, hedef, *x.args)
    for yol, kapi, hedef in [
        ("omur140/yon", "calistir_omur140", "runtime/kullanici/ortak/kem_ssh_yon.kem"),
        ("tampon144/olc", "calistir_tampon144", MASA),
    ]:
        s = Sinama(f"tests/drivers/{yol}.py", kapi)
        for x in s.cagrilar("degis"):
            yield s.kalip(x, hedef, *x.args[1:])

    yol = "tests/drivers/uygulama/duzenle_pano_harness.sh"
    for s in gomulu(yol, "calistir_duzenle_pano"):
        atama, = (a for a in s.dugumler if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Tuple)
                   and isinstance(a.value, ast.Call) and ast.unparse(a.value.func).endswith(".encode"))
        baytlar = dict(zip((a.id for a in atama.targets[0].elts), s.hesapla(atama.value).encode(), strict=True))
        for x in s.cagrilar("replace"):
            yield s.kalip(x, "tests/drivers/uygulama/duzenle_pano_test.kem.in",
                          x.args[0], str(baytlar[x.args[1].args[0].id]), sayiyor=False)
    yol = "test/e4k_harness.sh"
    kaynaklar = re.findall(r"--llvm (test/e4k/\S+\.kem) >[^\n]*\n\s*python3 -", oku(yol))
    for s, kaynak in zip(gomulu(yol, "calistir_e4k_bellek"), kaynaklar, strict=True):
        for x in s.cagrilar("replace"):
            yield s.kalip(x, kaynak, *x.args[:2], sayiyor=False, bolum="üretilen",
                          neden="Geçici LLVM çıktısındaki giriş işlevi")
    s = Sinama("test/yukleyici138/sinama.py", "calistir_yukleyici138")
    for x in s.cagrilar("replace"):
        if ast.unparse(x.func.value) == "kaynak":
            yield s.kalip(x, "selfhost/codegen.kem", *x.args)
        else:
            yield s.kalip(x, "m0.kem", *x.args, bolum="üretilen", sayiyor=False,
                          neden="Çalışma anında üretilen yükleyici grafiği")
    s = Sinama("tools/belge/ornek_test.py", "calistir_kitap")
    for x in s.cagrilar("replace"):
        alici = x.func.value
        while isinstance(alici, ast.Call):
            alici = alici.func.value
        if alici.id == "ders":
            hedef = "belgeler/kitap/15-hatalar.md"
            adet = 2 if s.hesapla(x.args[0]) == "T001" else 1
            yield s.kalip(x, hedef, *x.args, sayiyor=False, adet=adet)
        elif isinstance(x.args[1], ast.JoinedStr):
            dongu, = (d for d in s.dugumler if isinstance(d, ast.For) and x in ast.walk(d))
            for yol in s.hesapla(dongu.iter):
                yield s.kalip(x, s.yol, x.args[0], deger(x.args[1], {"yol": yol}),
                              bolum=alici.id, sayiyor=False)
        else:
            yield s.kalip(x, s.yol, *x.args, bolum=alici.id, sayiyor=False)

    s = Sinama("test/hedef131/bozma.py", "hedef131-kanit")
    for x in s.cagrilar("degistir", "replace"):
        if ast.unparse(x.func) in ("replace", "ir.replace"):
            continue
        if ast.unparse(x.func) == "t.komut.replace":
            yield s.kalip(x, "Makefile", *x.args, bolum="_kem_os_x86_derle", sayiyor=False)
        elif ast.unparse(x.args[0]) == "t.komut":
            yield s.kalip(x, "Makefile", x.args[1], ast.unparse(x.args[2]), bolum="_kem_os_x86_derle",
                          sayiyor=False, neden="Ek kaynak geçici dizinde oluşturuluyor")
        else:
            adlar = s.sabitler(x.lineno)
            bicim = next((d for d in s.dugumler if isinstance(d, ast.For) and x in ast.walk(d)), None)
            for _, yeni in s.hesapla(bicim.iter) if bicim else [(None, None)]:
                yield s.kalip(x, "ARM IR" if x.args[0].id == "a" else "ELF IR", s.hesapla(x.args[1]),
                              deger(x.args[2], dict(adlar, yeni=yeni)), sayiyor=False, bolum="üretilen",
                              neden="LLVM imzası geçici IR içinde aranıyor")
    s = Sinama("tests/drivers/ag/dalga37_arm_olcum_qemu.py", "calistir_dalga37_sftp_olcum")
    yama, = s.cagrilar("replace")
    for x, (yer, deger_adi) in s.dongu("yer", "deger"):
        yield s.kalip(x, "tests/drivers/ag/dalga37_arm_olcum_konuk.kem.in",
                      deger(yama.args[0], {"yer": s.hesapla(yer)}), ast.unparse(deger_adi),
                      sayiyor=False, neden="Konuk şablonu çalışma anında dolduruluyor")

    for yol, kapi, hedef, desen in [
        ("test/cekirdek_onbellek_harness.sh", "calistir_cekirdek_onbellek",
         "test/ornekler/kem_os_x86_ekran.kem", r'sub\(/(.*?)/,"(.*?)"\)'),
        ("tests/drivers/dalga24_kabuk_harness.sh", "calistir_tcp_coklu",
         "tests/drivers/ag/tcp_coklu_konuk.kem.in", r"sed 's/([^/]+)/([^/]*)/'"),
    ]:
        m, = re.finditer(desen, oku(yol))
        yield Kalip(yol, oku(yol).count("\n", 0, m.start())+1, hedef, m[1], m[2], kapi,
                    sayiyor=False, bolum="desen")

    s = Sinama("tests/drivers/dosya119.py", "qemu-dosya119")
    dosya = "stdlib/dosya.kem"
    bosalt, liste, yol = s.cagrilar("replace")
    yield s.kalip(bosalt, dosya, *bosalt.args)
    ara, = (x for x in s.cagrilar("findall") if ast.unparse(x.args[1]) == "kod")
    yer, = re.findall(s.hesapla(ara.args[0]), oku(dosya), re.M | re.S)
    yield s.kalip(liste, dosya, yer, deger(liste.args[1], {"liste": yer}))
    for hedef in (yol.args[1].body, yol.args[1].orelse):
        yield s.kalip(yol, "test/stdlib/dalga119/konuk.kem.in", yol.args[0], hedef, adet=2, sayiyor=False)

    s = Sinama("tests/qemu/ag_tablo_imaj.py", "calistir_bm_x86_nic")
    x, = s.cagrilar("replace")
    adlar = s.sabitler(x.lineno)
    adlar["fikstur"] = oku("tests/qemu/ag_tablo_fikstur.kem")
    yield s.kalip(x, adlar["p"], x.args[0], deger(x.args[1], adlar))

    for ad, kapi in [("dalga52_kemgu_kahin", "dalga52-token"), ("dalga53_llvm", "dalga53-llvm")]:
        s = Sinama("tests/qemu/"+ad+".py", kapi)
        for x in s.cagrilar("replace"):
            if ast.unparse(x.func.value) == "kod":
                yield s.kalip(x, "runtime/mimari/x86_64/kullanici/kem_kullanici_arac.kem", *x.args)
    s = Sinama("tests/qemu/dalga54_olcum.py", "dalga54-olcum")
    sil, ek = s.cagrilar("replace")
    dongu, = (d for d in s.dugumler if isinstance(d, ast.For) and sil in ast.walk(d))
    for satir in dongu.iter.elts:
        yield s.kalip(satir, KABUK, satir, sil.args[1])
    yield s.kalip(ek, KABUK, *ek.args, sayiyor=False)
    s = Sinama("tests/qemu/dalga53_ilk_acilis_olcum.py", "dalga53-acilis-olcum")
    for x in s.cagrilar("replace"):
        adlar = s.sabitler(x.lineno)
        if x.args[0].id == "SON":
            yield s.kalip(x, MASA, x.args[0], adlar["SON"]+adlar["olcum"].rstrip())
        else:
            sec, = (d for d in s.dugumler if isinstance(d, ast.IfExp) and ast.unparse(d.body) == "BAS")
            ek, = (d for d in s.dugumler if isinstance(d, ast.AugAssign) and ast.unparse(d.target) == "baslangic")
            for gecikme in ("", s.hesapla(ek.value)):
                for sorgu in (sec.body, sec.orelse):
                    yield s.kalip(x, MASA, x.args[0], adlar["baslangic"]+gecikme+s.hesapla(sorgu))
    for ad, belge in (("ir", "sinir"), ("deney", "ses"), ("metin", "metin")):
        s = Sinama(f"tools/derleme/{ad}121.py")
        hedef = f"docs/drivers/codex121/{belge}.kem"
        for x in s.cagrilar("replace"):
            if ad == "metin":
                dongu, = (d for d in s.dugumler if isinstance(d, ast.For) and x in ast.walk(d))
                for isim in s.hesapla(dongu.iter):
                    if isim != "pgm":
                        yeni = deger(x.args[1], {"ad": isim})
                        if yeni != s.hesapla(x.args[0]):  # alan özgün karşılaştırma kolu.
                            yield s.kalip(x, hedef, x.args[0], yeni, sayiyor=False)
            else:
                yield s.kalip(x, hedef, *x.args, sayiyor=False)

    s = Sinama("tools/derleme/dosya119.py", "dosya119")
    for d in s.dugumler:
        if isinstance(d, ast.For) and ast.unparse(d.target) == "ad" and isinstance(d.iter, ast.Tuple):
            for ad in s.hesapla(d.iter):
                desen = re.compile(deger(d.body[0].value.args[0], {"ad": ad}), re.M | re.S)
                asil, = desen.findall(oku("stdlib/dosya.kem"))
                kopya, = desen.findall(oku("test/stdlib/dalga119/once.kem.in"))
                yield s.kalip(d, "stdlib/dosya.kem", asil, kopya)
    s = Sinama("tools/kapi/kurulum.py", "calistir_kurulum")
    for x, (sayi,) in s.dongu("sayi"):
        yama, = (c for c in s.cagrilar("replace") if ast.unparse(c.func.value) == "kaynak")
        yeni = deger(yama.args[1], {"sayi": s.hesapla(sayi)})
        if s.hesapla(yama.args[0]) != yeni:  # İlk çalıştırma temiz karşılaştırma.
            yield s.kalip(x, "README.md", yama.args[0], yeni, sayiyor=False, bolum="örnek")
    s = Sinama("tests/qemu/izgara135.py", "calistir_masa135")
    tablo, = s.cagrilar("dict")
    yama, = s.cagrilar("replace")
    adetler = dict(GEN=4, YUK=3, ARTI=2, SAG=1, ADET=3, SON=4)
    boyut, = (d.value for d in s.dugumler if isinstance(d, ast.Assign)
              and ast.unparse(d.targets[0]) == "(g, y)")
    for _, (w, h) in s.dongu("w", "h"):
        g, y = deger(boyut, {"w": s.hesapla(w), "h": s.hesapla(h)})
        for alan in tablo.keywords:
            n = deger(alan.value, {"g": g, "y": y})
            yield s.kalip(alan, "tests/drivers/masa135/izgara_test.kem.in",
                          deger(yama.args[0], {"ad": alan.arg}), deger(yama.args[1], {"n": n}),
                          adet=adetler[alan.arg], sayiyor=False)
    for ad in ("rsa", "x509", "zincir", "pem"):
        taban = "tests/drivers/kripto/dalga39_"+ad
        s = Sinama(taban+"_kahin.py", "dalga39-"+("der-x509" if ad == "x509" else ad))
        for x in s.cagrilar("replace"):
            if ast.unparse(x.func.value) != "kaynak":
                continue
            if isinstance(x.args[0], ast.JoinedStr):
                yerler = [deger(x.args[0], {"ad": s.hesapla(a)}) for _, (a,) in s.dongu("ad")]
            else:
                yerler = [s.hesapla(x.args[0])]
            for yer in yerler:
                yield s.kalip(x, taban+"_test.kem.in", yer, ast.unparse(x.args[1]), sayiyor=False,
                              neden="Vektör veya dosya yolu konak sınamasında oluşuyor")
