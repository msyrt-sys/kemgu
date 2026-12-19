"""Kurulu veri bölümünün şifreli baytlarını konak AEAD uygulamasıyla doğrula."""

import argparse
from dataclasses import replace
from hashlib import pbkdf2_hmac
import hmac
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import uuid

from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

from dalga41_kur_qemu import acilis_konsolu, bolumler, imaj, komut, ozet
from dalga12_fat import Fat
from dalga12_kahin import QmpKapandi, boot, wait_for
from surec_imaj import usb_hazirla


SIFRE_TURU=uuid.UUID('2b353ad4-8718-4b40-84dd-7a5ed8c43cec')
PAROLA='dalga41denemeparolasi'
TANIK=b'dalga41-sifreli-veri'
SIFRE_SECENEKLERI=dict(klavye='ps2', ag_aygitlari=('-nic','none'),cpu_modeli='max,+rdrand')


def parola_komut(c, satir, parolalar, bitis=b'KABUK_HAZIR\n'):
    ilk=c.ser.stat().st_size
    c.input(satir)
    def yeni_cikti():
        return c.ser.read_bytes()[ilk:]

    try:
        for i, parola in enumerate(parolalar, 1):
            wait_for(c.p, lambda: yeni_cikti().count(b'OKU HAZIR\n')==i, seconds=25)
            c.input(parola)
        return wait_for(c.p, lambda: (v if bitis in (v:=yeni_cikti()) else None),
                        seconds=180)
    except AssertionError as e:
        raise AssertionError((satir, yeni_cikti()[-3000:])) from e


