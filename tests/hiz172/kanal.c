#include "ortak.h"

#include <pthread.h>

typedef struct {
    i64 d[1024];
    int n, t, adet, bas, son;
    pthread_mutex_t kilit;
    pthread_cond_t yer, veri;
} Kanal;

static void *uret(void *p) {
    Kanal *k = p;
    for (int i = 0; i < k->n; ++i) {
        pthread_mutex_lock(&k->kilit);
        while (k->adet == 1024) pthread_cond_wait(&k->yer,&k->kilit);
        GOZ(k->d,k->son,1024) = (i+k->t)%997;
        k->son = (k->son+1)%1024;
        ++k->adet;
        pthread_cond_signal(&k->veri);
        pthread_mutex_unlock(&k->kilit);
    }
    return NULL;
}
static i64 is(int n, int t) {
    Kanal k = {.n=n, .t=t, .kilit=PTHREAD_MUTEX_INITIALIZER,
               .yer=PTHREAD_COND_INITIALIZER, .veri=PTHREAD_COND_INITIALIZER};
    pthread_t g;
    if (pthread_create(&g,NULL,uret,&k)) abort();
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        pthread_mutex_lock(&k.kilit);
        while (!k.adet) pthread_cond_wait(&k.veri,&k.kilit);
        int x = GOZ(k.d,k.bas,1024);
        k.bas = (k.bas+1)%1024;
        --k.adet;
        pthread_cond_signal(&k.yer);
        pthread_mutex_unlock(&k.kilit);
        s += x*(1+i%7);
    }
    if (pthread_join(g,NULL)) abort();
    pthread_mutex_destroy(&k.kilit);
    pthread_cond_destroy(&k.yer);
    pthread_cond_destroy(&k.veri);
    return s;
}
