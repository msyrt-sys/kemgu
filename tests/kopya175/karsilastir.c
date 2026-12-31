#include <stdio.h>
#include <string.h>
#include <stdlib.h>
/* kem_heap.kem kopya işlevlerini libc ile karşılaştırır (hizalama 0..23, boy 0..70, iki yönlü çakışma). */
#define D(x) void*x##_memcpy(void*,void*,long);void*x##_memmove(void*,void*,long);void*x##_memset(void*,int,long);
D(yeni)
void kdl_panik(const char*i){fprintf(stderr,"%s\n",i);abort();} /* kaydırma miktarı denetimi */
int main(){static unsigned char a[4096],b[4096],c[4096];long say=0;
for(int n=0;n<=70;n++)for(int x=0;x<24;x++)for(int y=0;y<24;y++){for(int i=0;i<256;i++)a[i]=b[i]=rand();
 for(int i=0;i<256;i++)c[i]=a[i]; memmove(b+x,b+y,n); yeni_memmove(a+x,a+y,n); if(memcmp(a,b,256))return printf("memmove %d %d %d\n",n,x,y),1;
 memcpy(b+100+x,c+y,n); yeni_memcpy(a+100+x,c+y,n); if(memcmp(a,b,256))return printf("memcpy\n"),1;
 int v=rand(); memset(b+x,v,n); if(yeni_memset(a+x,v,n)!=a+x||memcmp(a,b,256))return printf("memset\n"),1; say+=3;}
printf("doğru %ld\n",say);
return 0;}
