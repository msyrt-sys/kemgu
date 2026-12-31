// Sabit sınıfın ilk geçişi ve ASCII JSON alt dili.
static S ara(S p) {
    while((p=strchr(p,'Z'))){
        if((unsigned)(p[1]-48)<10 && (unsigned)(p[2]-48)<10)return p;
        p++;
    }
    return NULL;
}
typedef signed char V __attribute__((vector_size(16)));
static S duz(KdlBolge *b,S s,int oku) {
    int n=strlen(s);
    if(oku){
        if(n<2||s[0]!=34||s[n-1]!=34)abort();
        s++;n-=2;
    }
    char *z=kdl_bolge_ayir(b,n+3),*p=z+!oku;
    int i=0;
    for(;i<=n-16;i+=16){
        V v;memcpy(&v,s+i,16);
        if(__builtin_reduce_or((v<32)|(v==34)|(v==92)))abort();
        memcpy(p+i,&v,16);
    }
    for(;i<n;i++){
        if(s[i]<32||s[i]==34||s[i]==92)abort();
        p[i]=s[i];
    }
    if(!oku)z[0]=z[n+1]=34;
    z[n+2*!oku]=0;
    return z;
}
static int adet(S s,int n,char h){
    int k=0,i=0;
    for(;i<=n-64;i+=64){
        V a,c,d,e;
        memcpy(&a,s+i,16);memcpy(&c,s+i+16,16);
        memcpy(&d,s+i+32,16);memcpy(&e,s+i+48,16);
        k-=(signed char)__builtin_reduce_add((a==(signed char)h)+(c==(signed char)h)+(d==(signed char)h)+(e==(signed char)h));
    }
    for(;i<n;i++)k+=s[i]==h;
    return k;
}
