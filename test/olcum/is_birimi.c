/* Sabit iş birimi: derleyici süresinin oranlandığı ölçü (G210). Derleyiciye benzer iş yapar (metin çözümleme, karma tablo,
 * ağaç kurma ve gezme, metin yazma) ama verisi çekirdeğin kendi önbelleğine sığar: 20 MB'lık ilk sürümün süresi komşu
 * çekirdeklerin yüküyle 0,08–0,21 sn arasında oynuyordu, derleyicininki %6.
 * DONDURULMUŞTUR: değişirse `sure_taban.json`daki sayılar anlamını yitirir (`derleme.py` karmasını denetler). */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define METIN (96u << 10)
#define TABLO (1u << 12)
typedef struct Dugum { struct Dugum *sol, *sag; uint32_t bas, boy, sira; } Dugum;

static uint32_t rasgele = 2463534242u;
static uint32_t sonraki(void) {
    rasgele ^= rasgele << 13; rasgele ^= rasgele >> 17; rasgele ^= rasgele << 5;
    return rasgele;
}

static uint64_t gez(const Dugum *d, uint64_t t) {
    for (; d; d = d->sag) t = gez(d->sol, t) * 31u + d->sira + d->boy;
    return t;
}

int main(void) {
    char *metin = malloc(METIN + 1), *cikti = malloc(1u << 20);
    Dugum *havuz = malloc(sizeof *havuz * METIN / 2);
    Dugum **tablo = malloc(sizeof *tablo * TABLO);
    if (!metin || !cikti || !havuz || !tablo) return 1;
    for (uint32_t i = 0; i < METIN; i++) {
        uint32_t r = sonraki() % 37u;
        metin[i] = r < 26u ? (char)('a' + r % 12u) : r < 30u ? (char)('0' + r % 10u) : ' ';
    }
    metin[METIN] = 0;
    uint64_t ozet = 0;
    for (uint32_t tur = 0; tur < 500u; tur++) {
        memset(tablo, 0, sizeof *tablo * TABLO);
        uint32_t n = 0;
        size_t yer = 0;
        for (uint32_t i = 0; i < METIN;) {
            if (metin[i] == ' ') { i++; continue; }
            uint32_t bas = i, k = 2166136261u + tur;
            while (metin[i] != ' ' && metin[i]) k = (k ^ (uint8_t)metin[i++]) * 16777619u;
            Dugum **p = &tablo[k & (TABLO - 1u)];
            while (*p) {
                int c = (*p)->boy == i - bas ? memcmp(metin + (*p)->bas, metin + bas, i - bas) : (int)((*p)->boy - (i - bas));
                if (!c) break;
                p = c < 0 ? &(*p)->sag : &(*p)->sol;
            }
            if (!*p) { havuz[n] = (Dugum){0, 0, bas, i - bas, n}; *p = &havuz[n++]; }
            memcpy(cikti + yer, "  %", 3); yer += 3;
            uint32_t s = (*p)->sira;
            do { cikti[yer++] = (char)('0' + s % 10u); s /= 10u; } while (s);
            memcpy(cikti + yer, " = ", 3); yer += 3;
            memcpy(cikti + yer, metin + bas, i - bas); yer += i - bas;
            cikti[yer++] = '\n';
        }
        for (uint32_t i = 0; i < TABLO; i++) ozet = gez(tablo[i], ozet);
        for (size_t i = 0; i < yer; i += 7) ozet = (ozet ^ (uint8_t)cikti[i]) * 1099511628211u;
    }
    printf("%" PRIu64 "\n", ozet);
    return 0;
}
