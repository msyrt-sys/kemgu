// Yalnız ölçüm ikilisine eklenir. Tek baytlık ayraçta konum dizisi gerekmez.
KdlDizi *bol112(KdlBolge *rho, const char *s, const char *ayrac) {
    KdlBolge *b = rho ? rho : kdl_global_bolge_al();
    KdlDizi *d = kdl_dizi_olustur(b, 8);
    if (!s || !*s) return d;
    if (!ayrac || !*ayrac || ayrac[1]) kdl_panik("tek bayt bekleniyor");
    for (;;) {
        const char *son = strchr(s, *ayrac);
        size_t n = son ? (size_t)(son - s) : strlen(s);
        char *parca = kdl_bolge_ayir(b, n + 1);
        memcpy(parca, s, n);
        parca[n] = 0;
        kdl_dizi_ekle_ptr(b, d, parca);
        if (!son) return d;
        s = son + 1;
    }
}

// Yalnız ikili_oku'nun kendi açtığı ve dışarı vermediği tutamaç.
int32_t oku112(uint64_t h, KdlBolge *rho, KdlDizi *d) {
    if (!h) return -2;
    KdlYuva *y = kdl_yuva_gir(h, KDL_TUT_DOSYA);
    FILE *f = y->nesne;
    unsigned char tampon[16384];
    size_t n;
    while ((n = fread(tampon, 1, sizeof tampon, f))) {
        for (size_t i = 0; i < n; ++i)
            kdl_dizi_ekle_tam(rho, d, tampon[i]);
    }
    int sonuc = ferror(f) ? -2 : -1;
    kdl_yuva_cik(y);
    return sonuc;
}
