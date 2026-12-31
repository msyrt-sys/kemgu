// Lig 198'in saatini, bölgesini ve karşılaştırıcısını kullanır.
#include <regex.h>
static void ek202(D *d,int x) {
    if(d->n==d->kap) kdl_dizi_kapasite_ayarla(d->b,d,2*d->n+1);
    d->v[d->n++]=x;
}

// Ölçülen ERE alt dilinde en sol ve en uzun eşleşme, tek dış grup.
// Her çağrının derleme, çıktı ve temizleme giderleri süreye dahildir.
enum {ARA, ESLESIR, TUM, GRUP};
static R rx202(KdlBolge *b,S s,S desen,int kip) {
    regex_t r;
    if(regcomp(&r,desen,REG_EXTENDED))abort();
    regmatch_t m[2];
    D *d=kip>=TUM?dizi(b,0):NULL;
    R sonuc=kip==ESLESIR?0:-1;
    S p=s;
    for(;;){
        int h=regexec(&r,p,kip==GRUP?2:1,m,0);
        if(h==REG_NOMATCH)break;
        if(h||m[0].rm_eo<=m[0].rm_so)abort();
        if(kip==ARA){sonuc=(int64_t)m[0].rm_so*4294967296+m[0].rm_eo-m[0].rm_so;break;}
        if(kip==ESLESIR){sonuc=1;break;}
        if(kip==GRUP){ek202(d,m[1].rm_so);ek202(d,m[1].rm_eo);break;}
        ek202(d,p-s+m[0].rm_so);ek202(d,m[0].rm_eo-m[0].rm_so);
        p+=m[0].rm_eo;
    }
    regfree(&r);
    return d?(R)d:sonuc;
}

// Düz desenlerde aynı üç komut dizisi. Sarmalayıcı iki dilde de
// komutları üçlüler halinde taşıyor, 65536 sınırına son komut dahil değil.
static D *derle202(KdlBolge *b,S s) {
    int n=strlen(s);
    for(int i=0;i<n;i++)if(!((s[i]>='0'&&s[i]<='9')||
            (s[i]>='A'&&s[i]<='Z')||(s[i]>='a'&&s[i]<='z')))abort();
    if(n>65536){D *d=dizi(b,1);d->v[0]=-1;return d;}
    D *op=dizi(b,n+1),*a=dizi(b,n+1),*y=dizi(b,n+1);
    for(int i=0;i<=n;i++){op->v[i]=i==n?4:0;a->v[i]=s[i];y->v[i]=0;}
    D *d=dizi(b,3*(n+1));
    for(int i=0;i<=n;i++){
        d->v[i*3]=op->v[i]; d->v[i*3+1]=a->v[i]; d->v[i*3+2]=y->v[i];
    }
    return d;
}

static D *kod202(KdlBolge *b,S s) {
    const unsigned char *p=(const unsigned char *)s;
    int n=strlen(s);
    D *d=dizi(b,n);
    // Düz ASCII'de dönüştürme ve doğrulama tek geçiş.
    int h=0;
    for(int i=0;i<n;i++){h|=p[i];d->v[i]=p[i];}
    if(!(h&128))return d;
    d->n=0;
    for(int i=0;i<n;){
        int c=p[i++];
        if(c<128){d->v[d->n++]=c;continue;}
        int k=c<194||c>=245?0:c<224?1:c<240?2:3;
        int z=c&(63>>k),j=0;
        while(j<k&&j<n-i&&(p[i+j]&192)==128)z=z*64+(p[i+j++]&63);
        if(!k||j!=k||(k==2&&z<2048)||(k==3&&z<65536)||z>1114111||
           (z>=55296&&z<=57343))z=65533;
        else i+=k;
        d->v[d->n++]=z;
    }
    return d;
}
static S json202(KdlBolge *b,S s) {
    int n=strlen(s),i=0;
    typedef unsigned char Blok __attribute__((vector_size(16)));
    while(n-i>=16){
        Blok v;memcpy(&v,s+i,16);
        if(__builtin_reduce_or((v<32)|(v==34)|(v==92)))break;
        i+=16;
    }
    while(i<n&&(unsigned char)s[i]>=32&&s[i]!=34&&s[i]!=92)i++;
    char *z=kdl_bolge_ayir(b,i==n?n+3:6*n+3),*p=z;
    *p++=34;memcpy(p,s,i);p+=i;
    for(;i<n;i++){
        unsigned c=(unsigned char)s[i];
        if(c==34||c==92){*p++=92;*p++=c;}
        else if(c>=32)*p++=c;
        else if(c==9||c==10||c==13){*p++=92;*p++=c==9?'t':c==10?'n':'r';}
        else {snprintf(p,7,"\\u%04x",c);p+=6;}
    }
    *p++=34;*p=0;return z;
}
#ifdef DOSYA
static R oku202(KdlBolge *b,int tek) {
    FILE *f=fopen("kaynak","rb");
    if(!f)abort();
    D *d=tek?NULL:yer(b,0,sizeof(S));
    char *s=NULL;
    size_t kap=0;
    ssize_t n;
    S sonuc="";
    while((n=getline(&s,&kap,f))>=0){
        if(memchr(s,0,n))abort();
        if(n&&s[n-1]==10)n--;
        if(n&&s[n-1]==13)n--;
        sonuc=kes(b,s,n);
        if(tek)break;
        if(d->n==d->kap)kdl_dizi_kapasite_ayarla(b,d,2*d->n+1);
        ((S*)d->v)[d->n++]=sonuc;
    }
    free(s);
    if(ferror(f)||fclose(f))abort();
    return tek?(R)sonuc:(R)d;
}
#endif
