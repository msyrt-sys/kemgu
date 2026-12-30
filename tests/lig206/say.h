// Sadece 206 sayım ikilisi bu başlığı içerir.
#define SAY206 1
static uint64_t bolum[5];
void say206(int a,int b,int c,int d,int e) {
    bolum[0]+=a; bolum[1]+=b; bolum[2]+=c; bolum[3]+=d; bolum[4]+=e;
}
static void bildir206(S ad,int kol) {
    fprintf(stderr,"%s %d",ad,kol);
    for(int i=0;i<5;i++)fprintf(stderr," %llu",(unsigned long long)bolum[i]);
    fputc('\n',stderr);
}
