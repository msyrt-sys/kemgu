// Yalnız sabit, herkese açık test girdileri. Yerel libsodium 23 ve OpenSSL 3.
typedef unsigned long long Boy;
typedef unsigned char U;
extern int sodium_init(void);
extern int crypto_hash_sha256(U*,const U*,Boy),crypto_hash_sha512(U*,const U*,Boy);
extern int crypto_auth_hmacsha256(U*,const U*,Boy,const U*),crypto_auth_hmacsha512(U*,const U*,Boy,const U*);
extern int crypto_onetimeauth_poly1305(U*,const U*,Boy,const U*);
extern int crypto_stream_chacha20_ietf_xor_ic(U*,const U*,Boy,const U*,uint32_t,const U*);
extern int crypto_aead_chacha20poly1305_ietf_encrypt_detached(U*,U*,Boy*,const U*,Boy,const U*,Boy,const U*,const U*,const U*);
extern int crypto_aead_chacha20poly1305_ietf_decrypt_detached(U*,U*,const U*,Boy,const U*,const U*,Boy,const U*,const U*);
extern int crypto_sign_seed_keypair(U*,U*,const U*);
extern int crypto_sign_detached(U*,Boy*,const U*,Boy,const U*);
extern int crypto_sign_verify_detached(const U*,const U*,Boy,const U*);
extern U *SHA384(const U*,size_t,U*);
static U anahtar[32],nonce[12],acik[32],ozel[64],imza[64],etiket[16];
static void hazirla(D *x,D *y,char *s,int n,S tip) {
    if(sodium_init()<0)abort();
    for(int i=0;i<32;i++)anahtar[i]=i;
    if(crypto_sign_seed_keypair(acik,ozel,anahtar))abort();
    if(crypto_sign_detached(imza,NULL,(U*)s,n,ozel))abort();
    if(!strcmp(tip,"coz")&&crypto_aead_chacha20poly1305_ietf_encrypt_detached(
        (U*)s,etiket,NULL,(U*)s,n,NULL,0,NULL,nonce,anahtar))abort();
    *x=(D){(int*)s,n,n,1,NULL};
    *y=(D){(int*)anahtar,32,32,1,NULL};
}
#define BAYT(d) ((U*)(d)->v)
static D *ozet(KdlBolge *b,D *x,int is) {
    int l=is==2?48:is==3||is==4?64:is==5?16:32;
    int en=is<2||is==5?4:1;
    D *d=yer(b,l/en,en);
    U *p=BAYT(d),*m=BAYT(x);
    int n=x->n,rc=0;
    switch(is){
      case 0:rc=crypto_hash_sha256(p,m,n);break;
      case 1:case 6:rc=crypto_auth_hmacsha256(p,m,n,anahtar);break;
      case 2:rc=!SHA384(m,n,p);break;
      case 3:rc=crypto_hash_sha512(p,m,n);break;
      case 4:rc=crypto_auth_hmacsha512(p,m,n,anahtar);break;
      case 5:rc=crypto_onetimeauth_poly1305(p,m,n,anahtar);break;
      case 7:{
          U *q=kdl_bolge_ayir(b,n+1);
          memcpy(q,m,n);q[n]=1;
          rc=crypto_auth_hmacsha256(p,q,n+1,anahtar);break;
      }
    }
    if(rc)abort();
    if(is<2)for(int i=0;i<8;i++)d->v[i]=__builtin_bswap32(d->v[i]);
    return d;
}
static D *sifrele(KdlBolge *b,D *x,int is) {
    int n=x->n;
    D *d=yer(b,n+(is==1?16:0),1);
    U *p=BAYT(d),*m=BAYT(x);
    int rc=is==0?crypto_stream_chacha20_ietf_xor_ic(p,m,n,nonce,1,anahtar):
        is==1?crypto_aead_chacha20poly1305_ietf_encrypt_detached(p,p+n,NULL,m,n,NULL,0,NULL,nonce,anahtar):
        crypto_aead_chacha20poly1305_ietf_decrypt_detached(p,NULL,m,n,etiket,NULL,0,nonce,anahtar);
    if(rc)abort();
    return d;
}
static D *aygit(KdlBolge *b,D *x,int ac) {
    if(x->n<32||x->n>4096)abort();
    D *k=ozet(b,x,0);
    if(ac)return k;
    U bos[64]={0},blok[64];
    D *d=yer(b,x->n,1);
    for(int i=0;i<x->n;i+=32) {
        if(crypto_stream_chacha20_ietf_xor_ic(blok,bos,64,nonce,i/32,BAYT(k)))abort();
        if(i&&!memcmp(blok,BAYT(d)+i-32,32))abort();
        memcpy(BAYT(d)+i,blok,32);memcpy(k->v,blok+32,32);
    }
    return d;
}
