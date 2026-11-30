#ifndef KEMGU_ARAYUZ_H
#define KEMGU_ARAYUZ_H

#include <stdio.h>
#include "ast.h"

/* [D-813] D7a — modül arayüzü (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §2-§3).
 * Programın üst düzey `genel` öğelerini satır/sekme biçiminde yazar. Tipler tip
 * DÜĞÜMÜNDEN basılır; gövde, parametre adı, yorum ve boşluk çıktıyı etkilemez. */
void arayuz_yaz(FILE *o, const Dugum *prog);

/* [D-822] D7e2 — arayüzü İMZA KAYNAĞINA çevir: KEMGU sözdiziminde `genel` bildirimler
 * (işlevler gövdesiz `;` — yalnız `Parser.ust_imza` kipinde ayrıştırılır). Çevrilemeyen
 * arayüz (JENERIK gövde gerekir, `?` sabit değeri katlanamaz, YENIDEN modülün kendi
 * ithalatını ister, bilinmeyen kayıt/sürüm) → NULL: çağıran modül KAYNAĞINA düşer.
 * Dönen metin `malloc`; çağıran serbest bırakır. */
char *arayuz_kaynaga(const char *arayuz);
#endif
