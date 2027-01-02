"""Yerleşiklerde imza ve gözlenebilir sonuçları ayrı doğrula."""
from pathlib import Path
import re

from ornek129 import Ornek, ana

BELGE = Path("belgeler/dil/yerlesik.md")


def tablo():
    satirlar = re.findall(r"^\| `([^`]+)` \| (\w+) \| (.*) \|$", BELGE.read_text(encoding="utf-8"), re.M)
    veri = {re.match(r"\w+", imza)[0]: (imza, tur) for imza, tur, _ in satirlar}
    if len(veri) != len(satirlar) or not veri:
        raise ValueError("Yerleşik tablosu bozuk")
    return veri


def imzalar():
    kod = []
    for ad, (imza, tur) in tablo().items():
        if tur == "normal" and not ad.startswith("bellek_"):
            kod.append(f"değişken f{len(kod)}: işlev{imza[len(ad):]} = {ad};")
    yield Ornek("imzalar", "YER.2.1", ana("\n".join(kod)))


def metin():
    yield Ornek("girdi-cikti", "SOZ.3.14 YER.2.1", ana("""yazdir_tam(arg_sayi());
yazdir_metin(arg_al(1)); yazdir_metin(arg_al(2)); yazdir_metin(arg_al(2147483647));
yaz_karakter(oku_karakter()); yaz_bayt(0); yaz_bayt(255); yazdir_satir();
yaz_tam(-2147483648); yaz_tam(0); yazdir_tam(2147483647);
yaz_tam64(-9223372036854775808); yaz_tam64(0); yazdir_tam64(9223372036854775807);
yazdir_isaretsiz_tam(0); yazdir_isaretsiz_tam(4294967295);
yazdir_isaretsiz_tam64(0); yazdir_isaretsiz_tam64(18446744073709551615);
yaz_onaltilik(0); yazdir_onaltilik(18446744073709551615);
yazdir_karakter(1114111 olarak karakter); yazdir_hata("uyarı");
değişken n: tam32 = yazdir("merhaba"); eğer n < 0 { ver 1; }
yazdir("");"""), ("3\nabc\n\n\nK\x00{bayt}\n-214748364802147483647\n-922337203685477580809223372036854775807\n"
        "0\n4294967295\n0\n18446744073709551615\n0x00xffffffffffffffff\n\U0010ffff\nmerhaba\n\n").encode().replace(b"{bayt}", b"\xff"),
        hata="uyarı\n", girdi=b"K", arg=("abc",""))
    # Python ile hesap: her giriş ve beklenen çıkış için Unicode/ASCII işlemi.
    satirlar = [
        ('metin_birlestir("a","ğ")', "ağ"), ('metin_birlestir("","")', ""),
        ('metin_buyuk("iı")', "İI"), ('metin_kucuk("İI")', "iı"),
        ('metin_buyuk_ascii("iı")', "Iı"), ('metin_kucuk_ascii("İI")', "İi"),
        ('metin_buyuk_tr("iış")', "İIŞ"), ('metin_kucuk_tr("İIŞ")', "iış"),
        ('metin_kirp("  abc ")', "abc"), ('metin_kirp(" ")', ""),
        ('metin_kes("abc",1,1)', "b"), ('metin_kes("abc",-1,-1)', "abc"),
        ('metin_kes("abc",1,2147483647)', "bc"),
        ('metin_yer_degistir("aba","a","y")', "yby"),
        ('kod_metin(287)', "ğ"), ('kod_metin(0)', ""), ('kod_metin(1114111)', chr(1114111)),
        ('tam_metin(-9223372036854775808)', str(-2**63)), ('tam_metin(0)', "0"),
        ('tam_metin(9223372036854775807)', str(2**63-1)),
        ('kesirli_metin(1.25)', "1.25"), ('kesirli_metin(0.0)', "0"),
        ('ondalik_bicimle("1_2.5")', "12.5"), ('ondalik_bicimle("0")', "0"),
        ('metin_baytlardan(metin_baytlari("ağ"),1,2)', "ğ"),
        ('metin_baytlardan(metin_baytlari(""),0,0)', "")]
    for ad in ("buyuk", "kucuk", "buyuk_ascii", "kucuk_ascii", "buyuk_tr", "kucuk_tr"):
        satirlar.append((f'metin_{ad}("")', ""))
    yield Ornek("metinler", "YER.2.2", ana("\n".join(f"yazdir_metin({x});" for x, _ in satirlar)),
                "".join(y+"\n" for _,y in satirlar))
    yield Ornek("ayristir", "YER.2.2", ana("""yazdir_tam(metin_uzunluk("ağ")); yazdir_tam(metin_uzunluk(""));
yazdir_tam(metin_bayt("ğ",0) olarak tam32); yazdir_tam(metin_bayt("",0) olarak tam32);
yazdir_tam(metin_bayt("abc",2147483647) olarak tam32);
yazdir_tam64(metin_tam("42")); yazdir_tam64(metin_tam("")); yazdir_tam64(metin_tam("x"));
yazdir_tam64(metin_tam("9223372036854775807")); yazdir_tam64(metin_tam("9223372036854775808"));
eğer değil metin_tam_gecerli("-9223372036854775808") veya metin_tam_gecerli("9223372036854775808") { ver 1; }
eğer metin_tam_gecerli("") veya metin_kesirli_gecerli("1e999") veya metin_kesirli_gecerli("") { ver 2; }
eğer değil metin_kesirli_gecerli("1.7976931348623157e308") veya metin_kesirli("1.5") != 1.5 { ver 3; }
eğer değil kod_gecerli(1114111) veya kod_gecerli(0) veya kod_gecerli(1114112) veya kod_gecerli(55296) { ver 4; }
eğer değil metin_baslar("abc","ab") veya metin_baslar("","a") { ver 5; }
eğer değil metin_biter("abc","bc") veya metin_biter("","b") { ver 6; }
eğer değil metin_icerir("abc","b") veya metin_icerir("","x") { ver 7; }
eğer değil metin_esit("","") veya metin_esit("a","b") veya değil metin_gecerli("") { ver 8; }"""),
        f"3\n0\n{'ğ'.encode()[0]-256}\n0\n0\n42\n0\n0\n{2**63-1}\n0\n")
    yield Ornek("ham-bellek", "BEL.4.2", ana("""güvensiz {
değişken p: metin = bellek_al(2);
bellek_kopyala(p,"a",2);
yazdir_metin(p); bellek_kopyala(p,"",0); bellek_serbest(p);
değişken r = bellek_al(0); bellek_serbest(r);
değişken bol: *tam8 = bölge_bu();
eğer bol != bölge_bu() { ver 1; }
}"""), "a\n")


