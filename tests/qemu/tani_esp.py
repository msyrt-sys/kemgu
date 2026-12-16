"""KEMGU'nun ürettiği FAT32 açılış bölümüne tanı dosyalarını ekler."""

from struct import pack_into, unpack_from

from dalga12_fat import Fat
from dalga12_imaj import SECTOR


def tani_esp(veri, *, panik=False, ayar=None, gunluk=None):
    """Bölümün görüntüsünü kopyala ve EFI/KEMGU dizinine tanı dosyalarını ekle."""
    veri = bytearray(veri)
    fat = Fat(veri)
    ayr, = unpack_from('<H', veri, 14)
    fatsz, = unpack_from('<I', veri, 36)
    efi, _, dizin = fat.directory(fat.root)['EFI']
    assert dizin
    kemgu, _, dizin = fat.directory(efi)['KEMGU']
    assert dizin
    kayitlar = fat.directory(kemgu)
    dosyalar = [('TANI.AC', b'TANI    AC ', b'')]
    if gunluk is not None:
        dosyalar.append(('GUNLUK.TXT', b'GUNLUK  TXT', gunluk))
    if panik:
        dosyalar.append(('PANIK.TXT',b'PANIK   TXT',bytes(4096)))
    if ayar is not None:
        if len(ayar)>256:
            raise ValueError('EFI AYAR.TXT en çok 256 bayt olabilir')
        dosyalar.append(('AYAR.TXT',b'AYAR    TXT',ayar))
    eklenecek = [(ad,kisa,veri) for ad,kisa,veri in dosyalar if ad not in kayitlar]
    if not eklenecek:
        return veri

    boy = fat.spc*SECTOR
    if len(fat.chain(kemgu))!=boy:
        raise ValueError('EFI/KEMGU için tek dizin kümesi bekleniyor')
    konum = (fat.first+(kemgu-2)*fat.spc)*SECTOR
    son = konum+boy
    while konum<son and veri[konum]:
        konum+=32
    if konum+32*len(eklenecek)>son:
        raise ValueError('EFI/KEMGU dizin kümesinde boş girdi yok')

    def kume_bul(n):
        ardarda=0
        for k in range(2,fat.count+2):
            girdi,=unpack_from('<I',veri,ayr*SECTOR+k*4)
            if girdi&0x0fffffff:
                ardarda=0
                continue
            ardarda+=1
            if ardarda==n:
                return k+1-n
        raise ValueError('ESP tanı dosyası için bitişik küme yok')

    yeni=0
    for _,ad,icerik in eklenecek:
        adet=(len(icerik)+boy-1)//boy
        bas=kume_bul(adet) if adet else 0
        for i in range(adet):
            k=bas+i
            sonraki=k+1 if i+1<adet else 0x0fffffff
            for kop in (ayr,ayr+fatsz):
                pack_into('<I',veri,kop*SECTOR+k*4,sonraki)
        if bas:
            ofs=(fat.first+(bas-2)*fat.spc)*SECTOR
            veri[ofs:ofs+adet*boy]=icerik.ljust(adet*boy,b'\0')
            yeni+=adet
        veri[konum:konum+11]=ad
        veri[konum+11]=32
        pack_into('<H',veri,konum+20,bas>>16)
        pack_into('<HHI',veri,konum+24,((2026-1980)<<9)|(1<<5)|1,bas&65535,len(icerik))
        konum+=32

    if yeni:
        # FSInfo'nun iki kopyasını koru. Sonraki boş konum bilinmiyor olarak işaretlenir.
        for s in (fat.info,fat.backup+fat.info):
            bos,=unpack_from('<I',veri,s*SECTOR+488)
            if bos<yeni or bos>fat.count:
                raise ValueError('Geçersiz ESP boş küme sayısı')
            pack_into('<II',veri,s*SECTOR+488,bos-yeni,0xffffffff)
    guncel=Fat(veri)
    guncel.verify_info()
    for ad,_,icerik in eklenecek:
        assert guncel.get(f'/EFI/KEMGU/{ad}')==icerik
    return veri
