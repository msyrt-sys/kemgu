// Yerel TCP akışı. Kısa okumalarda iki taraf da toplam boyu tamamlar.
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <pthread.h>
extern uint64_t kdl_soket_baglan(S,int);
extern int kdl_soket_kapat(uint64_t),kdl_soket_gonder(uint64_t,S),kdl_soket_zaman_asimi(uint64_t,int);
extern S kdl_soket_al_r(KdlBolge*,uint64_t,int);
static uint64_t h198;
static int es,al,m;
static S veri;
static pthread_t isci;
static void *eslik(void *arg) {
    char buf[16384];
    for(int i=0;i<m;){
        int n=m-i>16384?16384:m-i;
        int z=al?send(es,veri+i,n,0):recv(es,buf,n,0);
        if(z<=0||(!al&&memcmp(veri+i,buf,z)))abort();
        i+=z;
    }
    return arg;
}
static void basla(S s,int boy,int oku) {
    int fd=socket(AF_INET,SOCK_STREAM,0);
    struct sockaddr_in a={.sin_family=AF_INET,.sin_addr.s_addr=htonl(INADDR_LOOPBACK)};
    socklen_t l=sizeof a;
    if(fd<0||bind(fd,(void*)&a,l)||getsockname(fd,(void*)&a,&l)||listen(fd,1))abort();
    h198=kdl_soket_baglan("127.0.0.1",ntohs(a.sin_port));
    if(!h198||kdl_soket_zaman_asimi(h198,5000))abort();
    es=accept(fd,NULL,NULL);
    close(fd);
    veri=s;m=boy;al=oku;
    if(es<0||pthread_create(&isci,NULL,eslik,NULL))abort();
}
static void bitir(R r){
    if((al&&strcmp((S)r,veri))||(!al&&r))abort();
    if(pthread_join(isci,NULL)||close(es))abort();
}
static S al198(KdlBolge *b,int n){
    char *z=kdl_bolge_ayir(b,n+1);
    for(int i=0;i<n;){
        S p=kdl_soket_al_r(b,h198,n-i>16384?16384:n-i);
        if(!p||!*p)abort();
        int k=strlen(p);memcpy(z+i,p,k);i+=k;
    }
    if(kdl_soket_kapat(h198))abort();
    z[n]=0;return z;
}
