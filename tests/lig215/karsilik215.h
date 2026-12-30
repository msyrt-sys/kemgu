// İki kat kapasite, açık adresleme, doğrusal yoklama, yarı dolu tablo.
static R kur215(KdlBolge *b,D *x,int kume){
    unsigned k=2*x->n;
    int *a=kdl_bolge_ayir(b,4*k),*v=kume?NULL:kdl_bolge_ayir(b,4*k);
    unsigned char *dolu=kdl_bolge_ayir(b,k);
    memset(dolu,0,k);
    D *d=kume?dizi(b,x->n):NULL;
    if(d)d->n=0;
    int64_t toplam=0;
    for(int tur=0;tur<(kume?1:2);tur++)for(int j=0;j<x->n;j++){
        int h=x->v[j];
        unsigned i=((uint32_t)h*2654435761u)&(k-1);
        while(dolu[i]&&a[i]!=h)i=(i+1)&(k-1);
        if(tur){if(!dolu[i])abort();toplam+=v[i];}
        else{
            if(d&&!dolu[i])d->v[d->n++]=h;
            dolu[i]=1;a[i]=h;if(v)v[i]=h;
        }
    }
    return kume?(R)d:toplam;
}
static S liste215(KdlBolge *b,D *d){
    S *l=(S*)d->v;
    size_t n=d->n;
    for(int i=0;i<d->n;i++)n+=strlen(l[i]);
    char *s=kdl_bolge_ayir(b,n),*p=s;
    for(int i=0;i<d->n;i++){
        if(i)*p++=',';
        size_t m=strlen(l[i]);memcpy(p,l[i],m);p+=m;
    }
    *p=0;return s;
}
static S tekrar215(KdlBolge *b,S s,int adet){
    size_t n=strlen(s);
    char *p=kdl_bolge_ayir(b,adet*n+1);
    for(int i=0;i<adet;i++)memcpy(p+n*i,s,n);
    p[adet*n]=0;return p;
}
// Yalnız ölçülen ASCII alt dili. Türkçe I dönüşümünde iki bayt gerekir.
static S harf215(KdlBolge *b,S s,int buyuk){
    size_t n=strlen(s);char *p=kdl_bolge_ayir(b,2*n+1),*q=p;
    for(;*s;s++){
        if(*s==(buyuk?'i':'I')){*q++=0xc4;*q++=buyuk?0xb0:0xb1;}
        else if((unsigned)(*s-(buyuk?'a':'A'))<26)*q++=*s^32;
        else *q++=*s;
    }
    *q=0;return p;
}
static long long tamsayi215(int n){return n==16?123:n==512?-987654321:8123456789123456789LL;}
static double kesir215(int n){return n==16?1.5:n==512?-9876.125:123456789.123456;}
static int64_t bit215(double z){int64_t v;memcpy(&v,&z,sizeof v);return v;}
