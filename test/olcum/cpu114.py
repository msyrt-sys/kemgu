#!/usr/bin/env python3
"""Linux make tarifi ve alt süreçlerini wait4 ile ölç. Yalnız kendi başlattığı komutu izler."""
import ctypes
import platform
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time


# Linux ptrace.h. Yalnız süreç doğumu ve program değişimi gerekir.
TRACEME, CONT, DETACH, SETOPTIONS = 0, 7, 17, 0x4200
FORK, VFORK, CLONE, EXEC = 2, 4, 8, 16
EVENT_EXEC = 4


def sinif(ad, arg):
    if ad.startswith('qemu-system-'):
        return 'qemu'
    if ad in ('codegen', 'kemgu', 'derleyici') and '--llvm' in arg:
        return 'ir'
    if ad.startswith(('clang', 'opt', 'llc')):
        return 'clang'
    if ad.startswith(('ld.', 'lld', 'llvm-nm', 'llvm-objcopy')):
        return 'bag'
    if ad.startswith(('mkfs', 'mcopy', 'mformat', 'mmd', 'dd', 'truncate', 'cp', 'mke2fs', 'sgdisk', 'qemu-img')) or any('imaj.py' in a for a in arg[:3]):
        return 'imaj'
    if ad in ('cat', 'awk', 'mawk', 'gawk', 'sha256sum') or any(a.endswith(('heap_bagla.py', 'cekirdek_modulleri.py')) for a in arg[:3]):
        return 'kaynak'
    return 'denetim'


def kimlik(pid):
    dizin = Path('/proc') / str(pid)
    arg = (dizin/'cmdline').read_bytes().decode(errors='replace').rstrip('\0').split('\0')
    ad = Path(arg[0]).name
    tur = sinif(ad, arg)
    girdi = ''
    if tur == 'clang' and '-x' in arg and 'ir' in arg:
        for a in arg:
            if a.endswith('.ll'):
                yol = dizin / 'cwd' / a
                if yol.is_file():
                    h = hashlib.sha256(yol.read_bytes())
                    h.update((dizin/'exe').readlink().as_posix().encode())
                    h.update(repr([s for s in arg[1:] if s!=a and not s.endswith('.o')]).encode())
                    girdi = h.hexdigest()
                    break
    return tur, ad, girdi, ' '.join(arg[1:])[:250] if tur != 'denetim' else ''


def olc(hedef, komut, dizin):
    # Linux TRACEME yalnız alt süreçte. Sistem çağrılarını veya bellek içeriğini izleme.
    izle = ctypes.CDLL(None, use_errno=True).ptrace
    bas = time.time()
    kok = os.fork()
    if kok == 0:
        if izle(TRACEME, 0, 0, 0):
            os._exit(125)
        os.execv('/bin/bash', ['/bin/bash', *komut])
    pid, durum, _ = os.wait4(kok, 0)
    if not os.WIFSTOPPED(durum):
        raise RuntimeError('Linux alt süreç ölçümü başlatılamadı')
    if izle(SETOPTIONS, pid, 0, FORK | VFORK | CLONE | EXEC):
        raise OSError(ctypes.get_errno(), 'Süreç olayları açılamadı')
    izle(CONT, pid, 0, 0)
    adlar = {}
    sonuc = []
    while True:
        pid, durum, ru = os.wait4(-1, 0)
        if os.WIFSTOPPED(durum):
            sinyal = os.WSTOPSIG(durum)
            if durum >> 16 == EVENT_EXEC:
                bilgi = kimlik(pid)
                adlar[pid] = bilgi
                if bilgi[0] != 'denetim':
                    # Yaprak aracın tüm alt süreçleri kendi wait4 toplamındadır.
                    izle(SETOPTIONS, pid, 0, EXEC)
                # LeakSanitizer kendi süreç izleyicisini kullanır. Toplam süreye yine girer.
                if bilgi[1] == 'a.exe' and hedef == 'calistir_asan_denetim':
                    izle(DETACH, pid, 0, 0)
                    continue
            if durum >> 16 or sinyal == signal.SIGSTOP:
                sinyal = 0
            izle(CONT, pid, 0, sinyal)
            continue
        cpu = ru.ru_utime + ru.ru_stime
        if pid in adlar:
            sonuc.append((*adlar.pop(pid), cpu, os.waitstatus_to_exitcode(durum)))
        if pid == kok:
            break
    rc = os.waitstatus_to_exitcode(durum)
    son = time.time()
    kayit = dict(kapi=hedef, bas=bas, son=son, cpu=cpu, rc=rc, rss=ru.ru_maxrss, yaz=ru.ru_oublock*512, alt=sonuc)
    (dizin/f'{hedef}.{os.getpid()}.json').write_text(json.dumps(kayit),encoding='utf-8')
    return rc if rc >= 0 else 128 - rc


if __name__ == '__main__':
    if platform.system() != 'Linux' or not Path('/proc/self').exists():
        sys.exit('CPU dökümü için Linux /proc ve wait4 gerekli')
    if len(sys.argv) != 4 or sys.argv[2] != '-c':
        sys.exit('Make tarif kabuğu olarak çağırın. OLC114 sonuç dizinini belirtir.')
    import fcntl
    dizin = Path(os.environ['OLC114'])
    # Bir tarif kendi konuk havuzunu açıyorsa diğer iki iş önce bitsin.
    ozel = {'calistir_x86_masaustu_pxe', 'calistir_bm_x86_disk',
            'calistir_bm_x86_ps2_irq'}
    with (dizin / 'konuk.kilit').open('a') as kilit:
        fcntl.flock(kilit, fcntl.LOCK_EX if sys.argv[1] in ozel else fcntl.LOCK_SH)
        sys.exit(olc(sys.argv[1], sys.argv[2:], dizin))
