#!/usr/bin/env python3
"""Gerçek OVMF: EFI yükleme, ABI ve kendi CR3/GDT'si; KEMGU'dan bağımsız kâhin."""
from bekle import bekle, seri_oku, qmp_baglan, konuk_izle
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import os,sys,shutil,subprocess,time,json,struct,re,uuid,hashlib
from calisma_dizini import SUN_PATH, calisma_dizini
from psf_kahin import font_yukle, glif_ciz, screendump, karsilastir
from acpi_uefi_kahin import denetle as acpi_denetle
from fat_yazici import hazirla
from uefi_imaj import hazirla_uefi
from uefi_kabuk_kahin import denetle as kabuk_denetle
W=Path(sys.argv[1]).resolve()
PC=os.environ.get('UEFI_PC_IMG')
KABUK=os.environ.get('UEFI_KABUK')=='1' or bool(PC)

def boot(n=1,negative=False,ram='256M',mode='nvme',W=W):
    q = Path(os.path.relpath(W / 'qmp.sock'))
    if len(os.fsencode(q)) >= SUN_PATH:
        raise RuntimeError(f'UEFI QMP göreli soket yolu sun_path sınırını aşıyor: {q}')
    ser=W/'seri.txt';q.unlink(missing_ok=True);ser.unlink(missing_ok=True)
    shutil.copy('/usr/share/OVMF/OVMF_VARS_4M.fd',W/'vars.fd')
    cmd=['qemu-system-x86_64','-M','q35','-m',ram,'-vga','std','-display','none','-no-reboot',
         '-drive','if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd',
         '-drive',f'if=pflash,format=raw,file={W}/vars.fd','-drive',f'format=raw,file=fat:rw:{W}/esp',
         '-serial',f'file:{ser}','-qmp',f'unix:{q},server=on,wait=off',
         '-device','isa-debug-exit,iobase=0xf4,iosize=0x04']
    if KABUK:
        if negative:
            hazirla(W/'disk.img',True,True)
        else:
            # Kabuk kökünü firmware'in gerçekten yüklediği diskte ölç.
            if PC:
                shutil.copyfile(PC,W/'disk.img')
            else:
                hazirla_uefi(W/'disk.img',W/'esp/EFI/BOOT/BOOTX64.EFI',W/'esp/KEMGU/CEKIRDEK.ELF')
            i=cmd.index(f'format=raw,file=fat:rw:{W}/esp');del cmd[i-1:i+1]
        cmd+=['-device','qemu-xhci,id=x','-device','usb-kbd,bus=x.0','-drive',f'file={W}/disk.img,if=none,id=d0,format=raw']
        if os.environ.get('UEFI_PS2_IRQ')=='1':
            i=cmd.index('usb-kbd,bus=x.0');del cmd[i-1:i+1]
        cmd+=['-device',{'nvme':'nvme,drive=d0,serial=kemgu10','usb':'usb-storage,bus=x.0,drive=d0,bootindex=1','ahci':'ide-hd,drive=d0,bus=ide.0,bootindex=1'}[mode]]
        before=hashlib.sha256((W/'disk.img').read_bytes()).hexdigest()
    with (W/'qemu.log').open('w') as log:
        p=subprocess.Popen(cmd,stdout=log,stderr=log);s=None;limit=time.monotonic()+60
        try:
            s=qmp_baglan(q,p,sure=60,okuma_suresi=10)
            f=s.makefile('rwb',buffering=0)
            def response():
                while True:
                    line=f.readline();assert line,'QMP kapandı';d=json.loads(line)
                    if 'error' in d:raise AssertionError(d['error'])
                    if 'return' in d:return d['return']
            f.readline()
            def command(name,args=None):
                d={'execute':name}
                if args is not None:d['arguments']=args
                f.write(json.dumps(d).encode()+b'\n');return response()
            command('qmp_capabilities')
            konuk_izle(p, command, ser)
            target=('EFI HATA '+negative).encode() if negative else (b'KABUK_HAZIR' if KABUK else b'UEFI_HAZIR')
            if os.environ.get('UEFI_GUC_DOGRUDAN')=='1':target=b'GUC_HAZIR\n'
            def seri_hazir(data):
                if not negative and b'EFI HATA' in data:raise AssertionError(data)
                return target in data
            data=bekle(repr(target),lambda:seri_oku(ser),seri_hazir,sure=limit-time.monotonic(),surec=p,bildirim=ser)
            if negative:
                assert b'KEMGU-OS UEFI' not in data
                print(f'✓ UEFI negatif: {negative}',flush=True);return
            text=data.decode('utf-8','replace');assert 'KEMGU-OS UEFI\n' in text
            addr=int(re.search(r'BILGI_ADRES (\d+)',text)[1]);assert addr%4096==0
            def dump(a,n,path):
                command('pmemsave',{'val':a,'size':n,'filename':str(path)});return path.read_bytes()
            raw=dump(addr,192,W/'bilgi.bin');fields=struct.unpack('<24Q',raw)
            vals={int(i):int(v)&((1<<64)-1) for i,v in re.findall(r'BILGI (\d+) (-?\d+)',text)}
            assert vals==dict(enumerate(fields)),(vals,fields)
            assert fields[:3]==(int.from_bytes(b'KEMUEFI1','little'),192,1)
            elf=(W/'k.elf').read_bytes();ph=struct.unpack_from('<Q',elf,32)[0];count=struct.unpack_from('<H',elf,56)[0]
            seg=[struct.unpack_from('<II6Q',elf,ph+56*i) for i in range(count)]
            load=[s for s in seg if s[0]==1]
            assert fields[14]==min(x[4]&~4095 for x in load)
            assert fields[15]==max((x[4]+x[6]+4095)&~4095 for x in load)
            assert fields[11]>=40 and fields[10]%fields[11]==0 and fields[12]==1
            mmap=dump(fields[9],fields[10],W/'harita.bin')
            types=sorted({struct.unpack_from('<I',mmap,i)[0] for i in range(0,len(mmap),fields[11])})
            alloc=[(name,int(a),int(n)) for name,a,n in re.findall(r'TAHSIS (\w+) (\d+) (\d+)',text)]
            assert {'AYNA','PANIK','DMA','VIRTIO'}<={x[0] for x in alloc} and {x[0] for x in alloc}<={'AYNA','PANIK','DMA','VIRTIO','TABLO'},alloc
            reserved=[(fields[14],fields[15]),(addr,addr+4096),(fields[9],fields[9]+fields[16]),(fields[3],fields[3]+fields[4]),(fields[13],fields[13]+4096),(fields[20],fields[21])]
            descriptors=[struct.unpack_from('<IIQQQQ',mmap,i) for i in range(0,len(mmap),fields[11])]
            for name,a,size in alloc:
                assert a%4096==0 and size%4096==0 and a>=1048576 and a+size<=2**32
                assert all(a+size<=lo or a>=hi for lo,hi in reserved),(name,a,size,reserved)
                usable=sorted((d[2],d[2]+d[4]*4096) for d in descriptors if d[0] in (3,4,7) and not d[5]&(1<<63))
                pos=a
                for lo,hi in usable:
                    if lo<=pos<hi:pos=hi
                assert pos>=a+size,(name,a,size,usable)
            for i,(_,a,size) in enumerate(alloc):
                assert all(a+size<=b or a>=b+n for _,b,n in alloc[i+1:])
            guard=re.search(r'KORUMA (\d+) (\d+)',text)
            if guard:
                a,b=map(int,guard.groups())
                assert dump(a,8,W/'koruma.bin')==b'KORUMA10','ayrılmış sayfa ezildi'
                assert dump(b,8,W/'ayrilan.bin')==b'YAZILDI!' and a!=b
            print(f'✓ RAM {ram}: fiziksel tahsisler ve korunan bölgeler {alloc}',flush=True)
            rsdp=dump(fields[13],36,W/'rsdp.bin');assert rsdp[:8]==b'RSD PTR ' and sum(rsdp[:20])%256==0
            if rsdp[15]>=2:assert sum(rsdp)%256==0
            acpi_denetle(dump,W,descriptors,text)
            if os.environ.get('UEFI_GUC'):
                from guc_kahin import denetle as guc_denetle
                guc_denetle(command,dump,W,descriptors,text,ser,p)
                return
            if os.environ.get("UEFI_APIC")=="1":
                from apic_kahin import denetle as apic_denetle
                apic_denetle(command,dump,W,descriptors,text)
            if not KABUK:assert 'ACPI_BOZUK RED\n' in text and 'ACPI_BOZUK KABUL' not in text
            regs=command('human-monitor-command',{'command-line':'info registers'})
            nm=subprocess.check_output(['nm',str(W/'k.elf')],text=True)
            symbols={name:int(a,16) for a,t,name in (l.split() for l in nm.splitlines() if len(l.split())==3)}
            assert int(re.search(r'CR3=([0-9a-fA-F]+)',regs)[1],16)==symbols['uefi_pml4'],regs
            from pat_kahin import denetle as pat_denetle
            pat_denetle(dump,W,symbols['uefi_pml4'],text,fields,command('query-pci'))
            assert int(re.search(r'GDT=\s*([0-9a-fA-F]+)',regs)[1],16)==symbols['kdl_x86_gdt'],regs
            if KABUK:
                kabuk_denetle(command,response,f,W,ser,p,n,ram,W/'disk.img',mode=mode,esp=True)
            else:
                gw,gh,px=screendump(f,W/'gop.ppm',response)
                font=font_yukle();exp=[0x102040]*(gw*gh)
                lines=[('KEMGU-OS UEFI',0xffd800),('Merhaba Dünya — ğüşıöç İ',0xffffff),('ĞÜŞİÖÇ ğüşıöç 0123456789',0xffffff),('─│┌┐└┘├┤┬┴┼═║',0xffffff)]
                for row,(line,color) in enumerate(lines):
                    for col,ch in enumerate(line):glif_ciz(exp,gw,gh,font,8+col*font[1][0],8+row*(font[1][1]+4),ord(ch),color,0x102040)
                diff,first=karsilastir(px,exp,gw);assert diff==0,(diff,first)
                assert (gw,gh)==(fields[5],fields[6])
                print(f'✓ GOP {gw}x{gh}: {gw*gh} piksel birebir',flush=True)
            guid=str(uuid.UUID(bytes_le=raw[144:160]))
            print(f'✓ UEFI {ram} açılış {n}: ABI 24 alan, ELF, CR3/GDT; GOP {fields[5]}x{fields[6]} adım={fields[7]} biçim={fields[8]}; harita={types}; ACPI GUID={guid}',flush=True)
            (W/f'uefi-{mode}-{ram}-{n}.seri').write_bytes(ser.read_bytes())
            if KABUK:
                stats=[b['stats'] for b in command('query-blockstats') if b.get('device')=='d0']
                assert len(stats)==1 and stats[0]['wr_bytes']==0,stats
            command('quit');p.wait(timeout=5);assert p.returncode==0
            if KABUK:
                assert hashlib.sha256((W/'disk.img').read_bytes()).hexdigest()==before,'açılış/kapanış diski değiştirdi'
                print(f'✓ Disk {mode}: yazılan bayt=0, açılış/kapanış SHA256={before}',flush=True)
        finally:
            if s is not None: s.close()
            if p.poll() is None:p.kill()
            p.wait()

