// Yalnız QEMU initramfs içinde PID 1. Ayrı Linux vfat ölçüsü.
#define _GNU_SOURCE
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static unsigned char veri[4096];
static void denetle(int iyi, int satir) {
    if (!iyi) {
        dprintf(1,"HATA %d %m\n",satir);
        for (;;) pause();
    }
}
#define D(x) denetle((x),__LINE__)
static long saat(void) {
    struct timespec t;
    D(!clock_gettime(CLOCK_MONOTONIC_RAW,&t));
    return t.tv_sec*1000000000L+t.tv_nsec;
}

static void olc(int no, int n) {
    char yol[64], dizin[16];
    long bas=saat();
    if (no==6 && n==1000) {
        DIR *d=opendir("L");
        D(d!=NULL);
        int i=0;
        struct dirent *e;
        while ((e=readdir(d))) {
            if (!strcmp(e->d_name,".") || !strcmp(e->d_name,"..")) continue;
            snprintf(yol,sizeof yol,"%d",i++);
            D(!strcmp(yol,e->d_name));
        }
        D(i==n && !closedir(d));
    } else if (no==7) {
        int f=open("L/999",O_RDONLY);
        D(f>=0 && !close(f));
    } else if (no==8) {
        D(open("L/1000",O_RDONLY)<0 && errno==ENOENT);
    } else if (no<2) {
        int f=open("A",O_WRONLY|(no?0:O_APPEND));
        D(f>=0);
        long t=209;
        for(int i=0;i<n;i++) {
            t=t*48271%2147483647;
            if(no) D(lseek(f,t%16*4096,SEEK_SET)==t%16*4096);
            veri[0]=i;
            D(write(f,veri,4096)==4096);
            D(!fsync(f));
        }
        D(!close(f));
    } else for(int i=0;i<n;i++) {
        snprintf(dizin,sizeof dizin,"D%d",i%4);
        snprintf(yol,sizeof yol,"%s/%c%d",dizin,no==3?'M':no==6?'S':'F',i);
        int d=open(no==2?".":dizin,O_DIRECTORY|O_RDONLY);
        D(d>=0);
        if(no==2) D(!rename("A","B"));
        else if(no==3) D(!mkdir(yol,0755));
        else if(no==5) D(!unlink(yol));
        else {
            int f=open(yol,O_CREAT|O_EXCL|O_WRONLY,0644);
            D(f>=0);
            // KEMGU boş oluşturmayı da ayrı yayımlar.
            D(!fsync(d));
            int boy=no==6?4096:1;
            for(int j=0;j<(no==6?64:1);j++) {
                veri[0]=i+j;
                D(write(f,veri,boy)==boy);
            }
            D(!fsync(f));
            D(!close(f));
        }
        D(!fsync(d));
        D(!close(d));
    }
    dprintf(1,"NS %ld\n",saat()-bas);
}

int main(void) {
    if(getpid()!=1) return 1;
    D(!mount("devtmpfs","/dev","devtmpfs",0,NULL));
    int f=open("/dev/console",O_RDWR);
    D(f>=0);
    for(int i=0;i<3;i++) D(dup2(f,i)==i);
    int m=open("/nls.ko",O_RDONLY);
    D(m>=0 && !syscall(SYS_finit_module,m,"",0));
    D(!mount("/dev/vda2","/v","vfat",0,"iocharset=iso8859-1"));
    D(!chdir("/v"));
    for(int i=0;i<4096;i++) veri[i]=i;
    int adet=7;
    for(int i=0;i<adet;i++) {
        int n=0;
        dprintf(1,"HAZIR\n");
        D(scanf("%d",&n)==1 && n>0 && n<=1000);
        if (i==6 && n==1000) adet=9;
        olc(i,n);
    }
    D(!chdir("/") && !umount("/v"));
    dprintf(1,"BITTI\n");
    for (;;) pause();
}
