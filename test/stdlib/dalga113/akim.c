// C113-001 için maliyet deneyi. Her yol kendi dosyasını açar.
// Paylaşılan tutamacın kilidini döngü boyunca tutan bir yol yoktur.
#include "ortak.h"

extern uint64_t kdl_dosya_ac(const char *, const char *);
extern int32_t kdl_dosya_bayt_oku(uint64_t);
extern void kdl_dosya_kapat(uint64_t);

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    uint64_t toplam = 0, satir = 0, adet = 0;
    if (ES(argv[2], "bayt")) {
        uint64_t h = kdl_dosya_ac(argv[1], "okuma");
        if (!h) return 2;
        int c;
        while ((c = kdl_dosya_bayt_oku(h)) >= 0) {
            toplam += c;
            satir += c == '\n';
            adet++;
        }
        kdl_dosya_kapat(h);
        if (c != -1) return 3;
    } else {
        unsigned char b[65536];
        FILE *f = ac(argv[1], "rb");
        size_t n, boy = ES(argv[2], "tek") ? 1 : sizeof b;
        while ((n = fread(b, 1, boy, f)) > 0) {
            for (size_t i = 0; i < n; i++) {
                toplam += b[i];
                satir += b[i] == '\n';
            }
            adet += n;
        }
        int hata = ferror(f);
        if (fclose(f) || hata) return 3;
    }
    printf("%" PRIu64 " %" PRIu64 " %" PRIu64 "\n", toplam, satir, adet);
    return 0;
}
