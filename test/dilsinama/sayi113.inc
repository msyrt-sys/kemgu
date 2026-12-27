// İşaretten sonra en çok dokuz ASCII basamak. Bu aralıkta tam32 bile taşmaz.
static int kdl_kisa_sayi(const char *s, int arti, int64_t *n) {
    if (!s) return 0;
    int eksi = *s == '-';
    if (eksi || (arti && *s == '+')) ++s;
    int64_t v = 0;
    int i = 0;
    while (i < 9 && s[i] >= '0' && s[i] <= '9') {
        v = v * 10 + (s[i] - '0');
        ++i;
    }
    if (!i || s[i]) return 0;
    *n = eksi ? -v : v;
    return 1;
}

// Çağıran büyüklüğü denetler. Sıfırın kesirli yazımı eski yoldadır.
static void kdl_kisa_yaz(char *out, int64_t n, int eksi) {
    char ters[9];
    int i = 0;
    if (eksi) *out++ = '-';
    if (n < 0) n = -n;
    do {
        ters[i++] = (char)('0' + n % 10);
        n /= 10;
    } while (n);
    while (i) *out++ = ters[--i];
    *out = 0;
}
