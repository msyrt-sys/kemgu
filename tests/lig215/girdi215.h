// Her kolda aynı tohum. Küme girdisinde yinelenen değerler de var.
uint32_t r215=215;
for(int j=0;j<n;j++){
    r215^=r215<<13; r215^=r215>>17; r215^=r215<<5;
    if(!strcmp(tip,"karma")||!strcmp(tip,"yerinde"))v[j]=(int)r215;
    if(!strcmp(tip,"kume"))v[j]=r215%257;
}
if(!strcmp(tip,"zincir")){
    int k=(n-1)/3; v[0]=k;
    for(int j=0;j<k;j++){v[1+j]=(j+1)*k;v[1+2*k+j]=j%4?1:2;}
    dx.n=1+3*k;
}
if(!strcmp(tip,"liste")){
    S *l=kdl_bolge_ayir(b,8*sizeof(S));
    for(int j=0;j<8;j++)l[j]=kes(b,s+j*boy/8,boy/8);
    dx=(D){(int*)l,8,8,sizeof(S),b};
}
if(!strcmp(tip,"tam"))snprintf(s,boy,"%lld",tamsayi215(n));
if(!strcmp(tip,"kesir"))snprintf(s,boy,"%.15g",kesir215(n));
if(!strcmp(tip,"satir202"))for(int j=7;j<boy;j+=8)s[j]=10;
if(!strcmp(tip,"onek"))t[0]='z';
if(!strcmp(tip,"harf215"))for(int j=0;j<boy;j++)s[j]="aBcDeFgHjKLmNOPqRs"[j%18];
if(!strcmp(tip,"utf215"))for(int j=0;j<boy-1;j+=512){s[j]=0xc3;s[j+1]=0xa7;}
if(!strcmp(tip,"yazi")){
    int adet215=boy/8;
    S *l=kdl_bolge_ayir(b,adet215*sizeof(S));
    for(int j=0;j<adet215;j++){
        char *p=kdl_bolge_ayir(b,9);
        for(int k=0;k<8;k++){
            r215^=r215<<13; r215^=r215>>17; r215^=r215<<5;
            p[k]='a'+r215%26;
        }
        p[8]=0;l[j]=p;
    }
    dx=(D){(int*)l,adet215,adet215,sizeof(S),b};
}