def konak_coz(ham):
    imza, tur, tuz, fiziksel = struct.unpack_from('<8sI16sQ',ham)
    assert (imza,tur,fiziksel)==(b'K41CRYPT',100_000,len(ham)//512)
    kok=pbkdf2_hmac('sha256',PAROLA.encode(),tuz,tur)
    assert hmac.compare_digest(hmac.digest(kok,ham[:36],'sha256'),ham[36:68])
    aead=ChaCha20Poly1305(hmac.digest(kok,b'KEMGU K41 DATA V1','sha256'))
    acik=bytearray((fiziksel-1)//4*512)
    nonceler=set()
    for i in range(len(acik)//512):
        gecerli=[]
        for yer in (512+i*2048,1536+i*2048):
            hdr=ham[yer:yer+512]
            if hdr==bytes(512):
                continue
            imza,surum,nonce,etiket=struct.unpack_from('<8sQ12s16s',hdr)
            assert imza==b'K41SLOT1' and surum>0 and nonce not in nonceler
            nonceler.add(nonce)
            aad=struct.pack('<8sQQ',imza,i,surum)
            gecerli.append((surum,aead.decrypt(nonce,ham[yer+512:yer+1024]+etiket,aad)))
        if gecerli:
            acik[i*512:(i+1)*512]=max(gecerli)[1]
    assert nonceler
    return acik


def kos(w,derleyici,kaynak):
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ, 'UEFI_DERLEYICI':derleyici, 'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':kaynak})
    usb,_=usb_hazirla(w,{})
    nvme=imaj(w,'nvme.img',256*2048)
    sata=imaj(w,'sata.img',32*2048)
    with boot(w,usb,nvme,sata,**SIFRE_SECENEKLERI) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        ilk=ozet(nvme.disk)
        cikti=parola_komut(c,'kur --sifreli nvme0 --evet',[PAROLA,'tekrarhata'])
        assert b'kur: parolalar farkli' in cikti and ozet(nvme.disk)==ilk,cikti
        parola_komut(c,'kur --sifreli nvme0 --evet',[PAROLA,PAROLA],b'KUR ASAMA VERI\n')
        try:
            q.call('quit')
        except QmpKapandi:
            pass
        assert p.wait(timeout=10)==0
    with nvme.disk.open('rb') as f:
        assert f.read(512)==bytes(512)
        f.seek(34*512)
        assert f.read(8)==b'KEMKUR41'
    with boot(w,usb,nvme,sata,**SIFRE_SECENEKLERI) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        ilk=ozet(nvme.disk)
        cikti=komut(c,'kur nvme0 --evet')
        assert b'yarim kurulum sifreli' in cikti and ozet(nvme.disk)==ilk,cikti
        cikti=parola_komut(c,'kur --sifreli nvme0 --evet',['yanlisparola','yanlisparola'])
        assert b'sifreli veri parola veya baslik gecersiz' in cikti and ozet(nvme.disk)==ilk,cikti
        cikti=parola_komut(c,'kur --sifreli nvme0 --evet',[PAROLA,PAROLA])
        assert b'KUR TAMAM' in cikti,cikti[-3000:]
        assert PAROLA.encode() not in ser.read_bytes()
    _,_,_,veri=bolumler(nvme.disk, veri_turu=SIFRE_TURU)
    ham=veri.read()
    assert ham.startswith(b'K41CRYPT') and b'FAT32   ' not in ham[:512]
    assert struct.unpack_from('<I',konak_coz(ham),32)[0]==(veri.count-1)//4
    opts=dict(acilis='nvme',xhci=False,**SIFRE_SECENEKLERI)
    for tur in ('yaz','oku'):
        with boot(w,nvme,nvme,sata,**opts) as (q,p,ser):
            c=acilis_konsolu(w,q,p,ser)
            cikti=komut(c,'cat /ev/tanik.txt')
            assert b'HATA' in cikti and TANIK not in cikti,cikti
            ilk=ozet(nvme.disk)
            cikti=parola_komut(c,'sifreli ac nvme0p4',['yanlisparola'])
            assert b'sifreli veri parola veya baslik gecersiz' in cikti and ozet(nvme.disk)==ilk,cikti
            cikti=parola_komut(c,'sifreli ac nvme0p4',[PAROLA])
            assert b'SIFRELI VERI ACIK' in cikti,cikti
            if tur=='yaz':
                cikti=komut(c,'yaz /ev/tanik.txt dalga41-sifreli-veri')
                assert b'HATA' not in cikti,cikti
            assert TANIK+b'\n' in komut(c,'cat /ev/tanik.txt')
            assert PAROLA.encode() not in ser.read_bytes()
            c.expected=c.output()
            c.shutdown()
    ham=veri.read()
    assert TANIK not in ham
    acik=konak_coz(ham)
    fat=Fat(acik)
    ad=next(ad for ad in fat.directory(fat.root) if ad.casefold()=='tanik.txt')
    assert fat.get('/'+ad)==TANIK
    fat.verify_info()
    temiz=w/'sifre-cozuldu.fat'
    temiz.write_bytes(acik)
    subprocess.run(['fsck.fat','-n',temiz],check=True)
    # Son etkin BPB'nin bir veri baytını bir kopyada boz ve konukta reddi ölç.
    yedek=w/'tanik-kopya.img'
    shutil.copyfile(nvme.disk,yedek)
    kayit=max((struct.unpack_from('<Q',ham,n+8)[0],n) for n in (512,1536))[1]
    with yedek.open('r+b') as f:
        f.seek(veri.start*512+kayit+512)
        f.write(bytes([ham[kayit+512]^1]))
    with boot(w,replace(nvme,disk=yedek),nvme,sata,**opts) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        cikti=parola_komut(c,'sifreli ac nvme0p4',[PAROLA])
        assert b'sifreli veri sektor dogrulamasi' in cikti,cikti
    print(f'DALGA41 SIFRELI KUR OK {derleyici}',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('derleyici')
    parser.add_argument('kaynak',nargs='?',default='test/ornekler/kem_os_x86_kabuk.kem')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='d41s-',dir='build') as work:
        kos(Path(work).resolve(),args.derleyici,args.kaynak)
