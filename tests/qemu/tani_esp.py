"""KEMGU USB imajındaki EFI/KEMGU dizinine tanı işaretini ekle."""

from struct import pack_into

from dalga12_fat import Fat
from dalga12_imaj import SECTOR


def tani_esp(veri):
    """Yalnız doğrulanmış EFI/KEMGU dizinine boş TANI.AC girdisi ekle."""
    veri=bytearray(veri)
    fat=Fat(veri)
    efi,_,dizin=fat.directory(fat.root)['EFI']
    if not dizin:
        raise ValueError('EFI dizini gerekli')
    kemgu,_,dizin=fat.directory(efi)['KEMGU']
    if not dizin:
        raise ValueError('EFI/KEMGU dizini gerekli')
    kayitlar=fat.directory(kemgu)
    if 'TANI.AC' in kayitlar:
        if fat.get('/EFI/KEMGU/TANI.AC')!=b'':
            raise ValueError('TANI.AC boş bir dosya olmalı')
        return veri
    # Standart KEMGU ESP üreticisi EFI/KEMGU'yu bir kümeye yerleştirir.
    boy=fat.spc*SECTOR
    if len(fat.chain(kemgu))!=boy:
        raise ValueError('EFI/KEMGU için tek dizin kümesi bekleniyor')
    bas=(fat.first+(kemgu-2)*fat.spc)*SECTOR
    for konum in range(bas,bas+boy,32):
        if veri[konum]==0:
            veri[konum:konum+32]=bytes(32)
            veri[konum:konum+11]=b'TANI    AC '
            veri[konum+11]=32
            pack_into('<H',veri,konum+24,((2026-1980)<<9)|(1<<5)|1)
            assert Fat(veri).get('/EFI/KEMGU/TANI.AC')==b''
            return veri
    raise ValueError('EFI/KEMGU dizin kümesinde boş girdi yok')
