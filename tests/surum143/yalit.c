// Yalnız prova dizinini ve sistem dosyalarını okumaya izin ver.
#define _GNU_SOURCE
#include <fcntl.h>
#include <linux/landlock.h>
#include <stdio.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(int argc, char **argv) {
    struct landlock_ruleset_attr kural = {
        .handled_access_fs = LANDLOCK_ACCESS_FS_READ_FILE | LANDLOCK_ACCESS_FS_READ_DIR |
                             LANDLOCK_ACCESS_FS_EXECUTE | LANDLOCK_ACCESS_FS_REFER
    };
    int fd = syscall(SYS_landlock_create_ruleset, &kural, sizeof(kural), 0);
    if (fd < 0 || argc < 2) goto hata;
    const char *dizin[] = {".", "/usr", "/etc", "/proc", "/sys", "/dev", "/lib", "/bin", NULL};
    for (int i = 0; dizin[i]; ++i) {
        struct landlock_path_beneath_attr izin = {
            .allowed_access = kural.handled_access_fs & ~(i ? LANDLOCK_ACCESS_FS_REFER : 0),
            .parent_fd = open(dizin[i], O_PATH | O_CLOEXEC)
        };
        if (syscall(SYS_landlock_add_rule, fd, LANDLOCK_RULE_PATH_BENEATH, &izin, 0)) goto hata;
        close(izin.parent_fd);
    }
    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) ||
        syscall(SYS_landlock_restrict_self, fd, 0)) goto hata;
    close(fd);
    execvp(argv[1], argv + 1);
hata:
    perror("Paket yalıtımı");
    return 1;
}
