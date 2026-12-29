"""Kabulden bağımsız olarak düğüm derinliklerini ve EBNF tüketim aralıklarını sına."""


def oncelik(der, tani):
    # EBNF'de tekrar soldan katlanır. --parse düz ağacında her
    # düğümün derinliği ve işleci, yapraklar dahil, ayrı doğrulanır.
    ornekler = [
        ("a - b - c", "4IKILI- 5IKILI- 6TANIMLAYICIa 6TANIMLAYICIb 5TANIMLAYICIc",
         [("toplam", 0, 5), ("çarpım", 0, 1), ("çarpım", 2, 3), ("çarpım", 4, 5)]),
        ("değil a == b", "4IKILI== 5TEKLIdegil 6TANIMLAYICIa 5TANIMLAYICIb",
         [("önek", 0, 2), ("eşitlik", 0, 4)]),
        ("-a olarak T", "4TEKLIneg 5TIP_DONUSTUR 6TANIMLAYICIa 6TIP_BASITT",
         [("önek", 0, 4), ("önek", 1, 4), ("sonek", 2, 4)]),
        ("a < b > (c)", "4IKILI> 5IKILI< 6TANIMLAYICIa 6TANIMLAYICIb 5TANIMLAYICIc",
         [("sıra", 0, 7), ("kaydır", 0, 1), ("kaydır", 2, 3), ("kaydır", 4, 7)]),
        ("a >> b", "4IKILI>> 5TANIMLAYICIa 5TANIMLAYICIb", [("kaydır", 0, 4)]),
        ("değişken d:A<B<C>> = 1", "4TIP_KULLANICI 5TANIMLAYICIA 5TIP_KULLANICI "
         "6TANIMLAYICIB 6TIP_BASITC 4TAM1", [("tip", 3, 10), ("tip", 5, 9), ("tip", 7, 8)]),
    ]
    for x, beklenen, araliklar in ornekler:
        kaynak = "işlev f(){" + x + ";}"
        iz = []
        if der.dene(kaynak) or not tani.tani(kaynak, iz):
            raise ValueError(("Öncelik örneği reddedildi", kaynak))
        agac = der.kos(der.yol, "--parse")
        gelen = ["".join(s.split("\t")[:3]) for s in agac[4:]]
        # İşlevin açılışına kadar beş simge var.
        gercek = {(ad, i-5, j-5) for ad, i, j in iz}
        if gelen != beklenen.split() or not gercek.issuperset(araliklar):
            raise ValueError((x, agac, gercek))


def sinirlar(der, tani):
    # Birer sözcük silmek veya yer değiştirmek ayrımı görünür yapar.
    # Bu üç biçim için karar verilene dek iki tarafın sonucunu ayrı kilitle.
    farklar = [
        ("boş bildirim listesi", "işlev f<>(){}"),
        ("virgülsüz varyantlar", "çeşit C{A B}"),
        *(("yapıcı ile yol", f"işlev f(){{eşleş x{{{a}::V=>{{}}}}}}")
          for a in ("hiç", "değer", "tamam", "hata")),
    ]
    for grup, x in farklar:
        if der.dene(x) or tani.tani(x):
            raise ValueError(("Karar satırını yeniden değerlendir", grup, x))
    for x, kod in [
        ("işlev f<T,>(){}", ""), ("çeşit C{A,B}", ""), ("yapı opak {}", ""),
        ("işlev f(x:T,){}", "P012"), ("işlev f(x:Dizi<A,B>){}", "P318b"),
        ("işlev f(x:m::Dizi<A,B>){}", ""), ("işlev f(x:Dizi<&A,>){}", ""),
        ("işlev f(){/* a /* b */ */}", ""), ("işlev f(){/*}", "L012"),
        ("işlev f(){satıriçi_asm{}}", "P266"),
        ('işlev f(){satıriçi_asm{mimari:x şablon:""}}', "P267"),
        ('işlev f(){satıriçi_asm{şablon:"x" çevrim:(1) mimari:x}}', ""),
        ('işlev f(){satıriçi_asm{mimari:x şablon:"x" çevrim:9223372036854775808}}', "P268"),
        ("işlev f(){eğer (A{}){}}", ""), ("işlev f(){eğer x {};}", "P010"),
        ("işlev f(){{};}", "P010"), ("işlev f(){{}}", ""),
        ("işlev f(){eşleş x{_()=>{}}}", "P220"),
        ("işlev f(){x olarak T < a;}", "P319"), ("işlev f(){(x olarak T) < a;}", ""),
        ("işlev f(){x olarak T::<A>();}", "P124"), ("işlev f(){x olarak A<B>>a;}", ""),
        ("işlev f(){a > > b;}", "P010"), ("işlev f(){f(1,);}", ""),
        ("işlev f(){delege(1,);}", "P010"), ("işlev f(){geri_al(1,);}", "P010"),
        *((f"işlev f(){{{s};}}", "L013") for s in ("0x", "0O_", "0b_", "1e", "1.e+", "1E-_")),
    ]:
        gelen = der.dene(x)
        if (kod and kod not in gelen) or (not kod and gelen) or tani.tani(x) == bool(kod):
            raise ValueError((x, kod, gelen, tani.hata))
