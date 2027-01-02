"""Geniş takımın isteğe bağlı konak araçları."""
import os
from pathlib import Path
import shutil

EFI_YOLLARI = tuple(map(Path, (
    '/usr/share/qemu-efi-aarch64/QEMU_EFI.fd',
    '/usr/share/AAVMF/AAVMF_CODE.fd',
    '/usr/share/edk2/aarch64/QEMU_EFI.fd',
    '/usr/share/qemu/edk2-aarch64-code.fd',
)))


def efi(yollar=EFI_YOLLARI):
    return next((p for p in yollar if p.is_file()), None)


def arac(ad):
    yol = shutil.which(ad)
    if yol or ad not in ('java', 'keytool'):
        return yol
    # JDK'nın bin dizini her zaman PATH içinde değil.
    dizinler = []
    if os.environ.get('JAVA_HOME'):
        dizinler.append(Path(os.environ['JAVA_HOME']) / 'bin')
    java = shutil.which('java')
    if java:
        dizinler.append(Path(java).resolve().parent)
    dizinler.extend(sorted(Path('/usr/lib/jvm').glob('*25*/bin')))
    return shutil.which(ad, path=os.pathsep.join(map(str, dizinler))) if dizinler else None


def atla(hedef, eksik):
    print(f'ATLANDI ({eksik} bulunamadı): {hedef}', flush=True)
    if os.environ.get('KEMGU_TAM_TAKIM') == '1':
        print(f'{hedef} · konak önkoşulu nedeniyle 1 atlama', flush=True)
    raise SystemExit(0)


def efi_gerekli(hedef):
    if efi() is None:
        atla(hedef, 'ARM EFI ' + ', '.join(map(str, EFI_YOLLARI)))
