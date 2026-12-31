#!/usr/bin/env python3
"""Ayrı kullanıcı ELF'lerini gerçek QEMU ve OVMF ile sınar."""

from bekle import bekle, gozle, tam_seri
from protokol_suresi import BOSTA_GOZLEM
import argparse
import os
import re
from yuk170 import dilim_bekle
import struct
import subprocess
import time
from hashlib import sha256
from contextlib import contextmanager
from dalga12_imaj import veri_haricinde_ozet
from pathlib import Path

from dalga12_fat import Fat
from dalga12_kahin import Console, boot, fsck, sha, wait_for
from surec_imaj import BUYUK, GUNLUK, imajlar
import kaynak14_kahin
import v1_kahin
from usb14_imaj import dogrula as usb_dogrula
from kabuk14_kahin import kabuk14_kos
from duzenle_kahin import duzenle_kos, gezgin_kos, salt_gezgin
from dalga33_pencere_kahin import acpi_guc_dugmesi, pencere_kos, terminal_kos
from dalga42_masaustu_kahin import (MENU_DOSYASI, acilis_kos, belgeler_kos, cizim_kos, cubuk_kos,
                                  dosyalar_kos, duvar_kos, duvar_ornekleri, masa_belge_ornekleri,
                                  menu_kos, odak_kos, pencere_islemleri)
from uefi_kabuk_kahin import keys
from psf_kahin import font_yukle, glif_ciz, screendump, karsilastir


SAYFA = 4096
YUVALAR = 8
TABLOLAR = 10
CERCEVELER = 7 * 512 + TABLOLAR
ALAN = CERCEVELER * SAYFA
PENCERE = 0x54200000
YIGIN = 0x54F00000
KORUMA = 0x54E00000
NX = 1 << 63
ADRES = (1 << 52) - SAYFA
VARSAYILAN = ("baslat", "dosya", "buyuk", "yazma", "tus-usb", "tus-ps2",
             "bolme", "tekrar", "dosya", "yazma")


def kullanici_bellek(c, cr3, adres, boy):
    """Bir kullanıcı aralığını, her fiziksel eşlemeyi ayrı çevirerek oku."""
    sonuc = bytearray()
    while boy:
        taban = cr3 & ADRES
        for kay in (39, 30, 21, 12):
            konum = taban + ((adres >> kay) & 511) * 8
            deger, = struct.unpack('<Q', c.mem(konum, 8))
            assert deger & 1, (hex(adres), kay, hex(deger))
            taban = deger & ADRES
            if kay in (30, 21) and deger & 128:
                break
        maske = (1 << kay) - 1
        ofset = adres & maske
        parca = min(boy, maske + 1 - ofset)
        sonuc.extend(c.mem((taban & ~maske) + ofset, parca))
        adres += parca
        boy -= parca
    return bytes(sonuc)


def fiziksel_cerceve_haritasi(oku, ayirici):
    _, bitmap, _, toplam = struct.unpack("<3QI", oku(ayirici, 28))
    # KdlDizi başlığı { veri@0, boyut@8, kapasite@12, eleman_byte@16 }. [D-778] Yuva genişliği
    # BAŞLIKTAN okunur: dar eleman (dtam8) artık 1 bayt; eski düzen 4 bayttı (`[::4]` varsayımı
    # D-778'de bm_x86_kaynak ve bm_x86_ag_pc kapılarını yanlış "896 çerçeve" ile düşürmüştü).
    adres, boy, _kap, eb = struct.unpack("<QiiI", oku(bitmap, 20))
    assert boy == (toplam + 7) // 8
    adim = eb if eb in (1, 2) else 4
    bitler = oku(adres, boy * adim)[::adim]
    return bitler, toplam - sum(v.bit_count() for v in bitler)


class SurecConsole(Console):
    def input(self, text):
        tr = {"&": ("6", True), "ü": ("bracket_right", False), "ö": ("comma", False),
              "-": ("equal", False), "_": ("equal", True)}
        for harf in text + "\n":
            ad, shift = tr.get(harf, keys(harf))
            self.vurus(ad,'shift' if shift else None)

    def bosta_gozle(self, heap=True, seri=False):
        ilk=self.heap() if heap else None
        def saglam():
            if heap: assert self.heap()==ilk, 'boşta heap değişti'
            if seri: assert self.output()==self.expected, 'boşta seri değişti'
        gozle('süreç boşta',BOSTA_GOZLEM,saglam,surec=self.p)

    def sayi(self, sembol):
        return struct.unpack("<Q", self.mem(self.symbols[sembol], 8))[0]

    def bos_cerceve(self):
        return fiziksel_cerceve_haritasi(self.mem, self.sayi("uefi_surec_ayirici"))[1]


