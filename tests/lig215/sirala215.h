// Üç kol aynı yerinde sıralamayı çağırır. Yalnız karşılaştırıcı değişir.
extern int sozluk_karsilastir(KdlBolge *,S,S);
extern int eski_sozluk_karsilastir(KdlBolge *,S,S);
static int c_kiyas(const void *x,const void *y,void *b){
    return strcmp(*(S const *)x,*(S const *)y);
}
static int k_kiyas(const void *x,const void *y,void *b){
    return sozluk_karsilastir(b,*(S const *)x,*(S const *)y);
}
static int e_kiyas(const void *x,const void *y,void *b){
    return eski_sozluk_karsilastir(b,*(S const *)x,*(S const *)y);
}
static R c_sirala215(PARAM){qsort_r(x->v,x->n,sizeof(S),c_kiyas,b);DON(x);}
static R k_sirala215(PARAM){qsort_r(x->v,x->n,sizeof(S),k_kiyas,b);DON(x);}
static R e_sirala215(PARAM){qsort_r(x->v,x->n,sizeof(S),e_kiyas,b);DON(x);}
