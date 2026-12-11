"""Her iki QEMU konuğunda aynı SSH işlem sınırlarına zaman sayacı ekle."""

import re

BOY = 8 * 1024**2


def girdi():
    # ARM konuğundaki dosya kaynağı aynı deseni küçük dilimler hâlinde üretir.
    desen = bytes((i * 37 + i // 251) & 255 for i in range(256 * 251))
    return (desen * (BOY // len(desen) + 1))[:BOY]


KONUK = '''
küresel değişken ssh_olcum_ag: tam64=0;
küresel değişken ssh_olcum_kopya: tam64=0;
küresel değişken ssh_olcum_sifre: tam64=0;
küresel değişken ssh_olcum_ilk: tam64=0;

işlev ssh_olcum_baslat() { güvensiz {
    ssh_olcum_ag=0; ssh_olcum_kopya=0; ssh_olcum_sifre=0;
    ssh_olcum_ilk=sis_tik();
} }
işlev ssh_olcum_kaydet(tur: tam32,ilk: tam64) { güvensiz {
    değişken sure: tam64=sis_tik()-ilk;
    eğer tur==0 { ssh_olcum_ag=ssh_olcum_ag+sure; }
    değilse eğer tur==1 { ssh_olcum_kopya=ssh_olcum_kopya+sure; }
    değilse { ssh_olcum_sifre=ssh_olcum_sifre+sure; }
} }
işlev ssh_olcum_goster() { güvensiz {
    değişken m: metin=metin_birlestir("SSH_OLCUM ",tam_metin(sis_tik()-ssh_olcum_ilk));
    m=metin_birlestir(m,metin_birlestir(" ",tam_metin(ssh_olcum_ag)));
    m=metin_birlestir(m,metin_birlestir(" ",tam_metin(ssh_olcum_sifre)));
    kag_satir(metin_birlestir(m,metin_birlestir(" ",tam_metin(ssh_olcum_kopya))));
} }
'''


def olc(kod, ilk, son, tur, ad):
    assert kod.count(ilk) == kod.count(son) == 1
    kod = kod.replace(ilk, f'değişken {ad}: tam64=sis_tik();\n    ' + ilk)
    return kod.replace(son, f'ssh_olcum_kaydet({tur},{ad});\n    ' + son)


def aktarim(kod):
    once = 'ssh_sifre_yuk(s.gelen,s.gs,bas,acik,ssh_kopya(s.tampon,kalan));'
    assert kod.count(once) == 1
    kod = kod.replace('    değişken yuk: sonuç<Dizi<dtam8>,metin> ='+once,
                      '    değişken govde: Dizi<dtam8> =ssh_kopya(s.tampon,kalan);\n'
                      '    değişken yuk: sonuç<Dizi<dtam8>,metin> =ssh_sifre_yuk(s.gelen,s.gs,bas,acik,govde);')
    kod = olc(kod, 'değişken bas: Dizi<dtam8> =ssh_kopya(s.tampon,header)', 'değişken acik: Dizi<dtam8> =ssh_sifre_bas', 1, 'olc_kopya_bas')
    kod = olc(kod, 'değişken govde: Dizi<dtam8> =ssh_kopya(s.tampon,kalan)', 'değişken yuk: sonuç<Dizi<dtam8>,metin> =ssh_sifre_yuk', 1, 'olc_kopya_govde')
    kod = olc(kod, 'değişken tel: Dizi<dtam8> =ssh_sifrele', 'eğer değil ssh_tampon_gonder(s.fd,s.tampon,tel)', 2, 'olc_sifre_yaz')
    kod = olc(kod, 'değişken acik: Dizi<dtam8> =ssh_sifre_bas', 'değişken n: tam32=ssh_dort_oku(acik,0)', 2, 'olc_sifre_bas')
    kod = olc(kod, 'değişken yuk: sonuç<Dizi<dtam8>,metin> =ssh_sifre_yuk', 'eşleş yuk {', 2, 'olc_sifre_oku')
    kod = olc(kod, 'değişken ag: tam64=ssh_ag_tam_al', 'eğer ag== -110 { ver hata("SSH paket başlığı', 0, 'olc_ag_bas')
    kod = olc(kod, 'ag=ssh_ag_tam_al(s.fd,s.tampon,kalan,son)', 'eğer ag== -110 { ver hata("SSH paket gövdesi', 0, 'olc_ag_govde')
    kod = olc(kod, 'iken i<n { sis_bayt_koy(p+(i olarak tam64),', 'ver kag_hepsini_yaz(fd,p,n olarak tam64)', 1, 'olc_kopya')
    once = 'ver kag_hepsini_yaz(fd,p,n olarak tam64)==(n olarak tam64);'
    assert kod.count(once) == 1
    kod = kod.replace(once, '''değişken ilk: tam64=sis_tik();
    değişken tamamlandi: mantıksal=kag_hepsini_yaz(fd,p,n olarak tam64)==(n olarak tam64);
    ssh_olcum_kaydet(0,ilk);
    ver tamamlandi;''')
    return KONUK + kod


def bildir(mimari, derleyici, seri, ozet):
    m = re.search(rb'SSH_OLCUM (\d+) (\d+) (\d+) (\d+)', seri)
    assert m, seri[-2000:]
    sure, ag, sifre, kopya = (int(x) / 100 for x in m.groups())
    assert sure > 0 and ag + sifre + kopya <= sure + 0.1, (sure, ag, sifre, kopya)
    print(f'SFTP {mimari} {derleyici}: {BOY} bayt, {sure:.2f} sn, {8/sure:.3f} MiB/sn, '
          f'ağ={ag:.2f} şifre={sifre:.2f} kopya={kopya:.2f} diğer={sure-ag-sifre-kopya:.2f} sn, SHA-256 {ozet}', flush=True)