def dosya():
    yield Ornek("dosya", "YER.3.1.3.5.7.8.9", ana("""değişken d: Dizi<dtam8> = [0,10,255];
değişken yok = dosya_ac("yok","okuma");
eğer dosya_gecerli(yok) veya dosya_gecerli(dosya_gecersiz()) veya dosya_gecerli(dosya_ac("a","")) { ver 1; }
eğer metin_gecerli(dosya_oku("yok")) veya metin_gecerli(dosya_dizin_listele("")) { ver 2; }
eğer dosya_boyut("yok") != -1 veya dosya_bayt_oku(yok) != -2 veya dosya_parca_oku(yok,d,1,yanlış) != -2 { ver 3; }
eğer dosya_yaz(yok,"a") != 0 veya dosya_bayt_yaz(yok,1) != 0 veya dosya_parca_yaz(yok,d,0,1) != -1 { ver 4; }
dosya_kapat(yok);
eğer dosya_dizin_olustur("d") != 0 veya değil dosya_dizin_var_mi("d") veya dosya_dizin_var_mi("") { ver 5; }
yazdir_metin(dosya_dizin_listele("d"));
değişken f: DosyaTutamacı = dosya_ac("d/a","yazma");
değişken kopya = f;
eğer dosya_yaz(f,"abc") != 3 veya dosya_yaz(f,"") != 0 { ver 6; }
dosya_kapat(f);
eğer dosya_gecerli(kopya) veya değil dosya_var_mi("d/a") { ver 7; }
değişken g = dosya_ac("d/a","ekleme");
eğer dosya_bayt_yaz(g,255) != 1 veya dosya_bayt_yaz(g,256) != 0 { ver 8; }
dosya_kapat(g); yazdir_tam64(dosya_boyut("d/a"));
değişken h = dosya_ac("d/a","yazma");
eğer dosya_parca_yaz(h,d,0,0) != 0 veya dosya_parca_yaz(h,d,1,2147483647) != -1 { ver 9; }
eğer dosya_parca_yaz(h,d,0,3) != 3 { ver 10; }
dosya_kapat(h);
değişken r = dosya_ac("d/a","okuma");
değişken b: Dizi<dtam8> = [];
eğer dosya_parca_oku(r,b,0,yanlış) != -2 veya dosya_parca_oku(r,b,10,doğru) != 2 { ver 11; }
yazdir_tam(b[0] olarak tam32); yazdir_tam(b[1] olarak tam32);
yazdir_tam(dosya_bayt_oku(r)); yazdir_tam(dosya_parca_oku(r,b,1,yanlış)); dosya_kapat(r);
eğer dosya_yeniden_adlandir("d/a","d/b") != 0 veya dosya_gecerli(kopya) { ver 12; }
yazdir_metin(dosya_dizin_listele("d"));
eğer dosya_sil("d/b") != 0 veya dosya_dizin_sil("d") != 0 { ver 13; }
eğer dosya_sil("") != -1 veya dosya_dizin_sil("") != -1 veya dosya_dizin_olustur("") != -1 { ver 14; }
eğer dosya_yeniden_adlandir("","") != -1 veya dosya_var_mi("") { ver 15; }"""), "\n4\n0\n10\n255\n-1\nb\n")
    yield Ornek("donusum", "YER.2.1", ana("""değişken r: dtam64 = os_rastgele();
değişken f = dosya_ac("girdi","yazma"); dosya_yaz(f,"abc"); dosya_kapat(f);
eğer otp_anahtar_uret("bos",0) != -1 veya otp_anahtar_uret("k",3) != 3 { ver 1; }
eğer otp_xor_uygula("","k","cikti") != -1 veya otp_xor_uygula("girdi","k","cikti") != 3 { ver 2; }
eğer otp_xor_uygula("cikti","k","geri") != 3 { ver 3; }
yazdir_metin(dosya_oku("geri"));"""), "abc\n")


