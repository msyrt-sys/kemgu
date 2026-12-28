"""ARM64 virt açılış ve istisna kaydını konakta FAT32 üzerinden ölç."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import re
import struct
import subprocess
import sys
from time import monotonic

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, qmp_baglan
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Qmp, fsck
from qemu_arm import komut, kos as seri_kos, qemu_ac
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi


ASAMALAR = [b"ACILIS_ASAMA " + ad for ad in
            (b"BELLEK", b"VIRTIO-BLOK", b"GIC/ZAMANLAYICI", b"VFS", b"KABUK")]
ERKEN = [b'ERKEN_ASAMA ARM ' + ad for ad in (b'GIRIS', b'BELLEK', b'MMU', b'HEAP')]


def asamalar(veri):
    return [satir for satir in veri.splitlines() if satir.startswith(b"ACILIS_ASAMA ")]


@contextmanager
def qmp_ac(w, imaj, disk, *, salt=False):
    soket, seri = w / 'qmp', w / 'seri'
    w.mkdir(exist_ok=True)
    kip = ',readonly=on' if salt else ''
    argv = komut(['-display', 'none', '-nic', 'none', '-monitor', 'none', '-kernel', str(imaj),
                  '-qmp', f'unix:{soket},server=on,wait=off', '-serial', 'stdio',
                  '-global', 'virtio-mmio.force-legacy=false', '-drive',
                  f'file={disk},format=raw,if=none,id=d0{kip}', '-device', 'virtio-blk-device,drive=d0'])
    with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.DEVNULL, stdout=f) as p:
        with qmp_baglan(soket, p) as s, s.makefile('wb', buffering=0) as fw, s.makefile('rb') as fr:
            q = Qmp(fw, fr)

            def bellek(adres, boy):
                hedef = w / 'bellek.bin'
                q.call('pmemsave', dict(val=adres, size=boy, filename=str(hedef)))
                return hedef.read_bytes()

            yield p, q, seri, bellek


def simge(elf, ad):
    s = subprocess.check_output(['llvm-nm', '--defined-only', elf], text=True)
    adres, = [l.split()[0] for l in s.splitlines() if l.split()[-1] == ad]
    return int(adres, 16)


def erken_takilma(w, kaynak, derleyici, disk, esp):
    w.mkdir()
    asm = w / 'erken.S'
    nesne = w / 'erken.o'
    s = Path('boot/start_aarch64.S').read_text(encoding='utf-8')
    ana = '    bl      main'
    assert s.count(ana) == 1
    asm.write_text(s.replace(ana, '91: wfe\n    b 91b'), encoding='utf-8')
    subprocess.run(['clang', '-target', 'aarch64-unknown-none', '-ffreestanding',
                    '-nostdlib', '-c', asm, '-o', nesne], check=True)
    imaj = derle(w, derleyici, kaynak, baslangic=nesne)
    once = sha256(esp.read()).digest()
    with qmp_ac(w, imaj, disk) as (p, _, seri, bellek):
        adres = simge(w / 'kem_os.elf', 'kdl_arm_erken_halka')
        bek = b'\n'.join(ERKEN) + b'\n'
        ham = bekle('ARM ana işlev öncesi halka', lambda: bellek(adres, 136),
                    lambda d: struct.unpack_from('<I', d)[0] == len(bek), sure=8, surec=p)
        assert ham[8:8+len(bek)] == bek
        assert seri.read_bytes() == b''
    assert once == sha256(esp.read()).digest()
    print(f'DALGA48 ARM64 main öncesinde dört aşama, {len(bek)} bayt, ESP değişmedi', flush=True)


def bekci_durumu(w, imaj, disk):
    bas = monotonic()
    with qmp_ac(w, imaj, disk, salt=True) as (p, q, seri, bellek):
        veri = bekle('ARM bekçiden sonra tanı', seri.read_bytes,
                     lambda b: b'[2] HEAP DIZI OK\n' in b, sure=15, surec=p)
        sure = monotonic() - bas
        satirlar = veri.splitlines()
        asim = b'SURUCU BASLATMA ZAMAN ASIMI VIRTIO-BLOK'
        assert asamalar(veri) == ASAMALAR[:2]
        assert satirlar.index(asim) < satirlar.index(b'[2] HEAP DIZI OK')
        assert sure >= .95, sure
        q.call('stop')
        kara = bellek(simge(w / 'kem_os.elf', 'vblk_reset_asimi'), 1)[0]
        baslar = [a for a in range(0x0a000000, 0x0a004000, 512)
                  if struct.unpack('<3I', bellek(a, 12)) == (0x74726976, 2, 2)]
        taban, = baslar
        yazmaclar = tuple(struct.unpack('<I', bellek(taban+i, 4))[0] for i in (112, 68, 96))
        return sure, (kara, *yazmaclar)


def kos(w, kaynak, x86, derleyici):
    imaj = derle(w, derleyici, kaynak)
    efi = x86 / 'esp/EFI/BOOT/BOOTX64.EFI'
    elf = x86 / 'k.elf'
    veri = w / 'veri.fat'
    dosyali_fat(veri, {})
    for kip in ('tani', 'isaretsiz', 'salt'):
        e = w / kip
        e.mkdir()
        boot = e / 'kaynak.img'
        disk = e / 'arm-esp.img'
        hazirla_uefi(boot, efi, elf, tani=kip!='isaretsiz', panik=True)
        esp, _ = gpt(disk, [(boot, 2048, ESP), (veri, 0, DATA)])
        once = sha256(esp.read()).digest()
        for i in range(1, 4 if kip=='tani' else 2):
            with kabuk_ac(e / f'acilis{i}', imaj, disk=disk, salt_okunur=kip=='salt') as (c, q, _):
                assert asamalar(c.seri.read_bytes()) == ASAMALAR
                c.komut('echo ARM tanı', b'ARM tan\xc4\xb1\n')
                if kip=='tani':
                    fat = Fat(esp.read())
                    kayit = fat.get('/EFI/KEMGU/GUNLUK.TXT')
                    assert len(re.findall(rb'^KEMGU [0-9]+ [0-9]+ [0-9]+$', kayit, re.M))==i
                    assert b'ARM FAT BAGLI' in kayit
                    assert asamalar(kayit) == ASAMALAR*i
                    assert [l for l in kayit.splitlines() if l.startswith(b'ERKEN_ASAMA ')] == ERKEN*i
                    assert kayit.index(ERKEN[0]) < kayit.index(b'[1] BOOT OK')
                    fat.verify_info()
                    if i==3:
                        c.yaz(b'echo dalga46-panik\n')
                        # İlk sektör başlığı taşır. Günlük sonraki yedi
                        # sektöre ayrıca yazılır. Yalnız başlık yetmez.
                        dokum = bekle('ARM ESP panik dökümü',
                            lambda: Fat(esp.read()).get('/EFI/KEMGU/PANIK.TXT'),
                            lambda d: d.startswith(b'PANIK ARM64\n') and b'ARM ABI v2' in d[512:],
                            sure=15, surec=c.surec)
                        assert re.match(rb'PANIK ARM64\nELR 0000000040[0-9a-f]{6} ESR 00000000f2001917 FAR [0-9a-f]{16}\n', dokum)
                else:
                    assert once==sha256(esp.read()).digest()
        fsck(e, esp, 'arm-tani')
        print(f'ARM64 ESP {kip}: doğrulandı', flush=True)

    erken_takilma(w / 'erken', kaynak, derleyici, disk, esp)

    # Aygıt kimliği geçerli, taşıma sürümü sürücünün başlatamayacağı legacy kip.
    seri = w / "legacy.seri"
    seri_kos(["-display", "none", "-nic", "none", "-kernel", str(imaj),
              "-global", "virtio-mmio.force-legacy=true",
              "-drive", f"file={disk},format=raw,if=none,id=d0,readonly=on",
              "-device", "virtio-blk-device,drive=d0"], seri, r"\[2\] HEAP DIZI OK", 15)
    acilis = seri.read_bytes().splitlines()
    assert asamalar(b"\n".join(acilis)) == ASAMALAR[:2]
    assert acilis.index(b"SURUCU BASLATMA HATASI VIRTIO-BLOK") < acilis.index(b"[2] HEAP DIZI OK")
    print("ARM64 legacy VirtIO reddi ve tanı yoluna geri dönüş doğrulandı", flush=True)

    # Etkin kuyruğu tohumla ve onay yerine değişmeyen sürüm yazmacını okut.
    s = kaynak.read_text(encoding="utf-8")
    kosul = "    iken kgic_oku32(base + VM_STATUS)!=0 {"
    assert s.count(kosul) == 1
    s = s.replace(kosul, '    vblk_kuyruk_kur(base);\n    iken kgic_oku32(base + VM_VERSION)!=0 {')
    ariza = w / 'virtio-yanitsiz.kem'
    ariza.write_text(s, encoding='utf-8')
    h = w / 'yanitsiz'
    sure, kayit = bekci_durumu(h, derle(h, derleyici, ariza), disk)
    assert kayit == (1, 0, 0, 0), kayit
    print(f'DALGA48 ARM64 bekçi {sure:.3f} sn, kara liste, durum, kuyruk ve kesme {kayit}', flush=True)

    ariza = w / 'virtio-durdurma-yok.kem'
    metin = 'ko_virtio_durdur(base); ver -7;'
    assert s.count(metin) == 2
    ariza.write_text(s.replace(metin, 'ver -7;'), encoding='utf-8')
    h = w / 'durdurma-yok'
    _, mutant = bekci_durumu(h, derle(h, derleyici, ariza), disk)
    assert mutant == (0, 15, 1, 0), mutant
    print(f'DALGA48 ARM64 durdurma mutasyonu reddedildi {mutant}', flush=True)


def ana(w, x86):
    kaynak = w / 'panik.kem'
    s = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    # Komut dalını bul. Argümanın tırnaklarını açan çağrı değişebilir.
    once = '    eğer bm_esit(cmd,"echo") { ekran_cift_yaz('
    assert s.count(once)==1
    ek = '    eğer bm_esit(cmd,"echo") ve bm_esit(arg,"dalga46-panik") { kah_panik(); }\n'
    kaynak.write_text(s.replace(once, ek+once), encoding='utf-8')
    d = 'codegen'
    kos(w/d, kaynak, x86, Path('build')/d)


if __name__=='__main__':
    ana(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
