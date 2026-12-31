#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef const signed char *Metin;
typedef uint32_t (*Kem)(void *, Metin, int);
typedef uint32_t (*C)(Metin, int);
#define BILDIR(ad) extern uint32_t ad##287(void *, Metin, int); extern uint32_t ad##_c(Metin, int)
BILDIR(satir);
BILDIR(sayi);
BILDIR(json);
BILDIR(yol);
BILDIR(sozcuk);

static Kem kem[] = {satir287, sayi287, json287, yol287, sozcuk287};
static C karsilik[] = {satir_c, sayi_c, json_c, yol_c, sozcuk_c};
unsigned long long komut287;

static int dene(int is, const char *m, int i, int yaz) {
    komut287 = 0;
    uint32_t k = kem[is](NULL, (Metin)m, i);
    unsigned long long adet = komut287;
    komut287 = 0;
    uint32_t c = karsilik[is]((Metin)m, i);
    if (k != c) {
        fprintf(stderr, "iş %d, boy %zu, i %d, K %u C %u\n", is, strlen(m), i, k, c);
        return 10 + is;
    }
    if (yaz) printf("%u %llu %llu\n", k, adet, komut287);
    return 0;
}

int main(void) {
    // Sınır, arka arkaya ayırıcı, kaçış, uzun sayı ve UTF-8.
    const char *veri[] = {"", "\n\n", "///a//b", "0 4294967297", "a\\\"b\"", "\\\\\"", "ç\tş\r\nğ", "a\0b"};
    const char *birim[] = {"başlık\nuzun bir satır\n\nson\n", "1,27,348,54006,71,5982;",
                           "uzun bir \\\"metin\\\" ve \\\\ yol", "/usr/local/share/kemgu",
                           "bir iki\tüç   dört\n"};
    char m[8192];
    uint32_t r = 287;
    for (int is = 0; is < 5; ++is) {
        for (int t = 0; t < 2048; ++t) {
            int n = t % 257;
            for (int j = 0; j < n; ++j) {
                r = 1664525u * r + 1013904223u;
                m[j] = (char)(1 + ((r >> 8) % 255));
            }
            m[n] = 0;
            const char *p = t < 8 ? veri[t] : m;
            int l = (int)strlen(p);
            int bas[] = {-2, 0, l/2, l, l+1, INT32_MAX};
            for (int j = 0; j < 6; ++j) {
                int rc = dene(is, p, bas[j], 0);
                if (rc) return rc;
            }
        }
        m[0] = 0;
        for (int j = 0; j < 128; ++j) strcat(m, birim[is]);
        if (is == 2) strcat(m, "\"");
        int rc = dene(is, m, 0, 1);
        if (rc) return rc;
    }
    return 0;
}