def ayrilmis():
    yield Ornek("dizi", "TIP.8.10.12 BEL.1.5", ana("""değişken d: Dizi<tam32> = dizi_olustur(0);
eğer dizi_boyut(d) != 0 { ver 1; }
dizi_kapasite_ayarla(d,4);
eğer dizi_kapasite(d) < 4 { ver 2; }
dizi_ekle(d,0); dizi_ekle(d,1); dizi_ekle(d,2); dizi_ekle(d,3);
dizi_yaz(d,3,2147483647);
yazdir_tam(dizi_al(d,3));
değişken v: vektör<tam32,2> = vektor_yukle(d,2);
değişken w: vektör<tam32,2> = vektor_eleman_yerlestir(v,1,1);
değişken m: vektör<mantıksal,2> = vektor_buyuk(v,w);
değişken n: vektör<mantıksal,2> = vektor_kucuk(w,v);
eğer vektor_ve_azalt(m) veya değil vektor_veya_azalt(n) veya değil vektor_ve_azalt(vektor_esit(v,v)) { ver 3; }
değişken z: vektör<tam32,2> = vektor_doldur(0);
değişken s: vektör<tam32,2> = vektor_sec(m,w,z);
vektor_sakla(&değişken d,2,s);
yazdir_tam(vektor_eleman(v,1)); yazdir_tam(vektor_max(w)); yazdir_tam(vektor_min(s));
yazdir_tam(vektor_topla(s)); yazdir_tam(dizi_boyut(d)); yazdir_tam(d[2]); yazdir_tam(d[3]);"""),
        "2147483647\n2147483647\n2\n0\n1\n4\n0\n1\n")
    yield Ornek("vektor-serit", "TIP.8.25.27.30.33.34.37.38.39", ana("""değişken d: Dizi<tam32> = [1,2,3,4];
değişken v: vektör<tam32,4> = vektor_yukle(d,0);
değişken a: vektör<tam32,2> = vektor_alt(v);
değişken u: vektör<tam32,2> = vektor_ust(v);
değişken b: vektör<tam32,4> = vektor_birlestir(u,a);
değişken k: vektör<tam32,4> = vektor_karistir(v,3,3,0,1);
yazdir_tam(vektor_eleman(a,1)); yazdir_tam(vektor_eleman(u,0));
yazdir_tam(vektor_eleman(b,0)); yazdir_tam(vektor_eleman(b,3));
yazdir_tam(vektor_eleman(k,1)); yazdir_tam(vektor_eleman(k,2));
değişken iki: vektör<tam32,4> = vektor_doldur(2);
değişken m: vektör<mantıksal,4> = vektor_buyuk(v,iki);
yazdir_tam64(vektor_maske(m) olarak tam64); yazdir_tam(vektor_bit_say(m));
değişken bos: vektör<dtam8,16> = vektor_doldur(0);
değişken t: vektör<dtam8,16> = vektor_eleman_yerlestir(bos,2,9);
değişken iki_s: vektör<dtam8,16> = vektor_doldur(2);
değişken yer: vektör<dtam8,16> = vektor_eleman_yerlestir(iki_s,1,16);
değişken sonuc_t: vektör<dtam8,16> = vektor_tablo(t,yer);
yazdir_tam(vektor_eleman(sonuc_t,0) olarak tam32); yazdir_tam(vektor_eleman(sonuc_t,1) olarak tam32);"""),
        "2\n3\n3\n2\n4\n1\n12\n2\n9\n0\n")
    yield Ornek("kurucular", "BEL.2.2 BEL.3.1.6.8.9 ES.2.4 TIP.7.3", ana("""değişken a: tam32 = sıfır(); değişken b: tam32 = bir();
değişken p: &tam32 = dondur(&değişken b);
// Bir kez açılan toplamı sınar.
değişken t: tekkez<tam32> = tekkez_olustur(a+*p);
değişken v: sabitsüre<tam32> = sabitsüre_olustur(kullan(t));
yazdir_tam(ifşa(v));
// Tek öğe tahsisi için bellek izni.
değişken y: yetki<Bellek> = yetki_olustur(3,3);
değişken alt = delege(y,1);
değişken q: *tam32 = bölge_al(y,1);
güvensiz { q[0] = 7; yazdir_tam(q[0]); }
geri_al(alt); geri_al(y);
değişken x: seçimlik<tam32> = değer(0);
değişken u: seçimlik<tam32> = hiç;
değişken iyi: sonuç<tam32,metin> = tamam(2147483647);
değişken kotu: sonuç<tam32,metin> = hata("yok");
eşleş x { değer(i) => { yazdir_tam(i); } hiç => { ver 1; } }
eşleş u { hiç => {} _ => { ver 2; } }
eşleş iyi { tamam(i) => { yazdir_tam(i); } _ => { ver 3; } }
eşleş kotu { hata(e) => { yazdir_metin(e); } _ => { ver 4; } }"""), "1\n7\n0\n2147483647\nyok\n")
    yield Ornek("esleme", "ES.1.1.2.11 ES.4.1 YER.3.1", ana("""değişken k: kanal<tam32> = kanal_oluştur(1);
değişken g: gönderen<tam32> = gönderen(k);
değişken a: alan<tam32> = alan(k);
kanal_gönder(g,2147483647); yazdir_tam(kanal_al(a));
eşleş görev_başlat(|| 0) { tamam(t) => { yazdir_tam(görev_birleştir(t)); } hata(e) => { ver 1; } }
değişken l: KilitTutamacı = kilit_olustur();
kilit_al(l); kilit_birak(l); kilit_yok(l);
değişken s: SemaforTutamacı = semafor_olustur(0);
semafor_birak(s); semafor_al(s); semafor_yok(s);
değişken b: BariyerTutamacı = bariyer_olustur(1);
bariyer_bekle(b); bariyer_yok(b);"""), "2147483647\n0\n")


