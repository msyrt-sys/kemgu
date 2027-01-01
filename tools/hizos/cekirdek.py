"""Gerçek x86_64 kabuğunda blok, zamanlayıcı, bellek ve TCP iş yükleri."""
from collections import Counter
from hashlib import sha256
from struct import unpack_from
from time import monotonic_ns

from ag_es import EthernetEs, TcpEs
from ag_tcp_kahin import MAC, pasif
from dalga12_kahin import boot
from kabuk100 import seri_komut
from pcap_oku import pcap_kayitlari
from seri_akis import SeriAkis
from surec_imaj import imajlar
from surec_kahin import SurecConsole

from hazirla import program
from iz import Iz


def tek(iz, ad):
    an, = [n for k, n in iz if k == ad]
    return an


def istatistik(q, ad, yon):
    disk, = [d for d in q.call('query-blockstats') if d['device'] == ad]
    return [disk['stats'][yon+'_'+k] for k in ('operations', 'bytes')]


def diskler(c, seri, say, disk, kaydet):
    for ad, aygit, _ in disk:
        for kip in range(4):
            oku = kip % 2
            yon = 'oku' if oku else 'yaz'
            duzen = 'daginik' if kip >= 2 else 'sirali'
            gc = 'hiz173_'+yon
            def durum():
                return [*istatistik(c.q, aygit, 'rd' if oku else 'wr'), c.sayi(gc)]

            ilk = durum()
            bas = say.yol_iz.stat().st_size
            cikti = seri_komut(seri, f'blok173 {ad} {kip}')
            assert b'BLOK173 8\n' in cikti, cikti
            iz = say.olay(bas)
            adet, boy, kopya = [a-b for a, b in zip(durum(), ilk)]
            assert (adet, boy, kopya) == (8, 32768, 32768), (ad, kip, adet, boy, kopya)
            assert sum(k == 'bd_dogrudan_'+yon for k, _ in iz) == adet
            # Veri aktarımı DMA sınırında bir kez ölçülür. Her sürücü
            # ayrıca Dizi ile parça arasında bir kopya yapar (bulgular).
            kaydet(f'{ad}_{duzen}_{yon}', tek(iz, 'ke_kabuk_hazir')-tek(iz, 'hiz173_disk'),
                   istek=adet, bayt=boy, dma_kopya_B=kopya, istek_B=boy//adet)


def disk_dogrula(bolum, son):
    # FAT verisinin son 1 MiB'ı boş. Konuk dışında da konumları, boşlukları
    # ve desenin her baytını denetle. 5 ile 8 aralarında asaldır.
    hedef = bytearray(2048*512)
    if son:
        for i in range(8):
            b = bytes([i+41])+bytes((j*17+3) % 256 for j in range(1, 4096))
            for lba in (i*8, 128+((i*5+3) % 8)*128):
                hedef[lba*512:lba*512+4096] = b
    with bolum.disk.open('rb') as f:
        f.seek((bolum.start+bolum.count-2048)*512)
        assert f.read(len(hedef)) == hedef, (bolum.disk, son)


def surec(c, seri, say, kaydet):
    for n in (1, 8, 32):
        once = say.oku()
        cikti = seri_komut(seri, f'sec173 {n}')
        # Python: sum(i % n for i in range(4096))
        assert f'SEC173 {4096*(n-1)//2}\n'.encode() in cikti, cikti
        kaydet(f'sec_{n}', say.fark(once)['k/hiz173_sec'], secim=4096, yuva=n)
    for ad, adet in [('baslat', 1), ('pid', 256), ('boru', 64), ('heap', 1024), ('tur', 16), ('sayfa', 1)]:
        bos = c.bos_cerceve()
        sayfa = c.sayi('hiz173_sayfa')
        bas = say.yol_iz.stat().st_size
        once = say.oku()
        cikti = seri_komut(seri, 'baslat is'+('' if ad == 'baslat' else ' '+ad))
        fark = say.fark(once)
        iz = say.olay(bas)
        assert c.bos_cerceve() == bos, ad
        giris = tek(iz, 'kullanici_main')
        sis = [n for k, n in iz if k == 'kdl_smp_kapi_128']
        ek = {}
        if ad == 'sayfa':
            assert b'SONLANDIRILDI: #PF adr=0x54e00000 (kullanici)]' in cikti, cikti
            komut = tek(iz, 'ke_kabuk_hazir')-tek(iz, 'kdl_smp_kapi_14')
        else:
            assert b' cikis=0]' in cikti, cikti
            if ad == 'baslat':
                komut = giris-tek(iz, 'kxs_hazirla')
                ek['sayfa'] = c.sayi('hiz173_sayfa')-sayfa
                ek['sifirla'] = fark['k/memset']
            elif ad == 'pid':
                assert len(sis) == adet+2
                komut = sis[-2]-sis[0]
            elif ad == 'boru':
                assert len(sis) == 2*adet+4
                komut = sis[-3]-sis[1]
                ek['bayt'] = adet*64
            elif ad == 'tur':
                gir = [n for k, n in iz if k == 'kdl_dilim_gir']
                assert len(gir) >= adet+1 and len(sis) == adet+1, iz
                komut = sis[-1]-sis[0]
                # Her uykudan sonraki son dilim girişinden bir sonraki
                # sistem çağrısına kadar dönüşü ve kullanıcı döngüsünü ayır.
                donus = [son-max(n for n in gir if ilk < n < son)
                         for ilk, son in zip(sis, sis[1:])]
                ek.update(dilim=len(gir), donus=sum(donus))
            else:
                assert len(sis) == 1
                komut = sis[0]-giris
                ek['bayt'] = adet*64
        kaydet(ad, komut, adet=adet, **ek)

    # 32 ayrı PID için aynı sekiz yuvayı dört kez doldur.
    toplam = 0
    for tur in range(4):
        bas = say.yol_iz.stat().st_size
        cikti = seri_komut(seri, 'baslat is grup')
        assert b' cikis=0]' in cikti and c.bos_cerceve() == bos, cikti
        iz = say.olay(bas)
        giris = [n for k, n in iz if k == 'kxs_hazirla']
        assert len(giris) == sum(k == 'kullanici_main' for k, n in iz) == 8
        n = tek(iz, 'ke_kabuk_hazir')-giris[0]
        if not tur:
            kaydet('grup_8', n, surec=8)
        toplam += n
    kaydet('grup_32', toplam, surec=32, grup=4)

    onceki = []
    for komut in ('baslat iz kirlet', 'baslat iz'):
        a, p = c.sayi('hiz173_fizik'), c.sayi('hiz173_kim')
        cikti = seri_komut(seri, komut)
        onceki.append((c.sayi('hiz173_fizik')-a, c.sayi('hiz173_kim')-p))
        assert b' cikis=0]' in cikti and c.bos_cerceve() == bos, (onceki, cikti)
    (a, p), (b, q) = onceki
    assert a == b != 0 and q > p > 0, onceki
    print('Yalıtım, fiziksel taban ve PID', onceki)


class YankiEs(TcpEs):
    """Eşin yalnız veri gönderimi ile yankı arasındaki beklemelerini say."""
    bas = None
    adet = toplam = 0

    def yolla(self, sp, dp, seq, ack, bayrak, yuk=b'', **ek):
        if yuk:
            assert self.bas is None
            self.bas = monotonic_ns()
        super().yolla(sp, dp, seq, ack, bayrak, yuk, **ek)

    def al(self):
        p, b = super().al()
        if b:
            self.toplam += monotonic_ns()-self.bas
            self.adet += 1
            self.bas = None
        return p, b


def ag(c, seri, say, hat, pcap, kaydet):
    for cmd, yanit in [('ag ayarla 192.0.2.2/24 192.0.2.1', b'AG AYAR OK'), ('ag tcp dinle', b'TCP dinle 9001')]:
        assert yanit in seri_komut(seri, cmd)
    def durum():
        return [c.sayi('hiz173_'+k) for k in ('al', 'gonder', 'yanki')]

    ilk = durum()
    once = say.oku()
    es = YankiEs(hat, MAC)
    ozet = pasif(es)
    assert es.bas is None and es.adet == 47
    fark = say.fark(once)
    al, gonder, yanki = [a-b for a, b in zip(durum(), ilk)]
    assert yanki == 65536 and min(al, gonder) >= yanki
    with pcap.open('rb') as f:
        paket = [p for p in pcap_kayitlari(f) if p.protokol == 6]
    # Eş her turda yankıyı bekler. Karşı ucun son ilanından sonra
    # uçuşta olan yükü TCP sıra uzayında ölç. Bu eş ölçek müzakere etmez.
    for giden, yon, kopya in [(False, 'al', al), (True, 'gonder', gonder)]:
        veri = bytearray()
        pencere = onay = tepe = doluluk = 0
        cerceve = 0
        for p in paket:
            if (p.kaynak == MAC) != giden:
                pencere = unpack_from('!H', p.yuk, 14)[0]
                onay = p.onay
                continue
            b = p.yuk[4*(p.yuk[12] >> 4):]
            if b:
                cerceve += 1
                veri.extend(b)
                ucus = (p.sira+len(b)-onay) & 0xffffffff
                assert 0 < ucus <= pencere, (ucus, pencere)
                tepe = max(tepe, ucus)
                doluluk = max(doluluk, ucus/pencere)
        assert len(veri) == yanki and sha256(veri).hexdigest() == ozet
        kaydet('tcp_'+yon, sum(v for k, v in fark.items() if k.endswith(
            ('.tcp_cikar', '/ag_donanim_gonder') if giden else ('.tcp_al', '/ag_tcp_girdi'))),
            veri_cercevesi=cerceve, bayt=len(veri), ucus_B=tepe, doluluk=round(doluluk, 5),
            dma_kopya_B=kopya, yanki_bekleme=es.adet)
    # Pencereye düşen çizim önceki komutun son satırıdır; pencere açılmadan bittiyse sıfırdır.
    assert 'k/ekran_kod' in say.ad
    kaydet('tcp_tur', sum(fark.values()), yanki_B=yanki, paket=len(paket), bekleme_ms=round(es.toplam/1e6, 3),
           konsol=fark.get('k/ekran_kod', 0), sicak=Counter(fark).most_common(6))


def kos(w, kaydet):
    usb, nvme, sata = imajlar(w, program(w), yazilacak=('nvme', 'sata'))
    disk = [('nvme0', 'dnvme', nvme), ('ahci0', 'dsata', sata), ('usb0', 'dusb', usb[1])]
    for _, _, bolum in disk:
        disk_dogrula(bolum, False)
    say = Iz(w, w/'is.elf')
    pcap = w/'tel.pcap'
    with EthernetEs(dizin=w) as hat:
        net = ('-netdev', hat.qemu_netdev(), '-device', f'e1000,id=ag0,netdev=n0,mac={MAC.hex(":")}',
               '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, smp=1,
                  qemu_ek=say.ek, ag_aygitlari=net) as (q, p, ser):
            assert len(q.call('query-cpus-fast')) == 1
            c = SurecConsole(w, q, p, ser)
            with ser.open('rb') as f:
                f.seek(0, 2)
                seri = SeriAkis(p, f)
                diskler(c, seri, say, disk, kaydet)
                surec(c, seri, say, kaydet)
                ag(c, seri, say, hat, pcap, kaydet)
    for _, _, bolum in disk:
        disk_dogrula(bolum, True)
