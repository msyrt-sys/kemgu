/*
 * KEMGU Bare-Metal Runtime — kdl_yazdir_* Test Paketi
 * ====================================================
 *
 * Mock PL011 backend ile yazdirma fonksiyonlarini host'ta dogrular.
 * Cikti mock buffer'a yazilir; karsilastirma strcmp ile yapilir.
 */

#include "../runtime/kdl_uart.h"
#include "../runtime/kdl_yazdir_bare.h"

#include <stdio.h>
#include <string.h>
#include <stdint.h>

#ifndef KEMGU_UART_MOCK
#  error "test_yazdir_bare.c: -DKEMGU_UART_MOCK gerekli"
#endif

static int toplam_test = 0;
static int basarili = 0;
static int basarisiz = 0;

static void test_sonuc(const char *ad, int durum) {
    toplam_test++;
    if (durum) {
        basarili++;
        printf("  [%d] %s ... \xe2\x9c\x93\n", toplam_test, ad);
    } else {
        basarisiz++;
        printf("  [%d] %s ... \xe2\x9c\x97  (buf=\"%s\", pos=%u)\n",
               toplam_test, ad, kdl_uart_pl011_mock_buf,
               (unsigned)kdl_uart_pl011_mock_pos);
    }
}

/* === Format yardimcisi (saf — UART cagirisi yok) === */

static void T1_format_pozitif(void) {
    char buf[24];
    int32_t n = kdl_format_tam64(42, buf, sizeof(buf));
    test_sonuc("format_tam64(42) -> \"42\"",
               n == 2 && strcmp(buf, "42") == 0);
}

static void T2_format_sifir(void) {
    char buf[24];
    int32_t n = kdl_format_tam64(0, buf, sizeof(buf));
    test_sonuc("format_tam64(0) -> \"0\"",
               n == 1 && strcmp(buf, "0") == 0);
}

static void T3_format_negatif(void) {
    char buf[24];
    int32_t n = kdl_format_tam64(-1, buf, sizeof(buf));
    test_sonuc("format_tam64(-1) -> \"-1\"",
               n == 2 && strcmp(buf, "-1") == 0);
}

static void T4_format_int32_min(void) {
    char buf[24];
    int32_t n = kdl_format_tam64((int64_t)INT32_MIN, buf, sizeof(buf));
    test_sonuc("format_tam64(INT32_MIN) -> \"-2147483648\"",
               n == 11 && strcmp(buf, "-2147483648") == 0);
}

static void T5_format_int64_max(void) {
    char buf[24];
    int32_t n = kdl_format_tam64(INT64_MAX, buf, sizeof(buf));
    test_sonuc("format_tam64(INT64_MAX) -> \"9223372036854775807\"",
               n == 19 && strcmp(buf, "9223372036854775807") == 0);
}

static void T6_format_int64_min(void) {
    char buf[24];
    int32_t n = kdl_format_tam64(INT64_MIN, buf, sizeof(buf));
    test_sonuc("format_tam64(INT64_MIN) -> \"-9223372036854775808\"",
               n == 20 && strcmp(buf, "-9223372036854775808") == 0);
}

static void T7_format_kapasite_yetersiz(void) {
    char buf[5];
    int32_t n = kdl_format_tam64(123, buf, 5);
    test_sonuc("format_tam64 kapasite<21 -> -1",
               n == -1);
}

/* === yazdir_metin === */

