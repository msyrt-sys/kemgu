// Sadece QEMU initramfs içinde PID 1. Dosya sistemi sürücüsünü Linux sağlar.
#define _GNU_SOURCE
#include <dirent.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/syscall.h>
#include <unistd.h>

#define D(x) do { if (!(x)) { dprintf(1,"HATA251 %d %m\n",__LINE__); for (;;) pause(); } } while (0)

__attribute__((noinline)) static void ayrac251(void) {
    unsigned long t;
    __asm__ volatile("isb\nmrs %0,cntvct_el0" : "=r"(t) :: "memory");
}

static int liste(const char *d) {
    DIR *p = opendir(d);
    D(p);
    int n = 0;
    while (readdir(p)) ++n;
    D(!closedir(p));
    return n;
}

static void olc(const char *kok, int n) {
    char d[64], ad[96], yeni[96];
    snprintf(d,sizeof d,"/%s/D%d",kok,n);
    snprintf(ad,sizeof ad,"%s/Belge-%05d.txt",d,n);
    snprintf(yeni,sizeof yeni,"%s/Yeni-Belge.txt",d);
    // Dizin sayfaları önceden yüklü, hedef dosya henüz açılmadı.
    D(liste(d)==n+2);
    ayrac251();
    int f = open(ad,O_RDONLY);
    D(f>=0 && !close(f));
    ayrac251();
    ayrac251();
    int say = liste(d);
    ayrac251();
    D(say==n+2);
    ayrac251();
    f = open(yeni,O_CREAT|O_EXCL|O_WRONLY,0644);
    D(f>=0 && write(f,"*",1)==1 && !close(f));
    ayrac251();
    ayrac251();
    D(!unlink(yeni));
    ayrac251();
    D(liste(d)==n+2);
}

int main(void) {
    if (getpid()!=1) return 1;
    D(!mount("devtmpfs","/dev","devtmpfs",0,NULL));
    int f = open("/dev/console",O_RDWR);
    D(f>=0);
    for (int i=0;i<3;i++) D(dup2(f,i)==i);
    int m=open("/nls.ko",O_RDONLY);
    D(m>=0 && !syscall(SYS_finit_module,m,"",0));
    D(!mount("/dev/vda","/e","ext2",MS_NOATIME,NULL));
    D(!mount("/dev/vdb","/f","vfat",MS_NOATIME,"iocharset=iso8859-1"));
    int adet[]={1,100,5000};
    for (int i=0;i<3;i++) {
        olc("e",adet[i]);
        olc("f",adet[i]);
    }
    D(!umount("/e") && !umount("/f"));
    dprintf(1,"OK251\n");
    for (;;) pause();
}
