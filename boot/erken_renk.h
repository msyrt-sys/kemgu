#ifndef KEMGU_ERKEN_RENK_H
#define KEMGU_ERKEN_RENK_H
#include <stdint.h>

static unsigned piksel_bayti(const uint64_t *b) {
    if (b[35]!=2) return 4;
    uint32_t m=(uint32_t)(b[36]|b[37]|b[38]|b[39]);
    return m>0xffffff ? 4 : m>0xffff ? 3 : m>0xff ? 2 : 1;
}

static uint32_t kanal(unsigned v,uint32_t maske) {
    unsigned bit=0;
    for(uint32_t m=maske;m;m&=m-1) ++bit;
    uint64_t duz=((uint64_t)v*(((uint64_t)1<<bit)-1)+127)/255;
    uint32_t cik=0;
    while(maske) {
        uint32_t alt=maske&-maske;
        if(duz&1)cik|=alt;
        duz>>=1;maske^=alt;
    }
    return cik;
}

static uint32_t renk(const uint64_t *b,uint32_t rgb) {
    unsigned r=rgb>>16,g=(rgb>>8)&255,m=rgb&255;
    if(b[35]==2)return kanal(r,b[36])|kanal(g,b[37])|kanal(m,b[38]);
    return b[35]==0 ? (m<<16)|(g<<8)|r : rgb;
}

#endif
