/* LD_PRELOAD: pthread_mutex_init ve ikinci readdir hata verir. */
#include <dirent.h>
#include <errno.h>
#include <pthread.h>
#include <stddef.h>
int pthread_mutex_init(pthread_mutex_t *m, const pthread_mutexattr_t *a) { (void)m; (void)a; return EAGAIN; }
struct dirent *readdir(DIR *d) {
    static struct dirent e;
    static int n;
    (void)d;
    if (n++ > 0) { errno = EIO; return NULL; }
    e.d_name[0] = 'a';
    return &e;
}
