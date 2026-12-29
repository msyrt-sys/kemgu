// İşlemden önce ve sonra, yalnız geçici çalışma dizininde.
#include <unistd.h>
#include <sys/stat.h>
#include <sys/socket.h>
#include <netinet/in.h>
extern S kdl_dosya_dizin_listele_r(KdlBolge *,S);
static S oku(KdlBolge *b,S yol,int m,int metin) {
    FILE *f=fopen(yol,"rb");
    if(!f)abort();
    char *z=kdl_bolge_ayir(b,m+1);
    if(fread(z,1,m,f)!=(size_t)m||fgetc(f)!=EOF||ferror(f)||fclose(f))abort();
    if(metin&&memchr(z,0,m))abort();
    z[m]=0;
    return z;
}
static int yaz(S yol,S p,int m,int satir,int ek) {
    FILE *f=fopen(yol,ek?"ab":"wb");
    if(!f||fwrite(p,1,m,f)!=(size_t)m||(satir&&fputc(10,f)==EOF)||fflush(f)||fclose(f))abort();
    return m+satir;
}
static D *adlar(KdlBolge *b,S yol) {
    S s=kdl_dosya_dizin_listele_r(b,yol);
    if(!s)abort();
    int n=!!*s;
    for(S p=s;*p;p++)n+=*p=='/';
    D *d=yer(b,n,sizeof(S));
    S *v=(S*)d->v;
    for(int i=0;i<n;i++){
        S p=strchr(s,'/');
        v[i]=kes(b,s,p?(size_t)(p-s):strlen(s));
        if(p)s=p+1;
    }
    return d;
}
static void dosyalar(int m,int kur) {
    char ad[300];
    if(kur&&mkdir("liste",0700))abort();
    for(int i=0;i<m;i+=128){
        snprintf(ad,sizeof ad,"liste/%0*d",m<128?m:128,i);
        if(kur)yaz(ad,"",0,0,0);
        else if(unlink(ad))abort();
    }
    if(!kur&&rmdir("liste"))abort();
}
static D *ham(KdlBolge *b,int n) {
    S p=oku(b,"kaynak",4*n,0);
    D *d=yer(b,4*n,1);
    memcpy(d->v,p,4*n);return d;
}
static D *satirlar(KdlBolge *b,int n) {
    S p=oku(b,"kaynak",4*n,1);
    if(strchr(p,10)||strchr(p,13))abort();
    D *d=yer(b,1,sizeof(S));
    *(S*)d->v=p;return d;
}
