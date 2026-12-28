// En çok dokuz basamakta taşma olamaz. Diğer her durum eski yoldan geçer.
static int kisa112(const char *s, int64_t *v) {
    if (!s || !*s) return 0;
    int eksi = *s == '-';
    if (eksi || *s == '+') s++;
    int64_t n = 0;
    int i = 0;
    for (; i < 9 && s[i] >= '0' && s[i] <= '9'; i++)
        n = 10*n + (s[i]-'0');
    if (!i || s[i]) return 0;
    *v = eksi ? -n : n;
    return 1;
}
