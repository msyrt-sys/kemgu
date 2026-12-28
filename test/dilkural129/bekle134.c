/* S36: Süreyi aşan herhangi bir programı boş kanalda bekliyor sayma. */
#include <pthread.h>
#include <unistd.h>

extern int __real_pthread_cond_wait(pthread_cond_t *, pthread_mutex_t *);

int __wrap_pthread_cond_wait(pthread_cond_t *kosul, pthread_mutex_t *kilit) {
    static int bildirildi;
    if (!bildirildi) {
        if (write(STDERR_FILENO, "S36\n", 4) != 4) _exit(125);
        bildirildi = 1;
    }
    return __real_pthread_cond_wait(kosul, kilit);
}
