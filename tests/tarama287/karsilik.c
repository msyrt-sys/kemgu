// C'de taşma tanımlı olsun. KEMGU tam8 her hedefte işaretlidir.
typedef unsigned U;
typedef const signed char *Metin;
extern int kdl_metin_uzunluk(Metin);

static int oku(Metin m, int i) {
    return i < 0 ? 0 : m[i];
}

U satir_c(Metin m, int i) {
    int n = kdl_metin_uzunluk(m);
    U s = 0;
    int bas = i;
    for (; i < n; ++i) {
        if (oku(m, i) == 10) {
            s = 31 * s + (U)(i - bas);
            bas = i + 1;
        }
    }
    return bas < n ? 31 * s + (U)(n - bas) : s;
}

U sayi_c(Metin m, int i) {
    int n = kdl_metin_uzunluk(m);
    U s = 0, x = 0;
    for (; i < n; ++i) {
        U r = (U)oku(m, i) - '0';
        if (r < 10) x = 10 * x + r;
        else { s += x; x = 0; }
    }
    return s + x;
}

U json_c(Metin m, int i) {
    int n = kdl_metin_uzunluk(m);
    for (; i < n; ++i) {
        int b = oku(m, i);
        if (b == '"') return (U)i;
        if (b == 92 && i + 1 < n) ++i;
    }
    return (U)-1;
}

U yol_c(Metin m, int i) {
    int n = kdl_metin_uzunluk(m);
    U s = 0, x = 0;
    for (; i < n; ++i) {
        int b = oku(m, i);
        if (b != '/') x = (x << 5) + x + (U)b;
        else { s = 17 * s + x + 1; x = 0; }
    }
    return s * 17 + x;
}

U sozcuk_c(Metin m, int i) {
    int n = kdl_metin_uzunluk(m);
    U s = 0;
    int bos = 1;
    for (; i < n; ++i) {
        unsigned char b = (unsigned char)oku(m, i);
        s += bos && b > 32;
        bos = b <= 32;
    }
    return s;
}
