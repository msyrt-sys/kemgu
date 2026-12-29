"""Yalnız deney imajında CNTVCT damgaları. Üretim kaynağına yazmaz."""
from pathlib import Path
import struct
import subprocess

from ag_arm_derle import derle

OLAY = ('', 'çağrı', 'hazır', 'bildir', 'iade', 'rx', 'ack', 'uyku',
        'uyan', 'kesme', 'dön', 'sınır', 'işle', 'toplu', 'yayım', 'used')


def damga(ad, x='0', y='0'):
    return f'''
    eğer iz196!=0 ve adet196<2000 {{
        değişken yer196: tam64=iz196+32*adet196;
        kg_yaz64(yer196,arm_ag_sayac());
        kg_yaz64(yer196+8,{OLAY.index(ad)});
        kg_yaz64(yer196+16,{x}); kg_yaz64(yer196+24,{y});
        adet196=adet196+1;
    }}
'''


def hazirla(w, imaj):
    s = imaj.with_name('kem_os_comb.kem').read_text(encoding='utf-8')

    # CAT içindeki kullan satırı derleme anında çözülür. Eski çekirdeği
    # bugünkü TCP ile ölçmemek için eş modülü deney dizininde ayır.
    if 'işlev av_tcp_toplu(' not in s:
        tcp = imaj.with_name('tcp.kem').read_bytes()
        assert b'tcp_ayrik_cikar' not in tcp and w.name.isidentifier()
        (w/'tcp.kem').write_bytes(tcp)
        assert s.count('kullan drivers::ag::tcp::{') == 1
        s = s.replace('kullan drivers::ag::tcp::{', 'kullan build::'+w.name+'::tcp::{')

    def ekle(yer, on='', son=''):
        nonlocal s
        assert s.count(yer) == 1, yer
        s = s.replace(yer, on+yer+son)

    ekle('işlev av_elf_tcp(', on='küresel değişken iz196: tam64=0;\nküresel değişken adet196: tam64=0;\n')
    ekle('değişken kayit: SkKayit=*q;', son='''
        eğer num==78 ve d>=4096 ve iz196==0 { iz196=av_halka_ayir(); eğer iz196!=0 { iz196=iz196+32; } }
    '''+damga('çağrı', 'num', 'd'))
    ekle('değişken n: tam32=tcp_cikar(&değişken b,v.ag.tx,34,simdi);',
         son='eğer n>0 {'+damga('hazır', 'b.sonraki', 'n olarak tam64')+'} değilse {'+
         damga('sınır', 'b.tx_ucus olarak tam64', 'b.pencere olarak tam64')+'}')
    if 'işlev av_tcp_toplu(' in s:
        ekle('işlev av_tcp_toplu(', son='alan196: tam64,say196: tam64,')
        ekle('paket: tam32=av_tcp_toplu(', son='iz196,adet196,')
        iz = damga('hazır', 'b.sonraki', '(h+n) olarak tam64')
        ekle('} değilse {\n            değişken n: tam32=b.tx_ucus-once;', son=iz.replace('iz196', 'alan196').replace('adet196', 'say196'))
        ekle('            eğer paket>0 {\n                    av_tx_kayit=k;', on='eğer iz196!=0 { adet196=adet196+(paket olarak tam64); }')
        ekle('vblk_y32(v.ag.taban+VM_QUEUE_NOTIFY,1);', on=damga('toplu', 'paket olarak tam64'))
        ekle('av_tx_kayit=0;', on=damga('iade'))
    ekle('vblk_y32(base + VM_QUEUE_NOTIFY, 1);', on=damga('bildir'))
    ekle('    vblk_dsb();\n    ver 0;\n}\n\n// Kuyruk boşsa', on=damga('iade'))
    ekle('vnet_rx_id = id;', son=damga('rx', 'id olarak tam64'))
    ekle('tcp_al(&değişken b,&bas,rx,h,arm_ag_ms(&değişken v.ag));',
         on=damga('işle', 'bas.ack', 'bas.seq'), son=damga('ack', 'b.una', 'b.tx_ucus olarak tam64'))
    ekle('        kbk_wfi();\n', on=damga('uyku', 'sinir'), son=damga('uyan', 'sinir'))
    ekle('kgic_yaz32(a + 100, d);', on=damga('kesme', 'a', 'd olarak tam64'))
    # Kopyalanan bayt sayısını av_elf_tcp'nin başarılı dönüşünde kaydet.
    ekle('        ver n olarak tam64;\n    }\n}\nişlev av_ag_istek(',
         on=damga('dön', 'num', 'n olarak tam64'))
    if 'işlev av_tcp_toplu(' in s:
        ekle('            ver adet olarak tam64;', on=damga('dön', 'num', 'adet olarak tam64'))
    if 'işlev av_tx_grup(' in s:
        # Birden çok yayın aynı anda bekleyebilir. İndeks ve zincir kimliğini
        # ayrı kaydet. Eski tek uçuş süresine bu olayları ekleme.
        ekle('av_tx_ekle(id,k,b.tx_boy);', on=damga('hazır', 'b.sonraki', '(h+n) olarak tam64'))
        ekle('vblk_y16(av_tx_a+2,av_tx_son olarak dtam16);',
             on=damga('yayım', 'av_tx_son olarak tam64', 'av_tx_iade olarak tam64'))
        ekle('av_tx_iade=(av_tx_iade+1)&65535;',
             son=damga('used', 'av_tx_iade olarak tam64', 'id olarak tam64'))
        ekle('av_rx_emanet=p;', son=damga('rx', 'id olarak tam64'))
        ekle('değişken al: tam32=tcp_odunc_al(&değişken b,&bas,rx,h,arm_ag_ms(&değişken v.ag));',
             on=damga('işle', 'bas.ack', 'bas.seq'), son=damga('ack', 'b.una', 'b.tx_ucus olarak tam64'))
        ekle('            ver al olarak tam64;', on=damga('dön', 'num', 'al olarak tam64'))
    kaynak = w/'iz.kem'
    kaynak.write_text(s, encoding='utf-8', newline='')
    return derle(w/'iz', Path('build/kemgu'), kaynak)