def soket():
    # Port işletim sisteminden. Karşı taraf ikinci komut gelmeden yazmaz.
    from concurrent.futures import ThreadPoolExecutor
    import socket
    with socket.socket() as sunucu, ThreadPoolExecutor(1) as havuz:
        sunucu.bind(("127.0.0.1", 0))
        sunucu.listen(1)
        sunucu.settimeout(6)

        def cevap():
            with sunucu.accept()[0] as bag:
                bag.settimeout(6)
                for harf in (b"A", b"B"):
                    if bag.recv(1) != harf:
                        raise ValueError("Yerel iletim farklı")
                bag.sendall(b"C")

        sonuc = havuz.submit(cevap)
        yield Ornek("soket", "YER.3.1.7", ana("""// Yalnız yerel sınama sunucusu için soket izni.
değişken y: yetki<Soket> = yetki_olustur(2,3);
değişken s: SoketTutamacı = soket_baglan(y,"127.0.0.1",metin_tam(arg_al(1)) olarak tam32);
eğer değil soket_gecerli(s) { geri_al(y); ver 1; }
yazdir_tam(soket_zaman_asimi(s,0)); yazdir_tam(soket_zaman_asimi(s,20));
yazdir_tam(soket_gonder(s,"")); yazdir_tam(soket_gonder(s,"A"));
eğer metin_gecerli(soket_al(s,0)) veya metin_gecerli(soket_al(s,1)) veya değil soket_zaman_asti() { geri_al(y); ver 2; }
soket_zaman_asimi(s,4000); soket_gonder(s,"B"); yazdir_metin(soket_al(s,2147483647));
yazdir_tam(soket_kapat(s)); geri_al(y);
eğer soket_gecerli(s) { ver 3; }"""), "0\n0\n0\n1\nC\n0\n", arg=(str(sunucu.getsockname()[1]),))
        sonuc.result()