def ayri_acilis(girdi):
    n, ram, mode = girdi
    # QEMU ve QMP istemcisi aynı kökten göreli soket yolunu kullanır.
    with calisma_dizini(prefix='uefi-', dir=W, soket=False) as temp:
        w = Path(temp)
        shutil.copytree(W / 'esp', w / 'esp')
        shutil.copyfile(W / 'k.elf', w / 'k.elf')
        gunluk = w / 'acilis.log'
        with gunluk.open('w', encoding='utf-8') as log, redirect_stdout(log), redirect_stderr(log):
            boot(n, ram=ram, mode=mode, W=w)
        for seri in w.glob('*.seri'):
            shutil.copyfile(seri, W / seri.name)
        return gunluk.read_text(encoding='utf-8')

def pxe_paket_denetle():
    # Tam takımda da EFI ile aynı çekirdekten imzalı bir ağ paketi bağla.
    import importlib.util
    if not shutil.which('opt') or not importlib.util.find_spec('cryptography'):
        print('ATLANDI (opt veya cryptography yok): bm_uefi PXE')
        return
    with calisma_dizini(prefix='pxe-', dir=W, soket=False) as temp:
        w = Path(temp)
        (w/'test.key').write_bytes(os.urandom(32))
        subprocess.run([sys.executable, '-B', 'tools/g6/imaj.py', W/'k.elf', w,
                        '--anahtar', w/'test.key', '--surum', '2', '--sunucu', '10.0.2.2'], check=True)
        paket = (w/'KEMGU.KGU').read_bytes()
        assert paket[128+56:] == (W/'k.elf').read_bytes()
        assert paket[32:64] == hashlib.sha256(paket[128:]).digest()
        assert (w/'KEMGU.EFI').read_bytes()[:2] == b'MZ'
        print('✓ PXE EFI bağlandı, paket özeti ve çekirdek aynı')


