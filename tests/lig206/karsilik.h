// NUL sonlu girdi her iki C kolunda da aynı. memmem boyunu burada bulur.
extern void *memmem(const void *, size_t, const void *, size_t);

static S bul206(S s, S son, S p, int m, int duz) {
    if(!duz)return memmem(s,son-s,p,m);
    for(;son-s>=m;s++){
        int j=0;
        while(j<m && s[j]==p[j])j++;
        if(j==m)return s;
    }
    return NULL;
}

static R ara206(KdlBolge *b, S s, int is, int duz) {
    S p=is==4?"Z31":"Z", son=s+strlen(s), q=s;
    int m=strlen(p);
    R yer=YOK;
    D *d=is==2?dizi(b,0):NULL;
    while((q=bul206(q,son,p,m,duz))){
        yer=q-s;
        if(is==2)ek202(d,yer);
        else if(is!=1)break;
        q+=m;
    }
    if(is==2)return (R)d;
    if(is==3){
        if(yer==YOK)return (R)s;
        char *z=kes(b,s,son-s);
        z[yer]='X';
        return (R)z;
    }
    return yer;
}