def diger():
    yield Ornek("kopya-sonucu", "YER.2.1", ana("""güvensiz {
değişken p = bellek_al(2 olarak tam64);
değişken q: metin = bellek_kopyala(p,"a",2 olarak tam64);
yazdir_metin(q); bellek_serbest(p);
}"""), "a\n")
    # Yordamı çağırmadan imzaları denetle. Konakta aygıt adresi çözülmez.
    for bit in (16,32,64):
        yield Ornek(f"mmio{bit}", "BEL.3.3", ana("", f"""işlev aygit(a: tam64) {{
// Yazma ve okuma aynı aygıt yetkisini ödünç alır.
değişken y: yetki<MMIO> = yetki_olustur(6,3);
değişken x: tam{bit} = mmio_oku{bit}(y,a);
mmio_yaz{bit}(y,a,x); geri_al(y);
}}
"""), yalniz_kontrol=True)


def yerlesik():
    d = Path("test/dilkural129")
    sinir = {}
    for satir in (d / "cekirdek.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        ad, neden = satir.split("\t")
        if not neden.strip() or ad in sinir:
            raise ValueError("Çekirdek gerekçesi eksik veya yinelenmiş")
        sinir[ad] = neden
    bek = (d / "yerlesik.tsv").read_text(encoding="utf-8").splitlines()
    veri = tablo()
    satirlar = ["imza\ttür\törnekler"]
    baglar = {ad: [] for ad in veri}
    for grup in (imzalar, metin, dosya, ayrilmis, diger, soket):
        for o in grup():
            for ad in set(re.findall(r"\b(\w+)\s*\(|\b(hiç)\b", o.kaynak)):
                isim = ad[0] or ad[1]
                if isim in veri:
                    if o.yalniz_kontrol and isim not in sinir:
                        continue
                    if not o.yalniz_kontrol and isim in sinir:
                        raise ValueError(f"{isim} konak sınırı")
                    baglar[isim].append(o.ad)
            yield o
    for ad, (imza, tur) in veri.items():
        if not baglar[ad]:
            raise ValueError(f"{ad} örneksiz")
        satirlar.append("\t".join((imza, tur, " ".join(baglar[ad]))))
    if set(sinir) - veri.keys() or satirlar != bek:
        raise ValueError("Yerleşik imzası veya örnek bağları değişti")
    print(f"{len(veri)} imza, {len(veri)-len(sinir)} konak, {len(sinir)} yalnız tip denetimi")
