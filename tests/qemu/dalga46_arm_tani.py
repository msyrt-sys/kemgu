"""ARM64 virt açılış ve istisna kaydını konakta FAT32 üzerinden ölç."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from time import monotonic

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import fsck
from qemu_arm import kos as seri_kos
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi


ASAMALAR = [b"ACILIS_ASAMA " + ad for ad in
            (b"BELLEK", b"VIRTIO-BLOK", b"GIC/ZAMANLAYICI", b"VFS", b"KABUK")]


def asamalar(veri):
    return [satir for satir in veri.splitlines() if satir.startswith(b"ACILIS_ASAMA ")]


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
                    fat.verify_info()
                    if i==3:
                        c.yaz(b'echo dalga46-panik\n')
                        dokum = bekle('ARM ESP panik dökümü',
                            lambda: Fat(esp.read()).get('/EFI/KEMGU/PANIK.TXT'),
                            lambda d: d.startswith(b'PANIK ARM64\n'), sure=15, surec=c.surec)
                        assert re.match(rb'PANIK ARM64\nELR 0000000040[0-9a-f]{6} ESR 00000000f2001917 FAR [0-9a-f]{16}\n', dokum)
                        assert b'ARM ABI v2' in dokum
                else:
                    assert once==sha256(esp.read()).digest()
        fsck(e, esp, 'arm-tani')
        print(f'ARM64 ESP {kip}: doğrulandı', flush=True)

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

    # Sıfırlama onay yazmacı yerine sıfırlamada da değişmeyen sürümü okut.
    ariza = w / "virtio-yanitsiz.kem"
    s = kaynak.read_text(encoding="utf-8")
    kosul = "kgic_bekle(base + VM_STATUS, -1)"
    assert s.count(kosul) == 1
    ariza.write_text(s.replace(kosul, "kgic_bekle(base + VM_VERSION, -1)"), encoding="utf-8")
    imaj = derle(w / "yanitsiz", derleyici, ariza)
    seri = w / "yanitsiz.seri"
    bas = monotonic()
    seri_kos(["-display", "none", "-nic", "none", "-kernel", str(imaj),
              "-global", "virtio-mmio.force-legacy=false",
              "-drive", f"file={disk},format=raw,if=none,id=d0,readonly=on",
              "-device", "virtio-blk-device,drive=d0"], seri, r"\[2\] HEAP DIZI OK", 15)
    sure = monotonic() - bas
    acilis = seri.read_bytes().splitlines()
    asim = b"SURUCU BASLATMA ZAMAN ASIMI VIRTIO-BLOK"
    assert asamalar(b"\n".join(acilis)) == ASAMALAR[:2]
    assert acilis.index(asim) < acilis.index(b"[2] HEAP DIZI OK")
    assert sure >= .95, sure
    print(f"ARM64 VirtIO sıfırlama bekçisi ve tanı yoluna dönüş {sure:.3f} sn", flush=True)


def ana(w, x86):
    kaynak = w / 'panik.kem'
    s = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    once = '    eğer bm_esit(cmd,"echo") { ekran_cift_yaz(arg); ver tamam(doğru); }'
    assert s.count(once)==1
    ek = '    eğer bm_esit(cmd,"echo") ve bm_esit(arg,"dalga46-panik") { kah_panik(); }\n'
    kaynak.write_text(s.replace(once, ek+once), encoding='utf-8')
    for d in ('kemgu', 'codegen'):
        kos(w/d, kaynak, x86, Path('build')/d)


if __name__=='__main__':
    ana(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