def rapor(w, q, imaj):
    simge = subprocess.check_output(['llvm-nm', imaj.with_suffix('.elf')], text=True)
    adres = {l.split()[-1]: int(l.split()[0], 16) for l in simge.splitlines() if len(l.split()) == 3}

    def oku(a, n):
        yol = w/'iz.bin'
        yol.unlink(missing_ok=True)
        q.call('pmemsave', {'val': a, 'size': n, 'filename': str(yol)})
        return yol.read_bytes()

    q.call('stop')
    try:
        p, = struct.unpack('<Q', oku(adres['iz196'], 8))
        n, = struct.unpack('<Q', oku(adres['adet196'], 8))
        assert p and 0 < n < 2000, (p, n)
        satir = list(struct.iter_unpack('<QQqq', oku(p, n*32)))
    finally:
        q.call('cont')
    toplam = {'uyku': 0, 'tık': 0}
    assert satir[0][1:] == (1, 78, 4096), satir[0]
    tx = None
    bas = satir[0][0]
    for t, no, x, y in satir:
        ad = OLAY[no]
        print(t-bas, ad, x, y)
        if ad in ('bildir', 'toplu'):
            tx = t
            tur = ad
        if ad == 'iade' and tx is not None:
            toplam[tur] = toplam.get(tur, 0)+t-tx
            tx = None
        if ad == 'uyku':
            uyku = t
        if ad == 'uyan':
            toplam['uyku'] += t-uyku
            toplam['tık'] += int(t >= x)
        if ad == 'dön' and x == 79 and y == 1:
            print('CNTVCT', t-bas, toplam)
            return
    raise AssertionError('Son onay gözlenmedi')
