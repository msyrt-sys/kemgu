// Beklenen her bayt başlangıçtaki konumundan gelir. Başvuru kopyası yok.
static unsigned durum = 253;
static unsigned rastgele(void) {
    durum ^= durum << 13;
    durum ^= durum >> 17;
    durum ^= durum << 5;
    return durum;
}
static bayt deger(unsigned i, unsigned tuz) {
    unsigned x = i*2654435761u + tuz;
    bayt c = x ^ (x >> 19);
    return c ? c : 1;
}

static void eslik(void) {
    unsigned ileri=0, geri=0, ayni=0, ayri=0;
    static boy hizalar[64];
    for (unsigned t=0; t<200000; ++t) {
        unsigned n = rastgele() & 255;
        if (!(t%64)) n = rastgele() & 8191;
        if (!(t%8192)) n = rastgele() % (M+1);
        unsigned ilk = 64 + (rastgele()&63), son = 64 + (rastgele()&63);
        unsigned tuz = rastgele(), renk = rastgele();
        unsigned sinir = n+192;
        hizalar[ilk-64] |= 1ULL<<(son-64);
        for (unsigned i=0; i<sinir; ++i) {
            a[i]=deger(i,tuz);
            b[i]=deger(i,~tuz);
        }
        memcpy(b+son,a+ilk,n);
        for (unsigned i=0; i<sinir; ++i) {
            bayt c = i-son<n ? deger(i-son+ilk,tuz) : deger(i,~tuz);
            if (b[i]!=c || a[i]!=deger(i,tuz)) sonuc("kopya bekci");
        }
        // NUL sonrasındaki baytlar farklı kalabilir.
        a[ilk+n]=b[son+n]=0;
        if (!kdl_metin_esit(a+ilk,b+son)) sonuc("esitlik");
        if (n) {
            unsigned j=rastgele()%n;
            b[son+j]^=1;
            if (kdl_metin_esit(a+ilk,b+son)) sonuc("ic fark");
        }
        a[ilk+n]=deger(ilk+n,tuz);
        memset(b+son,renk,n);
        for (unsigned i=0; i<sinir; ++i) {
            bayt c = i-son<n ? (bayt)renk : i==son+n ? 0 : deger(i,~tuz);
            if (b[i]!=c) sonuc("dolgu bekci");
        }
        if (ilk==son) ++ayni;
        else if (son>=ilk+n || ilk>=son+n) ++ayri;
        else if (ilk<son) ++geri;
        else ++ileri;
        memmove(a+son,a+ilk,n);
        for (unsigned i=0; i<sinir; ++i)
            if (a[i]!=deger(i-son<n ? i-son+ilk : i,tuz)) sonuc("tasi bekci");
    }
    // Python ile bağımsız sayım: xorshift32(253), her tur 5 çekim,
    // 64 ve 8192 katlarında birer ek çekim, n>0 için bir fark konumu.
    if (ayni!=3183 || ayri!=17176 || geri!=89723 || ileri!=89918 ||
        durum!=488793980) sonuc("ortusme");
    for (unsigned i=0; i<64; ++i) if (hizalar[i]!=~0ULL) sonuc("hiza");
}

// PVH kimlik eşlemesinde iki ayrı 2 MiB yaprağı kaldır. İki kaynaktan
// yalnız biri sınırda olduğunda da sekizli okuma sonraki sayfaya geçemez.
static void sinir(void) {
    boy cr3;
    __asm__ volatile("mov %%cr3,%0":"=r"(cr3));
    boy *kok=(boy *)(*(boy *)cr3 & ~4095ULL);
    boy *pd=(boy *)(kok[0] & ~4095ULL);
    pd[16]=pd[32]=0;
    __asm__ volatile("mov %0,%%cr3" :: "r"(cr3) : "memory");
    bayt *x=(bayt *)(32ULL*M), *y=(bayt *)(64ULL*M);
    if (!kdl_metin_esit(0,0) || kdl_metin_esit(0,x) || kdl_metin_esit(y,0)) sonuc("bos");
    for (unsigned n=0; n<=128; ++n) {
        bayt *p=x-n, *q=y-n;
        memset(p,195,n);
        memcpy(q,p,n);
        for (unsigned i=0; i<n; ++i) if (q[i]!=195) sonuc("sinir");
        if (!n) continue;
        p[n-1]=q[n-1]=0;
        if (!kdl_metin_esit(p,q)) sonuc("iki sinir");
        for (unsigned j=0; j<8; ++j) {
            memcpy(a+j,p,n);
            if (!kdl_metin_esit(a+j,q) || !kdl_metin_esit(p,a+j)) sonuc("tek sinir");
        }
        q[n-1]=1;
        if (kdl_metin_esit(p,q)) sonuc("kisa");
    }
}