def e1000_dma_sayfalari(c):
    model, = struct.unpack('<I', c.mem(c.symbols['ag_model'], 4))
    if model == 0:
        return set()
    assert model in (1, 2, 3), model
    taban = c.sayi('ag_dma')
    assert taban and taban % SAYFA == 0, taban
    rx = [adres for adres, in struct.iter_unpack('<Q8x', c.mem(taban, 32*16))]
    tx = [adres for adres, in struct.iter_unpack('<Q8x', c.mem(taban+SAYFA, 32*16))]
    # python3 -c 'print((45056+2*32*2048)//4096)' → 43 sayfa.
    assert rx == list(range(taban+45056, taban+110592, 2048)), rx
    assert tx == list(range(taban+110592, taban+176128, 2048)), tx
    return set(range(taban//SAYFA, (tx[-1]+2048)//SAYFA))


def uefi_alan_denetle(c, taban):
    assert taban % SAYFA == 0 and taban >= 0x100000
    b = int(re.search(rb"BILGI_ADRES (\d+)", c.ser.read_bytes())[1])
    alan = struct.unpack("<24Q", c.mem(b, 192))
    harita = c.mem(alan[9], alan[10])
    kayitlar = [struct.unpack_from("<IIQQQQ", harita, i) for i in range(0, len(harita), alan[11])]
    konum = taban
    for t, _, bas, _, sayfa, nitelik in sorted(kayitlar, key=lambda k: k[2]):
        if t in (3, 4, 7) and not nitelik & NX and bas <= konum < bas + sayfa * SAYFA:
            konum = bas + sayfa * SAYFA
    assert konum >= taban + ALAN
    korunan = [(alan[14], alan[15]), (b, b + SAYFA), (alan[9], alan[9] + alan[16]),
               (alan[3], alan[3] + alan[4]), (alan[20], alan[21])]
    assert all(taban + ALAN <= lo or taban >= hi for lo, hi in korunan)


def etkin_tablolar(c, elf):
    # Birinci süreç toplandı. İkinci süreç klavye beklerken özel tabloları canlı.
    assert c.sayi("kxs_havuz_dolu") == 2
    # Bekleyen süreç işlemciyi bırakmıştır. Özel kök adresini kayıttan,
    # beklemeyi donanımın CR3 ve kullanıcı kipinden bağımsız olarak gözle.
    kayit = c.symbols["kdl_dilim_tablo"] + 272
    wait_for(c.p, lambda: int.from_bytes(c.mem(kayit + 160, 8), "little") == 7)
    taban = int.from_bytes(c.mem(kayit + 192, 8), "little")
    uefi_alan_denetle(c, taban)
    # Durum alanı ve CR3 farklı konuk talimatlarında yazılır. IRQ ile aynı
    # anda okursak bağlamı bırakmayı bitirene kadar bekle.
    def cekirdek_adres_alani():
        kayitlar = c.q.call("human-monitor-command", {"command-line": "info registers"})
        cr3 = int(re.search(r"CR3=([0-9a-fA-F]+)", kayitlar)[1], 16)
        return kayitlar if cr3 != taban else None
    regs = wait_for(c.p, cekirdek_adres_alani)
    assert int(re.search(r"EFER=([0-9a-fA-F]+)", regs)[1], 16) & 2048
    for ofset, indeksler in ((0, [0]), (1, [1]), (2, range((PENCERE >> 21) & 511, ((PENCERE >> 21) & 511) + 7))):
        tablo = struct.unpack("<512Q", c.mem(taban + ofset * SAYFA, SAYFA))
        for j, i in enumerate(indeksler):
            assert tablo[i] & (ADRES | 7) == (taban + (ofset + 1 + j) * SAYFA) | 7
        assert all(not g & 4 for j, g in enumerate(tablo) if j not in indeksler), "gözetmen dalı kullanıcıya açıldı"
    ph = struct.unpack_from("<Q", elf, 32)[0]
    n = struct.unpack_from("<H", elf, 56)[0]
    beklenen = {}
    for i in range(n):
        tip, bayrak, _, va, _, _, boy, _ = struct.unpack_from("<II6Q", elf, ph + i * 56)
        if tip == 1 and boy:
            for a in range(va, va + boy, SAYFA):
                beklenen[a] = (5 if bayrak == 5 else NX | (7 if bayrak == 6 else 5))
    beklenen.update((a, NX | 7) for a in range(0x54600000, KORUMA, SAYFA))
    beklenen.update((a, NX | 7) for a in range(YIGIN, 0x55000000, SAYFA))
    ptes = struct.unpack("<3584Q", c.mem(taban + 3 * SAYFA, 7 * SAYFA))
    for i, g in enumerate(ptes):
        a = PENCERE + i * SAYFA
        if a in beklenen:
            assert (g & (NX | 7)) == beklenen[a], (hex(a), hex(g), hex(beklenen[a]))
            assert (g & ADRES) == taban + (TABLOLAR + i) * SAYFA
        else:
            assert g == 0, (hex(a), hex(g))
    print("✓ QMP: bekleyen süreç, kullanıcı PTE izinleri, NX ve boş koruma sayfası", flush=True)


def tam_seri_bekle(c):
    tam_seri("süreç seri çıktısı", c.output, c.expected, c.p, 15)


def tus_kos(c, metin, elf):
    c.input(metin)
    hazir = b"SAAT OK\nTUS_HAZIR\n"
    c.expected += hazir
    c.akis += "> " + metin + "\n" + hazir.decode()
    tam_seri_bekle(c)
    etkin_tablolar(c, elf)
    c.bosta_gozle(heap=False,seri=True)
    for ad, bas in (("shift", True), ("a", True), ("a", False), ("shift", False),
                    ("bracket_left", True)):
        c.key(ad,bas)
    c.q.call("input-send-event", {"events": [{"type": "key", "data": {
        "down": False, "key": {"type": "qcode", "data": "bracket_left"},
    }}]})
    satirlar = (b"TUS 42 0 1 1\nTUS 30 65 1 1\nTUS 30 65 0 1\nTUS 42 0 0 0\n"
                b"TUS 26 287 1 0\n[tus.elf pid=2 cikis=0]\nKABUK_HAZIR\n")
    c.expected += satirlar
    c.akis += satirlar.decode()
    tam_seri_bekle(c)


def ekran_kos(c,usb_fare):
    komut = "calistir /diskler/usb0p2/bin/ekranden.elf"
    c.input(komut)
    c.akis += "> " + komut + "\nEKRAN_HAZIR\n"
    c.expected += b"EKRAN_HAZIR\n"
    tam_seri_bekle(c)
    w,h,px = screendump(c.q.f,c.w/'uygulama.ppm',c.q.response)
    renk = 0x203040
    beklenen = [renk]*(w*h)
    font = font_yukle()
    for i, harf in enumerate("Ağaç İş"):
        glif_ciz(beklenen,w,h,font,(5+i)*8,2*16,ord(harf),0xffffff,renk)
    for y in (78,79):
        for x in range(24,32):
            beklenen[y*w+x] ^= 0xffffff
    def ekran_farki():
        gen,yuk,pikseller=screendump(c.q.f,c.w/'uygulama.ppm',c.q.response)
        assert (gen,yuk)==(w,h)
        return karsilastir(pikseller,beklenen,w)
    bekle('uygulama pikselleri',ekran_farki,lambda fark:fark[0]==0,surec=c.p)
    if usb_fare:
        assert c.sayi("kh_iman") != 0, "xHCI MSI-X kurulmadı"
        once_irq = c.sayi("bh_bildirim")
    c.bosta_gozle(seri=True)
    def hareket(dx,dy,bas):
        olay = [{"type":"rel","data":{"axis":a,"value":v}} for a,v in (("x",dx),("y",dy))]
        if bas:
            olay.append({"type":"btn","data":{"button":"left","down":True}})
        c.q.call("input-send-event",{"events":olay})
    sembol='bh_bildirim' if usb_fare else 'ps2_irq12_sayi'
    once=c.sayi(sembol)
    hareket(-12,-7,False)
    bekle('ilk fare hareketi',lambda:c.sayi(sembol),lambda n:n>once,surec=c.p)
    hareket(12,7,True)
    if usb_fare:
        wait_for(c.p,lambda:c.sayi("bh_bildirim")>once_irq)
    sonuc = "[ekranden.elf pid=2 cikis=0]\nKABUK_HAZIR\n"
    c.expected += sonuc.encode()
    c.akis += sonuc
    tam_seri_bekle(c)


def bolme_kos(c):
    c.run("calistir /diskler/usb0p2/bin/bolme.elf",
          b"PANIK: sifira bolme\n[bolme.elf pid=2 cikis=134]\n")
    c.run("echo yasiyor", b"yasiyor\n")


def fd_yalitimi(c):
    c.run("yaz /ram/d19a.txt AX")
    c.run("yaz /ram/d19b.txt BZ")
    once = c.sayi("kxs_pid_son")
    # Üç dönüş kodu alt üç nibble, B'nin kendi dosyasından okuduğu bayt üsttedir.
    cocuk = (ord('B') << 12) | (9 << 8) | (9 << 4) | 9
    beklenen = (f"FD 3 {ord('A')} {cocuk} {ord('X')}\n"
                f"[surecden.elf pid={once+1} cikis=0]\n").encode()
    c.run("calistir /diskler/usb0p2/bin/surecden.elf fd-a", beklenen)
    assert c.sayi("kxs_pid_son") == once+2
    c.run("cat /ram/d19a.txt", b"AX\n")
    c.run("cat /ram/d19b.txt", b"BZ\n")
    print(f"FD YALITIM A={once+1} B={once+2} fd=3 EBADF=-9/-9/-9 A=AX B=BZ",flush=True)


def cocuk_kos(c, bos):
    # Aynı simgeyi iki canlı çocuğun gerçek PT yaprakları üzerinden oku.
    semboller = subprocess.check_output(
        ["llvm-nm", c.w / "kullanici/surecden.elf"], text=True)
    va = int(re.search(r"^([0-9a-f]+) [bB] surec_nobet$", semboller, re.M)[1], 16)
    komut = "calistir /diskler/usb0p2/bin/surecden.elf"
    c.input(komut)

    def iki_cocuk():
        assert b"[surecden.elf pid=2 cikis=" not in c.output(), "çocuklar ortak adres doğrulamasına ulaşamadı"
        kayitlar = c.mem(c.symbols["kdl_dilim_tablo"], 8 * 272)
        bulunan = []
        for i in range(8):
            durum, pid, _, _, cr3 = struct.unpack_from("<5Q", kayitlar, i * 272 + 160)
            if durum == 5:
                bulunan.append((pid, cr3))
        return bulunan if len(bulunan) >= 2 else None

    cocuklar = wait_for(c.p, iki_cocuk)
    fizikler = set()
    for pid, cr3 in cocuklar:
        ptr = cr3
        for kaydir in (39, 30, 21, 12):
            pte, = struct.unpack("<Q", c.mem(ptr + ((va >> kaydir) & 511) * 8, 8))
            assert pte & 7 == 7
            ptr = pte & ADRES
        fizik = ptr + va % SAYFA
        deger, = struct.unpack("<Q", c.mem(fizik, 8))
        assert fizik not in fizikler and deger == pid, (pid, deger, hex(fizik))
        fizikler.add(fizik)
    son = "[surecden.elf pid=2 cikis=0]\nKABUK_HAZIR\n"
    c.expected += son.encode()
    c.akis += "> " + komut + "\n" + son
    # Tek bir seri satırı yüz tahsisi özetler. Her tahsisi gözlemek gerekmez,
    # ancak PID ilerlemeden geçen süreyi ve tüm deneyin süresini ayrı sınırla.
    bas = time.monotonic()
    son_pid = 2
    def cocuk_durumu():
        nonlocal son_pid
        veri = c.output()
        assert c.expected.startswith(veri), veri[-240:]
        pid = c.sayi("kxs_pid_son")
        assert son_pid <= pid <= 102, (son_pid, pid)
        son_pid = pid
        return pid, veri

    bekle("100 çocuk toplandı", cocuk_durumu,
          lambda durum: durum == (102, c.expected), sure=15, aralik=.2, surec=c.p,
          ilerleme=lambda durum: durum[0])
    print(f"Çocuklar son PID={son_pid}, {time.monotonic()-bas:.2f} sn", flush=True)
    assert c.bos_cerceve() == bos, "süreç çerçevesi geri dönmedi"
    print(f"✓ 100 çocuk, aynı VA için {len(fizikler)} farklı fiziksel sayfa, {bos} boş çerçeve", flush=True)


def tekrar_kos(c, exe, bos):
    once = c.heap()
    surec_artisi = 0
    # [D-846] SUREC_TEKRAR_TUR: tur sayısı (varsayılan 50). E4k-A4c kapısı tahliyeli kabukta 150 tur koşar —
    # tahliyesiz derlemede kabuk heap'i tur başına ~13 KB DOĞRUSAL büyür (150 turda +1.9 MB), tahliyede +0.
    tur = int(os.environ.get("SUREC_TEKRAR_TUR", "50"))
    # [D-1031] Varsayılan 512 KB eşik 150 turda dolmuyordu: kapı tahliyeyi değil ilk doluşun taban bloklarındaki
    # boşluğa sığıp sığmadığını ölçüyordu. Eşik küçültülünce tahliye pencerede koşmak ZORUNDADIR.
    esikli = bool(os.environ.get("KEMGU_TAHLIYE_ESIK"))
    tahliye = c.sayi("kem_tahliye_sayisi") if esikli else 0
    for pid in range(2, 2 + tur):
        c.run(f"calistir {exe}", f"{exe}\n[merhaba.elf pid={pid} cikis=1]\n".encode())
        assert c.bos_cerceve() == bos, f"süreç {pid}"
        giris, cikis = c.sayi("kxs_heap_giris"), c.sayi("kxs_heap_cikis")
        assert c.symbols["__heap_start"] <= giris <= cikis < c.symbols["__heap_end"], (giris, cikis)
        surec_artisi += cikis - giris
    sonra = c.heap()
    if esikli:
        tahliye = c.sayi("kem_tahliye_sayisi") - tahliye
        print(f"Tahliye: {tur} turda {tahliye}, kabuk heap {once} → {sonra}", flush=True)
        assert tahliye >= 2, (tahliye, f"{tur} turda en az iki tahliye beklenir")
    assert surec_artisi <= 64 * 1024 + 80, surec_artisi
    if os.environ.get("SMP_TEK_BELLEK") == "1":
        cpular = c.q.call("query-cpus-fast")
        assert len(cpular) == 1
        elf = (c.w/"k.elf").read_bytes()
        ph, = struct.unpack_from("<Q", elf, 32)
        adim, adet = struct.unpack_from("<2H", elf, 54)
        alanlar = []
        for i in range(adet):
            tip, _, _, _, fizik, _, boy, _ = struct.unpack_from("<II6Q", elf, ph+i*adim)
            if tip == 1 and boy:
                alanlar.append((fizik//4096, (fizik+boy+4095)//4096))
        sayfa = max(b for _, b in alanlar) - min(a for a, _ in alanlar)
        nic = e1000_dma_sayfalari(c)
        assert not any(bas <= p < son for bas, son in alanlar for p in nic), nic
        # PE SizeOfImage, firmware'in bellek haritasında koruduğu EFI sayfalarını belirler.
        efi = (c.w / "esp/EFI/BOOT/BOOTX64.EFI").read_bytes()
        pe, = struct.unpack_from("<I", efi, 60)
        assert efi[:2] == b"MZ" and efi[pe:pe+4] == b"PE\x00\x00"
        efi_boy, = struct.unpack_from("<I", efi, pe+24+56)
        assert efi_boy > 0 and efi_boy % 4096 == 0
        efi_sayfa = efi_boy // 4096
        toplam = bos + sayfa + len(nic) + efi_sayfa
        print(f"SMP tek vCPU: boş={bos}, ELF={sayfa} sayfa, NIC={len(nic)}, EFI={efi_sayfa}, toplam={toplam}, "
              f"kabuk heap={once}/{sonra}, süreç artışı={surec_artisi}", flush=True)
        from smp_sayfa import sayfa_denetle
        bitler, son_bos = fiziksel_cerceve_haritasi(c.mem, c.sayi("uefi_surec_ayirici"))
        assert son_bos == bos
        sayfa_denetle(c, alanlar, nic, efi_sayfa, bitler, bos)
        # [D-784] Kesin (önce, sonra) çiftleri D-772 ayırıcısına göre ölçülmüştü (C 4788464/5247552;
        # self-host dört çift, 5,05-5,18 MB → zamanlamaya bağlı ±1 blok oynuyordu). D-777 (yerinde
        # uzatma) ve D-778 (dar eleman) sonrası aynı senaryo C 2820848/2886432, self-host
        # 3083312/3148896 verdi; 50 tekrardaki büyüme ~6-7 bloktan 1 bloğa indi. Kesin çift
        # sabitlemek hem bu meşru iyileşmeyi hem zamanlama oynamasını kırmızı sayar; korunan
        # özellik iki sınırdır: süreç turları kabuk heap'ini en çok iki bölge bloğu büyütür ve
        # açılıştaki taban 4 MB'ı aşmaz (D-778'in geri alınması tabanı ~4,8 MB'a çıkarır).
        blok = 65584
        assert sonra - once <= 2 * blok, (once, sonra, f"{tur} tekrarda kabuk heap'i iki bloktan fazla büyüdü")
        assert once <= 4 * 1024 * 1024, (once, "açılış heap tabanı 4 MB'ı aştı")
        assert surec_artisi == 0
    print(f"✓ {tur} tekrar: {bos} boş çerçeve; süreç heap +{surec_artisi}; kabuk heap {once} → {sonra} bayt", flush=True)


@contextmanager
def diskleri_koru(once, esp_bolum, esp, veri, kullanici):
    # Seri kâhini önce kırılsa da gerçek disk mutasyonu mutlaka ölçülür.
    try:
        yield
    finally:
        assert all(sha(p) == h for p, h in once.items()), "salt okunur disk SHA256 değişti"
        assert sha256(esp_bolum.read()).digest() == esp, "ESP SHA256 değişti"
        if kullanici is not None:
            assert veri_haricinde_ozet(veri)==kullanici, "Kullanıcı dosyaları değişti"


def acilislar(ilk, tekrar, senaryo, ortak):
    # Yalnız matrisin art arda gelen salt okuma işleri aynı donanımı kullanır.
    son = ilk + tekrar
    n = ilk
    while n < son:
        if senaryo != "matris":
            yield n, (senaryo,)
            n += 1
            continue
        i = (n - 1) % len(VARSAYILAN)
        grup = [VARSAYILAN[i]]
        if ortak and grup[0] in ("baslat", "dosya", "buyuk"):
            for kip in VARSAYILAN[i+1:i+son-n]:
                if kip not in ("baslat", "dosya", "buyuk"):
                    break
                grup.append(kip)
        yield n, tuple(grup)
        n += len(grup)


def oku(c, kip, exe, pid):
    c.run(f"calistir {exe} Ağaç İş",
          (f"{exe}\nAğaç\nİş\n[merhaba.elf pid={pid} cikis=3]\n").encode())
    if kip == "dosya":
        c.run("calistir /diskler/usb0p2/bin/kedi.elf /diskler/usb0p2/notlar/günlük.txt",
              f"Ağaç ve İş\n[kedi.elf pid={pid+1} cikis=0]\n".encode())
        return pid + 1
    if kip == "buyuk":
        tahmin = f"satir={BUYUK.count(bytes((10,)))} kelime={len(BUYUK.split())} bayt={len(BUYUK)}"
        c.run("calistir /diskler/usb0p2/bin/say.elf /diskler/usb0p2/notlar/buyuk.txt",
              f"{tahmin}\n[say.elf pid={pid+1} cikis=0]\n".encode())
        return pid + 1
    return pid


def ara_denetle(c, bos, pid):
    c.run("ps -kaynak", b"PID DURUM AD DILIM CPU_US BELLEK FD AGIRLIK\n")
    c.run("pwd", b"/ev\n")
    c.run("ls /ram")
    assert c.sayi("kxs_pid_son") == pid, "beklenmeyen süreç"
    assert c.bos_cerceve() == bos, "ortak açılışta çerçeve kaldı"
    c.screen()


def kos(w, tekrar, senaryo, ilk=1, *, hazir=None, ps2_tam=True):
    ayar = os.environ.get("SUREC_SMP", os.environ.get("KEMGU_QEMU_SMP"))
    smp = int(ayar) if ayar is not None else None
    if ilk < 1 or tekrar < 1:
        raise ValueError("İlk açılış ve tekrar sayısı pozitif olmalı")
    if hazir is None:
        programlar = {p.name: p.read_bytes() for p in (w / "kullanici").glob("*.elf")}
    else:
        assert tekrar == 1
        programlar, diskler = hazir
    assert "merhaba.elf" in programlar
    ortak = hazir is None and os.getenv("SUREC_ORTAK_ACILIS") == "1"
    for n, grup in acilislar(ilk, tekrar, senaryo, ortak):
        kip = grup[-1]
        usb, nvme, sata = imajlar(w, programlar) if hazir is None else diskler
        if kip.startswith("v1"): usb_dogrula(w,usb,programlar)
        once = {p.disk: sha(p.disk) for p in (nvme, sata)}
        kullanici=None
        if kip not in ("kaynak-editor","yazma","duzenle-icerik","duzenle","gezgin","v1","v1-kesinti"):
            kullanici=veri_haricinde_ozet(usb[1])
        esp = sha256(usb[0].read()).digest()
        sci_kapanis = kip == "ekran-ps2" and n == ilk and ps2_tam
        klavye = "ps2" if kip in ("tus-ps2", "ekran-ps2") else "usb"
        fare = "usb" if kip in ("ekran-usb", "gezgin-salt", "gezgin", "v1", "v1-kesinti") else "ps2"
        with diskleri_koru(once, usb[0], esp, usb[1], kullanici), boot(
                w, usb[0], nvme, sata, smp=smp, klavye=klavye, fare=fare,
                kapaninca_dur=sci_kapanis) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            if smp:
                cpular = q.call("query-cpus-fast")
                assert len(cpular) == smp == len({cpu["thread-id"] for cpu in cpular})
                assert int.from_bytes(c.mem(c.symbols["smp_cevrimici"], 4), "little") == smp
            bos = c.bos_cerceve()
            assert bos >= 8 * CERCEVELER
            exe = "/diskler/usb0p2/bin/merhaba.elf"
            pid = 0
            for ara in grup[:-1]:
                with diskleri_koru(once, usb[0], esp, usb[1], kullanici):
                    pid = oku(c, ara, exe, pid + 1)
                    ara_denetle(c, bos, pid)
            oku(c, kip, exe, pid + 1)
            if kip=="kaynak-cocuk": kaynak14_kahin.cocuk(c,n)
            if kip=="kaynak-editor": kaynak14_kahin.editor(c,usb[1],n)
            if kip.startswith("v1"):
                v1_kahin.kos(c,usb[1],kip=="v1-kesinti")
            if kip == "fd-yalitim":
                fd_yalitimi(c)
            if kip == "kabuk14":
                kabuk14_kos(c)
            if kip == "gezgin-salt":
                salt_gezgin(c,nvme)
            if kip == "gezgin":
                gezgin_kos(c,usb[1])
            if kip in ("duzenle","duzenle-icerik"):
                duzenle_kos(c,usb[1],kip=="duzenle-icerik")
            if kip.startswith("ekran-"):
                ekran_kos(c,kip == "ekran-usb")
            if kip == "ekran-ps2" and n == ilk and ps2_tam:
                pencere_kos(c)
                terminal_kos(c)
                odak_kos(c)
                pencere_islemleri(c)
                cizim_kos(c)
            if kip == "buyukelf":
                assert len(programlar["buyukelf.elf"]) >= 300 * 1024
                giris = c.heap()
                if n == 1:
                    c.bosta_gozle()
                    assert c.heap() == giris
                c.run("calistir /diskler/usb0p2/bin/buyukelf.elf", b"[buyukelf.elf pid=2 cikis=0]\n")
                fark = c.heap()-giris
                c.run("calistir /diskler/usb0p2/bin/eski.elf", b"/diskler/usb0p2/bin/eski.elf\n[eski.elf pid=3 cikis=1]\n")
                print(f"✓ {len(programlar['buyukelf.elf'])} bayt ELF, 1280 KiB BSS, 4 MiB heap, kabuk heap farkı {fark}", flush=True)
            if kip == "arka":
                c.run("baslat /diskler/usb0p2/bin/hesap.elf uzun surekli &", b"pid=2\n")
                once_dilim = c.sayi("kdl_dilim_sayisi")
                c.run("echo cevap", b"cevap\n")
                c.run(f"calistir {exe}", f"{exe}\n[merhaba.elf pid=3 cikis=1]\n".encode())
                def ps(seri):
                    durum = rb"(?:hazir|kosuyor)" if (smp or 1)>1 else rb"hazir"
                    m = re.fullmatch(rb"2 "+durum+rb" hesap\.elf ([0-9]+)\n", seri)
                    assert m and int(m[1]) >= 2, seri
                dilim_bekle(c, 2, 2)
                c.run("ps", ps)
                assert c.sayi("kdl_dilim_sayisi") > once_dilim
                c.run("sonlandir 2")
                c.run("bekle 2", b"[hesap.elf pid=2 SONLANDIRILDI: sonlandir (kullanici)]\n")
            if kip == "cocuk":
                cocuk_kos(c, bos)
                fd_yalitimi(c)
            if kip == "hesap":
                once_tik = c.sayi("kdl_dilim_sayisi")
                c.run("calistir /diskler/usb0p2/bin/hesap.elf", b"[hesap.elf pid=2 cikis=0]\n")
                fark = c.sayi("kdl_dilim_sayisi") - once_tik
                assert fark >= 2, f"LAPIC zaman dilimi sayısı: {fark}"
                print(f"✓ hesap: {fark} zaman dilimi, toplam doğru", flush=True)
            if kip == "yazma":
                c.run("bagla --yazilabilir usb0p2")
                c.run("calistir /diskler/usb0p2/bin/yazdene.elf /diskler/usb0p2/notlar /diskler/nvme0p1/yok.txt /diskler/usb0p1/yok.txt",
                      b"YAZDENE OK\n[yazdene.elf pid=2 cikis=0]\n")
                c.run("pwd", b"/ev\n")
            if kip in ("tus-usb", "tus-ps2"):
                tus_kos(c, "calistir /diskler/usb0p2/bin/tus.elf", programlar["tus.elf"])
            if kip == "bolme":
                bolme_kos(c)
            if kip == "tekrar":
                tekrar_kos(c, exe, bos)
            if kip != "v1-kesinti":
                assert c.bos_cerceve() == bos, "süreç çerçevesi geri dönmedi"
                c.screen()
            if kip == "yazma":
                # Kabuğun kapanış sync'i eksik süreç temizliğini gizleyemez.
                q.call("stop")
                fsck(w, usb[1], "surec-cikis")
                q.call("cont")
            if sci_kapanis:
                acpi_guc_dugmesi(c)
            elif kip != "v1-kesinti":
                c.shutdown()
        assert all(sha(p) == h for p, h in once.items())
        assert sha256(usb[0].read()).digest() == esp
        if kip.startswith("v1"):
            fsck(w,usb[1],"v1-kapanis"); assert Fat(usb[1].read()).get("/NOTLAR/günlük.txt")==v1_kahin.SON
        if kip == "yazma":
            fsck(w, usb[1], "surec-yazma")
            fat = Fat(usb[1].read())
            assert fat.get("/NOTLAR/kalici.txt") == "Ağaç İşSon".encode()
            assert fat.get("/NOTLAR/kesilecek.txt") == b""
            assert fat.get("/NOTLAR/günlük.txt") == GUNLUK
            assert fat.get("/NOTLAR/buyuk.txt") == BUYUK
            assert not {"yeni.txt", "silinecek.txt", "gecici"} & fat.get("NOTLAR").keys()
            for ad, veri in programlar.items():
                assert fat.get("/BIN/" + ad) == veri, ad
            fat.verify_info()
        durum = "ortak açılış" if len(grup) > 1 else "tek açılış"
        for sira, ad in enumerate(grup, n):
            print(f"✓ Süreç OVMF {ad} #{sira}: {durum}, seri, GOP, kaynaklar ve disk", flush=True)
    if senaryo == "ekran-ps2" and ps2_tam:
        usb, nvme, sata = imajlar(w, programlar, masaustu=programlar["masaustu.elf"])
        ag = ("-netdev", "user,id=d42local,restrict=on", "-device", "e1000,netdev=d42local,id=d42net")
        with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
                  ag_aygitlari=ag, seri_baglanti=True) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            acilis_kos(c)
            cubuk_kos(c)
            c.shutdown()
        usb, nvme, sata = imajlar(w, programlar, masaustu=programlar["masaustu.elf"], masa_menu=MENU_DOSYASI)
        with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
                  ag_aygitlari=("-nic", "none")) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            menu_kos(c)
            c.shutdown()
        bicim, ham, resim = duvar_ornekleri()[0]
        usb, nvme, sata = imajlar(w, {}, masaustu=programlar["masaustu.elf"], duvar=ham)
        with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
                  ag_aygitlari=("-nic", "none")) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            duvar_kos(c, bicim, resim)
            c.shutdown()
        usb, nvme, sata = imajlar(w, programlar, dosyalar=masa_belge_ornekleri())
        with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800),
                  ag_aygitlari=("-nic", "none")) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            # İki masaüstü de aynı salt okunur örnekleri ve boş /ram dizinini görmeli.
            c.run("pwd", b"/ev\n")
            c.run("ls /ram")
            bos = c.bos_cerceve()
            dosyalar_kos(c)
            c.run("sil /ram/alpha.txt")
            c.run("sil /ram/beta.html")
            c.run("cd /ev")
            c.run("pwd", b"/ev\n")
            c.run("ls /ram")
            assert c.bos_cerceve() == bos, "Dosyalar çıkışında süreç çerçevesi kaldı"
            belgeler_kos(c)
            c.shutdown()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    p.add_argument("--ilk", type=int, default=1)
    p.add_argument("--tekrar", type=int, default=10)
    p.add_argument("--senaryo", choices=("fd-yalitim", "kaynak-cocuk", "kaynak-editor", "v1-kesinti", "v1", "kabuk14", "gezgin-salt", "gezgin", "duzenle-icerik", "duzenle", "ekran-ps2", "ekran-usb", "buyukelf", "arka", "cocuk", "hesap", "matris", "baslat", "dosya", "buyuk", "yazma", "tus-usb", "tus-ps2", "bolme", "tekrar"), default="matris")
    args = p.parse_args()
    if args.senaryo == "ekran-ps2" and (args.ilk, args.tekrar) == (1, 10):
        from functools import partial
        from parca208 import ayri_disk, birlikte, ps2_turlari

        # SCI ve dört ek masaüstü açılışı yalnız ilk parçaya aittir.
        birlikte('ps2', {str(ilk): partial(ayri_disk, args.dizin.resolve(),
                         partial(kos, tekrar=adet, senaryo=args.senaryo, ilk=ilk, ps2_tam=ilk == 1))
                         for ilk, adet in ps2_turlari()})
    elif os.environ.get("SUREC_ORTAK_IMAJ") == "1" and args.tekrar > 1:
        from surec_turlari import turlari_kos
        turlari_kos(kos, args.dizin.resolve(), args.tekrar, args.senaryo, args.ilk,
                    int(os.environ.get("SUREC_TUR_ISCISI", "2")))
    else:
        kos(args.dizin.resolve(), args.tekrar, args.senaryo, args.ilk)