static void T8_yazdir_metin(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_metin("KEMGU");
    test_sonuc("yazdir_metin(\"KEMGU\") -> \"KEMGU\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "KEMGU\n") == 0);
}

static void T9_yazdir_metin_null(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_metin(NULL);
    test_sonuc("yazdir_metin(NULL) -> \"(bos)\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "(bos)\n") == 0);
}

/* === yaz_metin (newline yok) === */

static void T10_yaz_metin(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yaz_metin("XY");
    test_sonuc("yaz_metin(\"XY\") -> \"XY\" (newline yok)",
               strcmp(kdl_uart_pl011_mock_buf, "XY") == 0 &&
               kdl_uart_pl011_mock_pos == 2);
}

/* === yazdir_satir === */

static void T11_yazdir_satir(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_satir();
    test_sonuc("yazdir_satir() -> \"\\n\"",
               kdl_uart_pl011_mock_buf[0] == '\n' &&
               kdl_uart_pl011_mock_pos == 1);
}

/* === yazdir_tam === */

static void T12_yazdir_tam_42(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_tam(42);
    test_sonuc("yazdir_tam(42) -> \"42\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "42\n") == 0);
}

static void T13_yazdir_tam_negatif(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_tam(-42);
    test_sonuc("yazdir_tam(-42) -> \"-42\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "-42\n") == 0);
}

/* === yazdir_tam64 === */

static void T14_yazdir_tam64(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_tam64(1234567890123LL);
    test_sonuc("yazdir_tam64(1234567890123) -> \"1234567890123\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "1234567890123\n") == 0);
}

/* === yazdir_mantiksal === */

static void T15_yazdir_mantik_dogru(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_mantiksal(1);
    /* "do\xc4\x9fru\n" — UTF-8: 6 byte + newline = 7 byte */
    test_sonuc("yazdir_mantiksal(1) -> \"do\xc4\x9fru\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "do\xc4\x9f" "ru\n") == 0);
}

static void T16_yazdir_mantik_yanlis(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_mantiksal(0);
    /* "yanl\xc4\xb1\xc5\x9f\n" — UTF-8: 8 byte + newline = 9 byte */
    test_sonuc("yazdir_mantiksal(0) -> \"yanl\xc4\xb1\xc5\x9f\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "yanl\xc4\xb1" "\xc5\x9f\n") == 0);
}

/* === C1: isaretsiz + onaltilik formatlar === */

static void T18_isaretsiz_tam(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_isaretsiz_tam(4000000000U);  /* INT32_MAX'in ustunde */
    test_sonuc("yazdir_isaretsiz_tam(4000000000) -> \"4000000000\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "4000000000\n") == 0);
}

static void T19_isaretsiz_tam64_max(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_isaretsiz_tam64(UINT64_MAX);
    test_sonuc("yazdir_isaretsiz_tam64(UINT64_MAX) -> \"18446744073709551615\\n\"",
               strcmp(kdl_uart_pl011_mock_buf,
                      "18446744073709551615\n") == 0);
}

static void T20_onaltilik_kucuk(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_onaltilik(0x42);
    test_sonuc("yazdir_onaltilik(0x42) -> \"0x42\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "0x42\n") == 0);
}

static void T21_onaltilik_sifir(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_onaltilik(0);
    test_sonuc("yazdir_onaltilik(0) -> \"0x0\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "0x0\n") == 0);
}

static void T22_onaltilik_64bit_max(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_onaltilik(UINT64_MAX);
    test_sonuc("yazdir_onaltilik(UINT64_MAX) -> \"0xffffffffffffffff\\n\"",
               strcmp(kdl_uart_pl011_mock_buf,
                      "0xffffffffffffffff\n") == 0);
}

static void T23_onaltilik_pl011_base(void) {
    /* QEMU virt PL011 taban adresi ornek — gercek hata ayiklama use case */
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_onaltilik(0x09000000ULL);
    test_sonuc("yazdir_onaltilik(0x9000000) -> \"0x9000000\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "0x9000000\n") == 0);
}

static void T24_yaz_onaltilik(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yaz_onaltilik(0xDEADBEEF);
    kdl_yazdir_satir();
    test_sonuc("yaz_onaltilik(0xDEADBEEF) + satir -> \"0xdeadbeef\\n\"",
               strcmp(kdl_uart_pl011_mock_buf, "0xdeadbeef\n") == 0);
}

/* === D1: UTF-8 karakter encode === */

static void T25_yazdir_karakter_ascii(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_karakter('A');  /* 0x41 — tek byte */
    test_sonuc("yazdir_karakter('A') -> \"A\\n\"",
               kdl_uart_pl011_mock_pos == 2 &&
               kdl_uart_pl011_mock_buf[0] == 'A' &&
               kdl_uart_pl011_mock_buf[1] == '\n');
}

static void T26_yazdir_karakter_2byte(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_karakter(0xE7);  /* 'ç' = 0xC3 0xA7 */
    test_sonuc("yazdir_karakter(0xE7='c-cedilla') -> 0xC3 0xA7 + \\n",
               kdl_uart_pl011_mock_pos == 3 &&
               (unsigned char)kdl_uart_pl011_mock_buf[0] == 0xC3 &&
               (unsigned char)kdl_uart_pl011_mock_buf[1] == 0xA7 &&
               kdl_uart_pl011_mock_buf[2] == '\n');
}

static void T27_yazdir_karakter_3byte(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_karakter(0x20AC);  /* '€' = 0xE2 0x82 0xAC */
    test_sonuc("yazdir_karakter(0x20AC=euro) -> 0xE2 0x82 0xAC + \\n",
               kdl_uart_pl011_mock_pos == 4 &&
               (unsigned char)kdl_uart_pl011_mock_buf[0] == 0xE2 &&
               (unsigned char)kdl_uart_pl011_mock_buf[1] == 0x82 &&
               (unsigned char)kdl_uart_pl011_mock_buf[2] == 0xAC &&
               kdl_uart_pl011_mock_buf[3] == '\n');
}

static void T28_yazdir_karakter_4byte(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_karakter(0x1F600);  /* 😀 = 0xF0 0x9F 0x98 0x80 */
    test_sonuc("yazdir_karakter(0x1F600=grinning) -> 4 byte UTF-8 + \\n",
               kdl_uart_pl011_mock_pos == 5 &&
               (unsigned char)kdl_uart_pl011_mock_buf[0] == 0xF0 &&
               (unsigned char)kdl_uart_pl011_mock_buf[1] == 0x9F &&
               (unsigned char)kdl_uart_pl011_mock_buf[2] == 0x98 &&
               (unsigned char)kdl_uart_pl011_mock_buf[3] == 0x80 &&
               kdl_uart_pl011_mock_buf[4] == '\n');
}

static void T29_yaz_karakter_no_satir(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yaz_karakter('X');
    kdl_yaz_karakter('Y');
    test_sonuc("yaz_karakter 'X' + 'Y' -> \"XY\" (newline yok)",
               kdl_uart_pl011_mock_pos == 2 &&
               kdl_uart_pl011_mock_buf[0] == 'X' &&
               kdl_uart_pl011_mock_buf[1] == 'Y');
}

static void T30_yazdir_karakter_turk_g(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_karakter(0x011F);  /* 'ğ' = 0xC4 0x9F */
    test_sonuc("yazdir_karakter(0x011F='g-breve') -> 0xC4 0x9F + \\n",
               kdl_uart_pl011_mock_pos == 3 &&
               (unsigned char)kdl_uart_pl011_mock_buf[0] == 0xC4 &&
               (unsigned char)kdl_uart_pl011_mock_buf[1] == 0x9F &&
               kdl_uart_pl011_mock_buf[2] == '\n');
}

/* [D-1165] G130: kod noktasi olmayan deger U+FFFD (konak kdl_runtime.c ile ayni) */
static void T30b_yaz_karakter_gecersiz(void) {
    static const int32_t kotu[5] = { -1, INT32_MIN, 0x110000, 0xD800, 0xDFFF };
    int tamam = 1;
    for (int i = 0; i < 5; i++) {
        kdl_uart_pl011_mock_temizle();
        kdl_yaz_karakter(kotu[i]);
        if (kdl_uart_pl011_mock_pos != 3 ||
            memcmp(kdl_uart_pl011_mock_buf, "\xEF\xBF\xBD", 3) != 0) tamam = 0;
    }
    kdl_uart_pl011_mock_temizle();
    kdl_yaz_karakter(0x10FFFF);
    if (kdl_uart_pl011_mock_pos != 4 ||
        memcmp(kdl_uart_pl011_mock_buf, "\xF4\x8F\xBF\xBF", 4) != 0) tamam = 0;
    test_sonuc("yaz_karakter gecersiz kod -> U+FFFD, U+10FFFF gecerli", tamam);
}

/* === D2: oku_karakter (mock RX) === */

static void T31_oku_karakter_basit(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_uart_pl011_mock_rx_doldur("K", 1);
    int32_t c = kdl_oku_karakter();
    test_sonuc("oku_karakter() -> 'K' (kdl_uart_pl011_oku_karakter backend)",
               c == 'K');
}

static void T32_oku_karakter_yuksek_bit(void) {
    kdl_uart_pl011_mock_temizle();
    char veri[2] = { (char)0xE2, (char)0x82 };
    kdl_uart_pl011_mock_rx_doldur(veri, 2);
    int32_t a = kdl_oku_karakter();
    int32_t b = kdl_oku_karakter();
    test_sonuc("oku_karakter 0xE2/0x82 -> 226/130",
               a == 0xE2 && b == 0x82);
}

/* === D3: oku_metin (line-buffered) === */

static void T33_oku_metin_basit(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_uart_pl011_mock_rx_doldur("KEMGU\n", 6);
    char buf[16];
    int32_t n = kdl_oku_metin(buf, 16);
    test_sonuc("oku_metin(\"KEMGU\\n\", 16) -> 5 byte + \"KEMGU\"",
               n == 5 && strcmp(buf, "KEMGU") == 0);
}

static void T34_oku_metin_crlf_normalize(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_uart_pl011_mock_rx_doldur("Hi\r\n", 4);
    char buf[16];
    int32_t n = kdl_oku_metin(buf, 16);
    test_sonuc("oku_metin CRLF -> \"Hi\" (CR yutuldu, LF durdurdu)",
               n == 2 && strcmp(buf, "Hi") == 0);
}

static void T35_oku_metin_max_kesim(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_uart_pl011_mock_rx_doldur("ABCDEFGHIJ\n", 11);
    char buf[5];
    int32_t n = kdl_oku_metin(buf, 5);
    test_sonuc("oku_metin max=5 -> 4 byte (\"ABCD\") + NUL",
               n == 4 && strcmp(buf, "ABCD") == 0);
}

static void T36_oku_metin_max_iki(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_uart_pl011_mock_rx_doldur("X\n", 2);
    char buf[2];
    int32_t n = kdl_oku_metin(buf, 2);
    test_sonuc("oku_metin max=2 -> 1 byte + NUL",
               n == 1 && strcmp(buf, "X") == 0);
}

/* === Birlesik akis — bir program akisini simule et === */

static void T17_program_akisi(void) {
    kdl_uart_pl011_mock_temizle();
    kdl_yazdir_metin("KEMGU");
    kdl_yazdir_tam(42);
    kdl_yazdir_mantiksal(1);
    /* Beklenen: "KEMGU\n42\ndo\xc4\x9fru\n" */
    test_sonuc("Cok cagrili akis -> birlesik tampon",
               strcmp(kdl_uart_pl011_mock_buf,
                      "KEMGU\n42\ndo\xc4\x9f" "ru\n") == 0);
}

int main(void) {
    printf("=== KEMGU Bare-Metal kdl_yazdir_* Test Paketi ===\n");

    puts("\n--- Format yardimcisi ---");
    T1_format_pozitif(); T2_format_sifir(); T3_format_negatif();
    T4_format_int32_min(); T5_format_int64_max();
    T6_format_int64_min(); T7_format_kapasite_yetersiz();

    puts("\n--- yazdir_metin / yaz_metin / yazdir_satir ---");
    T8_yazdir_metin(); T9_yazdir_metin_null();
    T10_yaz_metin(); T11_yazdir_satir();

    puts("\n--- yazdir_tam / yazdir_tam64 ---");
    T12_yazdir_tam_42(); T13_yazdir_tam_negatif();
    T14_yazdir_tam64();

    puts("\n--- yazdir_mantiksal ---");
    T15_yazdir_mantik_dogru(); T16_yazdir_mantik_yanlis();

    puts("\n--- C1: isaretsiz + onaltilik ---");
    T18_isaretsiz_tam(); T19_isaretsiz_tam64_max();
    T20_onaltilik_kucuk(); T21_onaltilik_sifir();
    T22_onaltilik_64bit_max(); T23_onaltilik_pl011_base();
    T24_yaz_onaltilik();

    puts("\n--- D1: UTF-8 karakter encode ---");
    T25_yazdir_karakter_ascii(); T26_yazdir_karakter_2byte();
    T27_yazdir_karakter_3byte(); T28_yazdir_karakter_4byte();
    T29_yaz_karakter_no_satir(); T30_yazdir_karakter_turk_g();
    T30b_yaz_karakter_gecersiz();

    puts("\n--- D2: oku_karakter ---");
    T31_oku_karakter_basit(); T32_oku_karakter_yuksek_bit();

    puts("\n--- D3: oku_metin (line-buffered) ---");
    T33_oku_metin_basit(); T34_oku_metin_crlf_normalize();
    T35_oku_metin_max_kesim(); T36_oku_metin_max_iki();

    puts("\n--- Birlesik akis ---");
    T17_program_akisi();

    printf("\n========================================\n");
    printf("Toplam: %d | Basarili: %d | Basarisiz: %d\n",
           toplam_test, basarili, basarisiz);

    return basarisiz == 0 ? 0 : 1;
}
