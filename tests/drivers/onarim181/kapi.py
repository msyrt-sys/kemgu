"""Üretim gövdelerini yerel saat, aygıt ve kullanıcı belleği modellerine bağla."""
from pathlib import Path
import subprocess
import tempfile

DIZIN = Path(__file__).parent
ARM = Path("runtime/mimari/arm64")
X86 = Path("runtime/mimari/x86_64")


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def kes(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def govde(s, ad):
    i = s.index("işlev " + ad + "(")
    return s[i:s.index("\n}", i)+2] + "\n"


def dene(ad, kod):
    with tempfile.TemporaryDirectory(dir="build", prefix="onarim181-") as yer:
        dosya = Path(yer) / (ad + ".kem")
        dosya.write_text(kod, encoding="utf-8", newline="")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", dosya], check=True, timeout=60)


def yigin(kod):
    # Üretim gövdeleri model yığını kullanır.
    for ad, yerel in (("malloc(", "yigin181("), ("free(", "iade181("), ("memset(", "sil181(")):
        kod = kod.replace(ad, yerel)
    return kod + oku(DIZIN / "yigin.kem.in")


def x86():
    kaynak = oku(X86 / "kem_apic_hw.kem")
    s = govde(kaynak, "smp_baslat")
    ap = govde(kaynak, "kem_ap_giris")
    kod = "çıplak işlev yayin181(k: tam64,id: tam64) {\n"
    kod += kes(ap, "        kem_mmio_yaz64(k+40,id);", "        smp_acilis_dene(no);") + "}\n"
    dene("sipi", kod + oku(DIZIN / "sipi.kem.in") + s[s.index("        no = 1;"):])


def soket():
    v = oku(ARM / "kem_vfs_hw.kem")
    m = oku("runtime/kem_ag_arm.kem")
    ortak = oku("test/ornekler/kem_os_vfs_ortak.kem")
    kod = kes(ortak, "sabit SK_ADET:", "işlev sk_port_bul(")
    kod += kes(v, "sabit SK_ADIM:", "yapı AvElfAg")
    kod += yigin(kes(v, "sabit AV_HALKA_RX:", "işlev av_elf_ag_kur("))
    kod += govde(v, "av_ag_pompa") + govde(v, "av_ag_birak")
    if "işlev av_ag_ilerlet(" in v:
        kod += govde(v, "av_ag_ilerlet")
    tur = kes(govde(v, "av_is_adim"), "-> mantıksal {", "// Aynı turda hazır ELF")
    kod += "işlev tur181(d: &değişken KabukDisk) " + tur + "ver doğru; }\n"
    if "işlev arm_ag_tx_hazir(" in m:
        kod += govde(m, "arm_ag_tx_hazir")
    kod += govde(v, "av_tcp_oku") + govde(v, "av_tcp_girdi") + govde(m, "arm_ag_oku")
    if "işlev arm_ag_tcp_cikar(" in m:
        kod += govde(m, "arm_ag_tcp_cikar")
    kod += govde(m, "atls_tcp_adim")
    abi = govde(v, "av_elf_tcp")
    kod += """işlev oku181(v: &değişken AvElfAg,k: tam64,d: tam64) -> tam64 {
    güvensiz {
        değişken num: tam64=79; değişken c: tam64=0;
        değişken s: tam64=k+832; değişken t: tam64=0;
        değişken p: *TcpBag=(k+AV_BAG) olarak *TcpBag;
        değişken b: TcpBag=*p;
""" + abi[abi.index("        eğer num!=78"):]
    dene("soket", kod + oku(DIZIN / "soket.kem.in"))


def arm():
    s = oku(ARM / "kem_smp_hw.kem")
    kod = kes(s, "çıplak işlev kas_kosan_sure", "çıplak işlev kas_baslat")
    kod += oku(DIZIN / "arm.kem.in")
    kod += kes(s, "        değişken aff: tam64 = kg_oku64(p + 8);", "// Aynı duvar saati")
    dene("arm", kod)


def orta():
    s = oku(ARM / "kem_smp_hw.kem")
    # BSP'nin CPU_ON döngüsü ve AP'nin gerçek yayın/IRQ sırası.
    model = oku(DIZIN / "arm.kem.in")
    model = model[:model.index("işlev main()")] + model[model.index("çıplak işlev kos181"):]
    kod = kes(s, "çıplak işlev kas_kosan_sure", "çıplak işlev kas_baslat") + model
    kod += kes(s, "        değişken aff: tam64 = kg_oku64(p + 8);", "// Aynı duvar saati")
    if "işlev kas_hazirla(" in s:
        kod += "çıplak " + govde(s, "kas_baslat")
        kod += "çıplak işlev kas_hazirla() -> tam64 { ver kos181(3); }\n"
    else:
        kod += "işlev kas_baslat() -> tam64 { ver kos181(3); }\n"
    kod += oku(DIZIN / "orta.kem.in")
    # dc cvac döngüsünün cmp komutu dış döngünün koşulunu ezmemeli.
    temizle = kes(s, "1: dc cvac", " } }")
    if "cmp " in temizle and '~{cc}' not in temizle and "kas_hazirla(" in s:
        raise ValueError("AP kayıt temizliğinde koşul bayrakları eksik")
    ap = govde(s, "kem_arm_ap")
    kod += kes(ap, "    kg_yaz64(p + 184, aralik);", "    iken doğru {") + "}\n"
    dene("orta", kod)


def ortak():
    v = oku(ARM / "kem_vfs_hw.kem")
    m = oku("runtime/kem_ag_arm.kem")
    kod = kes(v, "sabit AV_TCP_HALKA:", "işlev av_ag_yuva(")
    kod = yigin(kod.replace("malloc(boy)", "ayir181(boy)"))
    kod += govde(v, "av_ag_baglan")
    if "işlev arm_ag_ham_oku(" in m:
        kod += govde(m, "arm_ag_oku")
    else:
        kod += "işlev arm_ag_oku(a: &değişken ArmAg) -> tam32 { ver arm_ag_ham_oku(a); }\n"
    dene("ortak", kod + oku(DIZIN / "ortak.kem.in"))


def dar():
    s = oku("drivers/ag/bayt.kem")
    # Karışık genişlikte veya geçersiz aralıkta yerleşik denetimler kalmalı.
    bolum = govde(s, "ag_kopyala")
    nokta = "dizi_yaz(hedef,h+i,dizi_al(kaynak,k+i))"
    if bolum.count(nokta) != 1:
        raise ValueError("Kopya sayacı bağlanamadı")
    say = bolum.replace(nokta, "yavas181=yavas181+1; " + nokta)
    dene("dar", s.replace(bolum, say) + oku(DIZIN / "dar.kem.in"))


def uyari():
    v = oku(ARM / "kem_vfs_hw.kem")
    parca = kes(govde(v, "av_is_kos"), "        y.cevrim=y.cevrim+kgic_sayac()-bas;", "        dizi_yaz(p.isler,i,y); ver;")
    dene("uyari", govde(v, "av_ag_bekle") + oku(DIZIN / "uyari.kem.in") + parca + "    ver y.sonraki;\n}\n")


def http():
    s = oku("runtime/kem_ag_arm.kem")
    kod = kes(s, "yapı ArmAgAkis", "işlev arm_ag_veri_al")
    model = oku(Path("tests/drivers/hiz176/http.kem.in"))
    dene("http", kod + model[:model.index("işlev main()")] + oku(DIZIN / "http.kem.in"))


def hpet():
    apic = oku(X86 / "kem_apic_hw.kem")
    kod = kes(apic, "  değişken periyot: tam64 = (fark", "  eğer periyot < 100")
    dene("hpet", oku(DIZIN / "hpet.kem.in") + kod + "  ver periyot;\n}\n")


def sayfa():
    s = govde(oku(X86 / "kem_bellek_harita.kem"), "uefi_sayfa_sifirla")
    # rep stosq yerine sayaç. Negatif denemede belleğe yazma yapılmaz.
    kod = "çıplak " + s[:s.index(" güvensiz { satıriçi_asm")] + " adet181=sozcuk;\n}\n"
    dene("sayfa", kod + oku(DIZIN / "sayfa.kem.in"))


if __name__ == "__main__":
    x86()
    soket()
    arm()
    dene("ahci", oku(DIZIN / "ahci.kem.in"))
    orta()
    ortak()
    dene("tcp", oku("drivers/ag/tcp.kem") + oku(DIZIN / "tcp.kem.in"))
    dar()
    uyari()
    http()
    hpet()
    sayfa()
