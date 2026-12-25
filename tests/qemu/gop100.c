// OVMF'nin gerçek 1920×1080 tamponunu ve satır adımını koru.
// Yalnız görünür dikdörtgeni daralt. Sağdaki dolgu özete girmemeli.
#define efi_main kemgu_baslat
#include "../../boot/efi/stub.c"
#undef efi_main

Durum efi_main(void *handle, Sistem *system) {
    Gop *g = 0;
    if (system->servis->bul(&gop_guid, 0, (void **)&g) || !g ||
        !g->kip || !g->kip->bilgi || g->kip->bilgi->gen != 1920 ||
        g->kip->bilgi->yuk != 1080 || g->kip->bilgi->satir != 1920)
        return 1;
    KipBilgi alan = *g->kip->bilgi;
    KipBilgi *eski = g->kip->bilgi;
    alan.gen = 1366;
    alan.yuk = 768;
    g->kip->bilgi = &alan;
    Durum sonuc = kemgu_baslat(handle, system);
    g->kip->bilgi = eski;
    return sonuc;
}
