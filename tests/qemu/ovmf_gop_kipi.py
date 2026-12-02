"""EDK II PlatformDxe'nin PlatformConfig değişkenini boş test VARS kopyasına ekler."""
import struct
import uuid


def gop_kipi(kopya,coz):
    # AuthenticatedVariableStore biçimi, normal NV/BS/RT PlatformConfig verisi.
    buf=bytearray(kopya.read_bytes())
    assert buf[40:44]==b'_FVH'
    of=struct.unpack_from('<H',buf,48)[0]
    assert uuid.UUID(bytes_le=bytes(buf[of:of+16]))==uuid.UUID('aaf32c78-947b-439a-a180-2e144ec37792')
    boy=struct.unpack_from('<I',buf,of+16)[0]
    ilk=(of+28+3)&~3
    ad='PlatformConfig\0'.encode('utf-16le')
    veri=struct.pack('<II',*coz)
    guid=uuid.UUID('7235c51c-0c80-4cab-87ac-3b084a6304b1').bytes_le
    kayit=struct.pack('<HBBIQ16sIII16s',0x55aa,0x3f,0,7,0,bytes(16),0,len(ad),len(veri),guid)+ad+veri
    assert ilk+len(kayit)<of+boy and all(v==255 for v in buf[ilk:ilk+len(kayit)])
    buf[ilk:ilk+len(kayit)]=kayit
    kopya.write_bytes(buf)
