// KEMGU konak çağrı düzeni. Dizi başlığı için tests/lig217/kos.c.
#include <stdint.h>
#include "kdl_bolge.h"
typedef KdlBolge B;
typedef const char *M;
typedef int32_t T;
typedef struct { T *v; T n, kap, en; B *b; } D;

T karakter286(B *, M);
M ayna286(B *, M);
T harf286(B *, M);
T rakam286(B *, M);
M sol286(B *, M);
M sag286(B *, M);
T say286(B *, M, M);
D *bul286(B *, M, M);
M oku286(B *, M);
M yaz286(B *, M);
M uzanti286(B *, M);
M dosya286(B *, M);
D *sirala286(B *, D *);
T sira286(B *, D *);
T eslem286(B *, D *, D *, T);
D *sil286(B *, D *, T);
D *konum286(B *, D *, T);
T adet286(B *, D *, T);
D *ters286(B *, D *);
T toplam286(B *, D *);
