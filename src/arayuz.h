#ifndef KEMGU_ARAYUZ_H
#define KEMGU_ARAYUZ_H

#include <stdio.h>
#include "ast.h"

/* [D-813] D7a — modül arayüzü (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §2-§3).
 * Programın üst düzey `genel` öğelerini satır/sekme biçiminde yazar. Tipler tip
 * DÜĞÜMÜNDEN basılır; gövde, parametre adı, yorum ve boşluk çıktıyı etkilemez. */
void arayuz_yaz(FILE *o, const Dugum *prog);

#endif
