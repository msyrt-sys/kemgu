/* Beklenen SIGABRT için paylaşımlı konakta çekirdek dökümü üretme. */
#ifdef __linux__
#include <sys/prctl.h>
#include <stdlib.h>

__attribute__((constructor))
static void dokumu_kapat(void) {
    if (prctl(PR_SET_DUMPABLE, 0) != 0) _Exit(125);
}
#endif
