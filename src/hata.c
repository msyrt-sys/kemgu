#include "hata.h"
#include <stdio.h>
#include <string.h>

static HataCallback g_hata_callback = NULL;
static void *g_hata_callback_ctx = NULL;

/* [D-856] E4y: AYNI tanı (kod, satır, sütun) bir analizde yalnız BİR kez raporlanır. Çağrı argümanları iki pas
 * görür (D-320/D-375) ve modül yükleyici ile tip denetleyici aynı T040'ı ayrı ayrı bildirir → kullanıcıya yinelenen
 * satırlar gidiyordu. Liste her geri çağırma kurulumunda (LSP/test analiz sınırı) sıfırlanır; CLI süreç başına tek
 * analizdir. Sayaçlar (tip_kontrol hata_sayisi) ETKİLENMEZ — yalnız raporlama süzülür. */
#define HATA_TEKIL_KAP 4096
static int g_tekil_sayi = 0;
static int g_tekil_sat[HATA_TEKIL_KAP];
static int g_tekil_sut[HATA_TEKIL_KAP];
static char g_tekil_kod[HATA_TEKIL_KAP][12];

static int hata_tekil_gorulmus(int satir, int sutun, const char *kod) {
    for (int i = 0; i < g_tekil_sayi; i++)
        if (g_tekil_sat[i] == satir && g_tekil_sut[i] == sutun && strncmp(g_tekil_kod[i], kod, 11) == 0)
            return 1;
    if (g_tekil_sayi < HATA_TEKIL_KAP) {
        g_tekil_sat[g_tekil_sayi] = satir;
        g_tekil_sut[g_tekil_sayi] = sutun;
        strncpy(g_tekil_kod[g_tekil_sayi], kod, 11);
        g_tekil_kod[g_tekil_sayi][11] = '\0';
        g_tekil_sayi++;
    }
    return 0;
}

void hata_callback_ayarla(HataCallback cb, void *ctx) {
    g_tekil_sayi = 0;   /* [D-856] analiz sınırı */
    g_hata_callback = cb;
    g_hata_callback_ctx = ctx;
}

static const char *satir_baslangici_bul(const char *kaynak, int hedef_satir) {
    const char *p = kaynak;
    int satir = 1;
    while (*p && satir < hedef_satir) {
        if (*p == '\n') satir++;
        p++;
    }
    return p;
}

static int satir_uzunlugu_bul(const char *satir_bas) {
    int uz = 0;
    while (satir_bas[uz] && satir_bas[uz] != '\n' && satir_bas[uz] != '\r') {
        uz++;
    }
    return uz;
}

static void raporla_ic(
    const char *onek,
    const char *dosya_adi,
    const char *kaynak,
    int satir,
    int sutun,
    const char *kod,
    const char *mesaj,
    const char *ipucu
) {
    if (kod && hata_tekil_gorulmus(satir, sutun, kod)) return;   /* [D-856] */
    /* LSP/test toplama modu: callback varsa stderr yazma — sadece callback cagir. */
    if (g_hata_callback) {
        g_hata_callback(satir, sutun, kod, mesaj, ipucu, g_hata_callback_ctx);
        return;
    }

    int satir_genislik = 1;
    int s = satir;
    while (s >= 10) { satir_genislik++; s /= 10; }

    fprintf(stderr, "%s[%s]: %s\n", onek, kod, mesaj);
    fprintf(stderr, "%*s--> %s:%d:%d\n", satir_genislik + 1, "", dosya_adi, satir, sutun);
    fprintf(stderr, "%*s|\n", satir_genislik + 1, "");

    const char *satir_bas = satir_baslangici_bul(kaynak, satir);
    int satir_uz = satir_uzunlugu_bul(satir_bas);

    fprintf(stderr, "%*d | %.*s\n", satir_genislik, satir, satir_uz, satir_bas);
    fprintf(stderr, "%*s|", satir_genislik + 1, "");

    for (int i = 0; i < sutun; i++) {
        fputc(' ', stderr);
    }
    fprintf(stderr, "^\n");

    if (ipucu) {
        fprintf(stderr, "%*s|\n", satir_genislik + 1, "");
        fprintf(stderr, "%*s= ipucu: %s\n", satir_genislik + 1, "", ipucu);
    }

    fprintf(stderr, "\n");
}

void hata_raporla(const char *dosya_adi, const char *kaynak, int satir, int sutun,
                  const char *kod, const char *mesaj, const char *ipucu) {
    raporla_ic("hata", dosya_adi, kaynak, satir, sutun, kod, mesaj, ipucu);
}

/* [D-919] D7c2 1. adim: OLUMCUL OLMAYAN tani. Bicim ve geri cagirma yolu hata ile
 * AYNI (LSP/--checkdump toplar), yalniz onek "uyari"; sayaclara hic dokunulmaz. */
void uyari_raporla(const char *dosya_adi, const char *kaynak, int satir, int sutun,
                   const char *kod, const char *mesaj, const char *ipucu) {
    raporla_ic("uyari", dosya_adi, kaynak, satir, sutun, kod, mesaj, ipucu);
}