if __name__=='__main__':
    if not KABUK and not os.environ.get('UEFI_KAYNAK'):
        pxe_paket_denetle()
    if not PC:
        kernel=W/'esp/KEMGU/CEKIRDEK.ELF';save=kernel.read_bytes()
        try:
            kernel.unlink();boot(negative='ELF ac')
            bad=bytearray(save);bad[4]=1;kernel.write_bytes(bad);boot(negative='ELF baslik')
            bad=bytearray(save);struct.pack_into('<Q',bad,24,0);kernel.write_bytes(bad);boot(negative='ELF giris')
            bad=bytearray(save);ph=struct.unpack_from('<Q',bad,32)[0];struct.pack_into('<Q',bad,ph+40,0)
            kernel.write_bytes(bad);boot(negative='ELF LOAD')
        finally:kernel.write_bytes(save)
    modes=os.environ.get('UEFI_PC_TURLER','usb ahci').split() if PC else ['nvme']
    ramlar = os.environ.get('UEFI_RAM', '256M' if PC or not KABUK else '256M 512M 2G').split()
    turlar = range(1, int(os.environ.get('UEFI_TEKRAR', '5')) + 1)
    acilislar = [(n, ram, mode) for mode in modes for ram in ramlar for n in turlar]
    if os.environ.get('UEFI_ACILIS_ISCISI') == '2' and len(acilislar) > 1:
        tamamlanan = 0
        with ProcessPoolExecutor(2) as havuz:
            for log in havuz.map(ayri_acilis, acilislar):
                print(log, end='', flush=True)
                tamamlanan += 1
        assert tamamlanan == len(acilislar), (tamamlanan, len(acilislar))
    else:
        for n, ram, mode in acilislar:
            boot(n, ram=ram, mode=mode)
