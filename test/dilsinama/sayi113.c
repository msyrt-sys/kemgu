// İki sürümde de aynı doğrulama ve dönüştürme sırası. Çıktı baytları karşılaştırılır.
#include "ortak.h"

extern int32_t kdl_metin_tam_gecerli(const char *);
extern int64_t kdl_metin_tam(const char *);
extern int32_t kdl_metin_kesirli_gecerli(const char *);
extern double kdl_metin_kesirli(const char *);
extern const char *kdl_tam_metin(int64_t);
extern const char *kdl_kesirli_metin(double);

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    int kip = atoi(argv[1]);
    if (kip == 0) {
        char s[512];
        while (fgets(s, sizeof s, stdin)) {
            s[strcspn(s, "\r\n")] = 0;
            int64_t t = kdl_metin_tam(s);
            double d = kdl_metin_kesirli(s);
            printf("%d %" PRId64 " %d %a %s %s\n", kdl_metin_tam_gecerli(s), t,
                   kdl_metin_kesirli_gecerli(s), d, kdl_tam_metin(t), kdl_kesirli_metin(d));
        }
        return ferror(stdin) != 0;
    }
    const char *ornek[] = {"1", "-12", "123", "1234", "-12345", "123456",
                           "1234567", "12345678", "-123456789"};
    int64_t deger[9];
    for (int i = 0; i < 9; i++) deger[i] = strtoll(ornek[i], NULL, 10);
    uint64_t t = 0;
    for (int i = 0; i < 900000; i++) {
        const char *s = ornek[i % 9];
        int64_t x = (i % 2 ? -1 : 1) * deger[i % 9];
        if (kip == 1) {
            if (kdl_metin_tam_gecerli(s)) t += kdl_metin_tam(s);
        } else if (kip == 2) {
            if (kdl_metin_kesirli_gecerli(s)) t += (int64_t)kdl_metin_kesirli(s);
        } else {
            const char *v = kip == 3 ? kdl_tam_metin(x) : kdl_kesirli_metin((double)x);
            t += (unsigned char)v[strlen(v)-1];
        }
    }
    printf("%" PRIu64 "\n", t);
    return 0;
}
