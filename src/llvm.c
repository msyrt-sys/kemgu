#include "llvm.h"
#include "arena.h"
#include "lexer.h"
#include "parser.h"
#include "tip.h"           /* D-309: ρ_sahip confinement — TipBilgisi kategorileri */
#include "sembol.h"        /* D-309: cozum_sembol->tip erişimi */
#include "escape.h"        /* F4.2b: escape analizi (bölge yönlendirme oracle'ı) */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>

/* D-269 (P1): hedef mimari/triple çalışma-zamanı selector'ı tip.c'de TANIMLI
 * (hem checker=tip_kontrol.o hem codegen=llvm.o ile linklenen düşük-bağımlılıklı TU;
 * llvm.o'yu unit-testlere sokmadan paylaşım). Buradan getter ile erişilir. */

/*
 * KEMGU LLVM IR Backend v2 (ADIM 18)
 * ===================================
 *
 * Eklenenler:
 *   - Coklu int tipleri (tam8/16/32/64, dtam*, mantiksal i1, karakter i32)
 *   - Metin literali (global string constant + GEP)
 *   - Yapi tanimi + olusturma + alan erisimi (locals)
 *   - Tip annotation'larina dayali context-driven tip secimi
 *
 * Tasarim:
 *   - IfadeSonuc { reg, tip_ir } — her ifade hem reg hem LLVM IR tipi doner
 *   - LlvmIsim: deklare edilen degiskenin tipi de saklanir
 *   - Pre-pass: tum metin literalleri ve yapi tanimlari toplanir, module
 *     basinda emit edilir
 *
 * Sinirlamalar (v2'de hala):
 *   - kesirli32/64 (float/double) yok — sadece tam sayisal
 *   - Yapilar by-pointer (struct-by-value parametreler v3'te)
 *   - Karakter UTF-8 byte sequence yerine i32 code point (KEMGU spec uyumu)
 *   - mantiksal islevin parametre/donus tipi olarak kullanildigi zaman i1
 */

/* === Yapilar === */

typedef struct LlvmIsim {
    const char *ad;
    int ad_uz;
    int kategori;          /* 0 = parametre alloca, 1 = lokal alloca */
    int reg_no;            /* alloca register */
    const char *llvm_tip;  /* "i32", "i8", "ptr", "%Hasta" */
    /* Madde B: Dizi<T> tipli degiskenler icin eleman tipi (i32/i64/ptr).
     * dizi_ekle / dizi_al icin element-aware kdl_ cagrisi route etmek icin. */
    const char *eleman_llvm_tip;
    /* İç-içe Dizi<Dizi<T>> için eleman AST tip düğümü. eleman_llvm_tip iç diziyi
     * "ptr" (KdlDizi* descriptor) olarak gizlerken, bu alan iç dizinin GERÇEK AST
     * tipini (Dizi<T> ya da skaler T) saklar. `m[i][j]` zincirinde `m[i]`'nin heap
     * KdlDizi* mı olduğunu ve [j] eleman tipini recursive çözmek için
     * (heap_dizi_eleman_ast). arena_ayir_sifir → varsayılan NULL (init-uyarısı yok). */
    const Dugum *eleman_tip_ast;
    /* [D-465] Bagimanin BILDIRILEN tip AST dugumu (annotasyon). ATAMA yolunda
     * `o = değer(k)` gibi yapicilarin beklenen_tip'ini kurmak icin gerekli;
     * `eleman_tip_ast` yalnizca DIZI elemani tasir, genel tip tasimaz. */
    const Dugum *tip_ast;
    /* Adim 3 (B v2): heap dizi (KdlDizi*) ise 1; stack [N x T] ise 0.
     * dizi literal değişken annot ile heap olarak allocate edildiyse,
     * arr[i] sintaksi kdl_dizi_al ile route edilir. */
    int dinamik_dizi_mi;
    /* D-069 Kategori 2: sabit stack dizi [N x T] uzunluğu (derleme-zamanı N).
     * 0 = bilinmiyor (heap/region/skaler). >0 ise arr[i] indekslemesi
     * `icmp uge idx, N` + panic ile sınır-kontrollü (OOB → kdl_panik). */
    int dizi_uzunluk;
    /* [D-749] annotasyonsuz STACK dizi literali [N x T]: eleman IR + metin-lik
     * (`için x: l` stack yolu icin). NULL = bilinmiyor. */
    const char *stack_eleman_ir;
    int stack_eleman_metin;
    int stack_eleman_isz;   /* [D-951] eleman ISARETSIZ mi (dtam32/dtam64 [N x T]) */
    /* v1 bölge-container: *T degisken/parametrenin POINTEE IR tipi
     * (örn. "i8", "i64", "%N"). veri[i] oku/yaz eleman tipini/
     * genisligini BURADAN alir — beklenen/RHS'ten almak tam8/tam64/
     * struct icin yanlis genislik miscompile'iydi (ADIM-0 raporu). */
    const char *pointee_llvm_tip;
    /* D-347: pointee dtamN mi (isaretsiz)? Deref-read genisletmesinde
     * zext/sext secimi icin. Bkz. pointee_isaretsiz_al. */
    int pointee_isaretsiz;
    /* D-293: `işlev(...) -> T` tipli değişken/parametrenin DÖNÜŞ IR tipi.
     * llvm_tip bu değişkenler için "{ ptr, ptr }" (fat value) — T'yi SİLER.
     * Closure çağrı yeri (fat-value dispatch) eskiden `beklenen ? beklenen :
     * "i32"` tahmin ediyordu; lambda dönüşü sabit i32 olduğu sürece bu (yanlış
     * ama) tutarlıydı. Lambda dönüşü gövdeden çıkarsanınca tahmin KIRILDI:
     * `metin_uzunluk(f())` gibi beklenen'in yayılmadığı bağlamlarda ptr dönen
     * lambda i32 olarak çağrılıp SEGFAULT üretti. Bildirilen tip otoriter
     * bilgidir → burada saklanır ve çağrı yerinde beklenen'e TERCİH edilir.
     * NULL = closure değil / tip bilinmiyor (arena_ayir_sifir varsayılanı). */
    const char *kapanis_donus_ir;
    /* D-625: closure İMZA KAYNAĞI — bildirilen `işlev(T1,..) -> R` tip düğümü
     * (DUGUM_TIP_ISLEV) ya da annotasyonsuz bağlamada lambda'nın kendisi
     * (DUGUM_LAMBDA). Fat value parametre tiplerini de SİLER; çağrı yeri
     * argümanları buradan okunan tiple üretmezse `f(8589934592)` literali i32
     * doğar ve `i64 %a` parametresine SESSİZCE KIRPILMIŞ geçer (ölçüldü:
     * annotasyonlu `işlev(tam64) -> tam64` bile). NULL = bilinmiyor. */
    const Dugum *kapanis_imza;
    /* D-294: `görev<T>` tipli değişken/parametrenin T IR tipi. görev<T> IR'de
     * opak `ptr` (handle) — T'yi SİLER. Runtime birleştir'i i64 taşır; sonucu
     * T'ye daraltmak (trunc / inttoptr) için T gerekir. NULL = görev değil /
     * annotasyonsuz (arena_ayir_sifir varsayılanı) → beklenen'e düşülür. */
    const char *gorev_ic_ir;
    /* D-295: `kanal<T>` tipli değişken/parametrenin T IR tipi. kanal<T> de
     * IR'de opak `ptr` — T'yi SİLER. Runtime kanalı i64 taşır; gönderimde
     * T→i64, alımda i64→T dönüşümü için gerekir. NULL = kanal değil. */
    const char *kanal_ic_ir;
    /* Liste<T> BUG-2 fix: tek-tip-arg'li generic kullanici tipi
     * (Liste<tam64> -> "i64") — &Liste<T> parametresinden T inference
     * icin yan-kanal (yapi IR'i type-erased %Liste, T tasimaz). */
    const char *generic_arg_ir;
    /* Matris-A fix / D-005: dtamN (isaretsiz) degisken/parametre.
     * IR tipi ayni (iN) ama udiv/urem/lshr/u-pred + zext gerektirir. */
    int isaretsiz;
    /* D-029 fix: degisken/parametre bir YAPI ya da &Yapi veya *Yapi ise yapinin
     * IR adi ("%T"). Field erisiminde (erisim_uret / erisim_lvalue) DOGRU
     * yapiyi cozmek icin — onceki "ptr ise global alan-adi ara" fallback'i
     * iki yapi ayni alan adini paylasinca YANLIS yapiya cozuyordu. */
    const char *ref_yapi_ir;
    /* [D-449] degisken/parametre KEMGU `metin` mi? `llvm_tip` bunlar icin
     * "ptr" — metin/Dizi/görev/ham-isaretci hepsi ayni. `==` icerik mi
     * isaretci mi karsilastiracagini BURADAN ogrenir. */
    int metin_mi;
    /* [D-449] Dizi<E> degiskeninin ELEMANI `metin` mi? `için x: xs` dongu
     * degiskeni metin-ligini BURADAN alir (eleman_llvm_tip "ptr" der, ayrimi
     * siler). `dizi.kem`in icerir/bul/indeks_bul gövdeleri tam bu yoldan
     * geciyor: `için x: xs { eğer x == hedef ... }`. */
    int eleman_metin_mi;
    /* V2-F1 (fat-value closure ABI): "closure mu?" artık derleme-zamanı tag
     * DEĞİL — fn değeri {ptr fn, ptr env} fat value; çağrı yerinde env==null
     * runtime kontrolü bare/closure'ı ayırır (closure_mu kaldırıldı). */
    struct LlvmIsim *sonraki;
} LlvmIsim;

typedef struct StrKayit {
    const Dugum *d;        /* DUGUM_METIN node */
    int id;
    int byte_uz;           /* metin uzunlugu (\00 dahil edilmiyor) */
    struct StrKayit *sonraki;
} StrKayit;

typedef struct YapiKayit {
    const char *ad;
    int ad_uz;
    const Dugum *ast;      /* DUGUM_YAPI node */
    struct YapiKayit *sonraki;
} YapiKayit;

typedef struct IslevKayit {
    const char *ad;
    int ad_uz;
    const char *donus_tip;
    int donus_isaretsiz;   /* D-005: donus tipi dtamN ise 1 */
    int donus_metin;       /* [D-449] donus tipi `metin` ise 1 */
    /* Generic islev: AST'yi sakla, instantiation icin gerekli */
    const Dugum *ast;
    int generic_mi;  /* tip_param_sayi > 0 */
    struct IslevKayit *sonraki;
} IslevKayit;

/* Ust duzey sabit kaydi — referans yerlerinde deger ifadesi inline edilir.
 * Ayni dosyadaki + `kullan` ile yuklenen sabitleri codegen'de cozumler
 * (cross-file sabit "; HATA: tanimsiz tanimlayici" hatasinin kok cozumu). */
typedef struct SabitKayit {
    const char *ad;
    int ad_uz;
    const Dugum *deger;    /* sabit.deger — inline edilecek ifade */
    const Dugum *tip;      /* sabit.tip — beklenen IR tipi icin (NULL olabilir) */
    struct SabitKayit *sonraki;
} SabitKayit;

/* Tip substitution context: generic param adi -> ir tipi */
typedef struct TipSubst {
    const char *ad;
    int ad_uz;
    const char *ir;
    /* [D-449] Bu tip argumani KEMGU `metin` mi? `ir` yalnizca "ptr" tasir ve
     * metin/Dizi/görev/ham-isaretci ayrimi SILINIR. Generic govdede
     * `x == hedef` icerik mi isaretci mi karsilastiracagini BURADAN ogrenir
     * (`dizi.kem` icerir/bul/indeks_bul tam bu yoldan geciyor). */
    int metin_mi;
    struct TipSubst *sonraki;
} TipSubst;

/* Emit edilmis instantiation: ad$T1$T2 -> 1 */
typedef struct MonoKayit {
    const char *mangled;  /* arena */
    struct MonoKayit *sonraki;
} MonoKayit;

/* D-307: per-instantiation generic yapı/çeşit örneği (Kutu<metin> → %Kutu$ptr).
 * GERÇEK monomorphization: her (yapı, arg-IR'ları) çifti için AYRI tip emit
 * edilir (eski "T→i32 tek-layout" yerine). subst, alan/payload tiplerini
 * base'in T'sinden arg'a çözer; field access + construction + tip emit onu
 * push eder. base_mangled ("Kutu$ptr") % olmadan; ast = base yapı/çeşit. */
typedef struct MonoTip {
    const char *mangled;      /* "Kutu$ptr" (arena, % yok) */
    const Dugum *ast;         /* base yapı/çeşit AST düğümü */
    TipSubst *subst;          /* tip_param adı → arg IR (alan çözümü) */
    struct MonoTip *sonraki;
} MonoTip;

/* Yüklenmiş modül (cycle önleme) */

/* Bekleyen specialization (cagri sirasinda olustu, sonradan emit edilecek) */
typedef struct BekleyenSpec {
    const Dugum *ast;        /* generic islev AST */
    const char *mangled;     /* hedef ad */
    const char **tip_args;   /* substitusyon icin */
    const int *tip_args_metin;  /* [D-449] paralel: arg KEMGU metin mi */
    int tip_arg_sayi;
    struct BekleyenSpec *sonraki;
} BekleyenSpec;

/* D-071 (Sınıf B lambda V2): lambda OLUŞTURMA anında kaydedilir, çevre fonksiyon
 * gövdesi bitince (deferred) lifted `@lambda_N(ptr env, params)` olarak emit edilir.
 * Capture listesi OLUŞTURMA anında (scope canlıyken) hesaplanıp burada saklanır —
 * deferred emit'te enclosing scope artık yok. */
typedef struct BekleyenLambda {
    const Dugum *dugum;          /* DUGUM_LAMBDA */
    const char *mangled;         /* @lambda_N */
    const char **capture_adlar;  /* yakalanan serbest değişken adları (ilk-görülme sıralı) */
    int *capture_uzlar;          /* paralel: ad uzunlukları */
    const char **capture_irler;  /* paralel: IR tipleri (env struct alanı + load) */
    /* [D-881] G24: paralel: OLUŞTURMA anındaki ad kaydının KOPYASI (NULL = bulunamadı).
     * Lifted gövde yakalanan bağlamayı yalnız IR tipiyle (`ptr`) yeniden kaydediyordu →
     * Dizi<T>nin eleman tipi / heap-liği / işaretsizlik / metin-lik kayboluyordu:
     * `|| dizi_al(d, 0)` (Dizi<tam64>) `_tam` + `define i32` (SESSİZ kırpma, C 40 ≠ 42) ve
     * yakalanan diziye `d[0] = v` heap erişimcisi yerine HAM GEP+store (başlık bozulması, C 56). */
    const struct LlvmIsim **capture_isim;
    int capture_sayi;
    /* D-304: bildirilen dönüş IR'ı (işlev()->T annotasyonundan). Blok-form
     * gövde son-`ver` çıkarsaması yapamadığı için (döngüsel) dönüş tipini
     * BAĞLAMDAN alır. NULL → ifade-form (gövdeden çıkarsanır) ya da bilinmiyor. */
    const char *beklenen_donus_ir;
    struct BekleyenLambda *sonraki;
} BekleyenLambda;

typedef struct LlvmGen {
    int yalniz_bildir;   /* [D-820] içe aktarılan modül işlevi: `declare` */
    int spec_icinde;     /* [D-820] jenerik örnek gövdesi yayılıyor */
    FILE *out;
    Arena *arena;
    int reg;
    int label;
    LlvmIsim *isimler;
    StrKayit *strler;
    int str_sayaci;
    YapiKayit *yapilar;
    IslevKayit *islevler;
    TipSubst *substler;     /* aktif generic param substitutions */
    MonoKayit *monolar;     /* emit edilmis instantiation'lar */
    MonoTip *mono_tipler;   /* D-307: per-instantiation generic yapı/çeşit örnekleri */
    BekleyenSpec *bekleyenler;  /* sonradan emit edilecek */
    /* [D-936] G52 bölge-kapalı analiz önbelleği: işlev AST → 1 temiz / 2 kaçış kapısı / 3 işleniyor. */
    const Dugum **bk_ast;
    unsigned char *bk_durum;
    int bk_n, bk_kap;
    SabitKayit *sabitler;   /* ust duzey sabit tanimlari (inline icin) */
    SabitKayit *kureseller; /* D-252: küresel değişken (mutable global @ad, load/store) */
    /* C2.5: sonuç/seçimlik value codegen — yapısal beklenen tip kanalı.
     * tamam/hata/değer/hiç yapıcıları tam tipi (T, H) buradan okur. */
    const Dugum *beklenen_tip;       /* yapıcının inşa edeceği sonuç/seçimlik tip düğümü */
    const char *son_stack_eleman_ir; /* [D-749] son stack dizi literalinin eleman IR'i */
    int son_stack_eleman_metin;
    int son_stack_eleman_isz;        /* [D-951] */
    const Dugum *aktif_donus_dugum;  /* aktif islevin donus tipi AST düğümü (ver için) */
    int hata_sayisi;                 /* C5 AS001: olumcul codegen hatasi sayaci */
    /* Kampanya seed (a) / D-001: modul uyesi emit edilirken aktif
     * "modul.altmodul" oneki — kardes islevlere ciplak-ad cagrilar
     * islev_bul fallback'inde bu onekle mangle edilip cozulur. */
    const char *aktif_modul_onek;
    int aktif_modul_onek_uz;
    /* D-069 Kat.2 opt-out: güvensiz blok derinliği. >0 iken stack dizi sınır-
     * kontrolü ATLANIR (Rust modeli: varsayılan güvenli, güvensiz'de kontrolsuz —
     * açık + işaretli + programcı sorumluluğunda). */
    int guvensiz_derinlik;
    /* D-071 (Sınıf B lambda V2): lifted lambda emisyon kuyruğu + benzersiz sayaç. */
    BekleyenLambda *bekleyen_lambdalar;
    int lambda_sayaci;
    /* D-304: bir lambda değeri emit edilirken bağlamın beklediği dönüş IR'ı
     * (değişken/atama annotasyonu işlev()->T ise T'nin IR'i). Blok-form lambda
     * dönüş tipi için. Save/restore ile ayarlanır; yoksa NULL. */
    const char *lambda_beklenen_donus;
    /* V2-F1: son_closure (derleme-zamanı closure tag'i) kaldırıldı — fn değeri
     * artık {ptr fn, ptr env} fat value; closure'luk env!=null ile runtime'da. */
    /* V2-F4.2a: aktif fonksiyonun bölge (ρ) referansı (IR string). Normal fn →
     * "%rho" (ilk param); main + lambda → seed reg (global bölge). Kullanıcı-fn
     * çağrıları + DİZİ allokasyon helper'ları bunu ilk arg geçirir. Bu fazda
     * metin/closure/bölge_al ρ ALMAZ (global; F4.1 davranışı korunur). */
    const char *rho_ref;
    /* F4.2b: aktif işlevin escape + bölge analizi (per-fn; ρ_yerel yönlendirme
     * oracle'ı). (a) IR-NÖTR: çalışır + saklanır, (c-d) tahsis sitelerinde okunur. */
    EscapeAnaliz *aktif_escape;
    /* [D-894] G36: `BolgeAtama *aktif_bolge` KALDIRILDI — her işlev için kurulup escape'e bağlanıyor ama
     * sonucu HİÇ okunmuyordu (ρ_yerel yönlendirmesi `escape_kesin_yerel` kullanır). R-* bölge atama
     * modeli `src/bolge_atama.c`de kalır ve kendi birim testiyle (test_bolge_atama) sınanır. */
    /* F4.2b (c-d): scope-yerel bölge IR ref'i ("%rho_yerel" reg) — fn girişinde
     * kdl_bolge_olustur ile açılır, TÜM ret'lerden önce kdl_bolge_serbest. Kaçmayan
     * (BOLGE_YEREL) tahsisler buraya; kaçanlar rho_ref'e (ρ_caller). NULL → yok. */
    const char *rho_yerel;
    /* [D-775] E4k-C (self-host F4.3 aynası): en dış döngünün TUR bölgesi. Gövde girişinde
     * kdl_bolge_olustur, geri dalıştan ve döngü içindeki her `ver`den önce serbest. NULL = döngü dışı. */
    const char *rho_tur;
    int tur_derinlik;
    /* [D-834] E4k-A2b (`--tahliye`): en dış `iken doğru` döngüsünün bölgesi R. Gövdede rho_ref ve
     * rho_yerel R'ye yönlenir; geri dönüş kenarında eşik aşılınca kökler R''ye tahliye edilir. */
    const char *tahliye_R;             /* gövde başında yüklenen R; NULL = tahliye döngüsü dışı */
    const char *tahliye_ust;           /* `ver` çıkışında R'nin ekleneceği bölge (işlevin rho_ref'i) */
    const char *tahliye_gercek_yerel;  /* gövdede R'nin arkasına gizlenen asıl ρ_yerel */
    struct TahliyeDiziKayit *tahliye_kayitlar;   /* kök çağrılarının istediği Dizi/seçimlik/sonuç yürüyücüleri */
    int tahliye_onceki_r, tahliye_onceki_u;      /* [D-840] döngü girişindeki etkin bölge/çerçeve reg'leri */
    int *tahliye_destek, *tahliye_ic, tahliye_hazir;
    /* [D-543] Bu islevde CIKISTA serbest birakilacak kanal baglama adlari.
     * Liste BOS ise emisyon YOK (default-DENY). */
    const char **kanal_ad; int *kanal_uz; int kanal_sayi;
} LlvmGen;

/* [D-820] D7e1 ayrı birim kipi (`--birim` / `--birim-modul`). */
static int g_birim_kipi = 0;
static int g_tahliye_uret = 0;   /* [D-829] E4k-A1b --tahliye-uret */
static int g_tahliye_bolge = 0;  /* [D-833] E4k-A2a --tahliye: metin yerleşikleri çağıranın bölgesine */

/* [D-833] E4k-A2a (tasarım §9.3, A0-4): metin ÜRETEN yerleşikler bayraksız derlemede küresel bölgeye
 * tahsis eder (kdl_sizan_al) → ömür boyu döngüde metin çöpü toplanamaz. `--tahliye` ile bunlar
 * `<ad>_r(ptr %rho, ...)` varyantını çağırır: tahsis, kullanıcı çağrılarına geçilen bölgeye (rho_ref)
 * gider — dizi tahsisleriyle AYNI bölge sınıfı. İmzalar runtime/kdl_runtime.c ile birebir. */
static const char *const TAHLIYE_METIN_R[][2] = {
    { "kdl_metin_birlestir", "ptr, ptr" }, { "kdl_metin_kes", "ptr, i32, i32" },
    { "kdl_metin_kucuk", "ptr" }, { "kdl_metin_buyuk", "ptr" }, { "kdl_metin_kirp", "ptr" },
    { "kdl_metin_yer_degistir", "ptr, ptr, ptr" }, { "kdl_metin_kucuk_tr", "ptr" },
    { "kdl_metin_buyuk_tr", "ptr" }, { "kdl_metin_kucuk_ascii", "ptr" },
    { "kdl_metin_buyuk_ascii", "ptr" }, { "kdl_metin_kopya", "ptr" }, { "kdl_tam_metin", "i64" },
    { "kdl_kod_metin", "i32" }, { "kdl_kesirli_metin", "double" }, { "kdl_soket_al", "ptr, i32" },
    { "kdl_metin_baytlari", "ptr" }, { "kdl_metin_baytlardan", "ptr, i32, i32" },   /* [D-986] */
    { "kdl_dosya_oku", "ptr" },   /* [D-1010] */
};
static int tahliye_metin_uretir(const char *ad, int uz) {
    for (size_t i = 0; i < sizeof(TAHLIYE_METIN_R) / sizeof(TAHLIYE_METIN_R[0]); i++)
        if ((int)strlen(TAHLIYE_METIN_R[i][0]) == uz && memcmp(TAHLIYE_METIN_R[i][0], ad, (size_t)uz) == 0)
            return 1;
    return 0;
}

typedef struct IfadeSonuc {
    int reg;               /* -1 = error */
    const char *tip;       /* IR tipi */
    /* Matris-A fix / D-005: deger isaretsiz (dtamN) mi? IR tipinde
     * isaret bilgisi tasinamadigi icin yan kanal. Mevcut `{ reg, tip }`
     * baslaticilarinda C11 kurali geregi 0 (isaretli) kalir — guvenli
     * varsayilan. */
    int isaretsiz;
    /* [D-449] Deger KEMGU `metin` mi? IR'de `metin` opak `ptr`tir ve
     * Dizi/görev/kanal/ham-isaretci ile AYIRT EDILEMEZ. `==`/`!=` bu bilgi
     * olmadan `icmp eq ptr` yayiyordu = ISARETCI karsilastirmasi (D-440).
     * `isaretsiz` ile AYNI desen: IR'in sildigi bir KEMGU tip ozelligi icin
     * yan kanal; mevcut `{ reg, tip }` baslaticilarinda C11 geregi 0 kalir —
     * guvenli varsayilan (metin degil -> eski davranis). */
    int metin_mi;
} IfadeSonuc;

/* === Forward === */

static IfadeSonuc ifade_uret(LlvmGen *g, const Dugum *d, const char *beklenen);
static IfadeSonuc yapici_uret(LlvmGen *g, const char *yad, int yuz,
                              const Dugum *arg, const Dugum *beklenen);
static int blok_uret(LlvmGen *g, const Dugum *blok);
static void islev_uret(LlvmGen *g, const Dugum *islev);
/* [D-834] E4k-A2b döngü kökü: alloca reg'i; dolayli = 1 → yuva bir referans tutar, değer onun gösterdiği yerde */
typedef struct { int reg; int dolayli; const Dugum *td; } TahliyeKok;
static int tahliye_kok_topla(LlvmGen *g, TahliyeKok *k, int kap, char *sebep, size_t sebep_n);
static void tahliye_kok_yuru(LlvmGen *g, const char *t, const TahliyeKok *k);
static void tahliye_kanal_say(LlvmGen *g, const Dugum *govde);   /* [D-839] */
static int tahliye_yukselt_emit(LlvmGen *g, const Dugum *deger, IfadeSonuc *v, int hedef_reg);   /* [D-840] */
static int kosul_i1(LlvmGen *g, const Dugum *d);
static YapiKayit *yapi_bul(LlvmGen *g, const char *ad, int ad_uz);
static int mono_emitlendi(LlvmGen *g, const char *mangled);
static const char *mangle_et(LlvmGen *g, const char *ad, int ad_uz,
                              const char **tipler, int tip_sayi);
static int tip_kesirli_mi(const char *ir);
static int tip_genisligi(const char *ir);
static int int_donustur(LlvmGen *g, int src_reg, const char *src_tip,
                        const char *dst_tip);

/* === Isim tablosu === */

static void isim_ekle(LlvmGen *g, const char *ad, int ad_uz,
                      int kategori, int reg_no, const char *tip) {
    LlvmIsim *i = (LlvmIsim *)arena_ayir_sifir(g->arena, sizeof(LlvmIsim));
    if (!i) return;
    i->ad = ad;
    i->ad_uz = ad_uz;
    i->kategori = kategori;
    i->reg_no = reg_no;
    i->llvm_tip = tip;
    i->sonraki = g->isimler;
    g->isimler = i;
}

/* [D-883] G6b: `kendin` parametresinin tipi uygula hedef tipinden atanir. Alici `&kendin` /
 * `&değişken kendin` ise sentetik `&T` dugumu kurulur → imza `ptr` olur ve govde mevcut referans
 * alan erisimi yolunu kullanir. Oncesinde alici DEGERLE geciyordu: `&değişken kendin` ile yapilan
 * mutasyon cagirana YANSIMIYORDU (olculdu: s.artir(11) sonrasi s.n degismiyordu — sessiz yanlis cevap). */
static void kendin_tip_ata(Arena *a, Dugum *p, Dugum *hedef) {
    if (!p->veri.parametre.kendin_mi || p->veri.parametre.tip != NULL || !hedef) return;
    if (!p->veri.parametre.referans_mi) { p->veri.parametre.tip = hedef; return; }
    Dugum *r = dugum_olustur(a, DUGUM_TIP_REFERANS, p->satir, p->sutun);
    if (!r) { p->veri.parametre.tip = hedef; return; }
    r->veri.tip_referans.degisken_mi = p->veri.parametre.degisken_mi;
    r->veri.tip_referans.hedef_tip = hedef;
    p->veri.parametre.tip = r;
}

static LlvmIsim *isim_bul(LlvmGen *g, const char *ad, int ad_uz) {
    for (LlvmIsim *i = g->isimler; i; i = i->sonraki) {
        if (i->ad_uz == ad_uz && memcmp(i->ad, ad, (size_t)ad_uz) == 0) {
            return i;
        }
    }
    return NULL;
}

/* === D-071 (Sınıf B lambda V2): capture (serbest değişken) analizi === */
#define LAMBDA_MAX_CAPTURE 32
typedef struct {
    LlvmGen *g;
    const char **param_adlar; const int *param_uzlar; int param_sayi;
    const char *adlar[LAMBDA_MAX_CAPTURE];
    int uzlar[LAMBDA_MAX_CAPTURE];
    const char *irler[LAMBDA_MAX_CAPTURE];
    int sayi;
} CaptureCtx;

static int capture_param_mi(CaptureCtx *c, const char *ad, int uz) {
    for (int i = 0; i < c->param_sayi; i++)
        if (c->param_uzlar[i] == uz &&
            memcmp(c->param_adlar[i], ad, (size_t)uz) == 0) return 1;
    return 0;
}
static void lambda_serbest_tara(CaptureCtx *c, const Dugum *d);
static void lambda_serbest_liste(CaptureCtx *c, Dugum **l, int n) {
    for (int i = 0; i < n; i++) lambda_serbest_tara(c, l[i]);
}
/* Lambda gövdesindeki serbest değişkenleri topla: lambda paramı DEĞİL +
 * isim_bul ile çevre lokal/param ise capture. İç lambda'ya GİRME (kendi yönetir). */
static void lambda_serbest_tara(CaptureCtx *c, const Dugum *d) {
    if (!d) return;
    switch (d->tip) {
        case DUGUM_TANIMLAYICI: {
            const char *ad = d->veri.tanimlayici.metin;
            int uz = d->veri.tanimlayici.uzunluk;
            if (capture_param_mi(c, ad, uz)) return;
            for (int i = 0; i < c->sayi; i++)         /* dedup */
                if (c->uzlar[i] == uz &&
                    memcmp(c->adlar[i], ad, (size_t)uz) == 0) return;
            LlvmIsim *vi = isim_bul(c->g, ad, uz);    /* çevre lokal/param? */
            if (vi && c->sayi < LAMBDA_MAX_CAPTURE) {
                c->adlar[c->sayi] = ad; c->uzlar[c->sayi] = uz;
                c->irler[c->sayi] = vi->llvm_tip ? vi->llvm_tip : "i32";
                c->sayi++;
            }
            return;
        }
        case DUGUM_LAMBDA: return;   /* iç lambda kendi capture'ını yönetir (v1: yok) */
        case DUGUM_BLOK:
            lambda_serbest_liste(c, d->veri.blok.deyimler, d->veri.blok.sayi); return;
        case DUGUM_DEGISKEN: lambda_serbest_tara(c, d->veri.degisken.deger); return;
        case DUGUM_ATAMA:
            lambda_serbest_tara(c, d->veri.atama.hedef);
            lambda_serbest_tara(c, d->veri.atama.deger); return;
        case DUGUM_VER: lambda_serbest_tara(c, d->veri.ver.deger); return;
        case DUGUM_EGER:
            lambda_serbest_tara(c, d->veri.eger.kosul);
            lambda_serbest_tara(c, d->veri.eger.gozdoldur);
            lambda_serbest_tara(c, d->veri.eger.yan); return;
        case DUGUM_IKEN:
            lambda_serbest_tara(c, d->veri.iken.kosul);
            lambda_serbest_tara(c, d->veri.iken.govde); return;
        case DUGUM_ICIN:
            lambda_serbest_tara(c, d->veri.icin.koleksiyon);
            lambda_serbest_tara(c, d->veri.icin.govde); return;
        case DUGUM_IFADE_DEYIMI:
            lambda_serbest_tara(c, d->veri.ifade_deyimi.ifade); return;
        case DUGUM_IKILI:
            lambda_serbest_tara(c, d->veri.ikili.sol);
            lambda_serbest_tara(c, d->veri.ikili.sag); return;
        case DUGUM_TEKLI: lambda_serbest_tara(c, d->veri.tekli.operand); return;
        case DUGUM_CAGRI:
            lambda_serbest_tara(c, d->veri.cagri.hedef);
            lambda_serbest_liste(c, d->veri.cagri.argumanlar, d->veri.cagri.sayi); return;
        case DUGUM_ERISIM: lambda_serbest_tara(c, d->veri.erisim.nesne); return;
        case DUGUM_INDEKS:
            lambda_serbest_tara(c, d->veri.indeks.nesne);
            lambda_serbest_tara(c, d->veri.indeks.indeks); return;
        case DUGUM_DIZI_OLUSTUR:
            lambda_serbest_liste(c, d->veri.dizi_olustur.elemanlar,
                                 d->veri.dizi_olustur.sayi); return;
        case DUGUM_YAPI_OLUSTUR:
            for (int i = 0; i < d->veri.yapi_olustur.alan_sayi; i++) {
                Dugum *aa = d->veri.yapi_olustur.alanlar[i];
                if (aa && aa->tip == DUGUM_ALAN_ATAMA)
                    lambda_serbest_tara(c, aa->veri.alan_atama.deger);
            }
            return;
        case DUGUM_TIP_DONUSTUR: lambda_serbest_tara(c, d->veri.tip_donustur.kaynak); return;
        case DUGUM_KULLAN_IFADE: lambda_serbest_tara(c, d->veri.kullan_ifade.operand); return;
        case DUGUM_IMHA_IFADE: lambda_serbest_tara(c, d->veri.imha_ifade.operand); return;
        case DUGUM_ESLES:
            lambda_serbest_tara(c, d->veri.esles.deger);
            for (int i = 0; i < d->veri.esles.kol_sayi; i++) {
                Dugum *kol = d->veri.esles.kollar[i];
                if (kol && kol->tip == DUGUM_ESLES_KOLU)
                    lambda_serbest_tara(c, kol->veri.esles_kolu.govde);
            }
            return;
        default: return;
    }
}

/* === Ust duzey sabit tablosu === */

static void sabit_kayit(LlvmGen *g, const Dugum *d) {
    if (!d || d->tip != DUGUM_SABIT) return;
    SabitKayit *s = (SabitKayit *)arena_ayir_sifir(g->arena, sizeof(SabitKayit));
    if (!s) return;
    s->ad = d->veri.sabit.ad;
    s->ad_uz = d->veri.sabit.ad_uzunluk;
    s->deger = d->veri.sabit.deger;
    s->tip = d->veri.sabit.tip;
    s->sonraki = g->sabitler;
    g->sabitler = s;
}

static SabitKayit *sabit_bul(LlvmGen *g, const char *ad, int ad_uz) {
    for (SabitKayit *s = g->sabitler; s; s = s->sonraki) {
        if (s->ad_uz == ad_uz && memcmp(s->ad, ad, (size_t)ad_uz) == 0) {
            return s;
        }
    }
    return NULL;
}

/* === D-252: küresel değişken (modül-mutable global) tablosu === */
static void kuresel_kayit(LlvmGen *g, const Dugum *d) {
    if (!d || d->tip != DUGUM_DEGISKEN || !d->veri.degisken.kuresel_mi) return;
    SabitKayit *s = (SabitKayit *)arena_ayir_sifir(g->arena, sizeof(SabitKayit));
    if (!s) return;
    s->ad = d->veri.degisken.ad;
    s->ad_uz = d->veri.degisken.ad_uzunluk;
    s->deger = d->veri.degisken.deger;   /* init sabit-literal */
    s->tip = d->veri.degisken.tip;
    s->sonraki = g->kureseller;
    g->kureseller = s;
}

static SabitKayit *kuresel_bul(LlvmGen *g, const char *ad, int ad_uz) {
    for (SabitKayit *s = g->kureseller; s; s = s->sonraki) {
        if (s->ad_uz == ad_uz && memcmp(s->ad, ad, (size_t)ad_uz) == 0) {
            return s;
        }
    }
    return NULL;
}

/* Init sabit-literal → LLVM module-global constant string. */
/* [D-961] Kesirli sabitin LLVM IR metni (D-457 kisa gidis-donus + D-518 mantiste nokta).
 * TEK KAYNAK: ifade literali ve kuresel baslangic degeri ayni bicimi kullanir (D-407). */
static void kesirli_ir_bicimle(double deger, char *buf, size_t boyut) {
    int n = kesirli_kisa_bicimle(deger, buf, boyut);
    /* [D-518] NOKTA MANTISTE OLMALI — `e` ONU SAGLAMAZ.
     * Onceki kosul `'e'`yi "ondalik var" sayiyordu, oysa LLVM noktayi
     * MANTISTE ister: `1e+30` GECERSIZDIR ("integer constant must have
     * integer type") ve `1.5e+300` gecerlidir. Sonuc: `%.15g`in ustel
     * bicime dustugu HER literal (|x| >= 1e15, kucuk kesirler) programi
     * LINK-RED yapiyordu — gecerli bir KEMGU programi derlenmiyordu.
     * ⚠ `.0`i SONA eklemek YANLIS: `1e+30.0` da gecersizdir (self-host
     *   tam bunu yapiyordu). Ustel varsa nokta `e`den ONCE girer. */
    int exp_i = -1, nokta_var = 0, ozel = 0;
    for (int i = 0; i < n; i++) {
        if (buf[i] == '.') nokta_var = 1;
        else if (buf[i] == 'e' || buf[i] == 'E') { exp_i = i; break; }
        else if (buf[i] == 'n' || buf[i] == 'i') { ozel = 1; break; }
    }
    if (!ozel && !nokta_var && n + 3 < (int)boyut) {
        if (exp_i < 0) {                 /* 2 -> 2.0 */
            buf[n] = '.'; buf[n+1] = '0'; buf[n+2] = '\0';
        } else {                         /* 1e+30 -> 1.0e+30 */
            memmove(buf + exp_i + 2, buf + exp_i, (size_t)(n - exp_i) + 1);
            buf[exp_i] = '.'; buf[exp_i + 1] = '0';
        }
    }
}

static void kuresel_init_yaz(FILE *out, const Dugum *dv, const char *ir) {
    if (dv && dv->tip == DUGUM_BOS)       { fputs("null", out); return; }
    if (dv && dv->tip == DUGUM_MANTIKSAL) { fprintf(out, "%d", dv->veri.mantiksal.deger ? 1 : 0); return; }
    if (dv && dv->tip == DUGUM_KARAKTER)  { fprintf(out, "%d", dv->veri.karakter.kod_noktasi); return; }
    if (dv && dv->tip == DUGUM_TAM)       { fprintf(out, "%lld", (long long)dv->veri.tam.deger); return; }
    /* [D-961] Kesirli kuresel baslangic degeri: once `double 0` (GECERSIZ IR,
     * "integer constant must have integer type") yaziliyor ve DEGER de
     * kayboluyordu. Nokta mantiste (D-518); float ise float'a yuvarlanmis deger. */
    if (dv && dv->tip == DUGUM_KESIRLI && ir && (strcmp(ir, "double") == 0 || strcmp(ir, "float") == 0)) {
        char kb[64];
        double kv = dv->veri.kesirli.deger;
        if (strcmp(ir, "float") == 0) kv = (double)(float)kv;
        kesirli_ir_bicimle(kv, kb, sizeof(kb));
        fputs(kb, out);
        return;
    }
    if (ir && (strcmp(ir, "double") == 0 || strcmp(ir, "float") == 0)) { fputs("0.0", out); return; }
    fputs((ir && strcmp(ir, "ptr") == 0) ? "null" : "0", out);   /* fallback */
}

typedef struct ScopeMarker { LlvmIsim *eski_bas; } ScopeMarker;

static ScopeMarker scope_gir(LlvmGen *g) {
    ScopeMarker m;
    m.eski_bas = g->isimler;
    return m;
}

static void scope_cik(LlvmGen *g, ScopeMarker m) {
    g->isimler = m.eski_bas;
}

/* === Yardimcilar === */

static int yeni_reg(LlvmGen *g) { return g->reg++; }
static int yeni_label(LlvmGen *g) { return g->label++; }

/* === [D-543] KANAL OMRU: cikista serbest — POZITIF KANIT ===
 * OLCULDU (D-540/541/542): sekil 23/23 islevde tutuyor; elle prototip
 * sizintiyi 192 -> 8 bayta indirdi, davranis BIREBIR, ASan hatasi YOK.
 * ⚠ BELLEK SERBEST BIRAKAN KOD. Kanit dusen her sekil ESKI davranista kalir
 *   (sizar ama UAF yok) — "sizinti bir hata, UAF bir felaket".
 * ⚠ V1 SINIRI: `gönderen(k)`/`alan(k)` PROJEKSIYON takma adi olan kanallar
 *   KAPSAM DISI (asagida). */
static const char *d543_cagri_ad(const Dugum *d, int *uz) {
    if (!d || d->tip != DUGUM_CAGRI) return NULL;
    const Dugum *h = d->veri.cagri.hedef;
    if (!h || h->tip != DUGUM_TANIMLAYICI) return NULL;
    *uz = h->veri.tanimlayici.uzunluk;
    return h->veri.tanimlayici.metin;
}
static int d543_ad_mi(const Dugum *d, const char *lit, int litu) {
    int uz = 0; const char *a = d543_cagri_ad(d, &uz);
    return a && uz == litu && memcmp(a, lit, (size_t)litu) == 0;
}
/* KANIT KUR: P1 yerel + dogrudan `kanal_oluştur` · P4 hapsedilme ·
 * P2 imha == 0 · P3 join >= spawn (sayimlar AYNI yuruyusten). */
static void kanal_kanit_kur(LlvmGen *g, const Dugum *islev) {
    g->kanal_ad = NULL; g->kanal_uz = NULL; g->kanal_sayi = 0;
    if (!islev || islev->tip != DUGUM_ISLEV) return;
    const Dugum *govde = islev->veri.islev.govde;
    if (!govde || govde->tip != DUGUM_BLOK) return;

    int n = govde->veri.blok.sayi;
    if (n <= 0) return;
    const char **adlar = (const char **)arena_ayir_sifir(g->arena,
                            sizeof(const char *) * (size_t)n);
    int *uzlar = (int *)arena_ayir_sifir(g->arena, sizeof(int) * (size_t)n);
    if (!adlar || !uzlar) return;
    int say = 0;
    for (int i = 0; i < n; i++) {
        const Dugum *st = govde->veri.blok.deyimler[i];
        if (!st || st->tip != DUGUM_DEGISKEN) continue;
        if (!d543_ad_mi(st->veri.degisken.deger, "kanal_oluştur", 14)) continue;
        const char *ad = st->veri.degisken.ad;
        int uz = st->veri.degisken.ad_uzunluk;
        int spawn = 0, join = 0, imha = 1;
        if (!escape_kanal_hapsedilmis(govde, ad, uz, &spawn, &join, &imha)) continue;
        if (imha != 0) continue;
        if (join < spawn) continue;
        /* [D-544] TAKMA AD KANITI: `gönderen(k)`/`alan(k)` AYNI handle'i verir.
         * Kanali kanitlayip takma adi kanitlamamak SAGLAM DEGILDIR — `ver g`
         * ile kanal cerceveyi asar ve serbest birakma UAF uretir.
         * Her takma ad AYRICA hapsedilmis OLMALI; biri dusarse kanal listeye
         * GIRMEZ (default-DENY, eski davranis = sizar ama UAF yok). */
        int takma_ok = 1;
        for (int j = 0; j < n && takma_ok; j++) {
            const Dugum *t = govde->veri.blok.deyimler[j];
            if (!t || t->tip != DUGUM_DEGISKEN) continue;
            const Dugum *dv = t->veri.degisken.deger;
            if (!dv || dv->tip != DUGUM_CAGRI || dv->veri.cagri.sayi < 1) continue;
            if (!d543_ad_mi(dv, "gönderen", 9) && !d543_ad_mi(dv, "alan", 4)) continue;
            const Dugum *a0 = dv->veri.cagri.argumanlar[0];
            if (!a0 || a0->tip != DUGUM_TANIMLAYICI) continue;
            if (a0->veri.tanimlayici.uzunluk != uz
                || memcmp(a0->veri.tanimlayici.metin, ad, (size_t)uz) != 0) continue;
            int s2 = 0, j2 = 0, i2 = 1;
            if (!escape_kanal_hapsedilmis(govde, t->veri.degisken.ad,
                                          t->veri.degisken.ad_uzunluk, &s2, &j2, &i2))
                takma_ok = 0;
        }
        if (!takma_ok) continue;
        adlar[say] = ad; uzlar[say] = uz; say++;
    }
    if (say > 0) { g->kanal_ad = adlar; g->kanal_uz = uzlar; g->kanal_sayi = say; }
}
static void kanal_serbest_emit(LlvmGen *g) {
    for (int i = 0; i < g->kanal_sayi; i++) {
        LlvmIsim *v = isim_bul(g, g->kanal_ad[i], g->kanal_uz[i]);
        if (!v) continue;
        int r = yeni_reg(g);
        fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n", r, v->reg_no);
        fprintf(g->out, "  call void @kdl_kanal_serbest(ptr %%%d)\n", r);
    }
}
/* F4.2b (d): ρ_yerel'i serbest bırak — HER ret'ten ÖNCE çağrılır (R4: dönüş değeri
 * zaten materyalize/ρ_caller'da). NULL ρ_yerel → no-op. */
static void rho_tur_serbest_emit(LlvmGen *g) {
    if (g->rho_tur) fprintf(g->out, "  call void @kdl_bolge_serbest(ptr %s)\n", g->rho_tur);
}
/* [D-775] Gövde alt ağacında tur-yerel işaretli bir bağlama var mı? Yoksa tur bölgesi AÇILMAZ:
 * her turda kdl_bolge_olustur/serbest donanım bekleme döngülerinde çekirdeği ~1,7 kat yavaşlattı
 * (açılış 300 -> 530 ms; yük altında zaman aşımları — ölçüldü). */
static int tur_gerekli_mi(const LlvmGen *g, const Dugum *d) {
    if (!d || !g->aktif_escape) return 0;
    switch (d->tip) {
        case DUGUM_DEGISKEN:
            return d->veri.degisken.deger && escape_tur_yerel(g->aktif_escape, d->veri.degisken.deger);
        case DUGUM_BLOK:
            for (int i = 0; i < d->veri.blok.sayi; i++)
                if (tur_gerekli_mi(g, d->veri.blok.deyimler[i])) return 1;
            return 0;
        case DUGUM_EGER: return tur_gerekli_mi(g, d->veri.eger.gozdoldur) || tur_gerekli_mi(g, d->veri.eger.yan);
        case DUGUM_IKEN: return tur_gerekli_mi(g, d->veri.iken.govde);
        case DUGUM_ICIN: return tur_gerekli_mi(g, d->veri.icin.govde);
        case DUGUM_GUVENSIZ: return tur_gerekli_mi(g, d->veri.guvensiz.blok);
        case DUGUM_ESLES:
            for (int i = 0; i < d->veri.esles.kol_sayi; i++) {
                const Dugum *k = d->veri.esles.kollar[i];
                if (k && k->tip == DUGUM_ESLES_KOLU && tur_gerekli_mi(g, k->veri.esles_kolu.govde)) return 1;
            }
            return 0;
        default: return 0;
    }
}
/* [D-775] En dış döngü gövdesine giriş: tur bölgesi aç (çıplak işlevde YOK — sıfır bölge
 * sembolü invaryantı; ρ_yerel'in olmaması çıplaklığın işaretidir). Yalnız gövdede tur-yerel
 * bir tahsis varsa (tembel). */
static void rho_tur_gir(LlvmGen *g, const Dugum *govde) {
    g->tur_derinlik++;
    if (g->tur_derinlik == 1 && g->rho_yerel && tur_gerekli_mi(g, govde)) {
        int r = yeni_reg(g);
        fprintf(g->out, "  %%%d = call ptr @kdl_bolge_olustur()\n", r);
        char *s = (char *)arena_ayir(g->arena, 16);
        snprintf(s, 16, "%%%d", r);
        g->rho_tur = s;
    }
}
/* Gövde sonu: gövde sonlanmadıysa (fall-through -> geri dalış) serbest; derinlik geri. */
static void rho_tur_cik(LlvmGen *g, int govde_sonlandi) {
    if (g->tur_derinlik == 1) {
        if (!govde_sonlandi) rho_tur_serbest_emit(g);
        g->rho_tur = NULL;
    }
    g->tur_derinlik--;
}
static void rho_yerel_serbest_emit(LlvmGen *g) {
    kanal_serbest_emit(g);   /* [D-543] kanal ONCE — bolge serbestinden sonra
                              * slot okumak yanlis olurdu */
    if (g->tahliye_R) {
        /* [D-834] tahliye döngüsünden `ver`: dönen değer R'yi gösterebilir → R serbest BIRAKILMAZ,
         * blokları işlevin rho_ref bölgesine eklenir (§9.2); asıl ρ_yerel her zamanki gibi serbest. */
        fprintf(g->out, "  call void @kdl_bolge_ekle(ptr %s, ptr %s)\n", g->tahliye_ust, g->tahliye_R);
        fprintf(g->out, "  call void @kdl_tahliye_dongu_gir(ptr %%%d, ptr %%%d)\n",   /* [D-840] önceki durum */
                g->tahliye_onceki_r, g->tahliye_onceki_u);
        if (g->tahliye_gercek_yerel)
            fprintf(g->out, "  call void @kdl_bolge_serbest(ptr %s)\n", g->tahliye_gercek_yerel);
        return;
    }
    if (g->rho_yerel) {
        fprintf(g->out, "  call void @kdl_bolge_serbest(ptr %s)\n", g->rho_yerel);
    }
}

static void ad_yaz(FILE *out, const char *ad, int ad_uz) {
    fwrite(ad, 1, (size_t)ad_uz, out);
}

/* Liste<T> stdlib fix: IR yerel ad (%ad) yazimi — Turkce (non-ASCII)
 * karakterli KEMGU adlari (örn. parametre 'böl') ciplak %böl olarak
 * GECERSIZ IR uretiyordu (LLVM identifier ASCII). Non-ASCII veya IR'da
 * ozel karakter varsa LLVM'in tirnakli formu kullanilir: %"böl". */
static void yerel_ad_yaz(FILE *out, const char *ad, int ad_uz) {
    int ascii_guvenli = 1;
    for (int i = 0; i < ad_uz; i++) {
        unsigned char c = (unsigned char)ad[i];
        if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
              (c >= '0' && c <= '9') || c == '_' || c == '.' ||
              c == '$' || c == '-')) {
            ascii_guvenli = 0;
            break;
        }
    }
    if (ascii_guvenli) {
        fwrite(ad, 1, (size_t)ad_uz, out);
    } else {
        fputc('"', out);
        fwrite(ad, 1, (size_t)ad_uz, out);
        fputc('"', out);
    }
}

/* [C70-001] Parametre IR adı. Üreticinin kendi adlı parametreleri (`%rho` bölge, `%env` kapanış
 * ortamı) ile kullanıcı parametresi aynı adı taşırsa `define @f(ptr %rho, ptr %rho)` GEÇERSİZ IR
 * olurdu (LLVM: "redefinition of argument"). Bu adlar `.k` ekiyle yazılır; KEMGU tanımlayıcısında
 * '.' olamadığı için ek başka bir kullanıcı adıyla çakışamaz. Tanım ve tüm kullanımlar buradan. */
static void param_ad_yaz(FILE *out, const char *ad, int ad_uz) {
    if ((ad_uz == 3 && memcmp(ad, "rho", 3) == 0) || (ad_uz == 3 && memcmp(ad, "env", 3) == 0)) {
        fwrite(ad, 1, (size_t)ad_uz, out);
        fputs(".k", out);
        return;
    }
    yerel_ad_yaz(out, ad, ad_uz);
}

/* Türkçe kimlik: yapı/çeşit IR tip adı "%Ad" — non-ASCII (Türkçe) ad LLVM'de
 * quote'lanmalı (`%"Düğüm"`). yerel_ad_yaz ile aynı ASCII-güvenli kuralı;
 * arena'da null-terminated döner (tanım + tüm kullanımlar TUTARLI). */
static const char *yapi_ad_ir(LlvmGen *g, const char *ad, int uz) {
    int ascii = 1;
    for (int i = 0; i < uz; i++) {
        unsigned char c = (unsigned char)ad[i];
        if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
              (c >= '0' && c <= '9') || c == '_' || c == '.' ||
              c == '$' || c == '-')) {
            ascii = 0;
            break;
        }
    }
    int extra = ascii ? 1 : 3;  /* '%'  ya da  '%' '"' '"' */
    char *buf = (char *)arena_ayir(g->arena, (size_t)uz + (size_t)extra + 1);
    if (!buf) return "%yapi";
    int o = 0;
    buf[o++] = '%';
    if (!ascii) buf[o++] = '"';
    memcpy(buf + o, ad, (size_t)uz);
    o += uz;
    if (!ascii) buf[o++] = '"';
    buf[o] = '\0';
    return buf;
}

static YapiKayit *yapi_bul(LlvmGen *g, const char *ad, int ad_uz);

/* "%Ad" veya quote'lu "%\"Ad\"" IR tip stringinden YapiKayit bul. yapi_ad_ir
 * ile simetrik (Türkçe ad quote'lanır; bu okuma tarafı quote'u soyar). */
static YapiKayit *yapi_bul_ir(LlvmGen *g, const char *ir) {
    if (!ir || ir[0] != '%') return NULL;
    const char *nm = ir + 1;
    int nl = (int)strlen(nm);
    if (nl >= 2 && nm[0] == '"' && nm[nl - 1] == '"') {
        nm++;
        nl -= 2;
    }
    return yapi_bul(g, nm, nl);
}

/* AST tip dugumunden (DUGUM_TIP_BASIT, DUGUM_TIP_KULLANICI) LLVM IR tipi.
 * NULL -> NULL doner. Bilinmeyen -> "i32" (varsayilan). */
/* Generic param substitusyon kontrolu */
static const char *subst_bul(LlvmGen *g, const char *ad, int ad_uz) {
    for (TipSubst *s = g->substler; s; s = s->sonraki) {
        if (s->ad_uz == ad_uz && memcmp(s->ad, ad, (size_t)ad_uz) == 0) {
            return s->ir;
        }
    }
    return NULL;
}

/* v1 bölge-container: AST tip dugumu *T ise pointee'nin IR tipi,
 * degilse NULL. (LlvmIsim.pointee_llvm_tip kaynaklari icin.) */
static const char *ast_tip_to_ir(LlvmGen *g, const Dugum *tip_d);
static const char *mono_cesit_inline_ir(LlvmGen *g, const Dugum *cd,
    char **params, int param_sayi, Dugum **args, int arg_sayi);
static int agg_alan_ir(const char *agg, int idx, char *out, size_t out_n);  /* D-307 ileri */

/* D-307: bir tip düğümü tip_paramlardan birine (ADIYLA) atıfta bulunuyor mu?
 * Recursive (referans/pointer/dizi/seçimlik/sonuç/generic-arg içine iner).
 * Bir generic yapı/çeşit'in per-instantiation MONO gerektirip gerektirmediğini
 * belirler: T ALANDA geçiyorsa layout T'ye bağlı → mono (%Kutu$ptr). Geçmiyorsa
 * (Liste<T> gibi — T yalnız heap elemanında, alan {ptr,i64,i64}) → type-erased
 * tek %Liste (eski mono-FONKSİYON modeliyle uyumlu; per-inst KIRARDI). */
static int tip_dugum_param_gecer(const Dugum *td, char **params, int psay) {
    if (!td || psay <= 0) return 0;
    if (td->tip == DUGUM_TIP_BASIT) {
        const char *a = td->veri.tip_basit.ad;
        int u = td->veri.tip_basit.ad_uzunluk;
        for (int i = 0; i < psay; i++) {
            if ((int)strlen(params[i]) == u && memcmp(params[i], a, (size_t)u) == 0)
                return 1;
        }
        return 0;
    }
    switch (td->tip) {
        /* D-307: &T / *T / Dizi<T> / görev<T> / kanal<T> HER T için `ptr` →
         * layout T'den BAĞIMSIZ; T burada geçse bile mono GEREKMEZ (Liste<T>
         * veri:*T → type-erased %Liste doğru). Bu yüzden İNME (0 dön). */
        case DUGUM_TIP_REFERANS:
        case DUGUM_TIP_POINTER:
        case DUGUM_TIP_DIZI:
        case DUGUM_TIP_GOREV:
        case DUGUM_TIP_KANAL:
            return 0;
        case DUGUM_TIP_SECIMLIK:
            return tip_dugum_param_gecer(td->veri.tip_secimlik.ic_tip, params, psay);
        case DUGUM_TIP_SONUC:
            return tip_dugum_param_gecer(td->veri.tip_sonuc.deger_tip, params, psay) ||
                   tip_dugum_param_gecer(td->veri.tip_sonuc.hata_tip, params, psay);
        case DUGUM_TIP_KULLANICI:
            for (int i = 0; i < td->veri.tip_kullanici.tip_arg_sayi; i++)
                if (tip_dugum_param_gecer(td->veri.tip_kullanici.tip_arg[i], params, psay))
                    return 1;
            return 0;
        default: return 0;
    }
}

/* D-307: generic yapı/çeşit'in HERHANGİ bir alan/payload tipi tip_param'a atıf
 * yapıyor mu? Yaparsa layout T'ye bağlı → mono gerekli. */
static int generic_layout_param_bagimli(const Dugum *ast, char **params, int psay) {
    if (!ast) return 0;
    if (ast->tip == DUGUM_YAPI) {
        for (int i = 0; i < ast->veri.yapi.alan_sayi; i++)
            if (tip_dugum_param_gecer(ast->veri.yapi.alanlar[i]->veri.alan.tip,
                                      params, psay)) return 1;
        return 0;
    }
    if (ast->tip == DUGUM_CESIT) {
        for (int vi = 0; vi < ast->veri.cesit.varyant_sayi; vi++) {
            int pn = ast->veri.cesit.varyant_payload_sayilari
                ? ast->veri.cesit.varyant_payload_sayilari[vi] : 0;
            for (int j = 0; j < pn; j++)
                if (tip_dugum_param_gecer(
                        ast->veri.cesit.varyant_payload_tipleri[vi][j],
                        params, psay)) return 1;
        }
        return 0;
    }
    return 0;
}

/* D-307: bir IR tipini mangle-güvenli hâle getir (i32→i32, ptr→ptr, %Foo→Foo,
 * "{ i8, ptr }"→"i8_ptr"). Non-alfanumerik atlanır/'_' olur → geçerli IR-ad. */
static void mono_ir_sanitize(const char *ir, char *out, size_t out_n) {
    size_t j = 0;
    for (size_t i = 0; ir[i] && j + 1 < out_n; i++) {
        char c = ir[i];
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
            (c >= '0' && c <= '9')) out[j++] = c;
        else if (c == ',') { if (j + 1 < out_n) out[j++] = '_'; }
        /* '%', ' ', '{', '}' atlanır */
    }
    if (j == 0 && out_n > 1) out[j++] = 'x';
    out[j] = '\0';
}

/* D-307: generic yapı/çeşit örneğini kaydet (Kutu, [metin]) → "%Kutu$ptr".
 * base = yapı/çeşit AST; params = tip_paramlar; args = DUGUM tip arg düğümleri.
 * Örnek dedup edilir; yeni ise mono_tipler'e eklenir (deferred emit). subst,
 * base'in T'sini arg IR'ına eşler (alan/payload çözümü için). */
static const char *mono_tip_kayit(LlvmGen *g, const Dugum *base,
                                  const char *base_ad, int base_uz,
                                  char **params, int param_sayi,
                                  Dugum **args, int arg_sayi) {
    char mang[256];
    int mo = snprintf(mang, sizeof(mang), "%.*s", base_uz, base_ad);
    TipSubst *subst = NULL;
    int n = param_sayi < arg_sayi ? param_sayi : arg_sayi;
    for (int i = 0; i < n; i++) {
        const char *air = ast_tip_to_ir(g, args[i]);   /* nested mono destekli */
        if (!air) air = "i32";
        char san[96];
        mono_ir_sanitize(air, san, sizeof(san));
        mo += snprintf(mang + mo, sizeof(mang) - (size_t)mo, "$%s", san);
        TipSubst *ts = (TipSubst *)arena_ayir(g->arena, sizeof(TipSubst));
        ts->ad = params[i];
        ts->ad_uz = (int)strlen(params[i]);
        ts->ir = air;
        ts->sonraki = subst;
        subst = ts;
    }
    char *mkalici = (char *)arena_ayir(g->arena, (size_t)mo + 1);
    memcpy(mkalici, mang, (size_t)mo + 1);
    /* dedup: aynı mangled zaten kayıtlıysa yeniden kayıt etme */
    int yeni = 1;
    for (MonoTip *m = g->mono_tipler; m; m = m->sonraki) {
        if (strcmp(m->mangled, mkalici) == 0) { yeni = 0; break; }
    }
    if (yeni) {
        MonoTip *mt = (MonoTip *)arena_ayir(g->arena, sizeof(MonoTip));
        mt->mangled = mkalici;
        mt->ast = base;
        mt->subst = subst;
        mt->sonraki = g->mono_tipler;
        g->mono_tipler = mt;
    }
    char *res = (char *)arena_ayir(g->arena, (size_t)mo + 2);
    res[0] = '%';
    memcpy(res + 1, mkalici, (size_t)mo + 1);
    return res;
}

/* D-307: bir mangled IR tipini ("%Kutu$ptr") kayıtlı MonoTip'e çöz (yoksa NULL). */
static MonoTip *mono_tip_bul(LlvmGen *g, const char *ir_tip) {
    if (!ir_tip || ir_tip[0] != '%') return NULL;
    const char *ad = ir_tip + 1;
    for (MonoTip *m = g->mono_tipler; m; m = m->sonraki) {
        if (strcmp(m->mangled, ad) == 0) return m;
    }
    return NULL;
}
static const char *pointee_ir_al(LlvmGen *g, const Dugum *tip_d) {
    if (tip_d && tip_d->tip == DUGUM_TIP_POINTER) {
        return ast_tip_to_ir(g, tip_d->veri.tip_pointer.hedef_tip);
    }
    return NULL;
}

static int ast_tip_isaretsiz_mi(const Dugum *tip_d);   /* ileri bildirim */

/* D-347: pointee ISARETSIZ mi (*dtamN)? Deref-read'de pointee genisliginde
 * yukleyip beklenen tipe genisletirken zext/sext secimi buna bagli:
 * *dtam8 icinde 200 varsa tam64'e ZEXT ile 200 gelmeli, SEXT ile -56 gelirdi. */
static int pointee_isaretsiz_al(const Dugum *tip_d) {
    if (tip_d && tip_d->tip == DUGUM_TIP_POINTER) {
        return ast_tip_isaretsiz_mi(tip_d->veri.tip_pointer.hedef_tip);
    }
    return 0;
}

/* D-293: tip düğümü `işlev(...) -> T` ise T'nin IR tipini döner, değilse NULL.
 * Fat value ("{ ptr, ptr }") T'yi sildiği için closure çağrı yerinin dönüş
 * tipini bilmesinin TEK güvenilir kaynağı bildirilen tiptir. Bkz. LlvmIsim
 * kapanis_donus_ir. */
static const char *kapanis_donus_ir_al(LlvmGen *g, const Dugum *tip_d) {
    if (!tip_d || tip_d->tip != DUGUM_TIP_ISLEV) return NULL;
    const Dugum *dt = tip_d->veri.tip_islev.donus_tip;
    if (!dt) return NULL;
    return ast_tip_to_ir(g, dt);
}

/* D-625: closure imzasının i. parametre tip DÜĞÜMÜ (bkz. LlvmIsim.kapanis_imza).
 * Bilinmiyorsa NULL → çağrı yeri eski davranışa (beklenensiz üretim) düşer. */
static const Dugum *kapanis_param_tip(const Dugum *imza, int i) {
    if (!imza || i < 0) return NULL;
    if (imza->tip == DUGUM_TIP_ISLEV) {
        if (i >= imza->veri.tip_islev.param_sayi) return NULL;
        return imza->veri.tip_islev.parametreler[i];
    }
    if (imza->tip == DUGUM_LAMBDA) {
        if (i >= imza->veri.lambda.param_sayi) return NULL;
        const Dugum *pr = imza->veri.lambda.parametreler[i];
        return pr ? pr->veri.parametre.tip : NULL;
    }
    return NULL;
}
static const Dugum *kapanis_imza_al(const Dugum *tip_d) {
    return (tip_d && tip_d->tip == DUGUM_TIP_ISLEV) ? tip_d : NULL;
}

/* [D-940] C33-001: ÇIPLAK işlev değeri. Çıplak işlev C-ABI'dir (ρ parametresi YOK); fat değerine konunca
 * dolaylı çağrı ona ρ geçiriyor ve argümanlar bir yuva kayıyordu. Fat değerin env yuvasına ayırt edici bir
 * işaret konur (heap/bölge işaretçisi 1 olamaz) ve çağrı yeri üç yola ayrılır. Ham işaretçi çıkarma
 * (`sinyal_kaydol` deseni: `(&h) olarak *tam64`) yuva 0'ı okur → @f C-ABI adresi aynen korunur (D-934'ün
 * ara-işlev çözümü bunu bozmuştu, D-937). */
#define FAT_CIPLAK_ENV "inttoptr (i64 1 to ptr)"

static int fat_cagri_kol(LlvmGen *g, const char *donus, int fn_reg, const char *rho, int env_reg,
                         IfadeSonuc *iargs, int n, int slot, int L_join) {
    int r = yeni_reg(g);
    fprintf(g->out, "  %%%d = call %s %%%d(", r, donus, fn_reg);
    int ilk = 1;
    if (rho) { fprintf(g->out, "ptr %s", rho); ilk = 0; }
    if (env_reg >= 0) { fprintf(g->out, "%sptr %%%d", ilk ? "" : ", ", env_reg); ilk = 0; }
    for (int i = 0; i < n; i++) {
        fprintf(g->out, "%s%s %%%d", ilk ? "" : ", ", iargs[i].tip, iargs[i].reg);
        ilk = 0;
    }
    fputs(")\n", g->out);
    fprintf(g->out, "  store %s %%%d, ptr %%%d\n", donus, r, slot);
    fprintf(g->out, "  br label %%bb%d\n", L_join);
    return r;
}

/* D-334: fat value ({ ptr fn, ptr env }) uzerinden DOLAYLI CAGRI — ORTAK yol.
 *
 * Bu yardimci, closure'in NEREDE durdugundan bagimsizdir: degisken, YAPI ALANI
 * ya da (ileride) dizi elemani. TEK KAYNAK olmasi onemli — env-null dallanmasi
 * iki yere kopyalanirsa biri duzeltilip digeri unutulur (D-322'de env emisyonu
 * icin ayni ders alindi, `lam_env_uret` oradan cikti). D-940: yerel bağlama yolu
 * da artık burayı çağırır (eskiden ayrı bir kopyaydı).
 *
 * `fv_reg`: ZATEN YUKLENMIS fat deger. env==null → bare fn(ρ, args);
 * env==FAT_CIPLAK_ENV → çıplak fn(args) (D-940); diğer → closure fn(ρ, env, args). */
static IfadeSonuc fat_cagri_uret(LlvmGen *g, int fv_reg, const char *donus,
                                 IfadeSonuc *iargs, int n) {
    int fn_reg = yeni_reg(g);
    fprintf(g->out, "  %%%d = extractvalue { ptr, ptr } %%%d, 0\n", fn_reg, fv_reg);
    int env_reg = yeni_reg(g);
    fprintf(g->out, "  %%%d = extractvalue { ptr, ptr } %%%d, 1\n", env_reg, fv_reg);
    int slot = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", slot, donus);
    int isnull = yeni_reg(g);
    fprintf(g->out, "  %%%d = icmp eq ptr %%%d, null\n", isnull, env_reg);
    int L_bare = yeni_label(g);
    int L_env = yeni_label(g);
    int L_cip = yeni_label(g);
    int L_clo = yeni_label(g);
    int L_join = yeni_label(g);
    fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n", isnull, L_bare, L_env);
    fprintf(g->out, "bb%d:\n", L_bare);
    fat_cagri_kol(g, donus, fn_reg, g->rho_ref, -1, iargs, n, slot, L_join);
    fprintf(g->out, "bb%d:\n", L_env);
    int iscip = yeni_reg(g);
    fprintf(g->out, "  %%%d = icmp eq ptr %%%d, " FAT_CIPLAK_ENV "\n", iscip, env_reg);
    fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n", iscip, L_cip, L_clo);
    fprintf(g->out, "bb%d:\n", L_cip);
    fat_cagri_kol(g, donus, fn_reg, NULL, -1, iargs, n, slot, L_join);
    fprintf(g->out, "bb%d:\n", L_clo);
    fat_cagri_kol(g, donus, fn_reg, g->rho_ref, env_reg, iargs, n, slot, L_join);
    fprintf(g->out, "bb%d:\n", L_join);
    int rr = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", rr, donus, slot);
    IfadeSonuc s = { rr, donus, 0, 0};
    return s;
}

/* D-334: yapi ALANININ bildirilen tip dugumu (kapanis alani icin donus IR'i
 * buradan cikar). Bulunamazsa NULL. */
static const Dugum *yapi_alan_tip_dugumu(YapiKayit *yk,
                                         const char *ad, int ad_uz) {
    if (!yk || !yk->ast) return NULL;
    for (int i = 0; i < yk->ast->veri.yapi.alan_sayi; i++) {
        const Dugum *a = yk->ast->veri.yapi.alanlar[i];
        if (a->veri.alan.ad_uzunluk == ad_uz &&
            memcmp(a->veri.alan.ad, ad, (size_t)ad_uz) == 0)
            return a->veri.alan.tip;
    }
    return NULL;
}

/* D-325: ANNOTASYONSUZ closure'ın dönüş IR'ı — gövdeden MUHAFAZAKAR tahmin.
 *
 * NEDEN: lifted lambda ERTELENMIS emit edilir; define'in donusu gövdenin DOGAL
 * IR tipinden cikarsanir (D-293). Ama `değişken f = || 1.5` gibi ANNOTASYONSUZ
 * baglamada cagri yeri `kapanis_donus_ir`i NULL gorup beklenen'e (i32) duser →
 * `define double @lambda_0` ama `call i32 %fn(...)`. LLVM DOLAYLI cagrida imza
 * DENETLEMEZ (olculdu: program derlendi, exit 127 = SESSIZ YANLIS CEVAP).
 * Eski kod yorumu "bu vaka LLVM tarafindan GURULTULU reddediliyor" diyordu —
 * OLCUM BUNU CURUTTU (D-295 dersinin tekrari: LLVM imza uyusmazligini yutar).
 *
 * COZUM: ayni tahmin HEM define'a (bl->beklenen_donus_ir) HEM cagri yerine
 * (kapanis_donus_ir) verilir → ikisi DAIMA ayni. Tahmin edilemeyen sekil NULL
 * doner → bugunku i32 davranisi (yeni sessizlik EKLENMEZ). */
/* D-625: tahmin BAĞLAMI. Blok-form gövdede `ver x` çoğu zaman gövdenin KENDİ
 * yereline ya da lambda parametresine bakar; eski tahmin adı yalnız DIŞ kapsamda
 * (isim_bul) arıyordu → yerel bulunamıyor → NULL → i32 → `tam64` dönüş SESSİZCE
 * KIRPILIYORDU (ölçüldü: `değişken f = || { değişken x: tam64 = y + 42; ver x; }`
 * host -O2 exit 1; -O0 x86'da rax üst yarısı TESADÜFEN korunduğu için doğru
 * görünüyordu). Çözüm sırası = gölgeleme sırası: (1) bloktaki ÖNCEKİ `değişken`ler
 * (sondan başa; annotasyon varsa onun IR'ı, yoksa değerinin tahmini — yalnız DAHA
 * ÖNCEKİ bildirimlere bakarak, `değişken x = x + 1` sonlanır), (2) lambda
 * parametreleri, (3) dış kapsam. */
typedef struct {
    const Dugum *blok;      /* NULL = blok bağlamı yok */
    int sinir;              /* yalnız [0, sinir) aralığındaki deyimler görünür */
    const Dugum *lambda;    /* NULL = parametre bağlamı yok */
} TahminBaglam;

static const char *lambda_donus_tahmin_b(LlvmGen *g, const Dugum *govde,
                                         TahminBaglam bg) {
    if (!govde) return NULL;
    switch (govde->tip) {
        case DUGUM_METIN:     return "ptr";
        case DUGUM_KESIRLI:   return "double";
        case DUGUM_TAM:       return "i32";
        case DUGUM_MANTIKSAL: return "i32";
        case DUGUM_TANIMLAYICI: {
            const char *ad = govde->veri.tanimlayici.metin;
            int uz = govde->veri.tanimlayici.uzunluk;
            if (bg.blok) {
                for (int i = bg.sinir - 1; i >= 0; i--) {
                    const Dugum *st = bg.blok->veri.blok.deyimler[i];
                    if (!st || st->tip != DUGUM_DEGISKEN) continue;
                    if (st->veri.degisken.ad_uzunluk != uz ||
                        memcmp(st->veri.degisken.ad, ad, (size_t)uz) != 0)
                        continue;
                    if (st->veri.degisken.tip)
                        return ast_tip_to_ir(g, st->veri.degisken.tip);
                    TahminBaglam ic = bg;
                    ic.sinir = i;                  /* yalnız DAHA ÖNCEKİLER */
                    return lambda_donus_tahmin_b(g, st->veri.degisken.deger, ic);
                }
            }
            if (bg.lambda) {
                for (int i = 0; i < bg.lambda->veri.lambda.param_sayi; i++) {
                    const Dugum *pr = bg.lambda->veri.lambda.parametreler[i];
                    if (pr && pr->veri.parametre.ad_uzunluk == uz &&
                        memcmp(pr->veri.parametre.ad, ad, (size_t)uz) == 0)
                        return pr->veri.parametre.tip
                             ? ast_tip_to_ir(g, pr->veri.parametre.tip) : NULL;
                }
            }
            LlvmIsim *vi = isim_bul(g, ad, uz);
            return (vi && vi->llvm_tip) ? vi->llvm_tip : NULL;
        }
        case DUGUM_CAGRI: {
            const Dugum *h = govde->veri.cagri.hedef;
            if (!h || h->tip != DUGUM_TANIMLAYICI) return NULL;
            for (IslevKayit *i = g->islevler; i; i = i->sonraki) {
                if (i->ad_uz == h->veri.tanimlayici.uzunluk &&
                    memcmp(i->ad, h->veri.tanimlayici.metin,
                           (size_t)i->ad_uz) == 0)
                    return i->donus_tip;
            }
            return NULL;
        }
        case DUGUM_IKILI:     /* aritmetik: sol operandin tipi */
            return lambda_donus_tahmin_b(g, govde->veri.ikili.sol, bg);
        case DUGUM_BLOK: {    /* blok-form: ILK `ver` deyiminin degeri */
            for (int i = 0; i < govde->veri.blok.sayi; i++) {
                const Dugum *st = govde->veri.blok.deyimler[i];
                if (st && st->tip == DUGUM_VER) {
                    TahminBaglam ic = bg;
                    ic.blok = govde;
                    ic.sinir = i;
                    return lambda_donus_tahmin_b(g, st->veri.ver.deger, ic);
                }
            }
            return NULL;
        }
        default: return NULL;   /* bilinmeyen → tahmin YOK (eski davranis) */
    }
}

/* Lambda düğümünden tahmin (parametreler de bağlamda). */
static const char *lambda_donus_tahmin_l(LlvmGen *g, const Dugum *lam) {
    TahminBaglam bg = { NULL, 0, lam };
    return lambda_donus_tahmin_b(g, lam->veri.lambda.govde, bg);
}

/* D-294: tip düğümü `görev<T>` ise T'nin IR tipini döner, değilse NULL.
 * `görev<T>` IR'de opak `ptr` (handle) — T SİLİNİR. Runtime birleştir'i i64
 * taşır; sonucu T'ye daraltmak (trunc / inttoptr) için T'nin IR'i gerekir ve
 * tek güvenilir kaynağı bildirilen tiptir. Bkz. LlvmIsim.gorev_ic_ir. */
static const char *gorev_ic_ir_al(LlvmGen *g, const Dugum *tip_d) {
    if (!tip_d || tip_d->tip != DUGUM_TIP_GOREV) return NULL;
    const Dugum *it = tip_d->veri.tip_gorev.ic_tip;
    if (!it) return NULL;
    return ast_tip_to_ir(g, it);
}

/* D-295: tip düğümü `kanal<T>` ise T'nin IR tipini döner, değilse NULL.
 * `kanal<T>` de IR'de opak `ptr` (handle) — T SİLİNİR. Runtime kanalı i64
 * taşır; gönderimde T→i64, alımda i64→T dönüşümü için T gerekir. */
static const char *kanal_ic_ir_al(LlvmGen *g, const Dugum *tip_d) {
    if (!tip_d || tip_d->tip != DUGUM_TIP_KANAL) return NULL;
    const Dugum *it = tip_d->veri.tip_kanal.ic_tip;
    if (!it) return NULL;
    return ast_tip_to_ir(g, it);
}

/* D-029 fix: tip dugumu bir YAPI ya da &Yapi veya *Yapi ise yapinin IR adi ("%T"),
 * degilse NULL. Referans/pointer soyulur; ic tip yapi-kayitli ise ast_tip_to_ir
 * "%Ad" doner (Dizi/seçimlik/sonuç/jenerik degil — yalniz nominal yapi). Field
 * erisiminde nesnenin DOGRU yapi tipini (global alan-adi tahmini yerine) verir. */
static const char *ref_yapi_ir_al(LlvmGen *g, const Dugum *tip_d) {
    if (!tip_d) return NULL;
    const Dugum *ic = tip_d;
    if (ic->tip == DUGUM_TIP_REFERANS) ic = ic->veri.tip_referans.hedef_tip;
    else if (ic->tip == DUGUM_TIP_POINTER) ic = ic->veri.tip_pointer.hedef_tip;
    const char *ir = ast_tip_to_ir(g, ic);
    if (ir && ir[0] == '%') return ir;   /* yalniz yapi (%Ad) */
    return NULL;
}

/* Liste<T> BUG-2 fix: annot Kullanici<X> (tek tip-arg) ise X'in IR'i.
 * &Kullanici<X> icin referans soyulur. Subst aktifken (specialize
 * govdesi) X=T generic parami da dogru IR'a cozulur — ic cagri zinciri. */
static const char *generic_arg_ir_al(LlvmGen *g, const Dugum *tip_d) {
    if (tip_d && tip_d->tip == DUGUM_TIP_REFERANS) {
        tip_d = tip_d->veri.tip_referans.hedef_tip;
    }
    if (tip_d && tip_d->tip == DUGUM_TIP_KULLANICI &&
        tip_d->veri.tip_kullanici.tip_arg_sayi == 1) {
        return ast_tip_to_ir(g, tip_d->veri.tip_kullanici.tip_arg[0]);
    }
    return NULL;
}

/* === C2.7: çeşit (sum type) codegen yardımcıları === */

/* çeşit discriminant IR tipi: ≤256 varyant → i8, değilse i16. */
static const char *cesit_disc_ir(const Dugum *c) {
    return c->veri.cesit.varyant_sayi > 256 ? "i16" : "i8";
}

/* C3: çeşit'in payload taşıyan varyantı var mı? Varsa tagged-union struct
 * temsili (`%Ad = {iDISC, alanlar}`); yoksa bare iN disc (eski davranış). */
static int cesit_payload_var(const Dugum *c) {
    if (!c->veri.cesit.varyant_payload_sayilari) return 0;
    for (int i = 0; i < c->veri.cesit.varyant_sayi; i++) {
        if (c->veri.cesit.varyant_payload_sayilari[i] > 0) return 1;
    }
    return 0;
}

/* C3: vi. varyantın payload alanlarının struct'taki başlangıç indeksi.
 * Alan 0 = disc; varyantlar bildirim sırasıyla peş peşe (sonuç {tag,T,H}
 * deseni). offset(vi) = 1 + sum(payload_sayilari[0..vi-1]). */
static int cesit_varyant_alan_ofset(const Dugum *c, int vi) {
    int ofs = 1;
    if (!c->veri.cesit.varyant_payload_sayilari) return ofs;
    for (int i = 0; i < vi && i < c->veri.cesit.varyant_sayi; i++) {
        ofs += c->veri.cesit.varyant_payload_sayilari[i];
    }
    return ofs;
}

static int cesit_varyant_payload_n(const Dugum *c, int vi) {
    if (vi < 0 || vi >= c->veri.cesit.varyant_sayi ||
        !c->veri.cesit.varyant_payload_sayilari) return 0;
    return c->veri.cesit.varyant_payload_sayilari[vi];
}

/* C3: payload çeşit'in IR struct adı "%Ad" (arena). */
static const char *cesit_struct_ir(LlvmGen *g, const Dugum *cd) {
    return yapi_ad_ir(g, cd->veri.cesit.ad, cd->veri.cesit.ad_uzunluk);
}

/* D-307: generic çeşit örneği → INLINE aggregate "{ i8, <payloads T→arg> }".
 * Named %Secim$X yerine inline: agg_alan_ir positional parse eder, named-emit +
 * forward-ref gerekmez, yapısal-eşitlik ile aynı örnekler paylaşılır. YAPI ise
 * named (%Kutu$X) kalır (field-adı→index için). Payloadsuz generic çeşit → disc. */
static const char *mono_cesit_inline_ir(LlvmGen *g, const Dugum *cd,
    char **params, int param_sayi, Dugum **args, int arg_sayi) {
    /* subst: params[i] → arg IR (arg'lar mevcut subst'la çözülür — concrete). */
    TipSubst *subst = NULL;
    int n = param_sayi < arg_sayi ? param_sayi : arg_sayi;
    for (int i = 0; i < n; i++) {
        const char *air = ast_tip_to_ir(g, args[i]);
        if (!air) air = "i32";
        TipSubst *ts = (TipSubst *)arena_ayir(g->arena, sizeof(TipSubst));
        ts->ad = params[i]; ts->ad_uz = (int)strlen(params[i]);
        ts->ir = air; ts->sonraki = subst; subst = ts;
    }
    if (!cesit_payload_var(cd)) return cesit_disc_ir(cd);
    char buf[512];
    int o = snprintf(buf, sizeof(buf), "{ %s", cesit_disc_ir(cd));
    TipSubst *eski = g->substler;
    g->substler = subst;   /* payload T→arg */
    for (int vi = 0; vi < cd->veri.cesit.varyant_sayi; vi++) {
        int pn = cesit_varyant_payload_n(cd, vi);
        for (int j = 0; j < pn; j++) {
            const char *pir = ast_tip_to_ir(g,
                cd->veri.cesit.varyant_payload_tipleri[vi][j]);
            if (pir && strcmp(pir, "void") == 0) pir = "i8";   /* [D-863] */
            o += snprintf(buf + o, sizeof(buf) - (size_t)o, ", %s",
                          pir ? pir : "i32");
        }
    }
    g->substler = eski;
    snprintf(buf + o, sizeof(buf) - (size_t)o, " }");
    char *res = (char *)arena_ayir(g->arena, strlen(buf) + 1);
    strcpy(res, buf);
    return res;
}

/* C3 çapraz-modül: çeşit YapiKayit'ını sol-yoldan çöz — sol TANIMLAYICI
 * (Renk) ise adından, YOL (m::Renk) ise sag_ad'inden (çeşit adı düz IR-ad
 * uzayında, D-011). DUGUM_CESIT değilse NULL. */
static YapiKayit *cesit_kayit_yoldan(LlvmGen *g, const Dugum *sol) {
    if (!sol) return NULL;
    YapiKayit *yk = NULL;
    if (sol->tip == DUGUM_TANIMLAYICI) {
        yk = yapi_bul(g, sol->veri.tanimlayici.metin,
                      sol->veri.tanimlayici.uzunluk);
    } else if (sol->tip == DUGUM_YOL) {
        yk = yapi_bul(g, sol->veri.yol.sag_ad,
                      sol->veri.yol.sag_ad_uzunluk);
    }
    if (yk && yk->ast && yk->ast->tip == DUGUM_CESIT) return yk;
    return NULL;
}

/* C3: çeşit varyant değeri inşası. Payloadsuz çeşit → bare iN disc sabiti
 * (eski davranış). Payload çeşit → {iDISC, alanlar} struct (alloca + GEP+
 * store + load, yapici_uret deseni). cagri varsa argümanları payload'a yazar
 * (Cesit::V(args)); yoksa yalnız disc (bare Cesit::V — payloadsuz varyant). */
static IfadeSonuc cesit_yapici_uret(LlvmGen *g, const Dugum *cd, int vi,
                                    const Dugum *cagri, int n) {
    const char *disc = cesit_disc_ir(cd);
    if (!cesit_payload_var(cd)) {
        int r = yeni_reg(g);
        fprintf(g->out, "  %%%d = add %s 0, %d\n", r, disc, vi);
        IfadeSonuc s = { r, disc, 0, 0};
        return s;
    }
    const char *agg = cesit_struct_ir(g, cd);
    /* D-307: generic çeşit construction — beklenen (Secim<metin>) INLINE
     * aggregate ({i8, ptr}) verir → alloca/GEP per-instantiation; payload
     * tipleri agg_alan_ir ile inline'dan okunur (subst gereksiz). */
    int mono_cesit = 0;
    TipSubst *pl_subst = NULL;   /* D-308: nested-mono payload çözümü (params→args) */
    if (cd->veri.cesit.tip_param_sayi > 0 && g->beklenen_tip) {
        const char *mir = ast_tip_to_ir(g, g->beklenen_tip);
        if (mir && mir[0] == '{') { agg = mir; mono_cesit = 1; }
        /* D-308: payload'u BAŞKA mono yapı olan generic çeşit (Sec<T>{Var(Ic<T>)})
         * — iç construction'ın %Ic$ptr üretmesi için params→args subst kur. Bu
         * olmadan iç yapı_olustur %Ic base'ine düşüp pointer'ı i32'ye kırpardı
         * (sessiz miscompile — ölçüldü: metin_uzunluk çöp döndürüyordu). */
        if (mono_cesit && g->beklenen_tip->tip == DUGUM_TIP_KULLANICI) {
            Dugum **args = g->beklenen_tip->veri.tip_kullanici.tip_arg;
            int as = g->beklenen_tip->veri.tip_kullanici.tip_arg_sayi;
            int np = cd->veri.cesit.tip_param_sayi;
            int nn = np < as ? np : as;
            for (int i = 0; i < nn; i++) {
                const char *air = ast_tip_to_ir(g, args[i]);
                if (!air) air = "i32";
                TipSubst *ts = (TipSubst *)arena_ayir(g->arena, sizeof(TipSubst));
                ts->ad = cd->veri.cesit.tip_paramlar[i];
                ts->ad_uz = (int)strlen(cd->veri.cesit.tip_paramlar[i]);
                ts->ir = air; ts->sonraki = pl_subst; pl_subst = ts;
            }
        }
    }
    int ar = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", ar, agg);
    int gt = yeni_reg(g);
    fprintf(g->out, "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 0\n",
            gt, agg, ar);
    fprintf(g->out, "  store %s %d, ptr %%%d\n", disc, vi, gt);
    int pn = cesit_varyant_payload_n(cd, vi);
    int ofs = cesit_varyant_alan_ofset(cd, vi);
    for (int j = 0; j < pn && cagri && j < n; j++) {
        const char *pir;
        char pbuf[160];
        /* D-307: generic çeşit → payload tipini INLINE agg'den oku (agg_alan_ir);
         * base T ast_tip_to_ir'da çözülemez. Non-generic → eski yol. */
        if (mono_cesit && agg_alan_ir(agg, ofs + j, pbuf, sizeof(pbuf))) {
            pir = pbuf;
        } else {
            pir = ast_tip_to_ir(g,
                cd->veri.cesit.varyant_payload_tipleri[vi][j]);
        }
        if (!pir || strcmp(pir, "void") == 0) pir = "i8";
        /* D-308: payload mono yapı (%Ic$ptr) ise iç construction'a AST beklenen_tip
         * + subst ver → yapi_olustur mangled tipi üretir (yoksa %Ic base'e düşer). */
        const Dugum *pl_eski_bt = g->beklenen_tip;
        TipSubst *pl_eski_subst = g->substler;
        if (mono_cesit && pir[0] == '%') {
            g->beklenen_tip = cd->veri.cesit.varyant_payload_tipleri[vi][j];
            if (pl_subst) g->substler = pl_subst;
        }
        /* [D-572] Payload tipi `Dizi<T>` ise beklenen tip GECIRILMELI: yoksa
         * ciplak `[..]` literali DUGUM_DIZI_OLUSTUR'un stack `[N x T]` yoluna
         * duser, ama `esles` tarafi payload'i OPAK `ptr` olarak alip HEAP
         * erisimcisiyle (`kdl_dizi_al_tam`) okur -> yigin verisi KdlDizi
         * basligi sanilir. Olculdu: `dizi_boyut` 1/39 (dogrusu 2), `dizi_al`
         * SEGV — hicbir `guvensiz` blok yokken. Self-host heap-uniform oldugu
         * icin ZATEN dogruydu (parite ters yonde, D-442 sinifi).
         * DAR: yalniz dizi payload'i; diger payload konumlari degismedi. */
        else {
            const Dugum *pt = cd->veri.cesit.varyant_payload_tipleri[vi][j];
            if (pt && pt->tip == DUGUM_TIP_DIZI) g->beklenen_tip = pt;
        }
        IfadeSonuc pv = ifade_uret(g, cagri->veri.cagri.argumanlar[j], pir);
        g->beklenen_tip = pl_eski_bt;
        g->substler = pl_eski_subst;
        int pr = pv.reg;
        if (!tip_kesirli_mi(pir) && !tip_kesirli_mi(pv.tip) &&
            tip_genisligi(pir) > 0 && tip_genisligi(pv.tip) > 0) {
            pr = int_donustur(g, pv.reg, pv.tip, pir);
        }
        int gp = yeni_reg(g);
        fprintf(g->out,
                "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 %d\n",
                gp, agg, ar, ofs + j);
        fprintf(g->out, "  store %s %%%d, ptr %%%d\n", pir, pr, gp);
    }
    int lr = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", lr, agg, ar);
    IfadeSonuc s = { lr, agg, 0, 0};
    return s;
}

/* Varyant adından tag indeksi (bildirim sırası). -1 = bulunamadı. */
static int cesit_varyant_indeksi(const Dugum *c, const char *ad, int uz) {
    for (int i = 0; i < c->veri.cesit.varyant_sayi; i++) {
        if (c->veri.cesit.varyant_uzunluklar[i] == uz &&
            memcmp(c->veri.cesit.varyantlar[i], ad, (size_t)uz) == 0) {
            return i;
        }
    }
    return -1;
}

static const char *ast_tip_to_ir(LlvmGen *g, const Dugum *tip_d) {
    if (!tip_d) return NULL;
    if (tip_d->tip == DUGUM_TIP_BASIT) {
        const char *a = tip_d->veri.tip_basit.ad;
        int u = tip_d->veri.tip_basit.ad_uzunluk;
        /* Generic param substitusyon */
        const char *sub = subst_bul(g, a, u);
        if (sub) return sub;
        #define ESLES(s) (u == (int)(sizeof(s) - 1) && memcmp(a, s, sizeof(s) - 1) == 0)
        if (ESLES("tam8") || ESLES("dtam8")) return "i8";
        if (ESLES("tam16") || ESLES("dtam16")) return "i16";
        if (ESLES("tam32") || ESLES("dtam32")) return "i32";
        if (ESLES("tam64") || ESLES("dtam64")) return "i64";
        if (ESLES("kesirli32")) return "float";
        if (ESLES("kesirli64")) return "double";
        if (ESLES("mant" "\xc4\xb1" "ksal")) return "i1";
        if (ESLES("karakter")) return "i32";
        if (ESLES("metin")) return "ptr";
        if (ESLES("bo" "\xc5\x9f") || ESLES("bos")) return "void";
        #undef ESLES
        /* Taninmayan basit tip — kullanici yapisi olabilir mi? */
        YapiKayit *yk = yapi_bul(g, a, u);
        if (yk) {
            /* çeşit: payloadsuz → bare iN disc; payload → %Ad struct (aşağı). */
            if (yk->ast && yk->ast->tip == DUGUM_CESIT &&
                !cesit_payload_var(yk->ast)) {
                return cesit_disc_ir(yk->ast);
            }
            return yapi_ad_ir(g, yk->ad, yk->ad_uz);
        }
        return "i32";
    }
    if (tip_d->tip == DUGUM_TIP_KULLANICI && tip_d->veri.tip_kullanici.yol) {
        const Dugum *y = tip_d->veri.tip_kullanici.yol;
        /* Yapi adi: niteliksiz (Liste<T>) tanimlayici'dan, nitelikli
         * (modül::Tip — D dilim-1) YOL'un sag_ad'indan. Modül-içi yapilar
         * düz IR-ad uzayinda (type-erased %Liste, D-011) — sag_ad düz bul. */
        const char *yad = NULL;
        int yuz = 0;
        if (y->tip == DUGUM_TANIMLAYICI) {
            yad = y->veri.tanimlayici.metin;
            yuz = y->veri.tanimlayici.uzunluk;
        } else if (y->tip == DUGUM_YOL) {
            yad = y->veri.yol.sag_ad;
            yuz = y->veri.yol.sag_ad_uzunluk;
        }
        if (yad) {
            /* Yapi tipi mi? Kayitliysa "%Ad" doner (struct-by-value),
             * degilse "ptr" (trait vb. kullanici tipi). */
            YapiKayit *yk = yapi_bul(g, yad, yuz);
            if (yk) {
                if (yk->ast && yk->ast->tip == DUGUM_CESIT &&
                    !cesit_payload_var(yk->ast)) {
                    return cesit_disc_ir(yk->ast);
                }
                /* D-307: generic yapı/çeşit + tip argümanı → GERÇEK
                 * per-instantiation mono (%Kutu$ptr), "T→i32 tek-layout" yerine.
                 * tip_arg'lardan bir örnek kaydı üretilir + subst kurulur. */
                int psay = 0; char **prm = NULL;
                if (yk->ast && yk->ast->tip == DUGUM_YAPI) {
                    psay = yk->ast->veri.yapi.tip_param_sayi;
                    prm = yk->ast->veri.yapi.tip_paramlar;
                } else if (yk->ast && yk->ast->tip == DUGUM_CESIT) {
                    psay = yk->ast->veri.cesit.tip_param_sayi;
                    prm = yk->ast->veri.cesit.tip_paramlar;
                }
                if (psay > 0 && tip_d->veri.tip_kullanici.tip_arg_sayi > 0 &&
                    generic_layout_param_bagimli(yk->ast, prm, psay)) {
                    /* D-307: mono YALNIZ layout T'ye bağlıysa (Kutu<T> deger:T).
                     * Liste<T> gibi type-erased (T alanda geçmez) → base %Liste
                     * (mono-fonksiyon modeliyle uyumlu; aşağı düşer).
                     * YAPI → named %Kutu$X (field-adı→index gerek);
                     * ÇEŞİT → INLINE {i8, payloads} (positional; agg_alan_ir). */
                    if (yk->ast->tip == DUGUM_CESIT) {
                        return mono_cesit_inline_ir(g, yk->ast, prm, psay,
                            tip_d->veri.tip_kullanici.tip_arg,
                            tip_d->veri.tip_kullanici.tip_arg_sayi);
                    }
                    return mono_tip_kayit(g, yk->ast, yk->ad, yk->ad_uz,
                        prm, psay, tip_d->veri.tip_kullanici.tip_arg,
                        tip_d->veri.tip_kullanici.tip_arg_sayi);
                }
                return yapi_ad_ir(g, yk->ad, yk->ad_uz);
            }
            return "ptr";
        }
    }
    if (tip_d->tip == DUGUM_TIP_REFERANS || tip_d->tip == DUGUM_TIP_POINTER) {
        return "ptr";
    }
    if (tip_d->tip == DUGUM_TIP_DIZI) return "ptr";
    /* V2-F1 (fat-value closure ABI): işlev(...)→R = 2-word fat value
     * { ptr fn, ptr env }. env==null → bare fn; env!=null → closure. Önceki
     * `ptr` (bare fn-ptr) D-071'de closure ile çağrı-sınırında uyumsuzdu;
     * fat value + runtime env-null dispatch o tuzağı yapısal olarak eler. */
    if (tip_d->tip == DUGUM_TIP_ISLEV) return "{ ptr, ptr }";
    /* Katman 2 (Concurrency / DRF V1): görev<T> ve kanal<T> runtime'da OPAK
     * handle (ptr) — görev<T> = KdlGorev*, kanal<T> = KdlKanal*. T yalnız
     * tip-kontrolde yaşar (monomorfik temsil; runtime T bilgisi taşımaz).
     * Bu dal olmadan ikisi de fonksiyon sonundaki `return "i32"` fallback'ine
     * düşüyordu → handle 32 bite kırpılır (64-bit host'ta bozuk pointer). */
    if (tip_d->tip == DUGUM_TIP_GOREV || tip_d->tip == DUGUM_TIP_KANAL) {
        return "ptr";
    }
    /* Sabitsüre Spec V1: sabitsüre<T> runtime'da T (zero-overhead) */
    if (tip_d->tip == DUGUM_TIP_SABITSURE) {
        return ast_tip_to_ir(g, tip_d->veri.tip_sabitsure.ic_tip);
    }
    /* Tekkez de aynı şekilde — runtime overhead yok */
    if (tip_d->tip == DUGUM_TIP_TEKKEZ) {
        return ast_tip_to_ir(g, tip_d->veri.tip_tekkez.ic_tip);
    }
    /* Capability Spec V1: yetki<R> -> %kdl_yetki struct (16 byte)
     * Bu, monomorphic by-value temsil. R bilgisi sadece type-check'te;
     * runtime'da kaynak_tipi field (uint16) icinde.
     * struct: { i64, i16, i16, i8, [3 x i8] } */
    if (tip_d->tip == DUGUM_TIP_YETKI) {
        return "%kdl_yetki";
    }
    /* SIMD Spec V1: vektör<T, N> → <N x T> LLVM IR */
    if (tip_d->tip == DUGUM_TIP_VEKTOR) {
        const char *eleman_ir = ast_tip_to_ir(g, tip_d->veri.tip_vektor.eleman_tip);
        int lane = tip_d->veri.tip_vektor.lane_sayi;
        /* "<N x T>" stringini arena'da kur */
        int buf_sz = 32;
        char *buf = (char *)arena_ayir(g->arena, (size_t)buf_sz);
        if (buf) {
            int n = snprintf(buf, (size_t)buf_sz, "<%d x %s>", lane, eleman_ir);
            (void)n;
            return buf;
        }
        return "i32";
    }
    /* C2.5: sonuç<T,H> → {i8 tag, T, H} (tag: 0=tamam, 1=hata).
     *       seçimlik<T> → {i8 tag, T} (tag: 0=değer, 1=hiç).
     * Ayrık alanlar (union değil): by-value LLVM aggregate, struct ABI'siyle
     * aynı. void/boş payload → i8 dummy (LLVM struct alanı sized olmalı). */
    if (tip_d->tip == DUGUM_TIP_SONUC) {
        const char *t_ir = ast_tip_to_ir(g, tip_d->veri.tip_sonuc.deger_tip);
        const char *h_ir = ast_tip_to_ir(g, tip_d->veri.tip_sonuc.hata_tip);
        if (!t_ir || strcmp(t_ir, "void") == 0) t_ir = "i8";
        if (!h_ir || strcmp(h_ir, "void") == 0) h_ir = "i8";
        int sz = (int)strlen(t_ir) + (int)strlen(h_ir) + 16;
        char *buf = (char *)arena_ayir(g->arena, (size_t)sz);
        if (buf) {
            snprintf(buf, (size_t)sz, "{i8, %s, %s}", t_ir, h_ir);
            return buf;
        }
        return "i32";
    }
    if (tip_d->tip == DUGUM_TIP_SECIMLIK) {
        const char *t_ir = ast_tip_to_ir(g, tip_d->veri.tip_secimlik.ic_tip);
        if (!t_ir || strcmp(t_ir, "void") == 0) t_ir = "i8";
        int sz = (int)strlen(t_ir) + 12;
        char *buf = (char *)arena_ayir(g->arena, (size_t)sz);
        if (buf) {
            snprintf(buf, (size_t)sz, "{i8, %s}", t_ir);
            return buf;
        }
        return "i32";
    }
    return "i32";  /* default */
}

/* Yapi adi bul (sembol tablosunda yapi mi diye) */
static YapiKayit *yapi_bul(LlvmGen *g, const char *ad, int ad_uz) {
    for (YapiKayit *y = g->yapilar; y; y = y->sonraki) {
        if (y->ad_uz == ad_uz && memcmp(y->ad, ad, (size_t)ad_uz) == 0) {
            return y;
        }
    }
    return NULL;
}

/* Yapinin alaninin index ve tipini bul */
static int yapi_alan_indeksi(const YapiKayit *y, const char *ad, int ad_uz,
                             const Dugum **out_tip) {
    if (!y || !y->ast) return -1;
    if (y->ast->tip == DUGUM_CESIT) return -1;   /* cesidin alani yok (`--tip-atla`da cokuyordu) */
    for (int i = 0; i < y->ast->veri.yapi.alan_sayi; i++) {
        const Dugum *a = y->ast->veri.yapi.alanlar[i];
        if (a->veri.alan.ad_uzunluk == ad_uz &&
            memcmp(a->veri.alan.ad, ad, (size_t)ad_uz) == 0) {
            if (out_tip) *out_tip = a->veri.alan.tip;
            return i;
        }
    }
    return -1;
}

/* D-029 fix (2): dizi-builtin arg0 bir struct ALANI (s.ad, DUGUM_ERISIM) ise
 * alanin Dizi<T> eleman IR tipini ("ptr"/"i64"/"i32") doner — yoksa NULL.
 * dizi_eleman_beklenen yalniz TANIMLAYICI arg0 (duz degisken) icin set ediliyordu;
 * struct-alan tutan dizi (s.ad: Dizi<metin>) icin eleman tipi cikarsanmiyor ->
 * dizi_al kdl_dizi_al_tam (i32) route edip metin ptr'ini i32 okuyor -> SEGFAULT. */
/* Yukarıdakinin AST-temelli kardeşi: alan Dizi<T> ise T'nin AST tip düğümünü
 * döner (iç-içe Dizi<Dizi<T>> alanlarda iç dizi AST'sini recursive çözmek için).
 * dizi_alan_eleman_ir bunu ast_tip_to_ir'den geçirir. */
static IslevKayit *islev_bul(LlvmGen *g, const char *ad, int ad_uz);
static IslevKayit *cagri_hedef_kaydi(LlvmGen *g, const Dugum *h);
static const Dugum *heap_dizi_eleman_ast(LlvmGen *g, const Dugum *nesne);   /* ileri */
static YapiKayit *ifade_yapi_kaydi(LlvmGen *g, const Dugum *nesne, int derinlik);

/* [D-830] C-OOB: `a.b.c` gibi İÇ İÇE erişimde nesnenin yapı tipi. Önceden yalnız
 * TANIMLAYICI/CAGRI nesnesi çözülüyordu → `kk.kutu.ic` eleman tipi NULL → erişimci
 * BEKLENEN tipten seçiliyordu (`olarak tam64` → `_tam64`: 4 baytlık elemandan 8 bayt okuma,
 * sessiz yanlış) ve `kk.kutu.ic[0]` HEAP başlığını yığın dizisi sanıp ham GEP ile okuyordu
 * (sınır kontrolü YOK). ERISIM: üst yapının alan tipinden; INDEKS: Dizi<yapı> elemanından. */
static YapiKayit *ifade_yapi_kaydi(LlvmGen *g, const Dugum *nesne, int derinlik) {
    if (!nesne || derinlik > 32) return NULL;
    const Dugum *td = NULL;
    if (nesne->tip == DUGUM_ERISIM) {
        YapiKayit *ust = ifade_yapi_kaydi(g, nesne->veri.erisim.nesne, derinlik + 1);
        if (!ust || !ust->ast || ust->ast->tip != DUGUM_YAPI) return NULL;
        if (yapi_alan_indeksi(ust, nesne->veri.erisim.alan,
                              nesne->veri.erisim.alan_uzunluk, &td) < 0) return NULL;
    } else if (nesne->tip == DUGUM_INDEKS) {
        td = heap_dizi_eleman_ast(g, nesne->veri.indeks.nesne);
    } else if (nesne->tip == DUGUM_TANIMLAYICI) {
        LlvmIsim *vi = isim_bul(g, nesne->veri.tanimlayici.metin,
                                nesne->veri.tanimlayici.uzunluk);
        if (vi && vi->llvm_tip && vi->llvm_tip[0] == '%') return yapi_bul_ir(g, vi->llvm_tip);
        if (vi && vi->ref_yapi_ir) return yapi_bul_ir(g, vi->ref_yapi_ir);
        return NULL;
    } else if (nesne->tip == DUGUM_CAGRI && nesne->veri.cagri.hedef
               && nesne->veri.cagri.hedef->tip == DUGUM_TANIMLAYICI) {
        IslevKayit *ik = cagri_hedef_kaydi(g, nesne->veri.cagri.hedef);
        if (ik && !ik->generic_mi && ik->donus_tip && ik->donus_tip[0] == '%')
            return yapi_bul_ir(g, ik->donus_tip);
        return NULL;
    }
    if (!td) return NULL;
    const char *ir = ast_tip_to_ir(g, td);
    return (ir && ir[0] == '%') ? yapi_bul_ir(g, ir) : NULL;
}

static const Dugum *dizi_alan_eleman_ast(LlvmGen *g, const Dugum *erisim) {
    if (!erisim || erisim->tip != DUGUM_ERISIM) return NULL;
    const Dugum *nesne = erisim->veri.erisim.nesne;
    YapiKayit *yk = NULL;
    if (nesne && (nesne->tip == DUGUM_ERISIM || nesne->tip == DUGUM_INDEKS)) {
        yk = ifade_yapi_kaydi(g, nesne, 0);   /* [D-830] */
    } else if (nesne && nesne->tip == DUGUM_TANIMLAYICI) {
        LlvmIsim *vi = isim_bul(g, nesne->veri.tanimlayici.metin,
                                nesne->veri.tanimlayici.uzunluk);
        if (vi) {
            if (vi->llvm_tip && vi->llvm_tip[0] == '%')
                yk = yapi_bul_ir(g, vi->llvm_tip);
            else if (vi->ref_yapi_ir)
                yk = yapi_bul_ir(g, vi->ref_yapi_ir);
        }
    } else if (nesne && nesne->tip == DUGUM_CAGRI && nesne->veri.cagri.hedef
               && nesne->veri.cagri.hedef->tip == DUGUM_TANIMLAYICI) {
        /* [D-749] `f().alan`: generic OLMAYAN kullanici islevinin donus yapisi. */
        IslevKayit *ik = cagri_hedef_kaydi(g, nesne->veri.cagri.hedef);
        if (ik && !ik->generic_mi && ik->donus_tip && ik->donus_tip[0] == '%')
            yk = yapi_bul_ir(g, ik->donus_tip);
    }
    if (!yk) return NULL;
    const Dugum *alan_tip = NULL;
    int idx = yapi_alan_indeksi(yk, erisim->veri.erisim.alan,
                                erisim->veri.erisim.alan_uzunluk, &alan_tip);
    if (idx < 0 || !alan_tip || alan_tip->tip != DUGUM_TIP_DIZI) return NULL;
    return alan_tip->veri.tip_dizi.eleman_tip;
}
static const char *dizi_alan_eleman_ir(LlvmGen *g, const Dugum *erisim) {
    const Dugum *elem = dizi_alan_eleman_ast(g, erisim);
    return elem ? ast_tip_to_ir(g, elem) : NULL;
}

/* [D-092] Verilen eleman AST'sini saran sentetik DUGUM_TIP_DIZI üret. ATAMA
 * (`xs = [..]` / `k.xs = [..]`) yolunda beklenen_tip kanalına konur; böylece
 * DUGUM_DIZI_OLUSTUR (DIZI_OLUSTUR heap-path, ~2132) dizi-literalini HEAP
 * KdlDizi* olarak üretir — değişken-init (`değişken xs: Dizi<T> = [..]`) ile
 * AYNI yol. Aksi halde stack [N x T] pointer'ı Dizi<T> (KdlDizi*) slot'una
 * store edilir; sonraki dizi_ekle/dizi_boyut KdlDizi* beklerken stack-array
 * görür → SEGFAULT (accept-but-crash; D-070 ailesinin ATAMA analoğu, D-075
 * 🔴 KEŞİF notunda belgelenmişti).
 *
 * Heap-path Dizi düğümünden YALNIZ `tip` + `veri.tip_dizi.eleman_tip` okur;
 * arena_ayir_sifir gerisini sıfırlar. eleman_ast NULL ise NULL döner. */
static const Dugum *dizi_tip_sar(LlvmGen *g, const Dugum *eleman_ast) {
    if (!eleman_ast) return NULL;
    Dugum *d = (Dugum *)arena_ayir_sifir(g->arena, sizeof(Dugum));
    if (!d) return NULL;
    d->tip = DUGUM_TIP_DIZI;
    d->veri.tip_dizi.eleman_tip = (Dugum *)eleman_ast;
    return d;
}

/* D-085: heap KdlDizi eleman okuma/yazma intrinsic'i — eleman IR tipine göre
 * (i64/ptr ayrı; i8/i16/i32 → tam varyantı, i32 genişlikte taşınır). dizi_al/
 * dizi_yaz built-in'leri ile `[]` lowering'i AYNI seçimi paylaşsın diye ortak. */
static const char *kdl_al_fn(const char *et) {
    /* [D-451] kesirli eleman: bit-desen TASIYICI tamsayida saklanir
     * (double->i64, float->i32). Runtime bayt genisligi zaten dogru
     * (kdl_dizi_olustur eleman_byte), yalniz ERISIMCI SONEKI yanlisti. */
    if (et && strcmp(et, "double") == 0) return "kdl_dizi_al_tam64";
    if (et && strcmp(et, "float") == 0) return "kdl_dizi_al_tam";
    if (et && strcmp(et, "i64") == 0) return "kdl_dizi_al_tam64";
    if (et && strcmp(et, "ptr") == 0) return "kdl_dizi_al_ptr";
    return "kdl_dizi_al_tam";
}
static const char *kdl_yaz_fn(const char *et) {
    if (et && strcmp(et, "double") == 0) return "kdl_dizi_yaz_tam64";   /* [D-451] */
    if (et && strcmp(et, "float") == 0) return "kdl_dizi_yaz_tam";      /* [D-451] */
    if (et && strcmp(et, "i64") == 0) return "kdl_dizi_yaz_tam64";
    if (et && strcmp(et, "ptr") == 0) return "kdl_dizi_yaz_ptr";
    return "kdl_dizi_yaz_tam";
}
/* kdl_dizi_al_tam i32 döner; i8/i16 eleman da i32 olarak taşınır (sonra
 * int_donustur daraltır). i64/ptr kendi genişliğinde. */
static int int_donustur_im(LlvmGen *g, int src_reg, const char *src_tip,
                           const char *dst_tip, int isaretsiz);   /* [D-708] ileri bildirim */
/* [D-708] Dar tamsayi eleman (i8/i16) mi? Calisma zamani bunlari i32 yuvada
 * tasir; yazarken eleman ISARETINE gore genisletilmeli, okurken daraltilmali. */
static int dizi_dar_mi(const char *et) {
    return et && (strcmp(et, "i8") == 0 || strcmp(et, "i16") == 0);
}
/* [D-708] Degeri once eleman tipine, sonra i32 yuvaya getir: isaretsiz
 * (dtamN) eleman zext, isaretli eleman sext. Donus: i32 register. */
static int dizi_dar_yaz(LlvmGen *g, int reg, const char *src_tip,
                        const char *et, int isaretsiz) {
    int r = int_donustur_im(g, reg, src_tip, et, isaretsiz);
    return int_donustur_im(g, r, et, "i32", isaretsiz);
}
/* [D-708] i32 yuvadan oku (`call i32`), eleman genisligine daralt (trunc).
 * Eskiden bazi yollar `call i8 @kdl_dizi_al_tam` yayiyordu: declare i32 ile
 * uyusmaz, LLVM sessizce kabul eder (D-295) — yalniz ABI tesadufuyle calisir. */
static int dizi_dar_oku(LlvmGen *g, const char *fn, int dizi_reg,
                        int idx_reg, const char *et) {
    int raw = yeni_reg(g);
    fprintf(g->out, "  %%%d = call i32 @%s(ptr %%%d, i32 %%%d)\n",
            raw, fn, dizi_reg, idx_reg);
    return int_donustur(g, raw, "i32", et);
}
static const char *kdl_al_donus_ir(const char *et) {
    if (et && (strcmp(et, "i64") == 0 || strcmp(et, "ptr") == 0)) return et;
    return "i32";
}

/* D-087: eleman IR'i by-value YAPI mı (%Yapi)? Skaler/ptr → 0. */
/* D-334: by-value (memcpy'lenen) eleman mi?
 * `%Yapi` (nominal struct) VE `{ ptr, ptr }` (KAPANIS fat value) — ikisi de
 * 1 makine-kelimesine SIGMAZ, runtime'in `kdl_dizi_*_yapi` (eleman_byte +
 * memcpy) yolundan gitmelidir. Fat value'yu skaler sanmak, 16 baytlik
 * agregati `kdl_dizi_ekle_tam(i32)` imzasina gecirirdi (olculdu: LLVM bunu
 * SESSIZCE kabul ediyordu → bozuk dizi). */
/* [D-451] Kesirli dizi elemani icin TASIYICI tamsayi tipi; kesirli degilse NULL.
 *
 * Runtime'in dizi API'si tamsayi/isaretci tasir (kdl_dizi_*_tam / _tam64 / _ptr).
 * `Dizi<kesirli64>` icin eleman BAYT GENISLIGI zaten dogruydu (kdl_dizi_olustur
 * eleman_byte = 8) — yanlis olan yalnizca ERISIMCI SONEGIYDI: `double` deger
 * `_tam` (i32) imzasina geciriliyordu. Bellek guvenligi sorunu YOKTU (genislik
 * dogru), yalnizca degerler bozuluyordu; su anda ise LLVM-RED (olculdu).
 *
 * Cozum RUNTIME DEGISIKLIGI GEREKTIRMEZ: `_tam64` 8 bayti int64 olarak
 * tasir, yani BITLER korunur. Derleyici yaz yolunda `bitcast double -> i64`,
 * oku yolunda `bitcast i64 -> double` yapar. kesirli32 icin ayni sey i32 ile. */
/* [D-1013] Tamsayi ya da vektor tipinde ayni sabit: `7` · `<i32 7, i32 7, ...>`. */
static void tip_sabiti_yaz(LlvmGen *g, const char *tip, int v) {
    if (tip[0] != '<') { fprintf(g->out, "%d", v); return; }
    int lane = atoi(tip + 1);
    const char *el = strstr(tip, " x ");
    int el_uz = el ? (int)strcspn(el + 3, ">") : 0;
    fputs("<", g->out);
    for (int i = 0; i < lane; i++)
        fprintf(g->out, "%s%.*s %d", i ? ", " : "", el_uz, el ? el + 3 : "", v);
    fputs(">", g->out);
}
static const char *dizi_kesirli_tasiyici(const char *et) {
    if (!et) return NULL;
    if (strcmp(et, "double") == 0) return "i64";
    if (strcmp(et, "float") == 0) return "i32";
    return NULL;
}

/* [D-451] `%r = bitcast <src> %<reg> to <dst>` yay; yeni reg dondur. */
static int dizi_bitcast_emit(LlvmGen *g, int reg,
                             const char *src, const char *dst) {
    int r = yeni_reg(g);
    fprintf(g->out, "  %%%d = bitcast %s %%%d to %s\n", r, src, reg, dst);
    return r;
}

static int dizi_eleman_struct_mi(const char *et) {
    if (!et) return 0;
    if (et[0] == '%') return 1;
    /* F002: secimlik/sonuc da satirici agregattir (self-host aynasi). */
    return et[0] == '{';
}

/* [D-774] E4k-B — kullanıcı çağrısının ρ argümanı. Çağrılan DÖNÜŞ-SAF ise
 * (escape.c: bölgeye ayırdığını yalnız dönüşle verir) ve (a) sonucu
 * hapsedilmiş bir Dizi<skaler> bağlamasıdır (ÇAĞRI düğümü kesin_yerel) ya da
 * (b) dönüşü yok/skalerdir (dışarı işaretçi çıkamaz), çağıranın ρ_yerel'i
 * verilir: tahsisler çağıranın her `ret`inden önce topluca serbest. Aksi hâlde
 * eski davranış (ρ_caller). Kanıt yoksa DAİMA eski yol. */
static const char *cagri_rho_sec(LlvmGen *g, const Dugum *d) {
    if (!g->rho_yerel || !g->aktif_escape || !d || d->tip != DUGUM_CAGRI) return g->rho_ref;
    if (escape_kesin_yerel(g->aktif_escape, d)) {
        if (g->rho_tur && escape_tur_yerel(g->aktif_escape, d)) return g->rho_tur;   /* [D-775] */
        return g->rho_yerel;
    }
    const Dugum *h = d->veri.cagri.hedef;
    if (h && h->tip == DUGUM_TANIMLAYICI
        && escape_cagri_skaler_saf(h->veri.tanimlayici.metin, h->veri.tanimlayici.uzunluk))
        return g->rho_yerel;   /* [D-775] skaler dönüş: işlev düzeyi (tur bölgesi açtırmaz) */
    return g->rho_ref;
}

/* F4.2b YÖNLENDİRME (SOUND, principle 1+3): dizi-tahsis-düğümü `dizi_d` için ρ seç.
 * ρ_yerel'e (serbest edilecek) SADECE: escape analizinde AÇIKÇA KAYITLI
 * (escape_kayitli_mi) VE BOLGE_YEREL (kaçmaz) VE skaler-eleman dizisi gider.
 * Kayıtsız/belirsiz/CAGIRAN/struct-eleman → g->rho_ref (ρ_caller, serbest EDİLMEZ).
 * principle 1: bolge_belirle'nin default-YEREL'ine GÜVENME — kayıt zorunlu.
 * Hem doğrudan dizi-literali (ifade) hem `değişken xs = [...]` yolu bunu kullanır. */
static const char *bolge_yerel_yonlendir(LlvmGen *g, const Dugum *dizi_d,
                                          const char *elem_ir) {
    /* F4.2b SOUND free-routing — İKİ koşul (her ikisi de POZİTİF + inşa-gereği sound):
     * (1) SKALER-ELEMAN dizisi: elem ne struct (%Y) ne ptr. Skaler eleman → dizi_al
     *     KOPYA döndürür (iç-ptr kaçışı YOK). Dizi<Dizi<T>>/Dizi<metin>/Dizi<yapı>
     *     → ptr/struct eleman → iç heap-ref dizi_al ile kaçabilir → ρ_caller.
     * (2) KESİN-YEREL kanıtı: escape_kesin_yerel (confined değişken — tüm kullanımları
     *     yerinde okuma/yazma + retain-etmeyen dizi-builtin). Escape DFA'nın "kaçış
     *     bulamadım"ına GÜVENMEZ; POZİTİF yerellik kanıtı arar (alias/yeniden-atama/
     *     loop-carried/closure/nested hepsi confined-DENY → ρ_caller; escape hunt 18
     *     UAF bu koşulla kapanır). */
    if (g->aktif_escape && g->rho_yerel
        && !dizi_eleman_struct_mi(elem_ir)
        && strcmp(elem_ir, "ptr") != 0
        && escape_kesin_yerel(g->aktif_escape, dizi_d)) {
        /* [D-775] E4k-C: döngü gövdesinde bildirilmiş hapsedilmiş bağlama -> tur bölgesi
         * (self-host F4.3 rho_iter aynası; her turda serbest -> sonsuz döngüde sınırlı bellek). */
        if (g->rho_tur && escape_tur_yerel(g->aktif_escape, dizi_d)) return g->rho_tur;
        return g->rho_yerel;
    }
    return g->rho_ref;
}
/* kdl_dizi_olustur(eleman_byte) operandını yaz: skaler/ptr → derleme-zamanı
 * sabit; struct → LLVM `sizeof(%Yapi)` const-expr (padding/alignment LLVM
 * layout'uyla birebir; C tarafında elle hesaplama miscompile riski taşırdı). */
static void kdl_eleman_byte_yaz(FILE *out, const char *et) {
    if (dizi_eleman_struct_mi(et)) {
        fprintf(out,
            "ptrtoint (ptr getelementptr (%s, ptr null, i32 1) to i32)", et);
        return;
    }
    /* [D-778] DAR ELEMAN: i8 -> 1, i16 -> 2 baytlik yuva. Skaler erisimciler
     * (`kdl_dizi_*_tam`, host + kem_heap.kem) artik eleman_byte'a DUYARLI: yazma,
     * okuma ve buyume ayni genislikle yapilir. (D-776: bu yardimci 1/2 yazarken
     * erisimciler 4 baytlik yuva yaziyordu -> kapasite_ayarla ile TASMA; o gun
     * genislik 4'e hizalanmisti, simdi erisimciler genislige hizalandi.)
     * `dizi_olustur(N)` yolu ve self-host `dizi_eleman_byte` ayni kurali izler. */
    int eb = 4;
    if (et && strcmp(et, "i8") == 0) eb = 1;
    else if (et && strcmp(et, "i16") == 0) eb = 2;
    else if (et && (strcmp(et, "i64") == 0 || strcmp(et, "double") == 0 ||
                    strcmp(et, "ptr") == 0)) eb = 8;
    fprintf(out, "%d", eb);
}
/* D-087 struct-eleman dizi emit yardımcıları (ekle/al/yaz) — by-value yapı
 * memcpy ile taşınır (kdl_dizi_*_yapi). */
static void dizi_struct_ekle_emit(LlvmGen *g, int desc_reg, int val_reg,
                                  const char *et) {
    int tmp = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", tmp, et);
    fprintf(g->out, "  store %s %%%d, ptr %%%d\n", et, val_reg, tmp);
    fprintf(g->out,
        "  call void @kdl_dizi_ekle_yapi(ptr %s, ptr %%%d, ptr %%%d)\n",
        g->rho_ref, desc_reg, tmp);   /* V2-F4.2a: ρ */
}
static IfadeSonuc dizi_struct_al_emit(LlvmGen *g, int desc_reg, int idx_i32,
                                      const char *et) {
    int dst = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", dst, et);
    fprintf(g->out,
        "  call void @kdl_dizi_al_yapi(ptr %%%d, i32 %%%d, ptr %%%d)\n",
        desc_reg, idx_i32, dst);
    int rr = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", rr, et, dst);
    IfadeSonuc s = { rr, et, 0, 0};
    return s;
}
static void dizi_struct_yaz_emit(LlvmGen *g, int desc_reg, int idx_i32,
                                 int val_reg, const char *et) {
    int tmp = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", tmp, et);
    fprintf(g->out, "  store %s %%%d, ptr %%%d\n", et, val_reg, tmp);
    fprintf(g->out,
        "  call void @kdl_dizi_yaz_yapi(ptr %%%d, i32 %%%d, ptr %%%d)\n",
        desc_reg, idx_i32, tmp);
}

/* [F-dizi-arg] DUGUM_DIZI_OLUSTUR literalini HEAP KdlDizi* olarak emit eder
 * (kdl_dizi_olustur + kdl_dizi_ekle_*). DUGUM_DIZI_OLUSTUR'un D-044 heap-yolu
 * ile BİREBİR aynı IR'i üretir; tek fark bağlamın g->beklenen_tip yerine
 * parametreyle gelmesi → çıplak `[..]` literali doğrudan bir dizi_* built-in'e
 * (dizi_al/dizi_ekle/...) argüman olarak geçince de heap yoluna girebilir.
 * Aksi halde literal stack [N x T] alloca olur, runtime onu KdlDizi*
 * descriptor sanıp stack çöpünü `boyut`/`veri` olarak okur → ASan misaligned /
 * access-violation (repro: dizi_al([5,6,7],1), dizi_ekle(dis,[40,50,60])).
 *
 * elem_d  : eleman AST tipi (iç-içe Dizi<Dizi<T>> / yapıcı elemanları için
 *           recursive bağlam; NULL → skaler eleman).
 * elem_ir : eleman IR tipi. NULL ise elem_d'den (ast_tip_to_ir) hesaplanır;
 *           o da yoksa "i32" (literal varsayılan tamsayı genişliği). */
static IfadeSonuc dizi_literal_heap_emit(LlvmGen *g, const Dugum *d,
                                          const char *elem_ir,
                                          const Dugum *elem_d) {
    if (!elem_ir && elem_d) elem_ir = ast_tip_to_ir(g, elem_d);
    if (!elem_ir) elem_ir = "i32";
    int hn = d->veri.dizi_olustur.sayi;
    /* [KONSOLIDASYON F4.2b × doc17] Heap-zorlanan literalin ρ'sunu da yönlendir:
     * kesin-yerel (confined) → ρ_yerel (ret'te serbest), değilse → ρ_caller. Çıplak
     * dizi_* arg literali / temp kayıtsız → escape_kesin_yerel=0 → ρ_caller (serbest
     * EDİLMEZ) = güvenli. değişken-bağlı confined literal ρ_yerel'e gider. */
    const char *dizi_rho = bolge_yerel_yonlendir(g, d, elem_ir);
    int kdl_reg = yeni_reg(g);
    fprintf(g->out, "  %%%d = call ptr @kdl_dizi_olustur(ptr %s, i32 ",
            kdl_reg, dizi_rho);   /* F4.2b: yönlendirilmiş ρ */
    kdl_eleman_byte_yaz(g->out, elem_ir);
    fputs(")\n", g->out);
    const Dugum *eski_bt = g->beklenen_tip;
    g->beklenen_tip = elem_d;  /* iç içe dizi/yapıcı elemanları için */
    for (int i = 0; i < hn; i++) {
        IfadeSonuc v = ifade_uret(g, d->veri.dizi_olustur.elemanlar[i], elem_ir);
        if (dizi_eleman_struct_mi(elem_ir)) {
            dizi_struct_ekle_emit(g, kdl_reg, v.reg, elem_ir);
            continue;
        }
        /* [D-451] kesirli eleman → tasiyici tamsayiya bitcast; erisimci
         * sonegi tasiyiciya gore. `[1.5, 2.5]` literal dizisi de bu yoldan. */
        const char *kt_lit = dizi_kesirli_tasiyici(elem_ir);
        const char *ekle_tip = elem_ir;
        int vr;
        const char *fn;
        if (kt_lit) {
            vr = dizi_bitcast_emit(g, v.reg, elem_ir, kt_lit);
            ekle_tip = kt_lit;
            fn = (strcmp(kt_lit, "i64") == 0)
                 ? "kdl_dizi_ekle_tam64" : "kdl_dizi_ekle_tam";
        /* [D-708] dar eleman: tasiyici i32'ye genislet, ekle_tam cagir. */
        } else if (dizi_dar_mi(elem_ir)) {
            vr = dizi_dar_yaz(g, v.reg, v.tip, elem_ir, ast_tip_isaretsiz_mi(elem_d));
            ekle_tip = "i32";
            fn = "kdl_dizi_ekle_tam";
        } else {
            vr = int_donustur(g, v.reg, v.tip, elem_ir);
            fn = "kdl_dizi_ekle_tam";
            if (strcmp(elem_ir, "i64") == 0) fn = "kdl_dizi_ekle_tam64";
            else if (strcmp(elem_ir, "ptr") == 0) fn = "kdl_dizi_ekle_ptr";
        }
        fprintf(g->out, "  call void @%s(ptr %s, ptr %%%d, %s %%%d)\n",
                fn, dizi_rho, kdl_reg, ekle_tip, vr);   /* F4.2b: aynı ρ */
    }
    g->beklenen_tip = eski_bt;
    IfadeSonuc s = { kdl_reg, "ptr", 0, 0};
    return s;
}

/* Tip kategorisi: ayni tipler arasinda dogrudan donusum yok.
 * Sadece basit darlatma/genisletme yardimcisi: src->dst int donusumleri. */
static int tip_genisligi(const char *ir) {
    if (!ir) return 0;
    if (strcmp(ir, "i1") == 0) return 1;
    if (strcmp(ir, "i8") == 0) return 8;
    if (strcmp(ir, "i16") == 0) return 16;
    if (strcmp(ir, "i32") == 0) return 32;
    if (strcmp(ir, "i64") == 0) return 64;
    return 0;
}

/* src tipindeki reg'i dst tipine cevir. Sadece int donusumleri.
 * Ayni tip -> reg ayni doner. */
static int int_donustur_im(LlvmGen *g, int src_reg, const char *src_tip,
                           const char *dst_tip, int isaretsiz) {
    if (!src_tip || !dst_tip || strcmp(src_tip, dst_tip) == 0) return src_reg;
    /* SIMD Spec V1: vektör tipler arasında otomatik conversion yok (tip
     * kontrolü zaten engelliyor); src değişmeden döner. */
    if (src_tip[0] == '<' || dst_tip[0] == '<') return src_reg;
    int src_w = tip_genisligi(src_tip);
    int dst_w = tip_genisligi(dst_tip);
    if (src_w == 0 || dst_w == 0) return src_reg;
    int r = yeni_reg(g);
    if (src_w < dst_w) {
        /* Matris-A fix / D-005: i1 HER ZAMAN zext (dogru=1; sext -1
         * yapardi — '41 + (b olarak tam32)' 40 donuyordu). dtamN
         * (isaretsiz) genisletme de zext (200 -> 200, -56 degil). */
        if (strcmp(src_tip, "i1") == 0 || isaretsiz) {
            fprintf(g->out, "  %%%d = zext %s %%%d to %s\n",
                    r, src_tip, src_reg, dst_tip);
        } else {
            fprintf(g->out, "  %%%d = sext %s %%%d to %s\n",
                    r, src_tip, src_reg, dst_tip);
        }
    } else {
        /* Daralt */
        fprintf(g->out, "  %%%d = trunc %s %%%d to %s\n",
                r, src_tip, src_reg, dst_tip);
    }
    return r;
}

static int int_donustur(LlvmGen *g, int src_reg, const char *src_tip,
                        const char *dst_tip) {
    return int_donustur_im(g, src_reg, src_tip, dst_tip, 0);
}

/* D-005: AST tip dugumu isaretsiz tamsayi (dtamN) mi? */
/* [D-449] AST tip dugumu KEMGU `metin` mi? `sabitsüre<metin>` gibi seffaf
 * sarmalayicilar acilir (D-446 ile ayni gerekce: sarmalayici runtime'da T'dir).
 * `&metin` ve `Dizi<metin>` KASITLI olarak metin DEGIL — `==` yalnizca DOGRUDAN
 * metin degerlerinde icerik karsilastirmasina doner; referans/dizi kimlik
 * semantigini degistirmek ayri bir karardir. */
/* [D-459] Yerlesik cagri sonucu GERCEK bir dizgi mi?
 *
 * NEDEN KURATE LISTE, "donus tipi metin mi" DEGIL: tip tablosunda `metin`
 * donen 21 yerlesik var ama hepsi DIZGI DEGIL --
 *   · `bellek_al` / `bellek_kopyala` -> HAM BELLEK
 *   · `dosya_ac` / `kilit_olustur` / `semafor_olustur` / `bariyer_olustur`
 *     -> OPAK HANDLE
 * Bunlari icerik karsilastirmasina sokmak YANLIS olurdu (`bellek_al(8) ==
 * bellek_al(8)` isaretci esitligi sormalidir; olculdu: iki derleyici de
 * dogru davraniyordu, bu liste o dogrulugu KORUR).
 *
 * ⚠ Bu listenin AYNISI `selfhost/codegen.kem`deki `ifade_metin`in CAGRI
 * dalindadir. Ikisi ayrisirsa `codegen_diff` sessizce kayar (D-407: ayni
 * soruyu iki yerde ayri yanitlayan kod er ya da gec ayrisir) -- birini
 * degistirirken digerini de degistir. */
static int builtin_metin_donus_mu(const char *ad, int uz) {
    static const char *liste[] = {
        "metin_birlestir", "metin_kes", "metin_kirp", "metin_yer_degistir",
        "metin_baytlardan",   /* [H0] */
        "metin_kucuk", "metin_buyuk",
        "metin_kucuk_tr", "metin_buyuk_tr",
        "metin_kucuk_ascii", "metin_buyuk_ascii",
        "dosya_oku", "dosya_gecersiz", "arg_al", "ondalik_bicimle",
        "kesirli_metin",   /* D-457 */
        "kod_metin",       /* D-458 */
        "tam_metin",       /* D-459 */
        "dosya_dizin_listele"   /* D-804: gercek dizgi (ya da NULL) */
    };
    size_t i;
    if (!ad || uz <= 0) return 0;
    for (i = 0; i < sizeof(liste) / sizeof(liste[0]); i++) {
        if ((int)strlen(liste[i]) == uz && memcmp(liste[i], ad, (size_t)uz) == 0)
            return 1;
    }
    return 0;
}

static int ast_tip_metin_mi(const Dugum *tip_d) {
    while (tip_d && tip_d->tip == DUGUM_TIP_SABITSURE) {
        tip_d = tip_d->veri.tip_sabitsure.ic_tip;
    }
    if (!tip_d || tip_d->tip != DUGUM_TIP_BASIT) return 0;
    return tip_d->veri.tip_basit.ad_uzunluk == 5 &&
           memcmp(tip_d->veri.tip_basit.ad, "metin", 5) == 0;
}

/* [D-449] Bir tip dugumu `metin` mi — GENERIC PARAM ise aktif substitusyondan.
 * `Dizi<T>` elemani T=metin instantiation'inda metin sayilmali. */
static int tip_metin_mi_subst(LlvmGen *g, const Dugum *tip_d) {
    if (ast_tip_metin_mi(tip_d)) return 1;
    if (!tip_d || tip_d->tip != DUGUM_TIP_BASIT) return 0;
    const char *a = tip_d->veri.tip_basit.ad;
    int u = tip_d->veri.tip_basit.ad_uzunluk;
    for (TipSubst *ss = g->substler; ss; ss = ss->sonraki) {
        if (ss->ad_uz == u && memcmp(ss->ad, a, (size_t)u) == 0) {
            return ss->metin_mi;
        }
    }
    return 0;
}

static int ast_tip_isaretsiz_mi(const Dugum *tip_d) {
    /* [D-446] `sabitsüre<T>` runtime'da T'dir (zero-overhead) — IMZASIZLIK da
     * T'den gelir. `ast_tip_to_ir` bu sarmalayiciyi ZATEN aciyordu (yukarida),
     * bu yuklem ACMIYORDU: `sabitsüre<dtam32>` DUGUM_TIP_BASIT olmadigi icin
     * hemen 0 donuyor, yani IMZALI sayiliyordu. Sonuc: `>>` `lshr` yerine
     * `ashr` yayiliyordu ve stdlib/kripto TAMAMEN `sabitsüre<dtamN>` uzerine
     * kurulu oldugu icin SHA-256/ChaCha20 rotasyonlari yuksek bit set olan
     * girdilerde SESSIZCE YANLIS sonuc veriyordu (bilinen-cevap kapisi
     * olculdu: ChaCha20 QR ve SHA-256("abc") ikisi de KIRMIZI).
     * Olcum (C oracle): dtam32 param -> lshr, sabitsüre<dtam32> param -> ashr;
     * yerel degiskende de ayni. Yani kusur TAM OLARAK bu sarmalayicidaydi. */
    while (tip_d && tip_d->tip == DUGUM_TIP_SABITSURE) {
        tip_d = tip_d->veri.tip_sabitsure.ic_tip;
    }
    if (!tip_d || tip_d->tip != DUGUM_TIP_BASIT) return 0;
    return tip_d->veri.tip_basit.ad_uzunluk >= 4 &&
           memcmp(tip_d->veri.tip_basit.ad, "dtam", 4) == 0;
}

/* === Pre-pass: metin literallerini topla === */

static int dugum_metin_eslesir(const Dugum *a, const Dugum *b) {
    if (a == b) return 1;
    if (a->veri.metin_lit.uzunluk != b->veri.metin_lit.uzunluk) return 0;
    if (a->veri.metin_lit.uzunluk == 0) return 1;   /* bos dizge: isaretci NULL olabilir */
    return memcmp(a->veri.metin_lit.metin, b->veri.metin_lit.metin,
                  (size_t)a->veri.metin_lit.uzunluk) == 0;
}

static StrKayit *str_bul(LlvmGen *g, const Dugum *d) {
    for (StrKayit *s = g->strler; s; s = s->sonraki) {
        if (dugum_metin_eslesir(s->d, d)) return s;
    }
    return NULL;
}

static int str_kayit_et(LlvmGen *g, const Dugum *d) {
    StrKayit *e = str_bul(g, d);
    if (e) return e->id;
    StrKayit *yeni = (StrKayit *)arena_ayir_sifir(g->arena, sizeof(StrKayit));
    if (!yeni) return -1;
    yeni->d = d;
    yeni->id = g->str_sayaci++;
    yeni->byte_uz = d->veri.metin_lit.uzunluk;
    yeni->sonraki = g->strler;
    g->strler = yeni;
    return yeni->id;
}

static void ast_taransa_metinleri(LlvmGen *g, const Dugum *d);

static void ast_taransa_metinleri_liste(LlvmGen *g, Dugum **liste, int sayi) {
    for (int i = 0; i < sayi; i++) ast_taransa_metinleri(g, liste[i]);
}

static void ast_taransa_metinleri(LlvmGen *g, const Dugum *d) {
    if (!d) return;
    if (d->tip == DUGUM_METIN) {
        str_kayit_et(g, d);
        return;
    }
    switch (d->tip) {
        case DUGUM_PROGRAM:
            ast_taransa_metinleri_liste(g, d->veri.program.uyeler,
                                         d->veri.program.sayi); break;
        case DUGUM_ISLEV:
            /* D-307: param + dönüş tip annotasyonlarını mono-kaydet (param
             * alloca'ları per-instantiation tip ister → önceden emit). */
            for (int pi = 0; pi < d->veri.islev.param_sayi; pi++) {
                const Dugum *p = d->veri.islev.parametreler[pi];
                if (p && p->veri.parametre.tip)
                    (void)ast_tip_to_ir(g, p->veri.parametre.tip);
            }
            if (d->veri.islev.donus_tipi)
                (void)ast_tip_to_ir(g, d->veri.islev.donus_tipi);
            ast_taransa_metinleri(g, d->veri.islev.govde); break;
        case DUGUM_DISA:
            ast_taransa_metinleri(g, d->veri.disa.tanim); break;
        case DUGUM_BLOK:
            ast_taransa_metinleri_liste(g, d->veri.blok.deyimler,
                                         d->veri.blok.sayi); break;
        case DUGUM_DEGISKEN:
            /* D-307: değişken tip annotasyonunu mono-kaydet (alloca %Kutu$ptr
             * önceden tanımlı olmalı — forward-ref alloca'da geçersiz). */
            if (d->veri.degisken.tip)
                (void)ast_tip_to_ir(g, d->veri.degisken.tip);
            ast_taransa_metinleri(g, d->veri.degisken.deger); break;
        case DUGUM_ATAMA:
            ast_taransa_metinleri(g, d->veri.atama.hedef);
            ast_taransa_metinleri(g, d->veri.atama.deger); break;
        case DUGUM_VER:
            ast_taransa_metinleri(g, d->veri.ver.deger); break;
        case DUGUM_EGER:
            ast_taransa_metinleri(g, d->veri.eger.kosul);
            ast_taransa_metinleri(g, d->veri.eger.gozdoldur);
            ast_taransa_metinleri(g, d->veri.eger.yan); break;
        case DUGUM_IKEN:
            ast_taransa_metinleri(g, d->veri.iken.kosul);
            ast_taransa_metinleri(g, d->veri.iken.govde); break;
        case DUGUM_ICIN:
            ast_taransa_metinleri(g, d->veri.icin.koleksiyon);
            ast_taransa_metinleri(g, d->veri.icin.govde); break;
        case DUGUM_IFADE_DEYIMI:
            ast_taransa_metinleri(g, d->veri.ifade_deyimi.ifade); break;
        case DUGUM_IKILI:
            ast_taransa_metinleri(g, d->veri.ikili.sol);
            ast_taransa_metinleri(g, d->veri.ikili.sag); break;
        case DUGUM_TEKLI:
            ast_taransa_metinleri(g, d->veri.tekli.operand); break;
        case DUGUM_CAGRI:
            ast_taransa_metinleri(g, d->veri.cagri.hedef);
            ast_taransa_metinleri_liste(g, d->veri.cagri.argumanlar,
                                         d->veri.cagri.sayi); break;
        case DUGUM_ERISIM:
            ast_taransa_metinleri(g, d->veri.erisim.nesne); break;
        case DUGUM_INDEKS:
            ast_taransa_metinleri(g, d->veri.indeks.nesne);
            ast_taransa_metinleri(g, d->veri.indeks.indeks); break;
        case DUGUM_DIZI_OLUSTUR:
            ast_taransa_metinleri_liste(g, d->veri.dizi_olustur.elemanlar,
                                         d->veri.dizi_olustur.sayi); break;
        case DUGUM_YAPI_OLUSTUR:
            for (int i = 0; i < d->veri.yapi_olustur.alan_sayi; i++) {
                Dugum *aa = d->veri.yapi_olustur.alanlar[i];
                if (aa && aa->tip == DUGUM_ALAN_ATAMA) {
                    ast_taransa_metinleri(g, aa->veri.alan_atama.deger);
                }
            }
            break;
        case DUGUM_SABIT:
            ast_taransa_metinleri(g, d->veri.sabit.deger); break;
        case DUGUM_MODUL:
            /* A: modul uyeleri de taranir — onceden modul icindeki metin
             * literalleri @.str.N olarak toplanmiyordu (gap). */
            ast_taransa_metinleri_liste(g, d->veri.modul.uyeler,
                                         d->veri.modul.sayi); break;
        case DUGUM_ESLES:
            ast_taransa_metinleri(g, d->veri.esles.deger);
            for (int i = 0; i < d->veri.esles.kol_sayi; i++) {
                Dugum *kol = d->veri.esles.kollar[i];
                if (kol && kol->tip == DUGUM_ESLES_KOLU) {
                    const Dugum *ds = kol->veri.esles_kolu.desen;   /* [D-990] `"a" => ..` */
                    if (ds && ds->tip == DUGUM_DESEN_LITERAL)
                        ast_taransa_metinleri(g, ds->veri.desen_literal.deger);
                    ast_taransa_metinleri(g, kol->veri.esles_kolu.govde);
                }
            }
            break;
        /* Madde A genişletme: 'x olarak T' cast'i + diğer ifade sarmalayan
         * düğümler önceden taranmıyordu → altlarındaki metin literali
         * "kayitsiz" düşüp `add i32 0,0`'a derleniyordu (sessiz hatalı
         * codegen). En yaygın: `metin_uzunluk("...") olarak tam32`. */
        case DUGUM_TIP_DONUSTUR:
            ast_taransa_metinleri(g, d->veri.tip_donustur.kaynak); break;
        case DUGUM_LAMBDA:
            ast_taransa_metinleri(g, d->veri.lambda.govde); break;
        case DUGUM_KULLAN_IFADE:
            ast_taransa_metinleri(g, d->veri.kullan_ifade.operand); break;
        case DUGUM_IMHA_IFADE:
            ast_taransa_metinleri(g, d->veri.imha_ifade.operand); break;
        /* [D-724] Bu uc dal YOKTU -> `guvensiz { yazdir_metin("x"); }`,
         * `uygula` metot govdesindeki dizgi ve asm girdisindeki dizgi C'de
         * "metin literal kayitsiz" ile DERLENMIYORDU (olculdu; self-host
         * derliyordu). Genel cocuk yineleyici yok (D-543) -> acik dallar. */
        case DUGUM_GUVENSIZ:
            ast_taransa_metinleri(g, d->veri.guvensiz.blok); break;
        case DUGUM_UYGULA:
            ast_taransa_metinleri_liste(g, d->veri.uygula.islevler,
                                         d->veri.uygula.islev_sayi); break;
        case DUGUM_SATIRICI_ASM:
            ast_taransa_metinleri_liste(g, d->veri.satirici_asm.girdi_ifadeler,
                                         d->veri.satirici_asm.girdi_sayi); break;
        default: break;
    }
}

/* Yapi pre-pass */

static void islev_kayit(LlvmGen *g, const Dugum *i) {
    IslevKayit *r = (IslevKayit *)arena_ayir_sifir(g->arena, sizeof(IslevKayit));
    if (!r) return;
    r->ad = i->veri.islev.ad;
    r->ad_uz = i->veri.islev.ad_uzunluk;
    r->ast = i;
    r->generic_mi = (i->veri.islev.tip_param_sayi > 0);
    const char *dt = i->veri.islev.donus_tipi
        ? ast_tip_to_ir(g, i->veri.islev.donus_tipi)
        : "void";
    r->donus_tip = dt ? dt : "void";
    /* D-005: dtamN donusu cagri sonucuna tasinir */
    r->donus_isaretsiz = ast_tip_isaretsiz_mi(i->veri.islev.donus_tipi);
    r->donus_metin = ast_tip_metin_mi(i->veri.islev.donus_tipi);   /* [D-449] */
    r->sonraki = g->islevler;
    g->islevler = r;
}

static IslevKayit *islev_bul(LlvmGen *g, const char *ad, int ad_uz) {
    for (IslevKayit *i = g->islevler; i; i = i->sonraki) {
        if (i->ad_uz == ad_uz && memcmp(i->ad, ad, (size_t)ad_uz) == 0) {
            return i;
        }
    }
    return NULL;
}

/* === Kampanya seed (a) / DECISIONS_LOG D-001: modul ad-mangling ===
 * Sema: @<modul>.<ad> — ic ice modul "<m1>.<m2>.<ad>". LLVM @ adlari
 * nokta icerebilir (örn. @llvm.x86.*); KEMGU kullanici adlarinda '.'
 * olamayacagi icin cakisma riski yok. Onceki durum: modul uyeleri HIC
 * emit edilmiyordu + mat::f() cagrisi sessiz 0 donerdi (audit DUR-SOR
 * #2). Tip kontrolu modul scope'unu zaten cozuyor; bu katman yalniz
 * IR ad uzayini duzlestirir. */
static const char *modul_mangle(LlvmGen *g, const char *onek, int onek_uz,
                                const char *ad, int ad_uz, int *out_uz) {
    /* F005: dosya yolunun her parcasi ic ice modul gibi adlandirilir.
     * Cozumleme kanonik `a::b` adini korur; yalniz IR'da `a.b` olur.
     * Ad, baska hangi modullerin ithal edildiginden bagimsizdir. */
    char *m = (char *)arena_ayir(g->arena,
                                 (size_t)onek_uz + 1 + (size_t)ad_uz + 1);
    if (!m) return NULL;
    int n = 0;
    for (int i = 0; i < onek_uz; i++) {
        if (onek[i] == ':' && i + 1 < onek_uz && onek[i + 1] == ':') {
            m[n++] = '.';
            i++;
        } else m[n++] = onek[i];
    }
    m[n++] = '.';
    for (int i = 0; i < ad_uz; i++) {
        if (ad[i] == ':' && i + 1 < ad_uz && ad[i + 1] == ':') {
            m[n++] = '.';
            i++;
        } else m[n++] = ad[i];
    }
    m[n] = '\0';
    if (out_uz) *out_uz = n;
    return m;
}

/* D-085 + D-088 [YÜKSEK]: Bir indeks tabanı (`nesne`) HEAP KdlDizi* üretiyorsa
 * eleman AST tip düğümünü döner (skaler T ya da İÇ Dizi<T>); değilse NULL →
 * stack GEP yoluna düşer. Çağıran ast_tip_to_ir ile IR'a ("i32"/"ptr"/"%Yapi")
 * çevirir; iç Dizi<T> → "ptr" (zincir devam eder).
 *
 * Kök-neden (D-085): `[]` lowering'i yalnız `nesne == DUGUM_TANIMLAYICI +
 * dinamik_dizi_mi` için heap-route ediyordu; türetilmiş tabanlarda (yapı-alanı
 * k.xs, işlev dönüşü yap()) KdlDizi* DESKRİPTÖRÜNÜ düz veri sanıp GEP yapıyordu.
 *
 * Genişletme (D-088): NESTED INDEKS (`m[i][j]`) eklendi. `m: Dizi<Dizi<T>>`
 * iç içe literalde iç diziler artık heap (DEGISKEN heap path beklenen_tip'i
 * iç eleman tipine ayarlıyor), dolayısıyla `m[i]` heap KdlDizi* döner →
 * `m[i][j]` MUTLAKA kdl_dizi_al'a route edilmeli (stack-GEP iç descriptor'ı
 * bozardı). Recursive: `base[i]`'nin elemanı = base elemanının (Dizi<T>) eleman
 * tipi T. eleman_tip_ast iç dizi AST'sini taşır (eleman_llvm_tip="ptr" gizler).
 *
 * Kapsam: TANIMLAYICI (heap değişken/param) + nested INDEKS + ERISIM (yapı
 * alanı Dizi<T>) + CAGRI (Dizi<T> dönen işlev). */
/* [D-749] Cagri hedefinin IslevKayit'i — cagri yerindeki (~CAGRI codegen) cozumle AYNI
 * sira: resolver modul uyesi (secili import / nitelikli) -> global -> aktif modul oneki.
 * Eleman-tipi yardimcilari bunu kullanmazsa secili import edilen islevin donus tipini
 * bulamaz ve `için x: ithal_f()` gurultulu hataya duser (olculdu: kabuk). */
static IslevKayit *cagri_hedef_kaydi(LlvmGen *g, const Dugum *h) {
    if (!h || h->tip != DUGUM_TANIMLAYICI) return NULL;
    IslevKayit *ik = NULL;
    if (h->cozum_kategori == COZUM_MODUL_UYESI && h->cozum_modul_onek) {
        int muz = 0;
        const char *m = modul_mangle(g, h->cozum_modul_onek, h->cozum_modul_onek_uz,
                                     h->veri.tanimlayici.metin, h->veri.tanimlayici.uzunluk, &muz);
        if (m) ik = islev_bul(g, m, muz);
        if (ik) return ik;
    }
    ik = islev_bul(g, h->veri.tanimlayici.metin, h->veri.tanimlayici.uzunluk);
    if (!ik && g->aktif_modul_onek) {
        int muz = 0;
        const char *m = modul_mangle(g, g->aktif_modul_onek, g->aktif_modul_onek_uz,
                                     h->veri.tanimlayici.metin, h->veri.tanimlayici.uzunluk, &muz);
        if (m) ik = islev_bul(g, m, muz);
    }
    return ik;
}
static const Dugum *heap_dizi_eleman_ast(LlvmGen *g, const Dugum *nesne) {
    if (!nesne) return NULL;
    switch (nesne->tip) {
    case DUGUM_TANIMLAYICI: {
        LlvmIsim *vi = isim_bul(g, nesne->veri.tanimlayici.metin,
                                nesne->veri.tanimlayici.uzunluk);
        if (vi && vi->dinamik_dizi_mi) return vi->eleman_tip_ast;
        return NULL;
    }
    case DUGUM_INDEKS: {
        /* base[i]: base elemanı iç Dizi<T> ise base[i] de heap Dizi<T>,
         * onun elemanı T. (Dizi<Dizi<...>> derinliği için recursive.) */
        const Dugum *be = heap_dizi_eleman_ast(g, nesne->veri.indeks.nesne);
        if (be && be->tip == DUGUM_TIP_DIZI)
            return be->veri.tip_dizi.eleman_tip;
        return NULL;
    }
    case DUGUM_ERISIM:
        return dizi_alan_eleman_ast(g, nesne);
    case DUGUM_CAGRI: {
        /* [D-438] `dizi_al(X, i)` YERLESIGI: eleman tipi X.eleman.eleman.
         * Bu dal olmadan ic ice `dizi_al(dizi_al(d,0),0)` eleman tipini
         * KAYBEDER -> i32 fallback -> `Dizi<Dizi<metin>>`de ic dizi
         * elemanini ptr yerine i32 okur -> SEGFAULT. D-437 ile AYNI
         * SINIF (erisimci soneki) ama AYRI kaynak: orada payload
         * BAGLAMASI, burada ISIMSIZ ARA DEGER. Cesitle ILGISIZ —
         * cesitsiz de coker (olculdu), D-437 onariminin yan etkisi
         * DEGIL. Ara degiskene alininca calisiyordu (bagli isim tip
         * tasir); bu dal ayni bilgiyi ifade zincirinde kurtarir. */
        if (nesne->veri.cagri.hedef &&
            nesne->veri.cagri.hedef->tip == DUGUM_TANIMLAYICI &&
            nesne->veri.cagri.hedef->veri.tanimlayici.uzunluk == 7 &&
            memcmp(nesne->veri.cagri.hedef->veri.tanimlayici.metin,
                   "dizi_al", 7) == 0 &&
            nesne->veri.cagri.sayi >= 1) {
            const Dugum *ic = heap_dizi_eleman_ast(g,
                nesne->veri.cagri.argumanlar[0]);
            if (ic && ic->tip == DUGUM_TIP_DIZI)
                return ic->veri.tip_dizi.eleman_tip;
            return NULL;
        }
        if (nesne->veri.cagri.hedef &&
            nesne->veri.cagri.hedef->tip == DUGUM_TANIMLAYICI) {
            IslevKayit *ik = cagri_hedef_kaydi(g, nesne->veri.cagri.hedef);
            if (ik && ik->ast) {
                const Dugum *rt = ik->ast->veri.islev.donus_tipi;
                if (rt && rt->tip == DUGUM_TIP_DIZI)
                    return rt->veri.tip_dizi.eleman_tip;
            }
            /* [H0] `metin_baytlari` YERLEŞİĞİ Dizi<tam8> döner; AST'si yok. Bu dal olmadan
             * annotasyonsuz `degisken a = metin_baytlari(s)` heap-lik ve eleman tipini KAYBEDER
             * (D-442 sınıfı: `a[i]` başlığı veri sanıp SINIR DENETİMSİZ okur, `dizi_al` i8'i
             * işaretsiz verir — ölçüldü: -61 yerine 195). Kullanıcı işlevi gölgelerse (C009)
             * yukarıdaki dal onu zaten çözdü. */
            if (!ik && nesne->veri.cagri.hedef->veri.tanimlayici.uzunluk == 14 &&
                memcmp(nesne->veri.cagri.hedef->veri.tanimlayici.metin, "metin_baytlari", 14) == 0) {
                static Dugum tam8_dugum;
                if (tam8_dugum.tip != DUGUM_TIP_BASIT) {
                    tam8_dugum.tip = DUGUM_TIP_BASIT;
                    tam8_dugum.veri.tip_basit.ad = "tam8";
                    tam8_dugum.veri.tip_basit.ad_uzunluk = 4;
                }
                return &tam8_dugum;
            }
        }
        return NULL;
    }
    default:
        return NULL;
    }
}

/* mat::alt::f yol zincirini "mat.alt.f" noktali ada knit eder.
 * Donus: yazilan uzunluk, sigmazsa/desteklenmeyen dugumde -1. */
static int yol_noktali_ad(const Dugum *y, char *buf, int kap) {
    if (!y) return -1;
    if (y->tip == DUGUM_TANIMLAYICI) {
        int u = y->veri.tanimlayici.uzunluk;
        if (u >= kap) return -1;
        memcpy(buf, y->veri.tanimlayici.metin, (size_t)u);
        return u;
    }
    if (y->tip == DUGUM_YOL) {
        int o = yol_noktali_ad(y->veri.yol.sol, buf, kap);
        if (o < 0) return -1;
        int su = y->veri.yol.sag_ad_uzunluk;
        if (o + 1 + su >= kap) return -1;
        buf[o] = '.';
        memcpy(buf + o + 1, y->veri.yol.sag_ad, (size_t)su);
        return o + 1 + su;
    }
    return -1;
}

/* Modul uyelerini (islev + disa islev + ic ice modul) mangled adla
 * islev kayit tablosuna ekle. AST kopyasi arena'da kalici (kayit
 * ast pointer'i saklar; specialize_emit'in sahte-dugum deseni). */
/* [D-893] G35: tanımlayıcının KÜRESEL kaydı — önce resolver'ın modül öneki (`cozum_modul_onek`), sonra
 * aktif modül (modül işlev gövdesi: niteliksiz ad modülün KENDİ küreseli), sonra düz ad. Yerel bağlama
 * zaten daha önce bulunduğu için gölgeleme bozulmaz. Yayılan ad kaydın adıdır (`@m.sayac`). */
static SabitKayit *kuresel_coz(LlvmGen *g, const Dugum *d) {
    const char *ad = d->veri.tanimlayici.metin;
    int uz = d->veri.tanimlayici.uzunluk;
    int muz = 0;
    if (d->cozum_kategori == COZUM_MODUL_UYESI && d->cozum_modul_onek) {
        const char *m = modul_mangle(g, d->cozum_modul_onek, d->cozum_modul_onek_uz, ad, uz, &muz);
        SabitKayit *k = m ? kuresel_bul(g, m, muz) : NULL;
        if (k) return k;
    }
    if (g->aktif_modul_onek) {
        const char *m = modul_mangle(g, g->aktif_modul_onek, g->aktif_modul_onek_uz, ad, uz, &muz);
        SabitKayit *k = m ? kuresel_bul(g, m, muz) : NULL;
        if (k) return k;
    }
    return kuresel_bul(g, ad, uz);
}

static void modul_uyeleri_kayit(LlvmGen *g, const Dugum *m,
                                const char *onek, int onek_uz) {
    for (int i = 0; i < m->veri.modul.sayi; i++) {
        const Dugum *uye = m->veri.modul.uyeler[i];
        if (uye && uye->tip == DUGUM_DISA && uye->veri.disa.tanim) {
            uye = uye->veri.disa.tanim;
        }
        if (!uye) continue;
        if (uye->tip == DUGUM_ISLEV) {
            int muz = 0;
            const char *mangled = modul_mangle(g, onek, onek_uz,
                uye->veri.islev.ad, uye->veri.islev.ad_uzunluk, &muz);
            if (!mangled) continue;
            Dugum *kopya = (Dugum *)arena_ayir(g->arena, sizeof(Dugum));
            if (!kopya) continue;
            *kopya = *uye;
            kopya->veri.islev.ad = mangled;
            kopya->veri.islev.ad_uzunluk = muz;
            islev_kayit(g, kopya);
        } else if (uye->tip == DUGUM_SABIT) {
            /* [D-583] Modul sabitleri de kaydedilmeli — yoksa secili/alias
             * import ile gelen bir `sabit` referansi codegen'de "tanimsiz
             * tanimlayici" verir (islev yolu calisiyordu, sabit yolu YOK).
             * Ad islev ile AYNI semada mangle edilir; referans yeri
             * cozum_modul_onek ile once mangled adi arar. */
            int muz = 0;
            const char *mangled = modul_mangle(g, onek, onek_uz,
                uye->veri.sabit.ad, uye->veri.sabit.ad_uzunluk, &muz);
            if (!mangled) continue;
            Dugum *kopya = (Dugum *)arena_ayir(g->arena, sizeof(Dugum));
            if (!kopya) continue;
            *kopya = *uye;
            kopya->veri.sabit.ad = mangled;
            kopya->veri.sabit.ad_uzunluk = muz;
            sabit_kayit(g, kopya);
        } else if (uye->tip == DUGUM_DEGISKEN && uye->veri.degisken.kuresel_mi) {
            /* [D-893] G35: modül düzeyi `küresel değişken` de `<önek>.<ad>` ile kaydedilir (sabit yolunun
             * aynası). Öncesinde küreseller yalnız PROGRAM üst düzeyinden toplanıyordu → modül işlevindeki
             * referans "tanimsiz tanimlayici" veriyordu (iki `--check` OK iken). */
            int muz = 0;
            const char *mangled = modul_mangle(g, onek, onek_uz,
                uye->veri.degisken.ad, uye->veri.degisken.ad_uzunluk, &muz);
            if (!mangled) continue;
            Dugum *kopya = (Dugum *)arena_ayir(g->arena, sizeof(Dugum));
            if (!kopya) continue;
            *kopya = *uye;
            kopya->veri.degisken.ad = mangled;
            kopya->veri.degisken.ad_uzunluk = muz;
            kuresel_kayit(g, kopya);
        } else if (uye->tip == DUGUM_MODUL) {
            int yeni_uz = 0;
            const char *yeni_onek = modul_mangle(g, onek, onek_uz,
                uye->veri.modul.ad, uye->veri.modul.ad_uzunluk, &yeni_uz);
            if (yeni_onek) {
                modul_uyeleri_kayit(g, uye, yeni_onek, yeni_uz);
            }
        }
    }
}

/* Modul uyelerini emit et (kayit asamasinda olusan mangled-adli AST
 * kopyalari uzerinden). aktif_modul_onek emit suresince set edilir —
 * govde icindeki kardes ciplak-ad cagrilar islev_bul fallback'iyle
 * "<onek>.<ad>"a cozulur. */
static void modul_uyeleri_emit(LlvmGen *g, const Dugum *m,
                               const char *onek, int onek_uz) {
    /* [D-820] D7e1: içe aktarılan dosya-modülü → yalnız bildirim (iç içe
     * modüller dış bağlamı devralır); birimin kendi modülü → tanım. */
    int eski_bildir = g->yalniz_bildir;
    if (g_birim_kipi && m->veri.modul.dosya_modulu)
        g->yalniz_bildir = m->veri.modul.birim_kendi ? 0 : 1;
    for (int i = 0; i < m->veri.modul.sayi; i++) {
        const Dugum *uye = m->veri.modul.uyeler[i];
        if (uye && uye->tip == DUGUM_DISA && uye->veri.disa.tanim) {
            uye = uye->veri.disa.tanim;
        }
        if (!uye) continue;
        /* [D-822] D7e2: arayüzden gelen gövdesiz işlev yalnız bildirim bağlamında. */
        if (uye->tip == DUGUM_ISLEV && (uye->veri.islev.govde || g->yalniz_bildir)) {
            int muz = 0;
            const char *mangled = modul_mangle(g, onek, onek_uz,
                uye->veri.islev.ad, uye->veri.islev.ad_uzunluk, &muz);
            IslevKayit *ik = mangled ? islev_bul(g, mangled, muz) : NULL;
            if (ik && ik->ast) {
                const char *eski_onek = g->aktif_modul_onek;
                int eski_uz = g->aktif_modul_onek_uz;
                g->aktif_modul_onek = onek;
                g->aktif_modul_onek_uz = onek_uz;
                islev_uret(g, ik->ast);
                g->aktif_modul_onek = eski_onek;
                g->aktif_modul_onek_uz = eski_uz;
            }
        } else if (uye->tip == DUGUM_MODUL) {
            int yeni_uz = 0;
            const char *yeni_onek = modul_mangle(g, onek, onek_uz,
                uye->veri.modul.ad, uye->veri.modul.ad_uzunluk, &yeni_uz);
            if (yeni_onek) {
                modul_uyeleri_emit(g, uye, yeni_onek, yeni_uz);
            }
        }
    }
    g->yalniz_bildir = eski_bildir;
}

static void yapi_kayit(LlvmGen *g, const Dugum *y) {
    YapiKayit *r = (YapiKayit *)arena_ayir_sifir(g->arena, sizeof(YapiKayit));
    if (!r) return;
    r->ad = y->veri.yapi.ad;
    r->ad_uz = y->veri.yapi.ad_uzunluk;
    r->ast = y;
    r->sonraki = g->yapilar;
    g->yapilar = r;
}

/* C2.7: çeşit'i yapilar listesine kaydet (ast = DUGUM_CESIT; ast_tip_to_ir
 * ve DUGUM_YOL bunu çeşit olarak tanır). */
static void cesit_kayit(LlvmGen *g, const Dugum *c) {
    YapiKayit *r = (YapiKayit *)arena_ayir_sifir(g->arena, sizeof(YapiKayit));
    if (!r) return;
    r->ad = c->veri.cesit.ad;
    r->ad_uz = c->veri.cesit.ad_uzunluk;
    r->ast = c;
    r->sonraki = g->yapilar;
    g->yapilar = r;
}

/* A: modul icindeki yapi/cesit tanimlarini kaydet (recursive — ic ice
 * moduller dahil). Onceki gap: yapi pre-pass'i yalniz top-level'a
 * bakiyordu; modul icinde tanimlanan struct '%Ad = type' olarak HIC
 * emit edilmiyordu -> modul fonksiyonunda yapi kullanimi gecersiz IR.
 * Adlar duz (mangling'siz) IR tip uzayina kaydedilir; ayni adli ikinci
 * kayit ATLANIR (ilk kazanir — v1 siniri, capraz-modul ayni-adli
 * struct'lar D'de nitelikli tip ile ayrisacak). */
static void modul_tipleri_kayit(LlvmGen *g, const Dugum *m) {
    for (int i = 0; i < m->veri.modul.sayi; i++) {
        const Dugum *uye = m->veri.modul.uyeler[i];
        if (uye && uye->tip == DUGUM_DISA && uye->veri.disa.tanim) {
            uye = uye->veri.disa.tanim;
        }
        if (!uye) continue;
        if (uye->tip == DUGUM_YAPI) {
            if (!yapi_bul(g, uye->veri.yapi.ad, uye->veri.yapi.ad_uzunluk)) {
                yapi_kayit(g, uye);
            }
        } else if (uye->tip == DUGUM_CESIT) {
            if (!yapi_bul(g, uye->veri.cesit.ad,
                          uye->veri.cesit.ad_uzunluk)) {
                cesit_kayit(g, uye);
            }
        } else if (uye->tip == DUGUM_MODUL) {
            modul_tipleri_kayit(g, uye);
        }
    }
}

/* === Module-basi globaller === */

static void str_globalleri_emit(LlvmGen *g) {
    /* @.str.N = private unnamed_addr constant [K x i8] c"...\00" */
    for (StrKayit *s = g->strler; s; s = s->sonraki) {
        int uz = s->byte_uz;
        fprintf(g->out,
            "@.str.%d = private unnamed_addr constant [%d x i8] c\"",
            s->id, uz + 1);
        const char *m = s->d->veri.metin_lit.metin;
        for (int i = 0; i < uz; i++) {
            unsigned char c = (unsigned char)m[i];
            if (c == '\\' || c == '"' || c < 0x20 || c >= 0x7F) {
                fprintf(g->out, "\\%02X", c);
            } else {
                fputc(c, g->out);
            }
        }
        fputs("\\00\"\n", g->out);
    }
    if (g->strler) fputs("\n", g->out);
}

static void yapi_tip_tanimlari_emit(LlvmGen *g) {
    /* %YapiAdi = type { tip1, tip2, ... } */
    for (YapiKayit *y = g->yapilar; y; y = y->sonraki) {
        /* C3: çeşit — payload taşıyorsa tagged-union struct, taşımıyorsa
         * bare iN disc (struct tipi gerekmez, atla). */
        if (y->ast && y->ast->tip == DUGUM_CESIT) {
            const Dugum *c = y->ast;
            if (!cesit_payload_var(c)) continue;
            /* D-307: layout-param-bağımlı generic çeşit base tipi EMIT EDİLMEZ
             * (inline per-instantiation). Type-erased ise base emit edilir. */
            if (c->veri.cesit.tip_param_sayi > 0 &&
                generic_layout_param_bagimli(c, c->veri.cesit.tip_paramlar,
                                             c->veri.cesit.tip_param_sayi)) continue;
            fputs("%", g->out);
            yerel_ad_yaz(g->out, y->ad, y->ad_uz);
            fprintf(g->out, " = type { %s", cesit_disc_ir(c));
            for (int vi = 0; vi < c->veri.cesit.varyant_sayi; vi++) {
                int pn = cesit_varyant_payload_n(c, vi);
                for (int j = 0; j < pn; j++) {
                    const char *ir = ast_tip_to_ir(g,
                        c->veri.cesit.varyant_payload_tipleri[vi][j]);
                    /* [D-863] E4r-b: birim yük yuvası i8 (void alan GEÇERSİZ IR; seçimlik/sonuç ile aynı) */
                    if (ir && strcmp(ir, "void") == 0) ir = "i8";
                    fprintf(g->out, ", %s", ir ? ir : "i32");
                }
            }
            fputs(" }\n", g->out);
            continue;
        }
        /* D-307: layout-param-bağımlı generic yapı base tipi ('%Kutu') EMIT
         * EDİLMEZ — per-instantiation (%Kutu$ptr). Type-erased generic (Liste<T>,
         * T alanda geçmez) ise base %Liste emit EDİLİR (mono-fonksiyon modeli). */
        if (y->ast->veri.yapi.tip_param_sayi > 0 &&
            generic_layout_param_bagimli(y->ast, y->ast->veri.yapi.tip_paramlar,
                                         y->ast->veri.yapi.tip_param_sayi)) continue;
        fputs("%", g->out);
        yerel_ad_yaz(g->out, y->ad, y->ad_uz);
        fputs(" = type { ", g->out);
        for (int i = 0; i < y->ast->veri.yapi.alan_sayi; i++) {
            if (i > 0) fputs(", ", g->out);
            const Dugum *a = y->ast->veri.yapi.alanlar[i];
            const char *ir = ast_tip_to_ir(g, a->veri.alan.tip);
            fputs(ir ? ir : "i32", g->out);
        }
        fputs(" }\n", g->out);
    }
    if (g->yapilar) fputs("\n", g->out);
}

/* D-307: per-instantiation generic yapı/çeşit tip tanımlarını emit et
 * (%Kutu$ptr = type {...}). Fonksiyonlardan SONRA çağrılır — mono_tipler
 * codegen sırasında keşfedilir; LLVM adlı-tipleri modül-genelinde çözer
 * (forward-ref güvenli). Her örneğin subst'ı push edilir → alan/payload
 * tipleri T'den concrete arg'a çözülür. Yeni instantiation ekleyebileceği
 * için (nested generic) sabit-nokta: liste büyümeyi durdurana kadar tekrar. */
static void mono_tip_tanimlari_emit(LlvmGen *g) {
    int emitlenen = 0;
    /* dedup: emit edilmiş mangled'ları izle (basit — MonoKayit yeniden kullan) */
    for (int iter = 0; iter < 64; iter++) {
        int yeni_emit = 0;
        for (MonoTip *m = g->mono_tipler; m; m = m->sonraki) {
            if (mono_emitlendi(g, m->mangled)) continue;
            /* emit edildi işaretle (mangle kaydı) */
            MonoKayit *mk = (MonoKayit *)arena_ayir(g->arena, sizeof(MonoKayit));
            mk->mangled = m->mangled; mk->sonraki = g->monolar; g->monolar = mk;
            yeni_emit = 1; emitlenen = 1;
            const Dugum *a = m->ast;
            TipSubst *eski = g->substler;
            g->substler = m->subst;   /* param→concrete IR (base'de outer subst yok) */
            fprintf(g->out, "%%%s = type { ", m->mangled);
            if (a->tip == DUGUM_CESIT) {
                fprintf(g->out, "%s", cesit_disc_ir(a));
                for (int vi = 0; vi < a->veri.cesit.varyant_sayi; vi++) {
                    int pn = cesit_varyant_payload_n(a, vi);
                    for (int j = 0; j < pn; j++) {
                        const char *ir = ast_tip_to_ir(g,
                            a->veri.cesit.varyant_payload_tipleri[vi][j]);
                        /* [D-863] E4r-b: birim yük yuvası i8 (void alan GEÇERSİZ IR; seçimlik/sonuç ile aynı) */
                        if (ir && strcmp(ir, "void") == 0) ir = "i8";
                        fprintf(g->out, ", %s", ir ? ir : "i32");
                    }
                }
            } else {
                for (int i = 0; i < a->veri.yapi.alan_sayi; i++) {
                    if (i > 0) fputs(", ", g->out);
                    const char *ir = ast_tip_to_ir(g,
                        a->veri.yapi.alanlar[i]->veri.alan.tip);
                    fputs(ir ? ir : "i32", g->out);
                }
            }
            fputs(" }\n", g->out);
            g->substler = eski;
        }
        if (!yeni_emit) break;
    }
    if (emitlenen) fputs("\n", g->out);
}

/* === Ifade IR === */

/* D-326: codegen'in DESTEKLEMEDIGI durum → OLUMCUL. Eskiden bu yol IR'a bir YORUM
 * yazip `add i32 0, 0` uretiyordu: derleme BASARILI gorunuyor, program calisma
 * zamaninda SESSIZCE 0 donuyordu. Olculdu: `değişken xs: Dizi<işlev()->tam32> = [|| 42];
 * ver xs[0]();` → C exit 0 (dogrusu 42), tek iz IR icinde bir yorum satiri.
 * Artik stderr'e yazilir + hata_sayisi artar → ana.c IR'i YAYINLAMAZ ve exit 1
 * (AS001 ile ayni yol). Yayilma alani OLCULDU: 196 korpus/ornek/stdlib dosyasindan
 * yalniz kem_os.kem TEK BASINA derlenince tetikliyor (gercek OS yolu birlestirilmis
 * kaynak → 0 tetik), yani desteklenen hicbir yol kirilmiyor.
 * Kod atanmadi (kullanici-gorunur tani kodlari Mehmet'in karari) — duz metin. */
static IfadeSonuc hata(LlvmGen *g, const char *mesaj) {
    int r = yeni_reg(g);
    fprintf(g->out, "  ; HATA: %s\n", mesaj);
    fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
    fprintf(stderr, "codegen hatasi (desteklenmeyen sekil): %s\n", mesaj);
    g->hata_sayisi++;
    IfadeSonuc s = { r, "i32", 0, 0};
    return s;
}

/* ===== [D-936] G52: BÖLGE-KAPALI İŞLEV ==========================================================
 * Bir işlev (a) skaler/boş döndürüyorsa, (b) yalnız skaler ya da `metin` (değişmez) parametre alıyorsa
 * ve (c) ne kendisi ne GEÇİŞLİ olarak çağırdıkları bir "kaçış kapısı" içeriyorsa, o işlev SIRASINDA
 * ayrılan hiçbir bellek dönüşten sonra ulaşılabilir olamaz: dönüş skaler, parametreler yazılamaz,
 * küresel yalnız skaler/ham-işaretçi (E011) ve ona yazma kapıdır. Böyle bir işlevde çağıranın bölgesi
 * (ρ_caller) yerine işlevin kendi ρ_yerel'i ρ_ref olur → tüm tahsisler dönüşte toplu serbest.
 * Kapılar (KANIT POZİTİF; bilinmeyen = kapı): güvensiz / satıriçi asm, kapanış (lambda), küresel ATAMA,
 * dolaylı çağrı (YEREL hedef, ERISIM/YOL/İNDEKS hedef), çıplak işlev çağrısı, gövdesiz (bildirilen)
 * işlev, kanal, görev, dondur, bellek_, bölge_al, bölge_bu (D-939), mmio_ yerleşikleri. Ölçü: self-host derleyicinin tip
 * kapısı ve modül başına geçici durumları kod üretimi boyunca canlı kalıyordu (G52). */
static int bk_kapi_dugum(LlvmGen *g, const Dugum *d, int derinlik);
static int bk_islev_temiz(LlvmGen *g, const IslevKayit *ik, int derinlik);
static int bk_yerlesik_kapi(const char *a, int n) {
    static const char *yasak[] = { "kanal_", "g\xc3\xb6" "rev_", "gorev_", "dondur", "bellek_",
                                   "b\xc3\xb6" "lge_al", "bolge_al", "b\xc3\xb6" "lge_bu", "bolge_bu",
                                   "mmio_", "kdl_", NULL };
    for (int i = 0; yasak[i]; i++) {
        size_t k = strlen(yasak[i]);
        if ((size_t)n >= k && memcmp(a, yasak[i], k) == 0) return 1;
    }
    return 0;
}
static int bk_neden(const Dugum *d, const char *neden, const char *ad, int uz) {
    if (getenv("KEMGU_BOLGE_KAPALI_NEDEN"))
        fprintf(stderr, "BK_KAPI %s %.*s %d:%d\n", neden, uz, ad ? ad : "", d ? d->satir : 0, d ? d->sutun : 0);
    return 1;
}
static int bk_liste(LlvmGen *g, Dugum *const *l, int n, int dr) {
    for (int i = 0; i < n; i++) if (bk_kapi_dugum(g, l[i], dr)) return 1;
    return 0;
}
static int bk_kapi_dugum_ic(LlvmGen *g, const Dugum *d, int dr);
static int bk_kapi_dugum(LlvmGen *g, const Dugum *d, int dr) {
    return bk_kapi_dugum_ic(g, d, dr);
}
static int bk_kapi_dugum_ic(LlvmGen *g, const Dugum *d, int dr) {
    if (!d) return 0;
    switch (d->tip) {
    case DUGUM_GUVENSIZ: case DUGUM_SATIRICI_ASM: case DUGUM_LAMBDA: case DUGUM_HATA:
        return bk_neden(d, "dugum", NULL, 0);
    case DUGUM_BLOK: return bk_liste(g, d->veri.blok.deyimler, d->veri.blok.sayi, dr);
    case DUGUM_IFADE_DEYIMI: return bk_kapi_dugum(g, d->veri.ifade_deyimi.ifade, dr);
    case DUGUM_DEGISKEN:
        if (d->veri.degisken.kuresel_mi) return bk_neden(d, "kuresel", NULL, 0);
        return bk_kapi_dugum(g, d->veri.degisken.deger, dr);
    case DUGUM_ATAMA: {
        const Dugum *h = d->veri.atama.hedef;
        /* küresel ad yazımı kapıdır; yerel/alan/indeks yazımı işlevin kendi verisidir */
        while (h && (h->tip == DUGUM_ERISIM || h->tip == DUGUM_INDEKS))
            h = h->tip == DUGUM_ERISIM ? h->veri.erisim.nesne : h->veri.indeks.nesne;
        if (!h || h->tip != DUGUM_TANIMLAYICI || h->cozum_kategori != COZUM_YEREL) return bk_neden(d, "atama", NULL, 0);
        return bk_kapi_dugum(g, d->veri.atama.hedef, dr) || bk_kapi_dugum(g, d->veri.atama.deger, dr);
    }
    case DUGUM_VER: return bk_kapi_dugum(g, d->veri.ver.deger, dr);
    case DUGUM_EGER: return bk_kapi_dugum(g, d->veri.eger.kosul, dr) || bk_kapi_dugum(g, d->veri.eger.gozdoldur, dr)
                         || bk_kapi_dugum(g, d->veri.eger.yan, dr);
    case DUGUM_IKEN: return bk_kapi_dugum(g, d->veri.iken.kosul, dr) || bk_kapi_dugum(g, d->veri.iken.govde, dr);
    case DUGUM_ICIN: return bk_kapi_dugum(g, d->veri.icin.koleksiyon, dr) || bk_kapi_dugum(g, d->veri.icin.govde, dr);
    case DUGUM_ESLES:
        if (bk_kapi_dugum(g, d->veri.esles.deger, dr)) return 1;
        for (int i = 0; i < d->veri.esles.kol_sayi; i++)
            if (d->veri.esles.kollar[i] && bk_kapi_dugum(g, d->veri.esles.kollar[i]->veri.esles_kolu.govde, dr)) return 1;
        return 0;
    case DUGUM_IKILI: return bk_kapi_dugum(g, d->veri.ikili.sol, dr) || bk_kapi_dugum(g, d->veri.ikili.sag, dr);
    case DUGUM_TEKLI: return bk_kapi_dugum(g, d->veri.tekli.operand, dr);
    case DUGUM_ERISIM: return bk_kapi_dugum(g, d->veri.erisim.nesne, dr);
    case DUGUM_INDEKS: return bk_kapi_dugum(g, d->veri.indeks.nesne, dr) || bk_kapi_dugum(g, d->veri.indeks.indeks, dr);
    case DUGUM_YAPI_OLUSTUR:
        for (int i = 0; i < d->veri.yapi_olustur.alan_sayi; i++) {
            const Dugum *a = d->veri.yapi_olustur.alanlar[i];
            if (a && bk_kapi_dugum(g, a->veri.alan_atama.deger, dr)) return 1;
        }
        return 0;
    case DUGUM_DIZI_OLUSTUR: return bk_liste(g, d->veri.dizi_olustur.elemanlar, d->veri.dizi_olustur.sayi, dr);
    case DUGUM_KULLAN_IFADE: return bk_kapi_dugum(g, d->veri.kullan_ifade.operand, dr);
    case DUGUM_IMHA_IFADE: return bk_kapi_dugum(g, d->veri.imha_ifade.operand, dr);
    case DUGUM_TIP_DONUSTUR: return bk_kapi_dugum(g, d->veri.tip_donustur.kaynak, dr);
    case DUGUM_TAM: case DUGUM_KESIRLI: case DUGUM_METIN: case DUGUM_KARAKTER: case DUGUM_MANTIKSAL:
    case DUGUM_BOS: case DUGUM_TANIMLAYICI: case DUGUM_YOL:
        return 0;   /* okuma; küresel OKUMA kaçış değildir (skaler/ham-işaretçi değer) */
    case DUGUM_CAGRI: {
        if (bk_liste(g, d->veri.cagri.argumanlar, d->veri.cagri.sayi, dr)) return 1;
        const Dugum *h = d->veri.cagri.hedef;
        if (!h || h->tip != DUGUM_TANIMLAYICI) return bk_neden(d, "dolayli", NULL, 0);   /* dolaylı / metot / nitelikli */
        const char *ha = h->veri.tanimlayici.metin; int hu = h->veri.tanimlayici.uzunluk;
        if (h->cozum_kategori == COZUM_YEREL) return bk_neden(d, "yerel_cagri", ha, hu);   /* kapanış değişkeni */
        IslevKayit *ik = cagri_hedef_kaydi(g, h);
        if (ik) return !bk_islev_temiz(g, ik, dr + 1);
        /* İşlev kaydı yok ve yerel değil: yerleşik (D-787: sembol tablosu yerleşikleri GLOBAL çözülür).
         * Küresel değişken çağrılamaz (E011: yalnız skaler/ham-işaretçi). */
        if (bk_yerlesik_kapi(ha, hu)) return bk_neden(d, "yerlesik", ha, hu);
        return 0;
    }
    default:
        return bk_neden(d, "bilinmeyen", NULL, 0);   /* bilinmeyen düğüm: muhafazakâr */
    }
}
static int bk_islev_temiz(LlvmGen *g, const IslevKayit *ik, int dr) {
    const Dugum *f = ik ? ik->ast : NULL;
    if (!f || f->tip != DUGUM_ISLEV || !f->veri.islev.govde || f->veri.islev.ciplak_mi) {
        if (getenv("KEMGU_BOLGE_KAPALI_NEDEN")) fprintf(stderr, "BK_KAPI govdesiz/ciplak %.*s\n", ik ? ik->ad_uz : 0, ik ? ik->ad : "");
        return 0;
    }
    if (dr > 64) return 0;
    for (int i = 0; i < g->bk_n; i++)
        if (g->bk_ast[i] == f) return g->bk_durum[i] != 2;      /* 3 işleniyor: özyinelemede temiz say */
    if (g->bk_n == g->bk_kap) {
        int yk = g->bk_kap ? g->bk_kap * 2 : 64;
        const Dugum **ya = (const Dugum **)arena_ayir(g->arena, sizeof(*ya) * (size_t)yk);
        unsigned char *yd = (unsigned char *)arena_ayir(g->arena, (size_t)yk);
        if (!ya || !yd) return 0;
        if (g->bk_n) { memcpy(ya, g->bk_ast, sizeof(*ya) * (size_t)g->bk_n); memcpy(yd, g->bk_durum, (size_t)g->bk_n); }
        g->bk_ast = ya; g->bk_durum = yd; g->bk_kap = yk;
    }
    int k = g->bk_n++;
    g->bk_ast[k] = f; g->bk_durum[k] = 3;
    /* Çağrılanın gövdesi KENDİ modül bağlamında çözülür (kardeş çağrıları). */
    const char *eski_on = g->aktif_modul_onek; int eski_uz = g->aktif_modul_onek_uz;
    int son = -1;
    for (int i = 0; i < ik->ad_uz; i++) if (ik->ad[i] == '.') son = i;
    if (son > 0) { g->aktif_modul_onek = ik->ad; g->aktif_modul_onek_uz = son; }
    int kapi = bk_kapi_dugum(g, f->veri.islev.govde, dr);
    g->aktif_modul_onek = eski_on; g->aktif_modul_onek_uz = eski_uz;
    g->bk_durum[k] = kapi ? 2 : 1;
    return !kapi;
}
static int bk_skaler_ir(const char *t) {
    return t && (!strcmp(t, "void") || !strcmp(t, "i1") || !strcmp(t, "i8") || !strcmp(t, "i16")
              || !strcmp(t, "i32") || !strcmp(t, "i64") || !strcmp(t, "float") || !strcmp(t, "double"));
}
/* İşlevin KENDİ imza koşulları + gövdesinin geçişli temizliği. */
static int bolge_kapali_islev(LlvmGen *g, const Dugum *islev, const char *donus_ir) {
    if (getenv("KEMGU_BOLGE_KAPALI_YOK")) return 0;   /* ölçüm/sabotaj anahtarı */
    if (!islev || islev->veri.islev.ciplak_mi || islev->veri.islev.tip_param_sayi > 0
        || !islev->veri.islev.govde || g->spec_icinde || g->yalniz_bildir) return 0;
    if (!bk_skaler_ir(donus_ir)) return 0;
    for (int i = 0; i < islev->veri.islev.param_sayi; i++) {
        const Dugum *pt = islev->veri.islev.parametreler[i]->veri.parametre.tip;
        const char *ir = pt ? ast_tip_to_ir(g, pt) : NULL;
        if (bk_skaler_ir(ir)) continue;
        if (pt && pt->tip == DUGUM_TIP_BASIT && ir && !strcmp(ir, "ptr")) continue;   /* metin (değişmez) */
        return 0;
    }
    IslevKayit sahte; memset(&sahte, 0, sizeof(sahte));
    sahte.ad = islev->veri.islev.ad; sahte.ad_uz = islev->veri.islev.ad_uzunluk; sahte.ast = islev;
    if (g->aktif_modul_onek) return 0;   /* modül işlevi: adlandırma bağlamı ayrı (dar tutuldu) */
    return bk_islev_temiz(g, &sahte, 0);
}

/* Tanimlayici cozumle: alloca'dan load. */
static IfadeSonuc tanimlayici_yukle(LlvmGen *g, const Dugum *d,
                                    const char *beklenen) {
    /* C2.5: hiç → seçimlik<T> {i8 1, undef} (beklenen seçimlik ise). */
    if (d->veri.tanimlayici.uzunluk == 4 &&
        memcmp(d->veri.tanimlayici.metin, "hi\xc3\xa7", 4) == 0 &&
        g->beklenen_tip && g->beklenen_tip->tip == DUGUM_TIP_SECIMLIK) {
        return yapici_uret(g, "hi\xc3\xa7", 4, NULL, g->beklenen_tip);
    }
    LlvmIsim *i = isim_bul(g, d->veri.tanimlayici.metin,
                            d->veri.tanimlayici.uzunluk);
    if (!i) {
        /* Adim 7: islev adi mi? Eger oyle ise function pointer dön.
         * [C28-002] Cagri yeriyle AYNI cozum sirasi (cagri_hedef_kaydi: modul
         * uyesi -> global -> aktif modul oneki): modul govdesinde kardes islevi
         * DEGER olarak gecirmek (`cagir(ekle_iki)`) eskiden duz adi ariyor,
         * bulamayip "tanimsiz tanimlayici" ile duruyordu. Ad kaydin (mangled) adi. */
        IslevKayit *ik = cagri_hedef_kaydi(g, d);
        if (ik) {
            /* V2-F1: top-level fn DEĞERİ → fat value {@f, null} (bare fn; env
             * yok). Çağrı yerinde env==null → doğal imzayla @f(args). */
            int t0 = yeni_reg(g);
            fprintf(g->out, "  %%%d = insertvalue { ptr, ptr } undef, ptr ", t0);
            ad_yaz(g->out, "@", 1);
            yerel_ad_yaz(g->out, ik->ad, ik->ad_uz);
            fputs(", 0\n", g->out);
            int r = yeni_reg(g);
            int cip = ik->ast && ik->ast->tip == DUGUM_ISLEV && ik->ast->veri.islev.ciplak_mi;
            fprintf(g->out,   /* D-940: çıplak işlev → env işareti (ρ'suz çağrılır) */
                "  %%%d = insertvalue { ptr, ptr } %%%d, ptr %s, 1\n", r, t0,
                cip ? FAT_CIPLAK_ENV : "null");
            IfadeSonuc s = { r, "{ ptr, ptr }", 0, 0 };
            return s;
        }
        /* D-252: küresel değişken → @ad'den load (mutable global; sabit gibi
         * inline DEĞİL). Erişim güvensiz-only (checker E010 enforce etti). */
        SabitKayit *ku = kuresel_coz(g, d);   /* [D-893] */
        if (ku) {
            const char *ir = ku->tip ? ast_tip_to_ir(g, ku->tip) : "i32";
            if (!ir) ir = "i32";
            int r = yeni_reg(g);
            fprintf(g->out, "  %%%d = load %s, ptr @", r, ir);
            yerel_ad_yaz(g->out, ku->ad, ku->ad_uz);
            fputc('\n', g->out);
            IfadeSonuc s = { r, ir, 0, 0};
            return s;
        }
        /* Ust duzey sabit mi? Deger ifadesini inline et. Boylece ayni
         * dosyadaki ve `kullan` ile yuklenen sabitler codegen'de cozulur
         * (cross-file "; HATA: tanimsiz tanimlayici" sorununun kok cozumu). */
        /* [D-583] Resolver bu adi bir MODUL uyesine bagladiysa once
         * mangled adi ara (cagri yolunun aynasi, ~4886). Duz ad fallback'i
         * korunur: legacy duzlestirme ve ayni dosya sabitleri oradan gelir. */
        SabitKayit *sk = NULL;
        if (d->cozum_kategori == COZUM_MODUL_UYESI && d->cozum_modul_onek) {
            int muz = 0;
            const char *mangled = modul_mangle(g, d->cozum_modul_onek,
                d->cozum_modul_onek_uz, d->veri.tanimlayici.metin,
                d->veri.tanimlayici.uzunluk, &muz);
            if (mangled) sk = sabit_bul(g, mangled, muz);
        }
        if (!sk) sk = sabit_bul(g, d->veri.tanimlayici.metin,
                                d->veri.tanimlayici.uzunluk);
        if (sk && sk->deger) {
            const char *sb = beklenen;
            if (!sb && sk->tip) sb = ast_tip_to_ir(g, sk->tip);
            return ifade_uret(g, sk->deger, sb);
        }
        return hata(g, "tanimsiz tanimlayici");
    }
    int r = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n",
            r, i->llvm_tip, i->reg_no);
    IfadeSonuc s = { r, i->llvm_tip, i->isaretsiz, i->metin_mi };   /* [D-449] */
    return s;
}

/* Karsilastirma op kodu -> LLVM icmp predicate (signed) */
static const char *icmp_pred(Operator op) {
    switch (op) {
        case OP_ESIT:        return "eq";
        case OP_ESIT_DEGIL:  return "ne";
        case OP_KUCUK:       return "slt";
        case OP_BUYUK:       return "sgt";
        case OP_KUCUK_ESIT:  return "sle";
        case OP_BUYUK_ESIT:  return "sge";
        default:             return NULL;
    }
}

/* D-005: isaretsiz (dtamN) karsilastirma — u-pred'ler. Onceki durum:
 * dtam8 200 > 100 signed icmp'le (-56 > 100) YANLIS donuyordu. */
static const char *icmp_pred_u(Operator op) {
    switch (op) {
        case OP_ESIT:        return "eq";
        case OP_ESIT_DEGIL:  return "ne";
        case OP_KUCUK:       return "ult";
        case OP_BUYUK:       return "ugt";
        case OP_KUCUK_ESIT:  return "ule";
        case OP_BUYUK_ESIT:  return "uge";
        default:             return NULL;
    }
}

/* fcmp predicate (ordered) */
static const char *fcmp_pred(Operator op) {
    switch (op) {
        case OP_ESIT:        return "oeq";
        case OP_ESIT_DEGIL:  return "one";
        case OP_KUCUK:       return "olt";
        case OP_BUYUK:       return "ogt";
        case OP_KUCUK_ESIT:  return "ole";
        case OP_BUYUK_ESIT:  return "oge";
        default:             return NULL;
    }
}

static int tip_kesirli_mi(const char *ir) {
    if (!ir) return 0;
    if (strcmp(ir, "float") == 0 || strcmp(ir, "double") == 0) return 1;
    /* SIMD Spec V1: vektör IR tip "<N x float>" / "<N x double>" de kesirli */
    if (ir[0] == '<') {
        /* Suffix "x float>" veya "x double>" arar */
        const char *fp = strstr(ir, " x float>");
        const char *dp = strstr(ir, " x double>");
        if (fp || dp) return 1;
    }
    return 0;
}

/* SIMD Spec V1: IR tip vektör mi? ("<N x T>" formatı) */
static int tip_vektor_ir_mi(const char *ir) {
    return ir && ir[0] == '<' && strstr(ir, " x ") != NULL;
}

/* Beklenen tip 'metin' veya 'ptr' ise string literal pointer'a yukselt */
static IfadeSonuc metin_lit_uret(LlvmGen *g, const Dugum *d) {
    StrKayit *s = str_bul(g, d);
    if (!s) return hata(g, "metin literal kayitsiz");
    int r = yeni_reg(g);
    fprintf(g->out,
        "  %%%d = getelementptr [%d x i8], ptr @.str.%d, i32 0, i32 0\n",
        r, s->byte_uz + 1, s->id);
    IfadeSonuc res = { r, "ptr", 0, 1 };   /* [D-449] literal = metin */
    return res;
}

/* DUGUM_YAPI_OLUSTUR -> alloca + GEP/store alanlar + load struct value */
static IfadeSonuc yapi_olustur_uret(LlvmGen *g, const Dugum *d) {
    YapiKayit *y = yapi_bul(g, d->veri.yapi_olustur.tip_ad,
                             d->veri.yapi_olustur.tip_ad_uzunluk);
    if (!y) return hata(g, "yapi tipi bilinmiyor");

    /* Tip stringi: "%Ad" (Türkçe ad ise quote'lu — yapi_ad_ir). */
    const char *yapi_ir = yapi_ad_ir(g, y->ad, y->ad_uz);

    /* D-307: generic yapı construction — beklenen_tip (Kutu<metin>) mangled
     * tipi (%Kutu$ptr) + subst verir. Böylece alloca/GEP/store per-instantiation
     * tipiyle, alan tipleri (T→arg) doğru çözülür. Subst fn sonunda geri alınır. */
    TipSubst *mono_eski_subst = g->substler;
    if (y->ast && y->ast->tip == DUGUM_YAPI &&
        y->ast->veri.yapi.tip_param_sayi > 0 && g->beklenen_tip) {
        const char *mir = ast_tip_to_ir(g, g->beklenen_tip);
        MonoTip *mt = mono_tip_bul(g, mir);
        if (mt) { yapi_ir = mir; g->substler = mt->subst; }
    }

    int alloca_r = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", alloca_r, yapi_ir);

    /* Her alan icin: ad ile yapinin alan index'ini bul, GEP+store */
    for (int i = 0; i < d->veri.yapi_olustur.alan_sayi; i++) {
        Dugum *aa = d->veri.yapi_olustur.alanlar[i];
        if (!aa || aa->tip != DUGUM_ALAN_ATAMA) continue;
        const Dugum *alan_tip_d = NULL;
        int idx = yapi_alan_indeksi(y, aa->veri.alan_atama.ad,
                                     aa->veri.alan_atama.ad_uzunluk,
                                     &alan_tip_d);
        if (idx < 0) {
            fprintf(g->out, "  ; HATA: alan bulunamadi\n");
            continue;
        }
        const char *alan_ir = ast_tip_to_ir(g, alan_tip_d);
        /* [D-044] Alan tipini beklenen_tip kanalına koy: Dizi<T> alanına `[]`/
         * `[...]` verilince DIZI_OLUSTUR heap KdlDizi üretsin (stack değil). */
        const Dugum *eski_bt = g->beklenen_tip;
        g->beklenen_tip = alan_tip_d;
        IfadeSonuc deger = ifade_uret(g, aa->veri.alan_atama.deger, alan_ir);
        g->beklenen_tip = eski_bt;
        int dr = deger.reg;
        if (!tip_kesirli_mi(alan_ir) && !tip_kesirli_mi(deger.tip)
            && tip_genisligi(alan_ir) > 0 && tip_genisligi(deger.tip) > 0) {
            dr = int_donustur(g, deger.reg, deger.tip, alan_ir);
        }
        int gep_r = yeni_reg(g);
        fprintf(g->out, "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 %d\n",
                gep_r, yapi_ir, alloca_r, idx);
        fprintf(g->out, "  store %s %%%d, ptr %%%d\n", alan_ir, dr, gep_r);
    }

    /* Struct degerini yukle (by-value akis icin) */
    int load_r = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", load_r, yapi_ir, alloca_r);
    g->substler = mono_eski_subst;   /* D-307: subst geri al */
    IfadeSonuc s = { load_r, yapi_ir, 0, 0};
    return s;
}

/* DUGUM_ERISIM -> struct value uzerinde extractvalue, ptr uzerinde GEP+load */
/* ===================================================================
 * D-309 — ρ_sahip POZİTİF hapsedilme (confinement) kanıtı
 * -------------------------------------------------------------------
 * ρ_sahip yalnız DİZİ tahsislerini taşır: ρ-ABI'de `kdl_dizi_*` ilk argüman
 * olarak ρ alır; metin/closure/bölge_al ρ ALMAZ (global bölge — F4.1). Bir
 * ρ_sahip işaretçisinin görevi aşabildiği yollar ÖLÇÜLDÜ (adversarial):
 *   (1) görev DÖNÜŞÜ   — join sonucu çağırana taşır,
 *   (2) KANAL           — CANLI kaçış (ölçüldü: dizi gönder → join sonrası oku),
 *   (3) küresele yazma  — KAPALI (E011: küresel yalnız skaler),
 *   (4) yakalanan değişkene yazma — env KOPYASI, dışarı sızmaz.
 *
 * Kanıt POZİTİFTİR: escape DFA'nın "kaçış bulamadım"ına GÜVENMEZ; her koşul
 * inşa-gereği sound. Kanıtlanamayan her şey DENY (ρ_sahip sızdırılır = eski
 * güvenli davranış). Bilinmeyen AST düğüm tipi de DENY (`default:`) — dile
 * yeni düğüm eklenirse kanıt sessizce unsound olmaz, sadece muhafazakârlaşır.
 *   P1  gövdedeki her `ver e` için e KANITLI skaler,
 *   P2  erişilebilir kümede `kanal_gönder(k, e)` varsa e KANITLI skaler,
 *   P3  erişilebilir kümede iç-içe `görev_başlat` YOK (iç görev ρ'yu env'inde
 *       tutup dış join'i aşabilir),
 *   P4  her çağrı hedefi çözülebilir kullanıcı-işlevi ya da built-in; işlev
 *       DEĞERİ üzerinden dolaylı çağrı DENY (gövdesi bilinmez).
 *   P5  [D-807] erişilebilir kümede `kanal_al(k)` varsa k'nin yükü KANITLI
 *       skaler (alınan işaretçi paylaşılır; büyütülürse ρ_sahip ona yazılır).
 *   P6  [D-808] erişilebilir kümede bir dizi BÜYÜTÜLÜYORSA (`dizi_ekle`,
 *       `dizi_kapasite_ayarla`) ya da bir nesneye kanıtlı-skaler OLMAYAN değer
 *       YAZILIYORSA (`dizi_yaz`, `x[i] = v`, `s.a = v`, `*p = v`), hedef görevin
 *       KENDİ ayırdığı taze bir dizinin bağlaması olmalı. P1-P5 ρ_sahip
 *       işaretçisinin görevden ÇIKIŞINI soruyordu; bu yol, dışarıdan gelen bir
 *       nesnenin ρ_sahip'i GÖSTERMEYE başlamasıdır (D-505 yakalamayı ADA göre
 *       taşır, aynı nesnenin takma adlarını göremez).
 * =================================================================== */

#define RHO_MAX_GORULEN 64   /* call-graph kapanışı: ziyaret edilen fn tavanı */
#define RHO_MAX_YEREL   64   /* [D-808] P6 tablo tavanı (taşan bildirim hedef OLAMAZ) */

typedef struct {
    LlvmGen *g;
    const Dugum *gorulen[RHO_MAX_GORULEN];   /* döngü kırıcı (özyineleme) */
    int gorulen_sayi;
    int ihlal;                               /* 1 = kanıt düştü */
    /* [D-808] P6: yürüyüşte görülen TAZE dizi bildirimleri (görevin kendi nesneleri),
     * yerel hedef kabul edilen bağlamalar ve taze olmayan değerle YENİDEN atanan
     * (takma ad olabilecek) bağlamalar. İki liste sıra bağımsızlığı içindir: hangisi
     * önce görülürse görülsün ikincisi çelişkiyi yakalar. */
    const Dugum *yerel[RHO_MAX_YEREL];
    int yerel_sayi;
    const Sembol *hedef[RHO_MAX_YEREL];
    int hedef_sayi;
    const Sembol *zehir[RHO_MAX_YEREL];
    int zehir_sayi;
} RhoConfineCtx;

/* TipBilgisi işaretçi-benzeri mi? Bilinmeyen/çözülemeyen → 1 (DENY tarafı). */
static int rho_tip_isaretci_benzeri(const TipBilgisi *t) {
    if (!t) return 1;
    switch (t->kategori) {
        /* Skaler: değer olarak kopyalanır, ρ'ya iç-işaretçi taşımaz. */
        case TIP_TAM8:  case TIP_TAM16:  case TIP_TAM32:  case TIP_TAM64:
        case TIP_DTAM8: case TIP_DTAM16: case TIP_DTAM32: case TIP_DTAM64:
        case TIP_KESIRLI32: case TIP_KESIRLI64:
        case TIP_MANTIKSAL: case TIP_KARAKTER: case TIP_BOS:
            return 0;
        default:
            return 1;   /* dizi/metin/yapı/referans/görev/kanal/... + bilinmeyen */
    }
}

/* Çağrı hedefinin adı (TANIMLAYICI/YOL); dolaylı çağrıda NULL. */
static const char *rho_cagri_adi_ileri(const Dugum *hedef, int *uz) {
    if (!hedef) return NULL;
    if (hedef->tip == DUGUM_TANIMLAYICI) {
        *uz = hedef->veri.tanimlayici.uzunluk;
        return hedef->veri.tanimlayici.metin;
    }
    if (hedef->tip == DUGUM_YOL) {
        *uz = hedef->veri.yol.sag_ad_uzunluk;
        return hedef->veri.yol.sag_ad;
    }
    return NULL;
}

/* LLVM IR tipi skaler mi? ptr / %Yapi / {agg} → hayır. */
static int rho_skaler_ir(const char *t) {
    if (!t || !*t) return 0;
    if (strcmp(t, "ptr") == 0) return 0;
    if (t[0] == '%' || t[0] == '{') return 0;
    if (strcmp(t, "float") == 0 || strcmp(t, "double") == 0) return 1;
    return t[0] == 'i';   /* i1/i8/i16/i32/i64 */
}

/* İfade KANITLI skaler mi? (1 = kanıtlandı, 0 = kanıtlanamadı → DENY tarafı) */
static int rho_skaler_ifade(LlvmGen *g, const Dugum *d) {
    if (!d) return 0;
    switch (d->tip) {
        case DUGUM_TAM: case DUGUM_KESIRLI:
        case DUGUM_MANTIKSAL: case DUGUM_KARAKTER:
            return 1;
        case DUGUM_TANIMLAYICI:
            /* Çözülmüş sembolün tipi skalerse kanıtlı; çözülmemişse DENY. */
            return d->cozum_sembol && !rho_tip_isaretci_benzeri(
                       ((const Sembol *)d->cozum_sembol)->tip);
        case DUGUM_IKILI:
            /* KEMGU'da işaretçi aritmetiği YOK; yine de iki operandı da iste. */
            return rho_skaler_ifade(g, d->veri.ikili.sol) &&
                   rho_skaler_ifade(g, d->veri.ikili.sag);
        case DUGUM_TEKLI:
            if (d->veri.tekli.op == OP_REF || d->veri.tekli.op == OP_REF_DEGISKEN ||
                d->veri.tekli.op == OP_DEREFERANS) return 0;   /* adres/deref → DENY */
            return rho_skaler_ifade(g, d->veri.tekli.operand);
        case DUGUM_INDEKS:
            /* xs[i] — eleman tipi skalerse kanıtlı (kapsayıcının sembol tipinden). */
            {
                const Dugum *n = d->veri.indeks.nesne;
                if (!n || n->tip != DUGUM_TANIMLAYICI || !n->cozum_sembol) return 0;
                const TipBilgisi *kt = ((const Sembol *)n->cozum_sembol)->tip;
                if (!kt || kt->kategori != TIP_DIZI) return 0;
                return !rho_tip_isaretci_benzeri(kt->veri.dizi.eleman);
            }
        case DUGUM_TIP_DONUSTUR:
            return rho_skaler_ifade(g, d->veri.tip_donustur.kaynak);
        case DUGUM_CAGRI: {
            /* Kullanıcı işlevi + BİLDİRİLEN dönüşü skaler → sonuç kopya değer,
             * ρ'ya iç-işaretçi taşımaz. (`|| yardimci(x)` ifade-form gövdesi bu
             * dal olmadan kanıtlanamıyordu.) Built-in / dolaylı → kanıtlanmaz.
             * NOT: bu YALNIZ değerin skalerliğini kanıtlar; çağrılan işlevin
             * gövdesindeki kanal/spawn ihlalleri AYRICA rho_confine_tara'nın
             * call-graph kapanışında denetlenir. */
            int uz = 0;
            const char *ad = rho_cagri_adi_ileri(d->veri.cagri.hedef, &uz);
            if (!ad) return 0;
            IslevKayit *ik = islev_bul(g, ad, uz);
            if (ik) {
                if (ik->generic_mi) return 0;
                return rho_skaler_ir(ik->donus_tip);
            }
            /* [D-811] Ayrılmış dizi yerleşikleri (T024: kullanıcı aynı adı alamaz): dönüşü TANIM
             * GEREĞİ skaler olan `dizi_boyut`/`dizi_kapasite` ve eleman tipi skaler dizide
             * `dizi_al` (INDEKS kuralıyla aynı). Taşıyıcı i64 döndüren yerleşikler (`kanal_al`,
             * `görev_birleştir`) BİLEREK listede yok: yük işaretçi olabilir. `metin_uzunluk` da
             * yok: sembol tablosu yerleşiklerini P4 zaten dolaylı sayıyor (G28). */
            if (d->veri.cagri.hedef->tip != DUGUM_TANIMLAYICI) return 0;
            if ((uz == 10 && memcmp(ad, "dizi_boyut", 10) == 0) ||
                (uz == 13 && memcmp(ad, "dizi_kapasite", 13) == 0)) return 1;
            if (uz == 7 && memcmp(ad, "dizi_al", 7) == 0) {
                const Dugum *n = d->veri.cagri.sayi >= 1 ? d->veri.cagri.argumanlar[0] : NULL;
                if (!n || n->tip != DUGUM_TANIMLAYICI || !n->cozum_sembol) return 0;
                const TipBilgisi *kt = ((const Sembol *)n->cozum_sembol)->tip;
                if (!kt || kt->kategori != TIP_DIZI) return 0;
                return !rho_tip_isaretci_benzeri(kt->veri.dizi.eleman);
            }
            return 0;
        }
        default:
            return 0;   /* erişim/yapı_oluştur/dizi_oluştur/... → kanıtlanmaz */
    }
}

/* [D-808] P6 — değer TAZE bir dizi ayırımı mı (`[..]` literali ya da `dizi_olustur(n)`)?
 * `dizi_olustur` ayrılmış yerleşiktir (T024): kullanıcı işlevi o adı alamaz. */
static int rho_taze_dizi(const Dugum *v) {
    if (!v) return 0;
    if (v->tip == DUGUM_DIZI_OLUSTUR) return 1;
    if (v->tip == DUGUM_CAGRI && v->veri.cagri.hedef &&
        v->veri.cagri.hedef->tip == DUGUM_TANIMLAYICI) {
        int uz = 0;
        const char *ad = rho_cagri_adi_ileri(v->veri.cagri.hedef, &uz);
        return ad && uz == 12 && memcmp(ad, "dizi_olustur", 12) == 0;
    }
    return 0;
}

static int rho_sembol_listede(const Sembol *const *l, int n, const Sembol *s) {
    for (int i = 0; i < n; i++) if (l[i] == s) return 1;
    return 0;
}

/* [D-808] P6 — `h` görevin KENDİ ayırdığı bir dizinin bağlaması mı? Kesin çözüm: sembolün
 * bildirimi bu kanıt yürüyüşünde görülmüş bir `değişken` olmalı ve başlatıcısı taze dizi
 * olmalı. Yakalanan bağlamanın bildirimi spawn eden işlevdedir, parametre ise dışarıdan
 * gelir → ikisi de hedef OLAMAZ. Kabul edilen bağlama `hedef`e yazılır: sonradan görülen
 * taze olmayan yeniden atama (`x = d`) da ihlaldir. */
static int rho_yerel_hedef(RhoConfineCtx *c, const Dugum *h) {
    if (!h || h->tip != DUGUM_TANIMLAYICI || !h->cozum_sembol) return 0;
    const Sembol *s = (const Sembol *)h->cozum_sembol;
    if (s->kategori != SEMBOL_DEGISKEN || !s->ast_dugumu) return 0;
    int gorulen = 0;
    for (int i = 0; i < c->yerel_sayi && !gorulen; i++) gorulen = c->yerel[i] == s->ast_dugumu;
    if (!gorulen) return 0;
    if (rho_sembol_listede(c->zehir, c->zehir_sayi, s)) return 0;
    if (!rho_sembol_listede(c->hedef, c->hedef_sayi, s)) {
        if (c->hedef_sayi >= RHO_MAX_YEREL) return 0;
        c->hedef[c->hedef_sayi++] = s;
    }
    return 1;
}

/* [D-808] P6 — işaretçi-benzeri bağlama taze olmayan bir değerle YENİDEN atandı: artık
 * dışarıdaki bir nesnenin takma adı olabilir. Daha önce yerel hedef kabul edildiyse kanıt
 * düşer; kaydedilemezse (tablo dolu) de düşer — unutulan zehir sağlamsızlık olurdu. */
static void rho_zehirle(RhoConfineCtx *c, const Dugum *h) {
    if (!h || h->tip != DUGUM_TANIMLAYICI || !h->cozum_sembol) return;
    const Sembol *s = (const Sembol *)h->cozum_sembol;
    if (!rho_tip_isaretci_benzeri(s->tip)) return;   /* skaler bağlama hedef olamaz */
    if (rho_sembol_listede(c->hedef, c->hedef_sayi, s)) { c->ihlal = 1; return; }
    if (rho_sembol_listede(c->zehir, c->zehir_sayi, s)) return;
    if (c->zehir_sayi >= RHO_MAX_YEREL) { c->ihlal = 1; return; }
    c->zehir[c->zehir_sayi++] = s;
}

static void rho_confine_tara(RhoConfineCtx *c, const Dugum *d);

static void rho_confine_liste(RhoConfineCtx *c, Dugum **l, int n) {
    for (int i = 0; i < n; i++) rho_confine_tara(c, l[i]);
}

static void rho_confine_tara(RhoConfineCtx *c, const Dugum *d) {
    if (!d || c->ihlal) return;
    switch (d->tip) {
        /* --- yaprak / zararsız --- */
        case DUGUM_TAM: case DUGUM_KESIRLI: case DUGUM_METIN:
        case DUGUM_KARAKTER: case DUGUM_MANTIKSAL: case DUGUM_BOS:
        case DUGUM_TANIMLAYICI: case DUGUM_YOL:
            return;

        /* --- P1: dönüş kanıtlı skaler olmalı --- */
        case DUGUM_VER:
            if (d->veri.ver.deger && !rho_skaler_ifade(c->g, d->veri.ver.deger)) {
                c->ihlal = 1; return;
            }
            rho_confine_tara(c, d->veri.ver.deger);
            return;

        /* --- P2/P3/P4: çağrılar --- */
        case DUGUM_CAGRI: {
            int uz = 0;
            const char *ad = rho_cagri_adi_ileri(d->veri.cagri.hedef, &uz);
            if (!ad) { c->ihlal = 1; return; }   /* P4: dolaylı/hesaplanmış çağrı */
            /* [D-809] P4: hedef bir DEĞİŞKEN/PARAMETRE bağlamasına çözülüyorsa çağrı DOLAYLIDIR
             * — aynı adlı küresel bir işlev olsa bile yerel bağlama onu gölgeler. Aşağıdaki
             * `islev_bul` ADLA arar: yerel kapanış `f` küresel `f`yi gölgelediğinde kanıt küresel
             * `f`nin zararsız gövdesine iniyor, ÇALIŞAN kapanışın gövdesini hiç görmüyordu
             * (ölçüldü: bayrak 1, ASan heap-use-after-free). Yerleşikler ve kullanıcı işlevleri
             * SEMBOL_ISLEV'dir (ya da bağlamasızdır). */
            if (d->veri.cagri.hedef->tip == DUGUM_TANIMLAYICI && d->veri.cagri.hedef->cozum_sembol &&
                ((const Sembol *)d->veri.cagri.hedef->cozum_sembol)->kategori != SEMBOL_ISLEV) {
                c->ihlal = 1; return;
            }

            /* P3: iç-içe görev_başlat — iç görev ρ'yu env'inde tutabilir. */
            if (uz == 14 && memcmp(ad, "g\xc3\xb6rev_ba\xc5\x9f" "lat", 14) == 0) {
                c->ihlal = 1; return;
            }
            /* P2: kanal_gönder(k, e) — e kanıtlı skaler değilse ρ kaçabilir.
             * UZUNLUK 13: "kanal_gönder" 12 karakter ama ö 2 bayt (UTF-8).
             * (14 yazmak testi sessizce geçirmişti — adversarial korpus yakaladı.) */
            if (uz == 13 && memcmp(ad, "kanal_g\xc3\xb6nder", 13) == 0) {
                if (d->veri.cagri.sayi < 2 ||
                    !rho_skaler_ifade(c->g, d->veri.cagri.argumanlar[1])) {
                    c->ihlal = 1; return;
                }
            }
            /* [D-807] P5: kanal_al(k) — alınan değer DIŞARIDAN gelir ve PAYLAŞILIR:
             * gönderim sahipliği taşımaz, gönderen dizisini elinde tutmaya devam eder.
             * Görev işaretçi yükünü büyütürse yeni tampon ρ_sahip'ten ayrılır (D-770:
             * büyüten iş parçacığı bölgenin sahibi değil) ve paylaşılan dizi başlığına
             * yazılır → join'de serbest bırakmak gönderende USE-AFTER-FREE (ölçüldü:
             * ASan heap-use-after-free; ASan'sız exit 42 = SESSİZ). Yük KANITLI skaler
             * değilse DENY. P1-P4 yalnız ρ_sahip işaretçisinin görevden ÇIKIŞINI
             * soruyordu; bu yol, dışarıdan GELEN bir nesneye ρ_sahip yazılmasıdır. */
            if (uz == 8 && memcmp(ad, "kanal_al", 8) == 0) {
                const Dugum *k = d->veri.cagri.sayi >= 1 ? d->veri.cagri.argumanlar[0] : NULL;
                const TipBilgisi *kt = (k && k->tip == DUGUM_TANIMLAYICI && k->cozum_sembol)
                    ? ((const Sembol *)k->cozum_sembol)->tip : NULL;
                if (!kt || kt->kategori != TIP_KANAL ||
                    rho_tip_isaretci_benzeri(kt->veri.kanal.ic)) {
                    c->ihlal = 1; return;
                }
            }
            /* [D-808] P6: dizi BÜYÜTME ve dizi elemanına işaretçi YAZMA yalnız görevin
             * kendi taze dizisine. Büyüme yeni tamponu ρ_sahip'ten ayırır (D-770); dışarıdaki
             * bir dizi (yakalanan + takma adı olan, yardımcının parametresi) o tamponu join'den
             * sonra gösterir → serbest bırakmak USE-AFTER-FREE (ölçüldü: iki derleyicide ASan
             * heap-use-after-free, ASan'sız exit 42 = SESSİZ). Skaler `dizi_yaz` büyütmez. */
            if ((uz == 9 && memcmp(ad, "dizi_ekle", 9) == 0) ||
                (uz == 20 && memcmp(ad, "dizi_kapasite_ayarla", 20) == 0)) {
                if (d->veri.cagri.sayi < 1 ||
                    !rho_yerel_hedef(c, d->veri.cagri.argumanlar[0])) {
                    c->ihlal = 1; return;
                }
            }
            if (uz == 8 && memcmp(ad, "dizi_yaz", 8) == 0) {
                if (d->veri.cagri.sayi < 3 ||
                    (!rho_skaler_ifade(c->g, d->veri.cagri.argumanlar[2]) &&
                     !rho_yerel_hedef(c, d->veri.cagri.argumanlar[0]))) {
                    c->ihlal = 1; return;
                }
            }
            /* Kullanıcı işlevi → gövdesine in (call-graph kapanışı). */
            IslevKayit *ik = islev_bul(c->g, ad, uz);
            if (ik && ik->ast) {
                if (ik->generic_mi) { c->ihlal = 1; return; }  /* mono gövde belirsiz */
                int yeni = 1;
                for (int i = 0; i < c->gorulen_sayi; i++)
                    if (c->gorulen[i] == ik->ast) { yeni = 0; break; }
                if (yeni) {
                    if (c->gorulen_sayi >= RHO_MAX_GORULEN) { c->ihlal = 1; return; }
                    c->gorulen[c->gorulen_sayi++] = ik->ast;
                    rho_confine_tara(c, ik->ast->veri.islev.govde);
                    if (c->ihlal) return;
                }
            } else if (d->veri.cagri.hedef->cozum_sembol) {
                /* Sembol tablosunda VAR ama işlev kaydı YOK → işlev-değerli
                 * değişken (dolaylı çağrı). Built-in'ler COZUM_YOK kalır ve
                 * ρ'yu görevi aşan bir yere yazamaz (kanal/spawn hariç, ikisi
                 * de yukarıda) → güvenli. */
                c->ihlal = 1; return;
            }
            rho_confine_liste(c, d->veri.cagri.argumanlar, d->veri.cagri.sayi);
            return;
        }

        /* --- gövde/deyim yapıları --- */
        case DUGUM_BLOK:
            rho_confine_liste(c, d->veri.blok.deyimler, d->veri.blok.sayi); return;
        case DUGUM_DEGISKEN:
            /* [D-808] P6: taze dizi ile başlatılan bildirim görevin kendi nesnesidir.
             * Tablo doluysa kaydedilmez → o bağlama hedef olamaz (DENY tarafı). */
            if (rho_taze_dizi(d->veri.degisken.deger) && c->yerel_sayi < RHO_MAX_YEREL)
                c->yerel[c->yerel_sayi++] = d;
            rho_confine_tara(c, d->veri.degisken.deger); return;
        case DUGUM_ATAMA: {
            const Dugum *ah = d->veri.atama.hedef, *av = d->veri.atama.deger;
            if (ah && ah->tip == DUGUM_TANIMLAYICI) {
                /* Bağlamayı yeniden atamak dışarı sızmaz (D-309 (4)); ama taze olmayan değer
                 * onu dışarıdaki bir nesnenin TAKMA ADI yapabilir → P6 hedefi olamaz. */
                if (!rho_taze_dizi(av)) { rho_zehirle(c, ah); if (c->ihlal) return; }
            } else if (!rho_skaler_ifade(c->g, av)) {
                /* [D-808] P6: nesneye (indeks/alan/deref) işaretçi YAZMA yalnız görevin taze
                 * dizisinin elemanına (`x[i] = v`). Alan ve deref hedefi izlenmez → DENY. */
                const Dugum *taban = (ah && ah->tip == DUGUM_INDEKS) ? ah->veri.indeks.nesne : NULL;
                if (!rho_yerel_hedef(c, taban)) { c->ihlal = 1; return; }
            }
            rho_confine_tara(c, ah);
            rho_confine_tara(c, av); return;
        }
        case DUGUM_IFADE_DEYIMI:
            rho_confine_tara(c, d->veri.ifade_deyimi.ifade); return;
        case DUGUM_EGER:
            rho_confine_tara(c, d->veri.eger.kosul);
            rho_confine_tara(c, d->veri.eger.gozdoldur);
            rho_confine_tara(c, d->veri.eger.yan); return;
        case DUGUM_IKEN:
            rho_confine_tara(c, d->veri.iken.kosul);
            rho_confine_tara(c, d->veri.iken.govde); return;
        case DUGUM_ICIN:
            rho_confine_tara(c, d->veri.icin.koleksiyon);
            rho_confine_tara(c, d->veri.icin.govde); return;
        case DUGUM_ESLES:
            rho_confine_tara(c, d->veri.esles.deger);
            for (int i = 0; i < d->veri.esles.kol_sayi; i++) {
                const Dugum *kol = d->veri.esles.kollar[i];
                if (kol && kol->tip == DUGUM_ESLES_KOLU)
                    rho_confine_tara(c, kol->veri.esles_kolu.govde);
            }
            return;

        /* --- ifadeler --- */
        case DUGUM_IKILI:
            rho_confine_tara(c, d->veri.ikili.sol);
            rho_confine_tara(c, d->veri.ikili.sag); return;
        case DUGUM_TEKLI:
            rho_confine_tara(c, d->veri.tekli.operand); return;
        case DUGUM_ERISIM:
            rho_confine_tara(c, d->veri.erisim.nesne); return;
        case DUGUM_INDEKS:
            rho_confine_tara(c, d->veri.indeks.nesne);
            rho_confine_tara(c, d->veri.indeks.indeks); return;
        case DUGUM_DIZI_OLUSTUR:
            rho_confine_liste(c, d->veri.dizi_olustur.elemanlar,
                              d->veri.dizi_olustur.sayi); return;
        case DUGUM_YAPI_OLUSTUR:
            for (int i = 0; i < d->veri.yapi_olustur.alan_sayi; i++) {
                const Dugum *aa = d->veri.yapi_olustur.alanlar[i];
                if (aa && aa->tip == DUGUM_ALAN_ATAMA)
                    rho_confine_tara(c, aa->veri.alan_atama.deger);
            }
            return;
        case DUGUM_TIP_DONUSTUR:
            rho_confine_tara(c, d->veri.tip_donustur.kaynak); return;

        default:
            /* Bilinmeyen/ele alınmayan düğüm (lambda, güvensiz, satırici asm,
             * lineer ifadeler, ...) → KANITLANAMADI. Sessiz atlamak unsound
             * olurdu (lambda_serbest_tara'nın `default: return`'ü capture için
             * doğru ama kanıt için DEĞİL). */
            c->ihlal = 1;
            return;
    }
}

/* Görev gövdesi (lambda) ρ_sahip'i hapsediyor mu? 1 = join'de serbest EDİLEBİLİR. */
static int gorev_rho_confined(LlvmGen *g, const Dugum *lambda_d) {
    if (!lambda_d || lambda_d->tip != DUGUM_LAMBDA) return 0;   /* fn değeri → DENY */
    const Dugum *govde = lambda_d->veri.lambda.govde;
    if (!govde) return 0;
    /* P1 (İFADE-FORM): `|| ifade` gövdesinde `ver` DÜĞÜMÜ YOKTUR — gövdenin
     * KENDİSİ dönüş değeridir. Yalnız `ver`e bakmak burada kanıtı UNSOUND
     * yapardı: `görev_başlat(|| [40,2])` ρ_sahip dizisini join'e sızdırır
     * (ölçüldü: bu delik gerçekti, düzeltildi). Blok-form gövdede dönüşler
     * `ver` üzerinden zaten denetleniyor. */
    if (govde->tip != DUGUM_BLOK && !rho_skaler_ifade(g, govde)) return 0;
    RhoConfineCtx c;
    c.g = g; c.gorulen_sayi = 0; c.ihlal = 0;
    c.yerel_sayi = 0; c.hedef_sayi = 0; c.zehir_sayi = 0;   /* [D-808] P6 */
    rho_confine_tara(&c, govde);
    return !c.ihlal;
}

/* [D-902] G43: ALAN ERISIMININ `metin`-ligi. Alan erisimi `metin_mi`yi HIC kurmuyordu → `k.s == "abc"`
 * (hesaplanmis dizgi) ISARETCI karsilastiriyordu: generic OLMAYAN `yapı K { s: metin; }` dahil, iki
 * derleyicide (olculdu: exit 1). D-449 yalniz yerel/parametre/generic T/`için` yollarini kapatmisti.
 * Alicinin TIP DUGUMU kurulur (yerel/parametre tip_ast · ic ice alan · heap dizi elemani · cagri donusu);
 * alan tipi `metin` ise 1; generic yapi alani `T` ise alici tipinin karsilik gelen ARGUMANI (ikame altinda). */
static const Dugum *alici_tip_dugumu(LlvmGen *g, const Dugum *n);
static const char *metod_tip_adi(const Dugum *t, int *uz);
static const Dugum *alan_tip_cozumlu(LlvmGen *g, const Dugum *erisim) {
    const Dugum *rt = alici_tip_dugumu(g, erisim->veri.erisim.nesne);
    while (rt && rt->tip == DUGUM_TIP_REFERANS) rt = rt->veri.tip_referans.hedef_tip;
    int tuz = 0;
    const char *tad = rt ? metod_tip_adi(rt, &tuz) : NULL;
    if (!tad) return NULL;
    YapiKayit *yk = yapi_bul(g, tad, tuz);
    const Dugum *at = yapi_alan_tip_dugumu(yk, erisim->veri.erisim.alan, erisim->veri.erisim.alan_uzunluk);
    if (!at) return NULL;
    if (at->tip == DUGUM_TIP_BASIT && yk->ast && yk->ast->tip == DUGUM_YAPI &&
        rt->tip == DUGUM_TIP_KULLANICI) {
        for (int i = 0; i < yk->ast->veri.yapi.tip_param_sayi && i < rt->veri.tip_kullanici.tip_arg_sayi; i++) {
            const char *tp = yk->ast->veri.yapi.tip_paramlar[i];
            if ((int)strlen(tp) == at->veri.tip_basit.ad_uzunluk &&
                memcmp(tp, at->veri.tip_basit.ad, (size_t)at->veri.tip_basit.ad_uzunluk) == 0)
                return rt->veri.tip_kullanici.tip_arg[i];
        }
    }
    return at;
}
static const Dugum *alici_tip_dugumu(LlvmGen *g, const Dugum *n) {
    if (!n) return NULL;
    switch (n->tip) {
    case DUGUM_TANIMLAYICI: {
        LlvmIsim *vi = isim_bul(g, n->veri.tanimlayici.metin, n->veri.tanimlayici.uzunluk);
        return vi ? vi->tip_ast : NULL;
    }
    case DUGUM_ERISIM: return alan_tip_cozumlu(g, n);
    case DUGUM_INDEKS: return heap_dizi_eleman_ast(g, n->veri.indeks.nesne);
    case DUGUM_CAGRI: {
        IslevKayit *ik = cagri_hedef_kaydi(g, n->veri.cagri.hedef);
        return (ik && ik->ast && !ik->generic_mi) ? ik->ast->veri.islev.donus_tipi : NULL;
    }
    default: return NULL;
    }
}

static IfadeSonuc erisim_uret(LlvmGen *g, const Dugum *d) {
    IfadeSonuc nesne = ifade_uret(g, d->veri.erisim.nesne, NULL);

    /* Yapi tipini cikar: nesne.tip "%Ad" ise yapi adi, "ptr" ise once
     * nesnenin KAYITLI yapi tipi (ref_yapi_ir), yoksa alan-adi arama. */
    YapiKayit *yk = NULL;
    MonoTip *mono_mt = NULL;   /* D-307: mangled generic örnek (%Kutu$ptr) */
    const char *ptr_gep_ir = NULL;   /* D-308: ptr-path mono GEP tipi (%Kutu$ptr) */
    if (nesne.tip && nesne.tip[0] == '%') {
        yk = yapi_bul_ir(g, nesne.tip);
        if (!yk) {
            mono_mt = mono_tip_bul(g, nesne.tip);
            if (mono_mt && mono_mt->ast->tip == DUGUM_YAPI) {
                yk = yapi_bul(g, mono_mt->ast->veri.yapi.ad,
                              mono_mt->ast->veri.yapi.ad_uzunluk);
            }
        }
    } else {
        /* D-029 fix: nesne TANIMLAYICI ise (&Yapi param/lokal) kayitli yapi
         * tipini kullan — global alan-adi tahmini iki yapi ayni alan adini
         * paylasinca YANLIS yapiya cozuyordu (t.ad -> U.ad alan 0 -> t.kind). */
        const Dugum *nd = d->veri.erisim.nesne;
        if (nd && nd->tip == DUGUM_TANIMLAYICI) {
            LlvmIsim *vi = isim_bul(g, nd->veri.tanimlayici.metin,
                                    nd->veri.tanimlayici.uzunluk);
            if (vi && vi->ref_yapi_ir) {
                yk = yapi_bul_ir(g, vi->ref_yapi_ir);
                /* D-308: &Kutu<metin> pointee'si mangled mono tip (%Kutu$ptr) →
                 * yapi_bul_ir bulamaz (mono registry'de). mono_tip_bul + base yapı.
                 * ptr_gep_ir=mangled → GEP/load DOĞRU layout (aksi halde %Kutu base
                 * {i32} ile GEP → pointer i32'ye kırpılırdı, sessiz miscompile). */
                if (!yk) {
                    mono_mt = mono_tip_bul(g, vi->ref_yapi_ir);
                    if (mono_mt && mono_mt->ast->tip == DUGUM_YAPI) {
                        yk = yapi_bul(g, mono_mt->ast->veri.yapi.ad,
                                      mono_mt->ast->veri.yapi.ad_uzunluk);
                        ptr_gep_ir = vi->ref_yapi_ir;
                    }
                }
            }
        }
        /* Son care (yapi tipi bilinmiyorsa): alan-adi arama (geriye uyum). */
        for (YapiKayit *y = g->yapilar; y && !yk; y = y->sonraki) {
            if (yapi_alan_indeksi(y, d->veri.erisim.alan,
                                   d->veri.erisim.alan_uzunluk, NULL) >= 0) {
                yk = y;
            }
        }
    }
    if (!yk) return hata(g, "erisim: yapi tipi cozulemedi");

    const Dugum *alan_tip_d = NULL;
    int idx = yapi_alan_indeksi(yk, d->veri.erisim.alan,
                                 d->veri.erisim.alan_uzunluk, &alan_tip_d);
    if (idx < 0) return hata(g, "alan bulunamadi");
    /* D-307: mangled generic örnek ise alan tipini örneğin subst'ıyla çöz
     * (deger: T → arg IR). Subst hemen geri alınır (extractvalue/GEP etkilenmez). */
    TipSubst *mono_eski = g->substler;
    if (mono_mt) g->substler = mono_mt->subst;
    const char *alan_ir = ast_tip_to_ir(g, alan_tip_d);
    g->substler = mono_eski;

    int alan_isz = ast_tip_isaretsiz_mi(alan_tip_d);  /* D-005 */

    /* Struct value ise: extractvalue */
    if (nesne.tip && nesne.tip[0] == '%') {
        int r = yeni_reg(g);
        fprintf(g->out, "  %%%d = extractvalue %s %%%d, %d\n",
                r, nesne.tip, nesne.reg, idx);
        IfadeSonuc s = { r, alan_ir, alan_isz, 0};
        return s;
    }
    /* Ptr ise: GEP + load */
    int gep_r = yeni_reg(g);
    if (ptr_gep_ir) {   /* D-308: mono pointee → mangled tip ile GEP (DOĞRU layout) */
        fprintf(g->out, "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 %d\n",
                gep_r, ptr_gep_ir, nesne.reg, idx);
    } else {
        fprintf(g->out, "  %%%d = getelementptr %%", gep_r);
        yerel_ad_yaz(g->out, yk->ad, yk->ad_uz);
        fprintf(g->out, ", ptr %%%d, i32 0, i32 %d\n", nesne.reg, idx);
    }
    int load_r = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n",
            load_r, alan_ir, gep_r);
    IfadeSonuc s = { load_r, alan_ir, alan_isz, 0};
    return s;
}

/* C-track fix (init-test koku #3) + audit fix #3: `x.alan = v` ve
 * ic ice `a.b.c = v` LVALUE adresi. erisim_uret'in okuma mantigini
 * aynalar ama load YERINE alan ADRESINI (GEP) doner.
 *   - nesne tanimlayici + lokal struct (llvm_tip "%Ad"): alloca
 *     dogrudan struct adresi
 *   - nesne tanimlayici + referans param / ptr ("ptr"): alloca'dan
 *     ptr yukle, yapi tipi alan adina gore cozulur (erisim_uret ile
 *     ayni konservatif arama)
 *   - nesne ERISIM (audit gap #3): ozyineleme — ic alanin ADRESI
 *     taban olur, ic alan tipi ("%Ic") yapi kaydini verir. Onceden
 *     -1 donerdi -> a.b.c = v sessizce dusurulurdu.
 * Donus: alan adresi reg (>=0) + alan_ir_out; cozulemezse -1. */
static int erisim_lvalue(LlvmGen *g, const Dugum *d,
                         const char **alan_ir_out, const Dugum **alan_ast_out) {
    if (!d || d->tip != DUGUM_ERISIM) return -1;
    const Dugum *nesne_d = d->veri.erisim.nesne;
    if (!nesne_d) return -1;

    YapiKayit *yk = NULL;
    const char *taban_ir = NULL;
    MonoTip *mono_mt = NULL;
    int taban_reg = -1;

    if (nesne_d->tip == DUGUM_TANIMLAYICI) {
        LlvmIsim *vi = isim_bul(g, nesne_d->veri.tanimlayici.metin,
                                nesne_d->veri.tanimlayici.uzunluk);
        if (!vi || !vi->llvm_tip) return -1;
        if (vi->llvm_tip[0] == '%') {
            taban_ir = vi->llvm_tip;
            yk = yapi_bul_ir(g, taban_ir);
            taban_reg = vi->reg_no;  /* alloca = struct'in kendisi */
        } else if (strcmp(vi->llvm_tip, "ptr") == 0) {
            /* D-029 fix: &Yapi lokal/param -> kayitli yapi tipi; yoksa
             * son care alan-adi arama (iki yapi ayni alan adi paylasinca
             * eski global arama YANLIS yapiya cozuyordu). */
            taban_ir = vi->ref_yapi_ir;
            if (taban_ir) yk = yapi_bul_ir(g, taban_ir);
            for (YapiKayit *y = g->yapilar; y && !yk && !taban_ir; y = y->sonraki) {
                if (yapi_alan_indeksi(y, d->veri.erisim.alan,
                                       d->veri.erisim.alan_uzunluk,
                                       NULL) >= 0) {
                    yk = y;
                }
            }
            taban_reg = yeni_reg(g);
            fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n",
                    taban_reg, vi->reg_no);
        } else {
            return -1;
        }
    } else if (nesne_d->tip == DUGUM_ERISIM) {
        /* a.b.c: ic erisimin (a.b) ALAN ADRESINI al; tipi struct
         * ("%Ic") olmali ki alan GEP'i kurulabilsin. */
        const char *ic_ir = NULL;
        taban_reg = erisim_lvalue(g, nesne_d, &ic_ir, NULL);
        if (taban_reg < 0 || !ic_ir || ic_ir[0] != '%') return -1;
        taban_ir = ic_ir;
        yk = yapi_bul_ir(g, taban_ir);
    } else if (nesne_d->tip == DUGUM_TEKLI && nesne_d->veri.tekli.op == OP_DEREFERANS
               && nesne_d->veri.tekli.operand
               && nesne_d->veri.tekli.operand->tip == DUGUM_TANIMLAYICI) {
        /* [D-771] C17-001: `(*p).alan = v` — ham isaretcinin GOSTERDIGI yapiya yaz.
         * Onceden bu dal yoktu; cagiran `; atama: erisim hedefi cozulemedi` YORUMUNU
         * yazip atamayi SESSIZCE dusuruyordu (olculdu: GARP'ta IPv4 adresi 0 kaldi). */
        const Dugum *pd = nesne_d->veri.tekli.operand;
        LlvmIsim *vi = isim_bul(g, pd->veri.tanimlayici.metin, pd->veri.tanimlayici.uzunluk);
        if (!vi || !vi->pointee_llvm_tip || vi->pointee_llvm_tip[0] != '%') return -1;
        taban_ir = vi->pointee_llvm_tip;
        yk = yapi_bul_ir(g, taban_ir);
        taban_reg = yeni_reg(g);
        fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n", taban_reg, vi->reg_no);
    } else {
        return -1;
    }
    /* C6-001: okuma yolundaki gibi somut jenerik düzeni ve tip ikamesini koru. */
    if (!yk && taban_ir) {
        mono_mt = mono_tip_bul(g, taban_ir);
        if (mono_mt && mono_mt->ast->tip == DUGUM_YAPI)
            yk = yapi_bul(g, mono_mt->ast->veri.yapi.ad,
                          mono_mt->ast->veri.yapi.ad_uzunluk);
    }
    if (!yk || yk->ast->tip != DUGUM_YAPI) return -1;

    const Dugum *alan_tip_d = NULL;
    int idx = yapi_alan_indeksi(yk, d->veri.erisim.alan,
                                 d->veri.erisim.alan_uzunluk, &alan_tip_d);
    if (idx < 0) return -1;
    TipSubst *eski_subst = g->substler;
    if (mono_mt) g->substler = mono_mt->subst;
    if (alan_ir_out) *alan_ir_out = ast_tip_to_ir(g, alan_tip_d);
    g->substler = eski_subst;
    if (alan_ast_out) *alan_ast_out = alan_tip_d;

    int gep_r = yeni_reg(g);
    fprintf(g->out, "  %%%d = getelementptr ", gep_r);
    if (taban_ir) fprintf(g->out, "%s", taban_ir);
    else {
        fputc('%', g->out);
        yerel_ad_yaz(g->out, yk->ad, yk->ad_uz);
    }
    fprintf(g->out, ", ptr %%%d, i32 0, i32 %d\n", taban_reg, idx);
    return gep_r;
}

/* === C2.5: sonuç/seçimlik tagged-union yardımcıları === */

/* "{i8, T, H}" aggregate IR stringinden idx'inci alanın tipini cikar.
 * Derinlik farkında ({..}, [..], <..> içeren alanlar için). 1=başarı. */
static int agg_alan_ir(const char *agg, int idx, char *out, size_t out_n) {
    if (!agg || agg[0] != '{' || out_n == 0) return 0;
    const char *p = agg + 1;
    int field = 0, depth = 0;
    while (*p == ' ') p++;
    const char *bas = p;
    for (;;) {
        char c = *p;
        if (c == '\0') return 0;
        if (depth == 0 && (c == ',' || c == '}')) {
            if (field == idx) {
                const char *son = p;
                while (son > bas && son[-1] == ' ') son--;
                size_t k = (size_t)(son - bas);
                if (k >= out_n) k = out_n - 1;
                memcpy(out, bas, k);
                out[k] = '\0';
                return 1;
            }
            if (c == '}') return 0;
            field++;
            p++;
            while (*p == ' ') p++;
            bas = p;
            continue;
        }
        if (c == '{' || c == '[' || c == '<') depth++;
        else if (c == '}' || c == ']' || c == '>') depth--;
        p++;
    }
}

/* Yapıcı adı + beklenen sonuç/seçimlik tip düğümü → tag, payload alan indeksi,
 * payload tip düğümü. 1=tanınan yapıcı. payload_field<0 → payload yok (hiç). */
static int yapici_bilgi(const char *yad, int yuz, const Dugum *beklenen,
                        int *tag, int *payload_field,
                        const Dugum **payload_tip) {
    *payload_tip = NULL;
    if (!beklenen) return 0;
    if (beklenen->tip == DUGUM_TIP_SONUC) {
        if (yuz == 5 && memcmp(yad, "tamam", 5) == 0) {
            *tag = 0; *payload_field = 1;
            *payload_tip = beklenen->veri.tip_sonuc.deger_tip; return 1;
        }
        if (yuz == 4 && memcmp(yad, "hata", 4) == 0) {
            *tag = 1; *payload_field = 2;
            *payload_tip = beklenen->veri.tip_sonuc.hata_tip; return 1;
        }
        return 0;
    }
    if (beklenen->tip == DUGUM_TIP_SECIMLIK) {
        if (yuz == 6 && memcmp(yad, "de\xc4\x9f" "er", 6) == 0) {
            *tag = 0; *payload_field = 1;
            *payload_tip = beklenen->veri.tip_secimlik.ic_tip; return 1;
        }
        if (yuz == 4 && memcmp(yad, "hi\xc3\xa7", 4) == 0) {
            *tag = 1; *payload_field = -1; return 1;
        }
        return 0;
    }
    return 0;
}

/* tamam(x)/hata(e)/değer(x)/hiç → {i8 tag, payload...} inline inşa (by-value).
 * yapi_olustur_uret ile aynı desen: alloca + GEP+store + load. */
static IfadeSonuc yapici_uret(LlvmGen *g, const char *yad, int yuz,
                              const Dugum *arg, const Dugum *beklenen) {
    int tag = 0, pf = -1;
    const Dugum *payload_tip = NULL;
    if (!yapici_bilgi(yad, yuz, beklenen, &tag, &pf, &payload_tip)) {
        return hata(g, "sonuc/secimlik yapicisi cozulemedi");
    }
    const char *agg = ast_tip_to_ir(g, beklenen);
    int ar = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n", ar, agg);
    /* tag (alan 0) */
    int gt = yeni_reg(g);
    fprintf(g->out, "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 0\n",
            gt, agg, ar);
    fprintf(g->out, "  store i8 %d, ptr %%%d\n", tag, gt);
    /* payload (alan pf) */
    if (pf >= 0 && arg) {
        const char *pir = ast_tip_to_ir(g, payload_tip);
        if (!pir || strcmp(pir, "void") == 0) pir = "i8";
        const Dugum *eski = g->beklenen_tip;
        g->beklenen_tip = payload_tip;  /* iç içe yapıcı için */
        IfadeSonuc pv = ifade_uret(g, arg, pir);
        g->beklenen_tip = eski;
        int pr = pv.reg;
        if (!tip_kesirli_mi(pir) && !tip_kesirli_mi(pv.tip) &&
            tip_genisligi(pir) > 0 && tip_genisligi(pv.tip) > 0) {
            pr = int_donustur(g, pv.reg, pv.tip, pir);
        }
        int gp = yeni_reg(g);
        fprintf(g->out, "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 %d\n",
                gp, agg, ar, pf);
        fprintf(g->out, "  store %s %%%d, ptr %%%d\n", pir, pr, gp);
    }
    int lr = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", lr, agg, ar);
    IfadeSonuc s = { lr, agg, 0, 0};
    return s;
}

/* Bir eşleş deseni sonuç/seçimlik yapıcı deseni mi? (tamam/hata/değer/hiç) */
static int yapici_desen_mi(const Dugum *desen) {
    const char *ad = NULL; int uz = 0;
    if (!desen) return 0;
    if (desen->tip == DUGUM_DESEN_YAPICI) {
        ad = desen->veri.desen_yapici.ad; uz = desen->veri.desen_yapici.ad_uzunluk;
    } else if (desen->tip == DUGUM_DESEN_TANIMLAYICI) {
        ad = desen->veri.desen_tanimlayici.ad;
        uz = desen->veri.desen_tanimlayici.ad_uzunluk;
    } else {
        return 0;
    }
    if (!ad) return 0;
    return (uz == 5 && memcmp(ad, "tamam", 5) == 0) ||
           (uz == 4 && memcmp(ad, "hata", 4) == 0) ||
           (uz == 6 && memcmp(ad, "de\xc4\x9f" "er", 6) == 0) ||
           (uz == 4 && memcmp(ad, "hi\xc3\xa7", 4) == 0);
}

/* === Capraz-modul jenerik (C): ortak instantiation makinesi ===
 *
 * Asagidaki iki yardimci, generic islev cagrisinin codegen'ini TANIMLAYICI
 * (modul-ici / global) ve YOL (capraz-modul `m::f(...)`) yollari arasinda
 * PAYLASIR. Onceki durum: yalniz TANIMLAYICI yolu specialize ediyordu; YOL
 * yolu (1726+) jenerigi plain @modul.f olarak emit edip clang'da
 * 'use of undefined value' veriyordu (capraz-modul routing GAP'i).
 *
 * Binding-koruma: gislev->veri.islev.ad ZATEN modul-nitelikli ("dizi.ekle")
 * — mangle_et ile "dizi.ekle$i64" uretir; specialize_emit "dizi." onekini
 * aktif_modul_onek olarak kurar (kardes ciplak-ad cagrilari owning-modulun
 * uyelerine cozulur). Use-site baglaminda YENIDEN cozum YOK. */

/* Generic islev'in i. parametresi icin codegen-beklenen IR tipi.
 * Generic-param iceren param (T, *T, &K<T>) -> NULL (T inference arg'in
 * dogal tipinden gelir); somut param -> IR tipi. Non-generic islevde tum
 * paramlar somut sayilir. (TANIMLAYICI yolundaki 2439-2478 ile ozdes
 * mantik; tek dogruluk kaynagi.) */
/* [D-711 turbofish] Acik generic argumanlari (`f::<tam64>(..)`) islevin tip
 * parametrelerine IKAME olarak it; ESKI substler'i doner (cagiran geri
 * yukler). Turbofish yoksa ya da sayi uyusmuyorsa hicbir sey itmez. IR'lar
 * DIS baglamda, itmeden ONCE hesaplanir (callee'nin `T`si cagiranin `T`sini
 * golgelemesin). */
static TipSubst *turbofish_subst_it(LlvmGen *g, const Dugum *d,
                                    const Dugum *islevd) {
    TipSubst *eski = g->substler;
    int tf_n = (d && d->tip == DUGUM_CAGRI) ? d->veri.cagri.tip_arg_sayi : 0;
    int tps0 = islevd ? islevd->veri.islev.tip_param_sayi : 0;
    if (tf_n <= 0 || tf_n != tps0) return eski;
    TipSubst *ts = (TipSubst *)arena_ayir_sifir(g->arena,
        sizeof(TipSubst) * (size_t)tps0);
    if (!ts) return eski;
    for (int ti = 0; ti < tps0; ti++) {
        ts[ti].ad = islevd->veri.islev.tip_paramlar[ti];
        ts[ti].ad_uz = (int)strlen(ts[ti].ad);
        ts[ti].ir = ast_tip_to_ir(g, d->veri.cagri.tip_arg[ti]);
        ts[ti].metin_mi = tip_metin_mi_subst(g, d->veri.cagri.tip_arg[ti]);
    }
    for (int ti = 0; ti < tps0; ti++) {
        ts[ti].sonraki = g->substler;
        g->substler = &ts[ti];
    }
    return eski;
}

static const char *generic_param_beklenen(LlvmGen *g, const Dugum *d,
                                          const Dugum *islevd, int i) {
    if (i >= islevd->veri.islev.param_sayi) return NULL;
    const Dugum *pp = islevd->veri.islev.parametreler[i];
    const Dugum *ppt = pp ? pp->veri.parametre.tip : NULL;
    if (!ppt) return NULL;
    /* [D-711 turbofish] ACIK generic argumanli cagri (`f::<tam64>(..)`): generic
     * parametre de SOMUTTUR -> beklenen IR, parametre tipinin acik argumanlarla
     * IKAME edilmis halidir. Literal `92682` boylece i64 dogar (bugun cikarsama
     * onu i32 sayar ve `kare(92682)` tasar). Acik argumanlarin IR'i DIS ikame
     * baglaminda (cagiran specialization'in T'si) hesaplanir — hepsi ONCE
     * hesaplanir, sonra itilir (callee'nin `T`si cagiranin `T`sini golgelemesin). */
    if (d && d->tip == DUGUM_CAGRI && d->veri.cagri.tip_arg_sayi > 0 &&
        d->veri.cagri.tip_arg_sayi == islevd->veri.islev.tip_param_sayi) {
        TipSubst *eski = turbofish_subst_it(g, d, islevd);
        const char *r = ast_tip_to_ir(g, ppt);
        g->substler = eski;
        return r;
    }
    int generic_param_mi = 0;
    if (islevd->veri.islev.tip_param_sayi > 0) {
        for (int gi = 0; gi < islevd->veri.islev.tip_param_sayi; gi++) {
            const char *gp = islevd->veri.islev.tip_paramlar[gi];
            int gp_uz = (int)strlen(gp);
            const Dugum *bak = ppt;
            if (bak->tip == DUGUM_TIP_POINTER) {
                bak = bak->veri.tip_pointer.hedef_tip;
            }
            if (bak && bak->tip == DUGUM_TIP_REFERANS) {
                bak = bak->veri.tip_referans.hedef_tip;
            }
            if (bak && bak->tip == DUGUM_TIP_KULLANICI) {
                generic_param_mi = 1;  /* Liste<T> vb. */
                break;
            }
            if (bak && bak->tip == DUGUM_TIP_BASIT &&
                bak->veri.tip_basit.ad_uzunluk == gp_uz &&
                memcmp(bak->veri.tip_basit.ad, gp, (size_t)gp_uz) == 0) {
                generic_param_mi = 1;
                break;
            }
        }
    }
    if (generic_param_mi) return NULL;
    return ast_tip_to_ir(g, ppt);
}

/* [D-717] Literal dizi argumaninin DOGAL eleman tipi: elemanlarin HEPSI tamsayi
 * literali ise baglamsiz literal kuraliyla (D-630) -- herhangi biri i32'ye
 * sigmiyorsa "i64", degilse "i32"; hepsi kesirli literali ise "double"; aksi
 * (degisken, karisik, bos) NULL = bilinmiyor (eski davranis, default-DENY).
 * Iki cagiran: monomorfizasyon cikarsamasi (Dizi<T> param) ve arguman
 * uretimindeki gecici T ikamesi -- ayni soru iki yerde AYRI yanitlanmasin
 * (D-407). Olculen kusur: `ilk<T>(xs: Dizi<T>)` + `ilk([8589934592])` IKI
 * derleyicide `@ilk$i32` + `i32 8589934592` -> exit 1 (sessiz yanlis cevap). */
static const char *dizi_literal_dogal_eleman(const Dugum *lit) {
    int i, tam = 0, kes = 0, genis = 0;
    if (!lit || lit->tip != DUGUM_DIZI_OLUSTUR || lit->veri.dizi_olustur.sayi <= 0)
        return NULL;
    for (i = 0; i < lit->veri.dizi_olustur.sayi; i++) {
        const Dugum *e = lit->veri.dizi_olustur.elemanlar[i];
        if (!e) return NULL;
        if (e->tip == DUGUM_TAM) {
            uint64_t lv;
            memcpy(&lv, &e->veri.tam.deger, sizeof lv);
            tam++;
            if (lv > 2147483647ULL) genis = 1;
        } else if (e->tip == DUGUM_KESIRLI) {
            kes++;
        } else {
            return NULL;
        }
    }
    if (tam > 0 && kes == 0) return genis ? "i64" : "i32";
    if (kes > 0 && tam == 0) return "double";
    return NULL;
}

/* [D-717] Turbofish'SIZ generic cagrida literal dizi argumani: `xs: Dizi<T>`
 * parametresinin T'sini literalin DOGAL eleman tipine gecici olarak ikame et
 * (turbofish_subst_it'in aynasi). Eski substler'i doner. */
static TipSubst *literal_dizi_subst_it(LlvmGen *g, const Dugum *islevd,
                                       int pi, const Dugum *lit) {
    TipSubst *eski = g->substler;
    const char *dogal = dizi_literal_dogal_eleman(lit);
    if (!dogal || !islevd || pi >= islevd->veri.islev.param_sayi) return eski;
    const Dugum *pp = islevd->veri.islev.parametreler[pi];
    const Dugum *pt = pp ? pp->veri.parametre.tip : NULL;
    if (!pt || pt->tip != DUGUM_TIP_DIZI || !pt->veri.tip_dizi.eleman_tip ||
        pt->veri.tip_dizi.eleman_tip->tip != DUGUM_TIP_BASIT) return eski;
    const Dugum *et = pt->veri.tip_dizi.eleman_tip;
    for (int ti = 0; ti < islevd->veri.islev.tip_param_sayi; ti++) {
        const char *tp = islevd->veri.islev.tip_paramlar[ti];
        if ((int)strlen(tp) == et->veri.tip_basit.ad_uzunluk &&
            memcmp(tp, et->veri.tip_basit.ad, strlen(tp)) == 0) {
            TipSubst *ts = (TipSubst *)arena_ayir_sifir(g->arena, sizeof(TipSubst));
            if (!ts) return eski;
            ts->ad = tp; ts->ad_uz = (int)strlen(tp); ts->ir = dogal; ts->metin_mi = 0;
            ts->sonraki = g->substler;
            g->substler = ts;
            return eski;
        }
    }
    return eski;
}

/* Generic islev cagrisini specialize edip emit et. ALREADY-EVALUATED args
 * alir (her iki yol da kendi beklenen-baglamiyla evaluate eder). gislev =
 * generic islev AST (ad modul-nitelikli olabilir); donus = taban donus IR
 * tipi (ik/mik->donus_tip). Tip args param tiplerinden cikarsanir; mangled
 * ad bekleyenlere eklenir; donus tipi T-substitusyonuyla emit edilir. */
static IfadeSonuc generic_islev_cagri_uret(LlvmGen *g, const Dugum *d,
                                           const Dugum *gislev,
                                           IfadeSonuc *args, int n,
                                           const char *donus,
                                           const char **hazir_tip_args,
                                           const int *hazir_metin) {
    int tps = gislev->veri.islev.tip_param_sayi;
    const char **tip_args = (const char **)arena_ayir(g->arena,
        sizeof(const char *) * (size_t)tps);
    /* [D-449] tip argumanlarinin metin-ligi (IR dizgisi bunu silmez ama
     * "ptr" her seyi ayni gosterir) — arena_ayir_sifir: varsayilan 0. */
    int *tip_args_metin = (int *)arena_ayir_sifir(g->arena,
        sizeof(int) * (size_t)tps);
    /* Her generic param icin: parametrelerde T'yi bulan ilk arg tipinden
     * çıkar */
    for (int ti = 0; ti < tps; ti++) {
        /* [D-900] G42: METOT çağrısında tip argümanları ALICIDAN hesaplanır (çıkarsama atlanır; çağrının
         * `argumanlar`ı alıcıyı içermediği için aşağıdaki döngü indeks kaydırırdı). */
        if (hazir_tip_args) {
            tip_args[ti] = hazir_tip_args[ti];
            if (tip_args_metin && hazir_metin) tip_args_metin[ti] = hazir_metin[ti];
            continue;
        }
        const char *tp = gislev->veri.islev.tip_paramlar[ti];
        int tp_uz = (int)strlen(tp);
        const char *inferred = NULL;
        for (int pi = 0; pi < gislev->veri.islev.param_sayi &&
                           pi < n && !inferred; pi++) {
            const Dugum *p = gislev->veri.islev.parametreler[pi];
            const Dugum *pt = p->veri.parametre.tip;
            if (!pt) continue;
            if (pt->tip == DUGUM_TIP_BASIT) {
                const char *pad = pt->veri.tip_basit.ad;
                int puz = pt->veri.tip_basit.ad_uzunluk;
                if (puz == tp_uz && memcmp(pad, tp, (size_t)tp_uz) == 0) {
                    inferred = args[pi].tip;
                    if (tip_args_metin) {       /* [D-449] */
                        tip_args_metin[ti] = args[pi].metin_mi;
                    }
                }
                continue;
            }
            /* Liste<T> BUG-2 fix: compound param inference. Onceki durum:
             * yalniz duz `v: T` paramdan T cikarsanir, `veri: *T` /
             * `l: &Liste<T>` dusup $i32 default'a iner — bolge_al sizeof'u
             * 4'e duser = SESSIZ HEAP OVERFLOW (probe pF). */
            const Dugum *arg_d = d->veri.cagri.argumanlar[pi];
            /* (a) `veri: *T` param: arg pointee'sinden */
            if (pt->tip == DUGUM_TIP_POINTER &&
                pt->veri.tip_pointer.hedef_tip &&
                pt->veri.tip_pointer.hedef_tip->tip == DUGUM_TIP_BASIT) {
                const Dugum *h = pt->veri.tip_pointer.hedef_tip;
                if (h->veri.tip_basit.ad_uzunluk == tp_uz &&
                    memcmp(h->veri.tip_basit.ad, tp, (size_t)tp_uz) == 0 &&
                    arg_d && arg_d->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *vi = isim_bul(g,
                        arg_d->veri.tanimlayici.metin,
                        arg_d->veri.tanimlayici.uzunluk);
                    if (vi && vi->pointee_llvm_tip) {
                        inferred = vi->pointee_llvm_tip;
                    }
                }
                continue;
            }
            /* [D-535] (c) `xs: Dizi<T>` param: arg'in ELEMAN tipinden.
             * EKSIKTI ve SESSIZ YANLIS CEVAP uretiyordu — olculdu:
             *   islev al_ilk<T>(xs: Dizi<T>, v: T) -> T { ver dizi_al(xs,0); }
             *   Dizi<tam64> + 2^33  ->  call i32 @al_ilk$i32  ->  exit 1
             *   ayni is GENERIC'SIZ ->  exit 42
             * Derleme temiz, link temiz, program KOSUYOR ve YANLIS deger
             * veriyor. D-411'in "fallback yanlissa hata GURULTULU kalir,
             * sessiz yanlis cevaba donusmez" iddiasi BU SEKILDE CURUDU.
             * ⚠ `Dizi<T>` stdlib/dizi.kem'in TAMAMININ dayandigi sekildir —
             *   (a) `*T` ve (b) `&Kullanici<T>` zaten vardi, en yaygin olan
             *   yoktu. Yanindaki (a) yorumu bu sinifi zaten "SESSIZ HEAP
             *   OVERFLOW" diye aniyordu.
             * Eleman tipi `eleman_llvm_tip` yan-kanalindan gelir (D-442);
             * yoksa DOKUNMA -> eski i32 fallback (default-DENY). */
            if (pt->tip == DUGUM_TIP_DIZI &&
                pt->veri.tip_dizi.eleman_tip &&
                pt->veri.tip_dizi.eleman_tip->tip == DUGUM_TIP_BASIT) {
                const Dugum *et = pt->veri.tip_dizi.eleman_tip;
                if (et->veri.tip_basit.ad_uzunluk == tp_uz &&
                    memcmp(et->veri.tip_basit.ad, tp, (size_t)tp_uz) == 0 &&
                    arg_d && arg_d->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *vi = isim_bul(g,
                        arg_d->veri.tanimlayici.metin,
                        arg_d->veri.tanimlayici.uzunluk);
                    if (vi && vi->eleman_llvm_tip) {
                        inferred = vi->eleman_llvm_tip;
                    }
                }
                /* [D-717] literal dizi argumani: dogal eleman tipi. */
                if (!inferred && et->veri.tip_basit.ad_uzunluk == tp_uz &&
                    memcmp(et->veri.tip_basit.ad, tp, (size_t)tp_uz) == 0 &&
                    arg_d && arg_d->tip == DUGUM_DIZI_OLUSTUR) {
                    inferred = dizi_literal_dogal_eleman(arg_d);
                }
            }
            /* [D-536] (d) `k: Kutu<T>` param — DEGER olarak generic yapi.
             * (b) YALNIZ `&Kullanici<T>`yi kapsiyordu; deger konumu ACIKTI ve
             * D-535'in AYNI sinifini uretiyordu (olculdu, HER IKI derleyicide):
             *   yapi Kutu<T> { icerik: T; }
             *   islev al<T>(k: Kutu<T>) -> T { ver k.icerik; }
             *   Kutu<tam64> + 2^33 -> @al$i32 (oysa @olustur$i64 DOGRU)
             *   -> exit 1. Derleme temiz, link temiz, program KOSUYOR.
             * Yapi IR'i type-erased oldugu icin T `generic_arg_ir` yan-
             * kanalindan gelir — (b) ile AYNI kaynak, referans soyma adimi yok.
             * Kanal yoksa DOKUNMA -> i32 fallback (default-DENY). */
            if (pt->tip == DUGUM_TIP_KULLANICI &&
                pt->veri.tip_kullanici.tip_arg_sayi == 1 &&
                pt->veri.tip_kullanici.tip_arg[0] &&
                pt->veri.tip_kullanici.tip_arg[0]->tip == DUGUM_TIP_BASIT) {
                const Dugum *ta = pt->veri.tip_kullanici.tip_arg[0];
                if (ta->veri.tip_basit.ad_uzunluk == tp_uz &&
                    memcmp(ta->veri.tip_basit.ad, tp, (size_t)tp_uz) == 0) {
                    if (arg_d && arg_d->tip == DUGUM_TANIMLAYICI) {
                        LlvmIsim *vi = isim_bul(g,
                            arg_d->veri.tanimlayici.metin,
                            arg_d->veri.tanimlayici.uzunluk);
                        if (vi && vi->generic_arg_ir) {
                            inferred = vi->generic_arg_ir;
                        }
                    }
                    /* [D-539] Arg TANIMLAYICI degilse (ic ice cagri:
                     * `al(olustur(b))`) yan-kanal YOK — ama argumanin
                     * DEGERLENDIRILMIS IR tipi zaten `%Kutu$i64`dir ve
                     * MANGLE EDILMIS AD T'yi tasir. Sonek'ten oku.
                     * ⚠ BU BIR "GUZELLESTIRME" DEGILDI: fallback `al$i32`
                     * istiyordu, `%Kutu$i32` HIC ORNEKLENMEDIGI icin tip
                     * OPAK kaliyor -> `Cannot allocate unsized type` =
                     * GECERLI PROGRAM DERLENMIYOR (D-464/D-518 sinifi). */
                    if (!inferred && args[pi].tip) {
                        const char *d1 = strrchr(args[pi].tip, '$');
                        if (d1 && d1[1]) inferred = d1 + 1;
                    }
                    /* [D-902] G43: T'nin `metin`-ligi argumanin TIP DUGUMUNDEN (IR `ptr` metni ayirt etmez).
                     * Yoksa `esit<T>(k: Kutu<T>, x: T) { ver k.v == x; }` + `Kutu<metin>` isaretci
                     * karsilastiriyordu (olculdu: iki derleyicide yanlis). */
                    if (inferred && tip_args_metin) {
                        const Dugum *at = alici_tip_dugumu(g, arg_d);
                        while (at && at->tip == DUGUM_TIP_REFERANS) at = at->veri.tip_referans.hedef_tip;
                        if (at && at->tip == DUGUM_TIP_KULLANICI && at->veri.tip_kullanici.tip_arg_sayi == 1)
                            tip_args_metin[ti] = tip_metin_mi_subst(g, at->veri.tip_kullanici.tip_arg[0]);
                    }
                }
                continue;
            }
            /* (b) `l: &Kullanici<T>` param: arg `&x` -> x'in generic_arg_ir
             * yan-kanali (yapi IR'i type-erased, T'yi tasimaz). */
            if (pt->tip == DUGUM_TIP_REFERANS) {
                const Dugum *ic = pt->veri.tip_referans.hedef_tip;
                if (ic && ic->tip == DUGUM_TIP_KULLANICI &&
                    ic->veri.tip_kullanici.tip_arg_sayi == 1 &&
                    ic->veri.tip_kullanici.tip_arg[0] &&
                    ic->veri.tip_kullanici.tip_arg[0]->tip ==
                        DUGUM_TIP_BASIT) {
                    const Dugum *ta = ic->veri.tip_kullanici.tip_arg[0];
                    if (ta->veri.tip_basit.ad_uzunluk == tp_uz &&
                        memcmp(ta->veri.tip_basit.ad, tp,
                               (size_t)tp_uz) == 0) {
                        /* Arg `&x` (adres-al) ya da ciplak `l` (zaten
                         * &Liste<T> ref-param — ic generic-cagri zinciri). */
                        const Dugum *id_d = NULL;
                        if (arg_d && arg_d->tip == DUGUM_TEKLI &&
                            (arg_d->veri.tekli.op == OP_REF ||
                             arg_d->veri.tekli.op == OP_REF_DEGISKEN) &&
                            arg_d->veri.tekli.operand &&
                            arg_d->veri.tekli.operand->tip ==
                                DUGUM_TANIMLAYICI) {
                            id_d = arg_d->veri.tekli.operand;
                        } else if (arg_d &&
                                   arg_d->tip == DUGUM_TANIMLAYICI) {
                            id_d = arg_d;
                        }
                        if (id_d) {
                            LlvmIsim *vi = isim_bul(g,
                                id_d->veri.tanimlayici.metin,
                                id_d->veri.tanimlayici.uzunluk);
                            if (vi && vi->generic_arg_ir) {
                                inferred = vi->generic_arg_ir;
                            }
                        }
                    }
                }
                continue;
            }
        }
        tip_args[ti] = inferred ? inferred : "i32";
        /* [D-711 turbofish] ACIK argumanlar cikarsamayi EZER (checker'daki
         * gen_bagla "ilk gorulen kazanir" ile ayni karar). IR, DIS ikame
         * baglaminda (g->substler) hesaplanir. Metin-lik de acik tipten gelir
         * (D-449: generic govdede `==` icerik mi isaretci mi). */
        if (d->veri.cagri.tip_arg_sayi == tps) {
            tip_args[ti] = ast_tip_to_ir(g, d->veri.cagri.tip_arg[ti]);
            if (tip_args_metin) {
                tip_args_metin[ti] = tip_metin_mi_subst(g,
                    d->veri.cagri.tip_arg[ti]);
            }
        }
    }
    /* Mangled name */
    const char *mangled = mangle_et(g,
        gislev->veri.islev.ad, gislev->veri.islev.ad_uzunluk,
        tip_args, tps);

    /* Specialization bekleyenlere ekle (henuz emit edilmediyse). Dedup
     * anahtari = modul-nitelikli mangled ad ("dizi.ekle$i64") — ayni
     * specialization birden cok use-site'tan referanslansa da BIR kez. */
    if (!mono_emitlendi(g, mangled)) {
        int z_bekleyen = 0;
        for (BekleyenSpec *b = g->bekleyenler; b; b = b->sonraki) {
            if (strcmp(b->mangled, mangled) == 0) {
                z_bekleyen = 1; break;
            }
        }
        if (!z_bekleyen) {
            BekleyenSpec *bs = (BekleyenSpec *)arena_ayir_sifir(
                g->arena, sizeof(BekleyenSpec));
            if (bs) {
                bs->ast = gislev;
                bs->mangled = mangled;
                bs->tip_arg_sayi = tps;
                const char **kopya = (const char **)arena_ayir(
                    g->arena, sizeof(const char *) * (size_t)tps);
                for (int j = 0; j < tps; j++) kopya[j] = tip_args[j];
                bs->tip_args = kopya;
                if (tip_args_metin) {           /* [D-449] */
                    int *mk = (int *)arena_ayir_sifir(
                        g->arena, sizeof(int) * (size_t)tps);
                    if (mk) {
                        for (int j = 0; j < tps; j++) mk[j] = tip_args_metin[j];
                        bs->tip_args_metin = mk;
                    }
                }
                bs->sonraki = g->bekleyenler;
                g->bekleyenler = bs;
            }
        }
    }

    /* Liste<T> BUG-1 + D1 fix: donus tipi T substitusyonu CALL emisyonundan
     * ONCE hesaplanmali (imza-uyumlu IR). Onceki kod yalniz `-> T` (ciplak
     * DUGUM_TIP_BASIT) durumunu yamiyordu; `-> sonuç<T,E>` / `-> seçimlik<T>`
     * gibi BILESIK generic donusler yamasiz kaliyor ve registered donus_tip'in
     * generic-fallback i32'siyle CALL ediliyor, define ise dogru ptr ile
     * emit edildigi icin clang "result type mismatch" verir. Cozum: donus tipi
     * AST'sini, CALL'in tip_args'i gecici subst baglami olarak push edilmis
     * halde ast_tip_to_ir ile yeniden lower et (DUGUM_TIP_SONUC/SECIMLIK/
     * KULLANICI dallari E=ptr'yi gorur). specialize_emit ile ayni push/pop. */
    const char *donus_t = donus;
    if (gislev->veri.islev.donus_tipi && tps > 0) {
        TipSubst *eski_substler = g->substler;
        for (int ti = 0; ti < tps; ti++) {
            TipSubst *s = (TipSubst *)arena_ayir(g->arena, sizeof(TipSubst));
            if (!s) continue;
            s->ad = gislev->veri.islev.tip_paramlar[ti];
            s->ad_uz = (int)strlen(s->ad);
            s->ir = tip_args[ti];
            s->sonraki = g->substler;
            g->substler = s;
        }
        const char *yeniden = ast_tip_to_ir(g, gislev->veri.islev.donus_tipi);
        g->substler = eski_substler;
        if (yeniden) donus_t = yeniden;
    }
    /* D-257: çıplak callee → C-ABI (ρ param YOK). Çağrıda ρ geçme. */
    int callee_rho = !gislev->veri.islev.ciplak_mi;
    if (strcmp(donus_t, "void") == 0) {
        /* donussuz generic (or. buyu<T>) — void call */
        fputs("  call void @", g->out);
        yerel_ad_yaz(g->out, mangled, (int)strlen(mangled));
        fputs("(", g->out);
        if (callee_rho) fprintf(g->out, "ptr %s", g->rho_ref);   /* V2-F4.2a: ρ (kullanıcı-fn) */
        for (int i = 0; i < n; i++) {
            if (i > 0 || callee_rho) fputs(", ", g->out);
            fprintf(g->out, "%s %%%d", args[i].tip, args[i].reg);
        }
        fputs(")\n", g->out);
        int r0 = yeni_reg(g);
        fprintf(g->out, "  %%%d = add i32 0, 0\n", r0);
        IfadeSonuc s0 = { r0, "i32", 0, 0};
        return s0;
    }
    int r = yeni_reg(g);
    fprintf(g->out, "  %%%d = call %s @", r, donus_t);
    yerel_ad_yaz(g->out, mangled, (int)strlen(mangled));
    fputs("(", g->out);
    if (callee_rho) fprintf(g->out, "ptr %s", g->rho_ref);   /* V2-F4.2a: ρ (kullanıcı-fn) */
    for (int i = 0; i < n; i++) {
        if (i > 0 || callee_rho) fputs(", ", g->out);
        fprintf(g->out, "%s %%%d", args[i].tip, args[i].reg);
    }
    fputs(")\n", g->out);
    IfadeSonuc s = { r, donus_t, 0, 0};
    return s;
}

/* [D-725] `uygula` METOT ADLANDIRMASI: "<Tip>.<metod>". Oncesinde metotlar
 * CIPLAK adla (`@alan`) uretiliyordu -> iki tip ayni metodu tanimlayinca
 * `invalid redefinition of function 'alan'` (olculdu, IKI derleyicide de);
 * cagri yeri de yalniz adla bulup ILK kaydi seciyordu. Tip kontrolu metodu
 * zaten tipe gore cozuyor (uygula_tablosu_method_bul); eksik olan codegen'di.
 * Tip adi: TIP_BASIT ad / TIP_KULLANICI kok TANIMLAYICI (`uygula Cift` ve
 * generic `Cift<A,B>` ikisi de "Cift"); `&T` soyulur. */
static const char *metod_tip_adi(const Dugum *t, int *uz) {
    while (t && t->tip == DUGUM_TIP_REFERANS) t = t->veri.tip_referans.hedef_tip;
    if (!t) return NULL;
    if (t->tip == DUGUM_TIP_BASIT) { *uz = t->veri.tip_basit.ad_uzunluk; return t->veri.tip_basit.ad; }
    if (t->tip == DUGUM_TIP_KULLANICI && t->veri.tip_kullanici.yol &&
        t->veri.tip_kullanici.yol->tip == DUGUM_TANIMLAYICI) {
        *uz = t->veri.tip_kullanici.yol->veri.tanimlayici.uzunluk;
        return t->veri.tip_kullanici.yol->veri.tanimlayici.metin;
    }
    return NULL;
}

static char *metod_ad_kur(LlvmGen *g, const char *tip, int tuz,
                          const char *m, int muz, int *out_uz) {
    char *b = (char *)arena_ayir(g->arena, (size_t)(tuz + muz + 2));
    if (!b) return NULL;
    memcpy(b, tip, (size_t)tuz);
    b[tuz] = '.';
    memcpy(b + tuz + 1, m, (size_t)muz);
    b[tuz + 1 + muz] = '\0';
    *out_uz = tuz + 1 + muz;
    return b;
}

/* Cagri yerinde: alicinin IR tipinden (`%Kare`, mono `%Cift$i32$i32` ya da
 * tirnakli `%"Cift$i32"`) tip adini cikar ve "<Tip>.<m>" kaydini bul. Bulunamazsa
 * (alici `ptr` vb.) ".<m>" ile biten TEK kayit varsa o; yoksa NULL (eski yol). */
/* [D-900] G42: generic uygula metodunun tip argümanları ALICIDAN — metot imzasındaki `kendin` tipi `K<A,B>`
 * (uygula.tip; `&` soyulur), alıcının somut argümanları (1) alıcı bağlamasının annotasyonundan, yoksa (2) alıcının
 * mono IR adından (`%K$i32$ptr`, '$' ile bölünür) okunur ve metodun tip parametresi sırasına (uygula'nın adlarıyla)
 * eşlenir. Çözülemezse NULL → çağıran GÜRÜLTÜLÜ hata verir (sessiz i32 varsayımı = D-897'nin ölçtüğü UB). */
static const char **metot_tip_args(LlvmGen *g, const Dugum *m, const Dugum *nesne,
                                   const char *alici_ir, int **metin_out) {
    const Dugum *kt = m->veri.islev.parametreler[0]->veri.parametre.tip;
    while (kt && kt->tip == DUGUM_TIP_REFERANS) kt = kt->veri.tip_referans.hedef_tip;
    if (!kt || kt->tip != DUGUM_TIP_KULLANICI) return NULL;
    int na = kt->veri.tip_kullanici.tip_arg_sayi, tps = m->veri.islev.tip_param_sayi;
    if (na <= 0 || tps <= 0) return NULL;
    const char **parca = (const char **)arena_ayir_sifir(g->arena, sizeof(char *) * (size_t)na);
    int *pm = (int *)arena_ayir_sifir(g->arena, sizeof(int) * (size_t)na);
    if (!parca || !pm) return NULL;
    int ok = 0;
    if (nesne && nesne->tip == DUGUM_TANIMLAYICI) {
        LlvmIsim *vi = isim_bul(g, nesne->veri.tanimlayici.metin, nesne->veri.tanimlayici.uzunluk);
        const Dugum *at = vi ? vi->tip_ast : NULL;
        while (at && at->tip == DUGUM_TIP_REFERANS) at = at->veri.tip_referans.hedef_tip;
        if (at && at->tip == DUGUM_TIP_KULLANICI && at->veri.tip_kullanici.tip_arg_sayi == na) {
            ok = 1;
            for (int i = 0; i < na && ok; i++) {
                parca[i] = ast_tip_to_ir(g, at->veri.tip_kullanici.tip_arg[i]);
                pm[i] = tip_metin_mi_subst(g, at->veri.tip_kullanici.tip_arg[i]);
                if (!parca[i]) ok = 0;
            }
        }
    }
    if (!ok && alici_ir && alici_ir[0] == '%') {
        const char *d = strchr(alici_ir, '$');
        int i = 0;
        while (d && i < na) {
            const char *bas = d + 1;
            const char *son = strchr(bas, '$');
            int uz = son ? (int)(son - bas) : (int)strlen(bas);
            while (uz > 0 && bas[uz - 1] == '"') uz--;
            char *k = (char *)arena_ayir(g->arena, (size_t)uz + 1);
            if (!k) return NULL;
            memcpy(k, bas, (size_t)uz); k[uz] = 0;
            parca[i++] = k;
            d = son;
        }
        ok = (i == na && !d);
    }
    if (!ok) return NULL;
    const char **ta = (const char **)arena_ayir_sifir(g->arena, sizeof(char *) * (size_t)tps);
    int *tm = (int *)arena_ayir_sifir(g->arena, sizeof(int) * (size_t)tps);
    if (!ta || !tm) return NULL;
    for (int ti = 0; ti < tps; ti++) {
        const char *tp = m->veri.islev.tip_paramlar[ti];
        int tuz = (int)strlen(tp), bulundu = 0;
        for (int i = 0; i < na && !bulundu; i++) {
            const Dugum *a = kt->veri.tip_kullanici.tip_arg[i];
            if (a && a->tip == DUGUM_TIP_BASIT && a->veri.tip_basit.ad_uzunluk == tuz &&
                memcmp(a->veri.tip_basit.ad, tp, (size_t)tuz) == 0) {
                ta[ti] = parca[i]; tm[ti] = pm[i]; bulundu = 1;
            }
        }
        if (!bulundu) return NULL;
    }
    *metin_out = tm;
    return ta;
}

static IslevKayit *metod_kaydi_bul(LlvmGen *g, const char *alici_ir,
                                   const char *ref_tad, int ref_tuz,
                                   const char *m, int muz) {
    /* Alici `ptr` (`k: &Kare`): tip adi degiskenin BILDIRILEN tipinden. */
    if (ref_tad && ref_tuz > 0) {
        int nuz = 0;
        char *ad = metod_ad_kur(g, ref_tad, ref_tuz, m, muz, &nuz);
        if (ad) {
            IslevKayit *k = islev_bul(g, ad, nuz);
            if (k) return k;
        }
    }
    if (alici_ir && alici_ir[0] == '%') {
        const char *a = alici_ir + 1;
        if (*a == '"') a++;
        int tuz = 0;
        while (a[tuz] && a[tuz] != '$' && a[tuz] != '"') tuz++;
        if (tuz > 0) {
            int nuz = 0;
            char *ad = metod_ad_kur(g, a, tuz, m, muz, &nuz);
            if (ad) {
                IslevKayit *k = islev_bul(g, ad, nuz);
                if (k) return k;
            }
        }
    }
    IslevKayit *tek = NULL;
    int adet = 0;
    for (IslevKayit *i = g->islevler; i; i = i->sonraki) {
        if (i->ad_uz > muz + 1 && i->ad[i->ad_uz - muz - 1] == '.' &&
            memcmp(i->ad + i->ad_uz - muz, m, (size_t)muz) == 0 &&
            i->ast && i->ast->veri.islev.param_sayi > 0 &&
            i->ast->veri.islev.parametreler[0]->veri.parametre.kendin_mi) {
            tek = i; adet++;
        }
    }
    return adet == 1 ? tek : NULL;
}

static IfadeSonuc ifade_uret(LlvmGen *g, const Dugum *d,
                              const char *beklenen) {
    if (!d) {
        IfadeSonuc s = { yeni_reg(g), "i32", 0, 0};
        fprintf(g->out, "  %%%d = add i32 0, 0\n", s.reg);
        return s;
    }

    switch (d->tip) {
        case DUGUM_TAM: {
            /* D-630: bağlamsız literal checker ile AYNI kuralla genişletilir
             * (≤2^31-1 → i32, ≤2^63-1 → i64, üstü → i64 İŞARETSİZ). Eskiden
             * daima i32 → `değişken x = 8589934592` SESSİZCE kırpılıyordu. */
            uint64_t lv;
            memcpy(&lv, &d->veri.tam.deger, sizeof lv);
            const char *bagsiz = lv <= 2147483647ULL ? "i32" : "i64";
            int lit_isz = (!beklenen && lv > 9223372036854775807ULL);
            const char *tip = beklenen ? beklenen : bagsiz;
            int w = tip_genisligi(tip);
            int kf = tip_kesirli_mi(tip);
            if (w == 0 && !kf) tip = bagsiz;
            int r = yeni_reg(g);
            if (kf) {
                fprintf(g->out, "  %%%d = fadd %s 0.0, %" PRId64 ".0\n",
                        r, tip, d->veri.tam.deger);
            } else {
                fprintf(g->out, "  %%%d = add %s 0, %" PRId64 "\n",
                        r, tip, d->veri.tam.deger);
            }
            IfadeSonuc s = { r, tip, lit_isz, 0};
            return s;
        }

        case DUGUM_MANTIKSAL: {
            const char *tip = "i1";
            if (beklenen && strcmp(beklenen, "i1") != 0) tip = "i32";
            int r = yeni_reg(g);
            if (strcmp(tip, "i1") == 0) {
                fprintf(g->out, "  %%%d = or i1 %d, 0\n",
                        r, d->veri.mantiksal.deger ? 1 : 0);
            } else {
                fprintf(g->out, "  %%%d = add %s 0, %d\n",
                        r, tip, d->veri.mantiksal.deger ? 1 : 0);
            }
            IfadeSonuc s = { r, tip, 0, 0};
            return s;
        }

        case DUGUM_KARAKTER: {
            int r = yeni_reg(g);
            fprintf(g->out, "  %%%d = add i32 0, %u\n",
                    r, d->veri.karakter.kod_noktasi);
            IfadeSonuc s = { r, "i32", 0, 0};
            return s;
        }

        case DUGUM_KESIRLI: {
            const char *tip = beklenen && tip_kesirli_mi(beklenen)
                ? beklenen : "double";
            int r = yeni_reg(g);
            /* LLVM IR ondalik literali her zaman decimal point gerektirir.
             * %g 2.0'i "2" yapabilir — emin olmak icin formatla, sonra
             * gerekirse ".0" ekle. */
            /* [D-457] "%g" ALTI anlamli basamak verir -> `3.14159265358979`
             * IR'a `3.14159` olarak yaziliyordu: DERLEME ZAMANINDA SESSIZ VERI
             * KAYBI. `kesirli_kisa_bicimle` (ast.c) kisa gidis-donus yapar ve
             * ayni yardimciyi `--ast` dokumu de kullanir (TEK KAYNAK, D-407).
             * 2.0 hala "2" uretir -> asagidaki ".0" eki KORUNUR. */
            char buf[64];
            /* [D-961] `float` baglaminda sabit FLOAT'ta TAM temsil edilebilmeli:
             * LLVM `fadd float 0.0, 0.1`i "floating point constant invalid for
             * type" ile REDDEDER (0.1 float'ta tam degil). `kesirli32 = 0.85`
             * iceren her program (drone_kontrol.kem) LINK-RED'di. Float'a
             * yuvarlanmis degerin kisa gidis-donus ondaligi (0.85000002384185791)
             * hem gecerli hem DEGER-KORUYAN (float'a zaten bu deger yuklenir). */
            double kdeg = d->veri.kesirli.deger;
            if (strcmp(tip, "float") == 0) kdeg = (double)(float)kdeg;
            kesirli_ir_bicimle(kdeg, buf, sizeof(buf));
            fprintf(g->out, "  %%%d = fadd %s 0.0, %s\n", r, tip, buf);
            IfadeSonuc s = { r, tip, 0, 0};
            return s;
        }

        case DUGUM_METIN:
            return metin_lit_uret(g, d);

        case DUGUM_TANIMLAYICI:
            return tanimlayici_yukle(g, d, beklenen);

        case DUGUM_YAPI_OLUSTUR:
            return yapi_olustur_uret(g, d);

        case DUGUM_ERISIM: {
            IfadeSonuc es = erisim_uret(g, d);
            if (!es.metin_mi && es.tip && strcmp(es.tip, "ptr") == 0)   /* [D-902] G43 */
                es.metin_mi = tip_metin_mi_subst(g, alan_tip_cozumlu(g, d));
            return es;
        }

        case DUGUM_YOL: {
            /* C2.7/C3: Cesit::Varyant (bare) → disc/struct. sol TANIMLAYICI
             * (Renk) ya da YOL (m::Renk — çapraz-modül) olabilir. */
            const Dugum *sol = d->veri.yol.sol;
            YapiKayit *yk = cesit_kayit_yoldan(g, sol);
            if (yk) {
                int idx = cesit_varyant_indeksi(yk->ast,
                    d->veri.yol.sag_ad, d->veri.yol.sag_ad_uzunluk);
                if (idx < 0) idx = 0;
                /* payloadsuz çeşit → disc; payload çeşit → struct
                 * (bare varyant: yalnız disc, payload alanları undef). */
                return cesit_yapici_uret(g, yk->ast, idx, NULL, 0);
            }
            /* [D-586] Nitelikli / alias'li MODUL SABITI: `m::K`, `sm::K`.
             * D-583 modul sabitlerini `<onek>.<ad>` ile kaydetti; resolver
             * YOL dugumune de cozum_modul_onek yaziyor (cagri yolu ~4186 ayni
             * bilgiyi kullanir). Binding yoksa noktali ada dus. Oncesinde bu
             * sekil gurultulu reddediliyordu; self-host ise SESSIZCE 0 okuyordu. */
            {
                SabitKayit *sk = NULL;
                if (d->cozum_kategori == COZUM_MODUL_UYESI && d->cozum_modul_onek) {
                    int muz = 0;
                    const char *mangled = modul_mangle(g, d->cozum_modul_onek,
                        d->cozum_modul_onek_uz, d->veri.yol.sag_ad,
                        d->veri.yol.sag_ad_uzunluk, &muz);
                    if (mangled) sk = sabit_bul(g, mangled, muz);
                }
                if (!sk) {
                    char tam_ad[256];
                    int tuz = yol_noktali_ad(d, tam_ad, (int)sizeof(tam_ad));
                    if (tuz > 0) sk = sabit_bul(g, tam_ad, tuz);
                }
                if (sk && sk->deger) {
                    const char *sb = beklenen;
                    if (!sb && sk->tip) sb = ast_tip_to_ir(g, sk->tip);
                    return ifade_uret(g, sk->deger, sb);
                }
            }
            return hata(g, "yol ifadesi desteklenmiyor (cesit disi)");
        }

        case DUGUM_DIZI_OLUSTUR: {
            /* [D-044] Beklenen tip Dizi<T> ise -> HEAP KdlDizi (kdl_dizi_olustur
             * + dizi_ekle), stack [N x T] DEĞİL. değişken-annot dışı bağlamlar
             * (yapı alanı, çağrı argümanı, ver) için kök-fix: önceden bu yol yoktu
             * → struct-field `[]` 0-byte stack alloca olur, dizi_ekle SEGFAULT. */
            if (g->beklenen_tip && g->beklenen_tip->tip == DUGUM_TIP_DIZI) {
                /* [KONSOLIDASYON doc17 × F4.2b] D-044 heap-yolu ortak helper'da
                 * (dizi_literal_heap_emit) — çıplak `[..]` literali dizi_* built-in
                 * arg'ı olarak da aynı heap-yoluna girsin (doc17). F4.2b ρ-yönlendirmesi
                 * helper'ın İÇİNDE (bolge_yerel_yonlendir): heap-zorlama "heap olsun" +
                 * confinement "hangi bölge" = KOMPOZE (anlamca dik). Bu beklenen-tip
                 * DIZI yolunda d kesin-yerel ise ρ_yerel, değilse ρ_caller — eski
                 * inline davranışla IR birebir aynı. */
                return dizi_literal_heap_emit(g, d, NULL,
                    g->beklenen_tip->veri.tip_dizi.eleman_tip);
            }

            /* [e1, e2, ...] -> alloca [N x T] + store + return ptr (stack)
             *
             * SSA register sirasi onemli: alloca emit etmeden once eleman
             * degerlerini hesaplayamayiz cunku alloca_reg = %N rezerve eder
             * ama eleman ifadeleri %N+1 vs uretir. Cozum: ilk elemani once
             * degerlendir (tipini ogren), sonra alloca'yi ayri reg ile yaz.
             * Aslinda en kolay: alloca'yi ilk eleman'dan SONRA tahsis et,
             * yani register sirasinda dogru cikar. */
            int n = d->veri.dizi_olustur.sayi;
            const char *elem_ir = "i32";

            if (n == 0) {
                g->son_stack_eleman_ir = NULL; g->son_stack_eleman_metin = 0;   /* [D-749] */
                g->son_stack_eleman_isz = 0;
                int alloca_r = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca [0 x i8]\n", alloca_r);
                IfadeSonuc s = { alloca_r, "ptr", 0, 0};
                return s;
            }

            /* Once tum elemanlari hesapla — register'lar peshape consume edilir */
            IfadeSonuc *vals = (IfadeSonuc *)arena_ayir(g->arena,
                sizeof(IfadeSonuc) * (size_t)n);
            for (int i = 0; i < n; i++) {
                vals[i] = ifade_uret(g, d->veri.dizi_olustur.elemanlar[i],
                                     i == 0 ? NULL : elem_ir);
                if (i == 0) elem_ir = vals[0].tip;
                if (i == 0) { g->son_stack_eleman_ir = vals[0].tip; g->son_stack_eleman_metin = vals[0].metin_mi;
                              g->son_stack_eleman_isz = vals[0].isaretsiz; }   /* [D-951] */
            }
            /* Simdi alloca */
            int alloca_r = yeni_reg(g);
            fprintf(g->out, "  %%%d = alloca [%d x %s]\n",
                    alloca_r, n, elem_ir);
            /* Store her elemani */
            for (int i = 0; i < n; i++) {
                int er = int_donustur(g, vals[i].reg, vals[i].tip, elem_ir);
                int gepi = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = getelementptr [%d x %s], ptr %%%d, i32 0, i32 %d\n",
                    gepi, n, elem_ir, alloca_r, i);
                fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                        elem_ir, er, gepi);
            }
            IfadeSonuc s = { alloca_r, "ptr", 0, 0};
            return s;
        }

        case DUGUM_INDEKS: {
            /* Adim 3 (B v2): heap dizi tanimlayicisi mi? Eger oyle ise
             * kdl_dizi_al route et. Aksi halde mevcut GEP yolu (stack). */
            const char *pointee_elem = NULL;
            int stack_uzunluk = 0;
            int stack_metin = 0;   /* [D-749] */
            int stack_isz = 0;     /* [D-951] */   /* D-069 Kat.2: sabit stack dizi N (>0 → sınır-kontrol) */
            if (d->veri.indeks.nesne &&
                d->veri.indeks.nesne->tip == DUGUM_TANIMLAYICI) {
                LlvmIsim *vi = isim_bul(g,
                    d->veri.indeks.nesne->veri.tanimlayici.metin,
                    d->veri.indeks.nesne->veri.tanimlayici.uzunluk);
                if (vi && vi->dinamik_dizi_mi) {
                    /* Heap dizi: kdl_dizi_al cagrisi */
                    /* nesne load: %v_load = load ptr, ptr %v_alloca */
                    int v_load = yeni_reg(g);
                    fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n",
                            v_load, vi->reg_no);
                    IfadeSonuc idx = ifade_uret(g, d->veri.indeks.indeks, "i32");
                    int idx_r = int_donustur(g, idx.reg, idx.tip, "i32");
                    const char *et = vi->eleman_llvm_tip
                        ? vi->eleman_llvm_tip : "i32";
                    /* D-087: struct eleman → by-value kdl_dizi_al_yapi. */
                    if (dizi_eleman_struct_mi(et)) {
                        return dizi_struct_al_emit(g, v_load, idx_r, et);
                    }
                    const char *fn = "kdl_dizi_al_tam";
                    /* [D-451] kesirli eleman: tasiyici tamsayi oku + bitcast.
                     * Bu INDEKSLEME yolu (`xs[i]`), `dizi_al` yerlesiginden
                     * AYRI bir kod noktasidir — ikisini de onarmak sart
                     * (olculdu: yalniz yerlesigi onarinca `xs[0]+xs[1]` 44). */
                    const char *kt_ix = dizi_kesirli_tasiyici(et);
                    if (kt_ix) {
                        fn = (strcmp(kt_ix, "i64") == 0)
                             ? "kdl_dizi_al_tam64" : "kdl_dizi_al_tam";
                        int raw = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                            raw, kt_ix, fn, v_load, idx_r);
                        int fr = dizi_bitcast_emit(g, raw, kt_ix, et);
                        IfadeSonuc sf = { fr, et, 0, 0};
                        return sf;
                    }
                    /* [D-708] dar eleman (i8/i16): tasiyici i32 oku + trunc. */
                    if (dizi_dar_mi(et)) {
                        int dr = dizi_dar_oku(g, "kdl_dizi_al_tam", v_load, idx_r, et);
                        IfadeSonuc sd = { dr, et, ast_tip_isaretsiz_mi(vi->eleman_tip_ast), 0};
                        return sd;
                    }
                    if (strcmp(et, "i64") == 0) fn = "kdl_dizi_al_tam64";
                    else if (strcmp(et, "ptr") == 0) fn = "kdl_dizi_al_ptr";
                    int rr = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                        rr, et, fn, v_load, idx_r);
                    /* [D-951] C37-001: i32/i64 eleman da ISARETSIZ olabilir (dtam32/dtam64,
                     * sabitsüre<dtamN>). D-708 yalniz DAR (i8/i16) yolda isaretsizligi
                     * tasiyordu; burada sabit 0 idi -> `a[0] >> 31` ashr, `a[0] olarak
                     * dtam64` sext (olculdu: iki derleyicide de Dizi<dtam32>/<dtam64>
                     * yanlis, yerel degisken dogru). Poly1305 etiketini SESSIZCE bozdu. */
                    IfadeSonuc s = { rr, et,
                        strcmp(et, "ptr") != 0 ? ast_tip_isaretsiz_mi(vi->eleman_tip_ast) : 0, 0};
                    return s;
                }
                /* v1 bölge-container: *T tabani — eleman tipi POINTEE'den
                 * (beklenen/i32 fallback yanlis genislik uretirdi). */
                if (vi && vi->pointee_llvm_tip) {
                    pointee_elem = vi->pointee_llvm_tip;
                }
                /* D-069 Kat.2: sabit stack dizi [N x T] → sınır-kontrol için N */
                if (vi) stack_uzunluk = vi->dizi_uzunluk;
                /* [D-749] annotasyonsuz stack literal: eleman IR'i baglamada
                 * kaydedildi. Onceden `beklenen`/i32'ye dusuyordu: `l = ["a","b"]`
                 * icin `l[1]` isaretciyi i32 okuyup kirpiyordu (olculdu: ASan SEGV). */
                if (vi && !pointee_elem && vi->stack_eleman_ir && vi->dizi_uzunluk > 0) {
                    pointee_elem = vi->stack_eleman_ir;
                    stack_metin = vi->stack_eleman_metin;
                    stack_isz = vi->stack_eleman_isz;
                }
            }
            /* D-085 [YÜKSEK]: TÜRETİLMİŞ heap dizi tabanı (yapı alanı k.xs /
             * işlev dönüşü yap()) → kdl_dizi_al route et. Descriptor'ı (KdlDizi*)
             * düz veri gibi GEP'leme (eski yol sessiz-yanlış/segfault'tu).
             * Skaler/ptr + struct eleman (D-087 by-value yapı). */
            if (d->veri.indeks.nesne &&
                d->veri.indeks.nesne->tip != DUGUM_TANIMLAYICI) {
                const Dugum *elem_ast = heap_dizi_eleman_ast(g,
                    d->veri.indeks.nesne);
                if (elem_ast) {
                    const char *et = ast_tip_to_ir(g, elem_ast);
                    if (!et) et = "i32";
                    IfadeSonuc base = ifade_uret(g, d->veri.indeks.nesne, NULL);
                    IfadeSonuc idx = ifade_uret(g, d->veri.indeks.indeks, "i32");
                    int idx_r = int_donustur(g, idx.reg, idx.tip, "i32");
                    if (dizi_eleman_struct_mi(et)) {
                        return dizi_struct_al_emit(g, base.reg, idx_r, et);
                    }
                    const char *rt = kdl_al_donus_ir(et);
                    int rr = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                        rr, rt, kdl_al_fn(et), base.reg, idx_r);
                    /* [D-951] C37-001: TURETILMIS taban (k.d[0], b[0][0], yap()[0]) de. */
                    IfadeSonuc s = { rr, rt,
                        strcmp(rt, "ptr") != 0 ? ast_tip_isaretsiz_mi(elem_ast) : 0, 0};
                    return s;
                }
            }
            /* arr[i] -> GEP ptr (T*) + load (stack) */
            IfadeSonuc nesne = ifade_uret(g, d->veri.indeks.nesne, NULL);
            IfadeSonuc idx = ifade_uret(g, d->veri.indeks.indeks, "i64");
            int idx_r = int_donustur(g, idx.reg, idx.tip, "i64");
            /* D-069 Kat.2: sabit stack dizi sınır-kontrolü (GEP'ten ÖNCE).
             * `icmp uge` unsigned → negatif (dev unsigned) + i>=N tek seferde.
             * OOB → kdl_panik (temiz durma), aksi GEP+load (bb<ok>).
             * güvensiz blok içinde ATLANIR (opt-out — programcı sorumluluğunda). */
            if (stack_uzunluk > 0 && g->guvensiz_derinlik == 0) {
                int c_r = yeni_reg(g);
                fprintf(g->out, "  %%%d = icmp uge i64 %%%d, %d\n",
                        c_r, idx_r, stack_uzunluk);
                int L_oob = yeni_label(g);
                int L_ok = yeni_label(g);
                fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                        c_r, L_oob, L_ok);
                fprintf(g->out, "bb%d:\n", L_oob);
                fprintf(g->out,
                    "  call void @kdl_panik(ptr @.str.dizi_sinir_panik)\n");
                fprintf(g->out, "  unreachable\n");
                fprintf(g->out, "bb%d:\n", L_ok);
            }
            const char *elem_ir = pointee_elem ? pointee_elem
                                  : (beklenen ? beklenen : "i32");
            int gep_r = yeni_reg(g);
            /* opaque pointer arithmetic: getelementptr T, ptr, idx */
            fprintf(g->out,
                "  %%%d = getelementptr %s, ptr %%%d, i64 %%%d\n",
                gep_r, elem_ir, nesne.reg, idx_r);
            int load_r = yeni_reg(g);
            fprintf(g->out, "  %%%d = load %s, ptr %%%d\n",
                    load_r, elem_ir, gep_r);
            IfadeSonuc s = { load_r, elem_ir, stack_isz, stack_metin};   /* [D-951] */
            return s;
        }

        case DUGUM_IKILI: {
            /* Kampanya seed (b) / D-002 [YUKSEK]: ve/veya KISA-DEVRE.
             * Onceki durum: 'and/or i32' — HER IKI taraf da kosulsuz
             * degerlendiriliyordu; yan etkili sag taraf (cagri) icin
             * SESSIZ-YANLIS semantik. Standart kisa-devre: sol
             * yeterliyse sag hic degerlendirilmez. phi yerine mevcut
             * codegen idiomu olan bellek-slot deseni. Sonuc tipi i1
             * (icmp/degil ile ayni yuzey). */
            if (d->veri.ikili.op == OP_VE || d->veri.ikili.op == OP_VEYA) {
                int ve_mi = (d->veri.ikili.op == OP_VE);
                int slot = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca i1\n", slot);
                int sol_i1 = kosul_i1(g, d->veri.ikili.sol);
                int L_sag = yeni_label(g);
                int L_kisa = yeni_label(g);
                int L_son = yeni_label(g);
                if (ve_mi) {
                    /* sol dogruysa sag belirler; yanlissa sonuc yanlis */
                    fprintf(g->out,
                        "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                        sol_i1, L_sag, L_kisa);
                } else {
                    /* sol dogruysa sonuc dogru; yanlissa sag belirler */
                    fprintf(g->out,
                        "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                        sol_i1, L_kisa, L_sag);
                }
                fprintf(g->out, "bb%d:\n", L_sag);
                int sag_i1 = kosul_i1(g, d->veri.ikili.sag);
                fprintf(g->out, "  store i1 %%%d, ptr %%%d\n",
                        sag_i1, slot);
                fprintf(g->out, "  br label %%bb%d\n", L_son);
                fprintf(g->out, "bb%d:\n", L_kisa);
                fprintf(g->out, "  store i1 %s, ptr %%%d\n",
                        ve_mi ? "false" : "true", slot);
                fprintf(g->out, "  br label %%bb%d\n", L_son);
                fprintf(g->out, "bb%d:\n", L_son);
                int r = yeni_reg(g);
                fprintf(g->out, "  %%%d = load i1, ptr %%%d\n", r, slot);
                IfadeSonuc s = { r, "i1", 0, 0};
                return s;
            }
            const char *cmp_i = icmp_pred(d->veri.ikili.op);
            const char *op_beklenen = cmp_i ? NULL : beklenen;
            /* [D-961] SOLDA kesirli LITERAL, sagda `kesirli32` (`0.5 * x`, `0.05 < x`):
             * literal baglamsiz `double` doguyor, sag `float` → `fmul double %a, %x(float)`
             * = GECERSIZ IR (iki derleyicide de LINK-RED). Literal YAN ETKISIZDIR →
             * once sag uretilir, literal onun tipini alir (D-021'in kesirli aynasi). */
            IfadeSonuc sol, sag;
            const Dugum *ks = d->veri.ikili.sol;
            int sol_kes_lit = ks && (ks->tip == DUGUM_KESIRLI ||
                (ks->tip == DUGUM_TEKLI && ks->veri.tekli.op == OP_NEG &&
                 ks->veri.tekli.operand && ks->veri.tekli.operand->tip == DUGUM_KESIRLI));
            int sag_kes_lit = d->veri.ikili.sag && d->veri.ikili.sag->tip == DUGUM_KESIRLI;
            if (sol_kes_lit && !sag_kes_lit && !(op_beklenen && tip_kesirli_mi(op_beklenen))) {
                sag = ifade_uret(g, d->veri.ikili.sag, op_beklenen);
                sol = ifade_uret(g, d->veri.ikili.sol,
                                 tip_kesirli_mi(sag.tip) ? sag.tip : op_beklenen);
            } else {
                sol = ifade_uret(g, d->veri.ikili.sol, op_beklenen);
                sag = ifade_uret(g, d->veri.ikili.sag, sol.tip);
            }
            /* D-005: operandlardan biri isaretsizse (dtamN) tum islem
             * isaretsiz semantikle yapilir (udiv/urem/lshr/u-pred). */
            int isz = sol.isaretsiz || sag.isaretsiz;
            /* Tipler ayniysa donusum yok; degilse int donusumu (float ile karisma yok) */
            int sag_r = sag.reg;
            if (!tip_kesirli_mi(sol.tip)) {
                sag_r = int_donustur_im(g, sag.reg, sag.tip, sol.tip,
                                        sag.isaretsiz);
            }
            int kesirli = tip_kesirli_mi(sol.tip);
            /* [D-449] `metin` uzerinde ==/!= ICERIK karsilastirir.
             * Oncesinde `icmp eq ptr` yayiliyordu = ISARETCI karsilastirmasi:
             * literaller tekillestirildigi icin literal<->literal TESADUFEN
             * dogru, hesaplanmis metinde SESSIZCE YANLIS (D-440). Ayrica
             * `dizi.kem`in generic aramalari (`icerir<T>`, `bul<T>`,
             * `indeks_bul<T>`) `x == hedef` uzerine kurulu oldugu icin
             * `Dizi<metin>` aramasi TAMAMEN BOZUKTU (olculdu).
             * IKI operand da metin olmali — biri metin digeri ham isaretci ise
             * eski davranis korunur (tip kontrolu zaten karisimi reddeder). */
            if ((d->veri.ikili.op == OP_ESIT ||
                 d->veri.ikili.op == OP_ESIT_DEGIL) &&
                sol.metin_mi && sag.metin_mi) {
                int r_eq = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call i1 @kdl_metin_esit(ptr %%%d, ptr %%%d)\n",
                    r_eq, sol.reg, sag_r);
                if (d->veri.ikili.op == OP_ESIT_DEGIL) {
                    int r_not = yeni_reg(g);
                    fprintf(g->out, "  %%%d = xor i1 %%%d, true\n",
                            r_not, r_eq);
                    r_eq = r_not;
                }
                IfadeSonuc s = { r_eq, "i1", 0, 0 };
                return s;
            }
            if (cmp_i) {
                if (isz) cmp_i = icmp_pred_u(d->veri.ikili.op);
                int r_cmp = yeni_reg(g);
                if (kesirli) {
                    const char *cmp_f = fcmp_pred(d->veri.ikili.op);
                    fprintf(g->out, "  %%%d = fcmp %s %s %%%d, %%%d\n",
                            r_cmp, cmp_f ? cmp_f : "oeq",
                            sol.tip, sol.reg, sag_r);
                } else {
                    fprintf(g->out, "  %%%d = icmp %s %s %%%d, %%%d\n",
                            r_cmp, cmp_i, sol.tip, sol.reg, sag_r);
                }
                IfadeSonuc s = { r_cmp, "i1", 0, 0};
                return s;
            }
            const char *op = NULL;
            switch (d->veri.ikili.op) {
                case OP_ARTI:  op = kesirli ? "fadd" : "add"; break;
                case OP_EKSI:  op = kesirli ? "fsub" : "sub"; break;
                case OP_CARPI: op = kesirli ? "fmul" : "mul"; break;
                case OP_BOLU:
                    op = kesirli ? "fdiv" : (isz ? "udiv" : "sdiv"); break;
                case OP_MOD:
                    op = kesirli ? "frem" : (isz ? "urem" : "srem"); break;
                /* OP_VE/OP_VEYA buraya ULASMAZ — yukarida kisa-devre
                 * dali (D-002) tum ve/veya'yi intercept eder. */
                /* Bit operatorleri — page table / kripto codegen */
                case OP_BIT_VE:      op = "and"; break;
                case OP_BIT_VEYA:    op = "or"; break;
                case OP_BIT_OZVEYA:  op = "xor"; break;
                case OP_SOLA_KAYDIR: op = "shl"; break;
                case OP_SAGA_KAYDIR:
                    /* D-005: isaretsizde mantiksal kaydirma */
                    op = isz ? "lshr" : "ashr"; break;
                default:
                    fputs("  ; ikili op desteklenmiyor\n", g->out);
                    return sol;
            }
            /* [D-502] SIFIRA BOLME KORUYUCUSU — cokmezlik degismezi.
             * OLCULDU (D-501): korumasiz sdiv/srem alti seklin altisinda da
             * SIGFPE (exit 136) veriyordu; tani YOK, panik mesaji YOK, ve duz
             * literal 10/0 bile --check ten temiz geciyordu.
             * MEKANIZMA dizi sinir ihlaliyle BIREBIR (D-069): inline icmp + br
             * + kdl_panik(noreturn) + unreachable. Yeni tani kodu YOK, tip
             * degisikligi YOK — dil zaten dizi icin panik SECMISTI.
             * ⚠ YALNIZ TAMSAYI: kesirli 0-bolme IEEE-754 te TANIMLI (inf/nan),
             *   tuzak DEGIL -> korunmaz.
             * ⚠ SABIT SIFIR-OLMAYAN bolende kontrol YAYILMAZ (yaygin durum;
             *   gereksiz dal). Sifir literalinde YAYILIR ki 10/0 da temiz dursun. */
            if (!kesirli && (d->veri.ikili.op == OP_BOLU || d->veri.ikili.op == OP_MOD)
                && !(d->veri.ikili.sag && d->veri.ikili.sag->tip == DUGUM_TAM
                     && d->veri.ikili.sag->veri.tam.deger != 0)) {
                int z_r = yeni_reg(g);
                fprintf(g->out, "  %%%d = icmp eq %s %%%d, ", z_r, sol.tip, sag_r);
                tip_sabiti_yaz(g, sol.tip, 0);
                fputs("\n", g->out);
                if (sol.tip[0] == '<') {   /* [D-1013] vektor: herhangi bir serit sifirsa panik (once gecersiz IR) */
                    int lane = atoi(sol.tip + 1);
                    int m_r = yeni_reg(g);
                    fprintf(g->out, "  %%%d = bitcast <%d x i1> %%%d to i%d\n", m_r, lane, z_r, lane);
                    z_r = yeni_reg(g);
                    fprintf(g->out, "  %%%d = icmp ne i%d %%%d, 0\n", z_r, lane, m_r);
                }
                int L_z = yeni_label(g);
                int L_ok = yeni_label(g);
                fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                        z_r, L_z, L_ok);
                fprintf(g->out, "bb%d:\n", L_z);
                fprintf(g->out,
                    "  call void @kdl_panik(ptr @.str.sifir_bolme_panik)\n");
                fprintf(g->out, "  unreachable\n");
                fprintf(g->out, "bb%d:\n", L_ok);
            }
            /* [D-513] KAYDIRMA MIKTARI KORUYUCUSU — cokmezlik degismezi.
             * OLCULDU: korumasiz `shl/ashr/lshr` miktar >= bit genisliginde
             * LLVM POISON uretiyordu ve sonuc OPTIMIZASYON SEVIYESINE BAGLIYDI
             * (dort sekilde de -O0 exit=0, -O2 exit=1 — AYNI PROGRAM, AYNI IR).
             * Bu SARMA DEGIL, UB'dir: aritmetik tasma (`add`, nsw/nuw YOK)
             * tanimli sarmadir ve -O0/-O2'de KARARLIDIR; kaydirma degildir.
             * MEKANIZMA sifira bolme (D-502) ve dizi siniri (D-069) ile BIREBIR.
             * Yeni tani kodu YOK, tip degisikligi YOK.
             * ⚠ TEK KARSILASTIRMA YETER: `icmp uge` ISARETSIZ oldugu icin
             *   NEGATIF miktar da (0-1 -> 0xFFFFFFFF) yakalanir.
             * ⚠ SABIT ve ARALIKTA olan miktarda kontrol YAYILMAZ (yaygin durum,
             *   gereksiz dal). Aralik disi sabitte YAYILIR ki `a << 40` da
             *   temiz dursun. */
            if ((d->veri.ikili.op == OP_SOLA_KAYDIR
                 || d->veri.ikili.op == OP_SAGA_KAYDIR)
                && sol.tip && sol.tip[0] == 'i') {
                int genislik = atoi(sol.tip + 1);
                const Dugum *sd = d->veri.ikili.sag;
                int sabit_guvenli = (sd && sd->tip == DUGUM_TAM
                                     && sd->veri.tam.deger >= 0
                                     && sd->veri.tam.deger < genislik);
                if (genislik > 0 && !sabit_guvenli) {
                    int k_r = yeni_reg(g);
                    fprintf(g->out, "  %%%d = icmp uge %s %%%d, %d\n",
                            k_r, sol.tip, sag_r, genislik);
                    int L_k = yeni_label(g);
                    int L_ko = yeni_label(g);
                    fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                            k_r, L_k, L_ko);
                    fprintf(g->out, "bb%d:\n", L_k);
                    fprintf(g->out,
                        "  call void @kdl_panik(ptr @.str.kaydirma_panik)\n");
                    fprintf(g->out, "  unreachable\n");
                    fprintf(g->out, "bb%d:\n", L_ko);
                }
            }
            /* [D-1013] EN KUCUK SAYI / -1: LLVM'de sdiv/srem icin UB'dir. Olculdu: -O2'de COP deger (kosudan kosuya
             * farkli), x86 -O0'da SIGFPE. Dilde tasma SARAR (D-591): x / -1 = 0 - x, x % -1 = 0. z = (bolen == -1);
             * bolen + 2z ile bolunur (-1 -> 1), bolumde sonuc z kadar olumsuzlanir: (q ^ -z) + z. Dalsiz; `select` YOK,
             * cunku KEMGU-OS'un ic arka ucu (ir_elf) onu tanimaz. Sabit bolende yayilmaz. */
            int z = 0;
            if (!kesirli && !isz && (d->veri.ikili.op == OP_BOLU || d->veri.ikili.op == OP_MOD)
                && !(d->veri.ikili.sag && d->veri.ikili.sag->tip == DUGUM_TAM)) {
                int m = yeni_reg(g);
                fprintf(g->out, "  %%%d = icmp eq %s %%%d, ", m, sol.tip, sag_r);
                tip_sabiti_yaz(g, sol.tip, -1);
                z = yeni_reg(g);
                fprintf(g->out, "\n  %%%d = zext ", z);
                if (sol.tip[0] == '<') fprintf(g->out, "<%d x i1>", atoi(sol.tip + 1));
                else fputs("i1", g->out);
                fprintf(g->out, " %%%d to %s\n", m, sol.tip);
                int iki = yeni_reg(g);
                fprintf(g->out, "  %%%d = add %s %%%d, %%%d\n", iki, sol.tip, z, z);
                int b2 = yeni_reg(g);
                fprintf(g->out, "  %%%d = add %s %%%d, %%%d\n", b2, sol.tip, sag_r, iki);
                sag_r = b2;
                if (d->veri.ikili.op == OP_MOD) z = 0;
            }
            int r = yeni_reg(g);
            fprintf(g->out, "  %%%d = %s %s %%%d, %%%d\n",
                    r, op, sol.tip, sol.reg, sag_r);
            if (z) {
                int e = yeni_reg(g);
                fprintf(g->out, "  %%%d = sub %s ", e, sol.tip);
                tip_sabiti_yaz(g, sol.tip, 0);
                fprintf(g->out, ", %%%d\n", z);
                int x = yeni_reg(g);
                fprintf(g->out, "  %%%d = xor %s %%%d, %%%d\n", x, sol.tip, r, e);
                r = yeni_reg(g);
                fprintf(g->out, "  %%%d = add %s %%%d, %%%d\n", r, sol.tip, x, z);
            }
            IfadeSonuc s = { r, sol.tip, isz, 0};
            return s;
        }

        case DUGUM_TEKLI: {
            /* C-track fix (&Struct segfault, D9 bulgusu): OP_REF ve
             * OP_REF_DEGISKEN operandin ADRESINI uretmeli. Onceki durum:
             * asagida "tekli op desteklenmiyor" yorumuna dusup operandin
             * DEGERI donuyordu -> `f(&v)` cagrisinda struct BY-VALUE
             * gecer, callee imzasi `ptr` bekler (opt -verify bunu
             * yakalamaz: imza-uyumsuz direkt cagri gecerli-ama-UB IR),
             * callee ilk 8 byte'i pointer sanip deref eder -> runtime
             * SEGFAULT. Tanimlayici: alloca adresi dogrudan donulur.
             * Diger operandlar (rvalue): degeri temp alloca'ya
             * materyalize edilir — read-only referans semantigi. */
            if (d->veri.tekli.op == OP_REF ||
                d->veri.tekli.op == OP_REF_DEGISKEN) {
                const Dugum *op_d = d->veri.tekli.operand;
                if (op_d && op_d->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *vi = isim_bul(g,
                        op_d->veri.tanimlayici.metin,
                        op_d->veri.tanimlayici.uzunluk);
                    if (vi) {
                        IfadeSonuc s = { vi->reg_no, "ptr", 0, 0};
                        return s;
                    }
                    /* [D-761] C13-002: küresel değişkenin adresi GERÇEK @ad'dır.
                     * Eskiden aşağıdaki geçici-yuva yoluna düşüp DEĞERİN KOPYASININ
                     * adresini veriyordu: `*(&küresel olarak *T) = v` küresele değil
                     * kopyaya yazıyordu (SESSİZ YANLIŞ CEVAP; ölçüldü 349 → exit 93). */
                    SabitKayit *ku = kuresel_coz(g, op_d);   /* [D-893] */
                    if (ku) {
                        int r = yeni_reg(g);
                        fprintf(g->out, "  %%%d = getelementptr i8, ptr @", r);
                        yerel_ad_yaz(g->out, ku->ad, ku->ad_uz);
                        fputs(", i64 0\n", g->out);
                        IfadeSonuc s = { r, "ptr", 0, 0};
                        return s;
                    }
                }
                /* C6-001: değiştirilebilir alan ödüncü kopyaya değil gerçek
                 * yuvaya bağlanır. Salt okunur & için eski geçici yol korunur. */
                if (op_d && op_d->tip == DUGUM_ERISIM &&
                    d->veri.tekli.op == OP_REF_DEGISKEN) {
                    int adres = erisim_lvalue(g, op_d, NULL, NULL);
                    if (adres >= 0) {
                        IfadeSonuc s = { adres, "ptr", 0, 0 };
                        return s;
                    }
                }
                IfadeSonuc v = ifade_uret(g, op_d, NULL);
                int t = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca %s\n", t, v.tip);
                fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                        v.tip, v.reg, t);
                IfadeSonuc s = { t, "ptr", 0, 0};
                return s;
            }
            /* Audit fix #1: OP_DEREFERANS — *p ham pointer YUKU.
             * Onceki durum: "tekli op desteklenmiyor" + ptr DEGERI
             * donerdi -> ret baglaminda gecersiz IR, aritmetikte sessiz
             * yanlis deger. Yuklenecek tip: beklenen (ver/atama/cagri
             * baglamindan forward edilir), yoksa i32 varsayilan. */
            if (d->veri.tekli.op == OP_DEREFERANS) {
                IfadeSonuc p = ifade_uret(g, d->veri.tekli.operand, NULL);
                /* D-265: yük tipi POINTEE'den (operand *tamN → tamN). beklenen
                 * VERİLMEZSE (ör. `*bp == 0` karşılaştırma bağlamı) eski i32
                 * varsayılanı DAR tiplerde YANLIŞ genişlik yüklüyordu (*tam8 → i32,
                 * 4 bayt oku → null-check bozulur; D-264 metin garbling). indeks +
                 * deref-write handler'ları zaten pointee_llvm_tip kullanıyordu; bu
                 * deref-READ gap'iydi. beklenen VERİLİRSE korunur (çağıran o tipi bekler). */
                const char *deref_pointee = NULL;
                int deref_isz = 0;
                if (d->veri.tekli.operand->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *dvi = isim_bul(g,
                        d->veri.tekli.operand->veri.tanimlayici.metin,
                        d->veri.tekli.operand->veri.tanimlayici.uzunluk);
                    if (dvi && dvi->pointee_llvm_tip) {
                        deref_pointee = dvi->pointee_llvm_tip;
                        deref_isz = dvi->pointee_isaretsiz;
                    }
                } else if (d->veri.tekli.operand->tip == DUGUM_TIP_DONUSTUR &&
                           d->veri.tekli.operand->veri.tip_donustur.hedef_tip &&
                           d->veri.tekli.operand->veri.tip_donustur.hedef_tip->tip ==
                               DUGUM_TIP_POINTER) {
                    /* [D-957] C43-006: `*(e olarak *T)` — pointee dönüşümün HEDEF
                     * tipinden. Eksikken yük tipi `beklenen`e düşüyordu; beklenen
                     * "ptr" (Dizi<T>/metin) bilerek dışlandığı için i32 kalıyordu →
                     * `load i32` + `store ptr %<i32>` = geçersiz IR (self doğruydu). */
                    const Dugum *ht = d->veri.tekli.operand->veri.tip_donustur
                                          .hedef_tip->veri.tip_pointer.hedef_tip;
                    const char *pir = ht ? ast_tip_to_ir(g, ht) : NULL;
                    if (pir && strcmp(pir, "void") != 0) {
                        deref_pointee = pir;
                        deref_isz = ast_tip_isaretsiz_mi(ht);
                    }
                }
                /* D-347 ONARIM — ONCELIK TERS CEVRILDI. Eskiden `beklenen`
                 * pointee'ye TERCIH ediliyordu ("cagiran o tipi bekler").
                 * Bu iki AYRI seyi karistiriyordu:
                 *   • pointee tipi = BELLEKTEKI nesnenin GERCEK genisligi,
                 *   • beklenen     = cagiranin istedigi DEGER tipi.
                 * Sonuc: `değişken p: *dtam8; ver (*p) olarak tam64;`
                 * `load i64` uretiyordu — 1 baytlik nesneden 8 BAYT okuma
                 * (sinir-disi okuma + cop deger). Ne hata ne uyari; SESSIZ
                 * YANLIS CEVAP. Gercek etkisi olculdu: DTB magic dogrulamasi
                 * 0x4c004500450044 gibi absurd bir deger gorup basarisiz oldu.
                 * Ayni ders `pointee_llvm_tip` yorumunda indeks oku/yaz icin
                 * ZATEN yaziliydi; deref-READ yolunda uygulanmamisti.
                 * Dogrusu: pointee genisliginde YUKLE, sonra beklenen'e
                 * DONUSTUR (dtamN -> zext, tamN -> sext). Pointee bilinmiyorsa
                 * eski davranis korunur (baska bilgi yok). */
                const char *yuk_tip =
                    deref_pointee ? deref_pointee
                        : ((beklenen && strcmp(beklenen, "ptr") != 0) ? beklenen
                                                                     : "i32");
                int r = yeni_reg(g);
                /* D-248 (GAP-3): güvensiz blokta VOLATILE load (MMIO okuması
                 * clang -O2 tarafından elenmez/yeniden-sıralanmaz). */
                const char *vol = (g->guvensiz_derinlik > 0) ? "volatile " : "";
                fprintf(g->out, "  %%%d = load %s%s, ptr %%%d\n",
                        r, vol, yuk_tip, p.reg);
                /* Yuklenen GERCEK genislikten beklenen tipe donustur.
                 * int_donustur_im tipler esitse no-op'tur (reg aynen doner). */
                if (beklenen && strcmp(beklenen, "ptr") != 0 &&
                    strcmp(beklenen, yuk_tip) != 0 &&
                    yuk_tip[0] == 'i' && beklenen[0] == 'i') {
                    int rc = int_donustur_im(g, r, yuk_tip, beklenen, deref_isz);
                    IfadeSonuc sc = { rc, beklenen, deref_isz, 0};
                    return sc;
                }
                IfadeSonuc s = { r, yuk_tip, deref_isz, 0};
                return s;
            }
            IfadeSonuc op_s = ifade_uret(g, d->veri.tekli.operand, beklenen);
            if (d->veri.tekli.op == OP_NEG) {
                int r = yeni_reg(g);
                if (tip_kesirli_mi(op_s.tip)) {
                    fprintf(g->out, "  %%%d = fsub %s 0.0, %%%d\n",
                            r, op_s.tip, op_s.reg);
                } else {
                    fprintf(g->out, "  %%%d = sub %s 0, %%%d\n",
                            r, op_s.tip, op_s.reg);
                }
                IfadeSonuc s = { r, op_s.tip, 0, 0};
                return s;
            }
            if (d->veri.tekli.op == OP_DEGIL) {
                /* op_s i1 ise xor 1; aksi halde icmp eq 0 */
                int r;
                if (strcmp(op_s.tip, "i1") == 0) {
                    r = yeni_reg(g);
                    fprintf(g->out, "  %%%d = xor i1 %%%d, true\n",
                            r, op_s.reg);
                    IfadeSonuc s = { r, "i1", 0, 0};
                    return s;
                }
                r = yeni_reg(g);
                fprintf(g->out, "  %%%d = icmp eq %s %%%d, 0\n",
                        r, op_s.tip, op_s.reg);
                IfadeSonuc s = { r, "i1", 0, 0};
                return s;
            }
            if (d->veri.tekli.op == OP_BIT_DEGIL) {
                /* ~x = xor TYPE x, -1 (tum bitleri ters cevir) */
                int r = yeni_reg(g);
                fprintf(g->out, "  %%%d = xor %s %%%d, -1\n",
                        r, op_s.tip, op_s.reg);
                IfadeSonuc s = { r, op_s.tip, 0, 0};
                return s;
            }
            fputs("  ; tekli op desteklenmiyor\n", g->out);
            return op_s;
        }

        case DUGUM_CAGRI: {
            /* Method dispatch: hedef DUGUM_ERISIM ise (x.method())
             * receiver'i ilk arg olarak gec. Method adi alan_adi. */
            if (d->veri.cagri.hedef &&
                d->veri.cagri.hedef->tip == DUGUM_ERISIM) {
                const Dugum *erisim = d->veri.cagri.hedef;
                /* D-334: KAPANIS ALANI mi, METOD mu? `k.fn()` iki sekli de
                 * gosterebilir. Once alicinin yapisina bakip alanin BILDIRILEN
                 * tipi `işlev(...) -> T` mi diye olc; oyleyse bu bir metod
                 * DEGIL, fat-value tutan ALANDIR → dolayli cagri.
                 * Onceki davranis: her ERISIM metod sayiliyordu → alan adiyla
                 * `call i32 @fn(...)` uretilip TANIMSIZ SEMBOL veriyordu (olculdu). */
                IfadeSonuc receiver_on_hazir;
                {
                    IfadeSonuc alici_on = ifade_uret(g,
                        erisim->veri.erisim.nesne, NULL);
                    YapiKayit *ryk = yapi_bul_ir(g, alici_on.tip);
                    const Dugum *alan_td = yapi_alan_tip_dugumu(ryk,
                        erisim->veri.erisim.alan, erisim->veri.erisim.alan_uzunluk);
                    const char *kap_donus = kapanis_donus_ir_al(g, alan_td);
                    if (kap_donus) {
                        /* Alan gercekten kapanis: fat degeri OKU (ERISIM'i
                         * yeniden uretmek yerine alici degerinden extractvalue —
                         * alici zaten hesaplandi, yan etki tekrarlanmaz). */
                        int alan_ix = yapi_alan_indeksi(ryk,
                            erisim->veri.erisim.alan,
                            erisim->veri.erisim.alan_uzunluk, NULL);
                        if (alan_ix >= 0) {
                            int fv = yeni_reg(g);
                            fprintf(g->out,
                                "  %%%d = extractvalue %s %%%d, %d\n",
                                fv, alici_on.tip, alici_on.reg, alan_ix);
                            int n2 = d->veri.cagri.sayi;
                            IfadeSonuc *ia = (IfadeSonuc *)arena_ayir(g->arena,
                                sizeof(IfadeSonuc) * (size_t)(n2 > 0 ? n2 : 1));
                            for (int i = 0; i < n2; i++)
                                ia[i] = ifade_uret(g, d->veri.cagri.argumanlar[i], NULL);
                            return fat_cagri_uret(g, fv, kap_donus, ia, n2);
                        }
                    }
                    /* [D-726] alici YUKARIDA (alici_on) zaten degerlendirildi;
                     * IKINCI kez uretmek yan etkisini tekrarliyordu (olculdu:
                     * `yap().al()` -> `yap` iki kez cagriliyor, "Y" iki kez). */
                    receiver_on_hazir = alici_on;
                }
                IfadeSonuc receiver = receiver_on_hazir;
                int n = d->veri.cagri.sayi;
                IfadeSonuc *args = (IfadeSonuc *)arena_ayir(g->arena,
                    sizeof(IfadeSonuc) * (size_t)(n + 1));
                args[0] = receiver;
                for (int i = 0; i < n; i++) {
                    args[i + 1] = ifade_uret(g, d->veri.cagri.argumanlar[i], NULL);
                }
                /* Method adi: erisim.alan */
                const char *m_ad = erisim->veri.erisim.alan;
                int m_ad_uz = erisim->veri.erisim.alan_uzunluk;
                /* [D-725] alici tipine gore "<Tip>.<metod>" */
                const char *ref_tad = NULL;
                int ref_tuz = 0;
                if (strcmp(receiver.tip, "ptr") == 0 && erisim->veri.erisim.nesne &&
                    erisim->veri.erisim.nesne->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *rv = isim_bul(g, erisim->veri.erisim.nesne->veri.tanimlayici.metin,
                        erisim->veri.erisim.nesne->veri.tanimlayici.uzunluk);
                    if (rv && rv->tip_ast) ref_tad = metod_tip_adi(rv->tip_ast, &ref_tuz);
                }
                IslevKayit *mik = metod_kaydi_bul(g, receiver.tip, ref_tad, ref_tuz,
                                                  m_ad, m_ad_uz);
                if (mik) { m_ad = mik->ad; m_ad_uz = mik->ad_uz; }
                else mik = islev_bul(g, m_ad, m_ad_uz);
                /* [D-900] G42: generic uygula metodu → tip argümanları alıcıdan; aşağıdaki alıcı uyarlamaları
                 * (D-883 adres, D-725 deref) `kendin` tipini İKAME altında çözsün diye ikameler şimdi kurulur. */
                const char **g42_args = NULL;
                int *g42_metin = NULL;
                TipSubst *g42_eski = g->substler;
                /* [D-904] G42b: generic OLMAYAN uygula'da metodun KENDİ tip parametreleri (`esle<U>`) → alıcının tip
                 * argümanı yok; normal generic işlev gibi ARGÜMANLARDAN çıkarsanır (aşağıda g42_ozgen). */
                int g42_ozgen = 0;
                if (mik && mik->generic_mi && mik->ast && mik->ast->veri.islev.param_sayi > 0 &&
                    mik->ast->veri.islev.parametreler[0]->veri.parametre.kendin_mi) {
                    const Dugum *kt0 = mik->ast->veri.islev.parametreler[0]->veri.parametre.tip;
                    while (kt0 && kt0->tip == DUGUM_TIP_REFERANS) kt0 = kt0->veri.tip_referans.hedef_tip;
                    if (!kt0 || kt0->tip != DUGUM_TIP_KULLANICI || kt0->veri.tip_kullanici.tip_arg_sayi == 0)
                        g42_ozgen = 1;
                }
                if (!g42_ozgen && mik && mik->generic_mi && mik->ast && mik->ast->veri.islev.param_sayi > 0 &&
                    mik->ast->veri.islev.parametreler[0]->veri.parametre.kendin_mi) {
                    g42_args = metot_tip_args(g, mik->ast, erisim->veri.erisim.nesne, receiver.tip, &g42_metin);
                    if (!g42_args)
                        return hata(g, "generic uygula metodu: alici tip argumanlari cozulemedi (G42)");
                    for (int ti = 0; ti < mik->ast->veri.islev.tip_param_sayi; ti++) {
                        TipSubst *ts = (TipSubst *)arena_ayir_sifir(g->arena, sizeof(TipSubst));
                        if (!ts) continue;
                        ts->ad = mik->ast->veri.islev.tip_paramlar[ti];
                        ts->ad_uz = (int)strlen(ts->ad);
                        ts->ir = g42_args[ti];
                        ts->sonraki = g->substler;
                        g->substler = ts;
                    }
                }
                /* [D-883] G6b: REFERANSLI ALICI (`&kendin` / `&değişken kendin`) imzada `ptr`
                 * ister. Alici bir yapi DEGERI ise ADRESI gecer: yerel/parametre degiskeninde
                 * kendi yuvasi (mutasyon cagirana yansir), aksi halde gecici yuvaya
                 * materyalize edilir (D-588'in `&f()` kalibi). Alici zaten `ptr` ise aynen gecer. */
                if (mik && mik->ast && mik->ast->veri.islev.param_sayi > 0 &&
                    mik->ast->veri.islev.parametreler[0]->veri.parametre.kendin_mi &&
                    mik->ast->veri.islev.parametreler[0]->veri.parametre.referans_mi &&
                    args[0].tip && args[0].tip[0] == '%') {
                    const Dugum *nes = erisim->veri.erisim.nesne;
                    LlvmIsim *ai = (nes && nes->tip == DUGUM_TANIMLAYICI)
                        ? isim_bul(g, nes->veri.tanimlayici.metin, nes->veri.tanimlayici.uzunluk)
                        : NULL;
                    const char *lv_ir = NULL;
                    int lv = (nes && nes->tip == DUGUM_ERISIM)
                        ? erisim_lvalue(g, nes, &lv_ir, NULL) : -1;
                    if (ai && ai->llvm_tip && strcmp(ai->llvm_tip, args[0].tip) == 0) {
                        args[0].reg = ai->reg_no;
                    } else if (lv >= 0 && lv_ir && strcmp(lv_ir, args[0].tip) == 0) {
                        args[0].reg = lv;   /* `k.s.artir()`: alanin KENDI adresi */
                    } else {
                        int t = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca %s\n", t, args[0].tip);
                        fprintf(g->out, "  store %s %%%d, ptr %%%d\n", args[0].tip, args[0].reg, t);
                        args[0].reg = t;
                    }
                    args[0].tip = "ptr";
                }
                /* [D-725] OTOMATIK DEREF: `kendin` YAPI DEGERI bekliyor ama alici
                 * `&Yapi` (ptr). Oncesinde ptr DOGRUDAN `%Kare` yerine geciriliyordu
                 * ve sonuc SESSIZCE YANLISTI (olculdu: IKI derleyicide de 0, dogrusu
                 * 42 — D-725 oncesinden var). Tip kontrolu `&T` uzerinde alan
                 * erisimini zaten auto-deref eder; metot alicisi da oyle. */
                if (mik && mik->ast && mik->ast->veri.islev.param_sayi > 0 &&
                    strcmp(args[0].tip, "ptr") == 0) {
                    const Dugum *kp = mik->ast->veri.islev.parametreler[0];
                    if (kp->veri.parametre.kendin_mi && kp->veri.parametre.tip) {
                        const char *kir = ast_tip_to_ir(g, kp->veri.parametre.tip);
                        if (kir && kir[0] == '%') {
                            int lr = yeni_reg(g);
                            fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", lr, kir, args[0].reg);
                            args[0].reg = lr;
                            args[0].tip = kir;
                        }
                    }
                }
                /* [D-900] METOT ARGÜMANLARI BİLDİRİLEN parametre tipine uyarlanır (generic metotta ikame
                 * ALTINDA). Argümanlar yukarıda bağlamsız (`NULL`) değerlendiriliyor → `x: tam64` metoduna
                 * `k.koy(0 - 5)` `i32` geçiyordu ve LLVM bunu sessizce kabul ediyordu (D-295): ölçüldü, iki
                 * derleyicide GENERIC OLMAYAN metotta da exit 2 (doğrusu -5). Normal çağrı yolu (D-393) bunu
                 * zaten yapıyordu; metot yolu eksikti. Yalnız tamsayı genişlik farkı (int_donustur). */
                if (mik && mik->ast && mik->ast->veri.islev.param_sayi > 0 &&
                    mik->ast->veri.islev.parametreler[0]->veri.parametre.kendin_mi) {
                    for (int i = 1; i < n + 1 && i < mik->ast->veri.islev.param_sayi; i++) {
                        const Dugum *pd = mik->ast->veri.islev.parametreler[i];
                        if (!pd || !pd->veri.parametre.tip || !args[i].tip) continue;
                        /* [D-904] metodun KENDİ tip parametresi (`u: U`) burada çözülmez (ikame yok → "i32"
                         * sanılır ve 2^33 KIRPILIRDI, ölçüldü); onu generic çıkarsama yolu belirler. */
                        if (g42_ozgen && pd->veri.parametre.tip->tip == DUGUM_TIP_BASIT) {
                            int ozp = 0;
                            for (int ti = 0; ti < mik->ast->veri.islev.tip_param_sayi && !ozp; ti++)
                                ozp = (int)strlen(mik->ast->veri.islev.tip_paramlar[ti]) ==
                                          pd->veri.parametre.tip->veri.tip_basit.ad_uzunluk &&
                                      memcmp(mik->ast->veri.islev.tip_paramlar[ti], pd->veri.parametre.tip->veri.tip_basit.ad,
                                             (size_t)pd->veri.parametre.tip->veri.tip_basit.ad_uzunluk) == 0;
                            if (ozp) continue;
                        }
                        const char *pir = ast_tip_to_ir(g, pd->veri.parametre.tip);
                        if (!pir || tip_genisligi(pir) == 0 || tip_genisligi(args[i].tip) == 0 ||
                            strcmp(pir, args[i].tip) == 0) continue;
                        args[i].reg = int_donustur_im(g, args[i].reg, args[i].tip, pir, args[i].isaretsiz);
                        args[i].tip = pir;
                    }
                }
                if (g42_ozgen)
                    return generic_islev_cagri_uret(g, d, mik->ast, args, n + 1,
                        mik->donus_tip ? mik->donus_tip : "i32", NULL, NULL);
                if (g42_args) {
                    g->substler = g42_eski;
                    return generic_islev_cagri_uret(g, d, mik->ast, args, n + 1,
                        mik->donus_tip ? mik->donus_tip : "i32", g42_args, g42_metin);
                }
                const char *donus = mik ? mik->donus_tip : "i32";
                if (strcmp(donus, "void") == 0) donus = "i32";
                /* D-257: çıplak method → C-ABI (ρ YOK). */
                int m_rho = !(mik && mik->ast && mik->ast->veri.islev.ciplak_mi);
                int r = yeni_reg(g);
                fprintf(g->out, "  %%%d = call %s @", r, donus);
                yerel_ad_yaz(g->out, m_ad, m_ad_uz);
                fputs("(", g->out);
                if (m_rho) fprintf(g->out, "ptr %s", g->rho_ref);   /* V2-F4.2a: ρ (metot=kullanıcı-fn) */
                for (int i = 0; i < n + 1; i++) {
                    if (i > 0 || m_rho) fputs(", ", g->out);
                    fprintf(g->out, "%s %%%d", args[i].tip, args[i].reg);
                }
                fputs(")\n", g->out);
                /* [D-767] C16-001: metot donusunun isaret/metin bayraklari
                 * kayittan tasinir (0,0 sabiti `k.m() == "x"` icin isaretci
                 * karsilastirmasi, dtamN icin sext uretiyordu). */
                IfadeSonuc s = { r, donus, mik ? mik->donus_isaretsiz : 0,
                                 mik ? mik->donus_metin : 0 };
                return s;
            }
            /* C3: çeşit varyant YAPICISI X::V(args) — modül-fonksiyon YOL
             * yolundan ÖNCE. sol bir çeşit + sag varyant ise tagged-union
             * inşası (cesit_yapici_uret), değilse normal modül çağrısı. */
            if (d->veri.cagri.hedef &&
                d->veri.cagri.hedef->tip == DUGUM_YOL) {
                const Dugum *yh = d->veri.cagri.hedef;
                /* sol TANIMLAYICI (Cesit) ya da YOL (m::Cesit — çapraz-modül) */
                YapiKayit *yk = cesit_kayit_yoldan(g, yh->veri.yol.sol);
                if (yk) {
                    int vi = cesit_varyant_indeksi(yk->ast,
                        yh->veri.yol.sag_ad, yh->veri.yol.sag_ad_uzunluk);
                    if (vi < 0) vi = 0;
                    return cesit_yapici_uret(g, yk->ast, vi, d,
                                             d->veri.cagri.sayi);
                }
            }
            /* Kampanya seed (a) / D-001: mat::kare(x) — YOL hedefli cagri.
             * Yol zinciri noktali ada knit edilir (@mat.kare) ve kayitli
             * modul uyesine direkt cagri emit edilir. Onceki durum:
             * '; HATA: cagri hedefi tanimlayici degil' + SESSIZ 0. */
            if (d->veri.cagri.hedef &&
                d->veri.cagri.hedef->tip == DUGUM_YOL) {
                const Dugum *yol_h = d->veri.cagri.hedef;
                IslevKayit *mik = NULL;
                /* Tek-gecis ad cozumu: binding'deki TAM onek + sag_ad ile
                 * mangle — goreli yol (m icinden ic::f -> @m.ic.f) dogru
                 * cozulur; eski string-knit yalniz yazildigi segmentleri
                 * biliyordu. Binding yoksa eski yola dus. */
                if (yol_h->cozum_kategori == COZUM_MODUL_UYESI &&
                    yol_h->cozum_modul_onek) {
                    int muz = 0;
                    const char *mangled = modul_mangle(g,
                        yol_h->cozum_modul_onek, yol_h->cozum_modul_onek_uz,
                        yol_h->veri.yol.sag_ad, yol_h->veri.yol.sag_ad_uzunluk,
                        &muz);
                    if (mangled) mik = islev_bul(g, mangled, muz);
                }
                if (!mik) {
                    char tam_ad[256];
                    int tuz = yol_noktali_ad(yol_h,
                                             tam_ad, (int)sizeof(tam_ad));
                    mik = (tuz > 0) ? islev_bul(g, tam_ad, tuz) : NULL;
                }
                if (mik) {
                    int n = d->veri.cagri.sayi;
                    /* Capraz-modul JENERIK routing (C): mik generic ise
                     * arg'lari generic-uyumlu beklenen ile evaluate edip
                     * ortak instantiation makinesine yonlendir. Onceki
                     * durum: YOL yolu jenerigi plain @modul.f olarak emit
                     * edip clang'da 'undefined value' veriyordu. */
                    int mik_generic = (mik->generic_mi && mik->ast);
                    IfadeSonuc *args = NULL;
                    if (n > 0) {
                        args = (IfadeSonuc *)arena_ayir(g->arena,
                            sizeof(IfadeSonuc) * (size_t)n);
                        for (int i = 0; i < n; i++) {
                            const char *bekle = mik_generic
                                ? generic_param_beklenen(g, d, mik->ast, i)
                                : NULL;
                            args[i] = ifade_uret(g,
                                d->veri.cagri.argumanlar[i], bekle);
                            /* somut param int genislik uyumu */
                            if (bekle && strcmp(args[i].tip, bekle) != 0 &&
                                (strcmp(bekle, "i64") == 0 ||
                                 strcmp(bekle, "i32") == 0 ||
                                 strcmp(bekle, "i16") == 0 ||
                                 strcmp(bekle, "i8") == 0) &&
                                (strcmp(args[i].tip, "i64") == 0 ||
                                 strcmp(args[i].tip, "i32") == 0 ||
                                 strcmp(args[i].tip, "i16") == 0 ||
                                 strcmp(args[i].tip, "i8") == 0)) {
                                int nr = int_donustur(g, args[i].reg,
                                                      args[i].tip, bekle);
                                args[i].reg = nr;
                                args[i].tip = bekle;
                            }
                        }
                    }
                    if (mik_generic) {
                        const char *gd = mik->donus_tip
                            ? mik->donus_tip : "i32";
                        return generic_islev_cagri_uret(g, d, mik->ast,
                                                        args, n, gd, NULL, NULL);
                    }
                    const char *donus = mik->donus_tip
                        ? mik->donus_tip : "i32";
                    int vd = (strcmp(donus, "void") == 0);
                    int r = -1;
                    if (vd) {
                        fputs("  call void @", g->out);
                    } else {
                        r = yeni_reg(g);
                        fprintf(g->out, "  %%%d = call %s @", r, donus);
                    }
                    /* D-257: çıplak modül-fn → C-ABI (ρ YOK). */
                    int mf_rho = !(mik->ast && mik->ast->veri.islev.ciplak_mi);
                    yerel_ad_yaz(g->out, mik->ad, mik->ad_uz);
                    fputs("(", g->out);
                    if (mf_rho) fprintf(g->out, "ptr %s", g->rho_ref);   /* V2-F4.2a: ρ (modül-fn) */
                    for (int i = 0; i < n; i++) {
                        if (i > 0 || mf_rho) fputs(", ", g->out);
                        fprintf(g->out, "%s %%%d",
                                args[i].tip, args[i].reg);
                    }
                    fputs(")\n", g->out);
                    if (vd) {
                        r = yeni_reg(g);
                        fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
                        IfadeSonuc s = { r, "i32", 0, 0};
                        return s;
                    }
                    /* [D-767] C16-001: nitelikli `m::f()` donus bayraklari. */
                    IfadeSonuc s = { r, donus, mik->donus_isaretsiz, mik->donus_metin };
                    return s;
                }
                /* cozulemedi — mevcut hata yoluna dus (gorunur yorum) */
            }
            /* D-334: DIZI ELEMANI kapanis cagrisi — `xs[i]()`.
             * Hedefi uret; IR tipi fat value ise dolayli cagir. Dizi elemani
             * by-value 16 bayt olarak saklanir (dizi_eleman_struct_mi).
             * Donus IR'i: dizinin BILDIRILEN eleman tipinden (cg kaydi) degil,
             * beklenen'den cikar — dizi eleman tipi `{ ptr, ptr }` T'yi siler;
             * beklenen yoksa i32 (mevcut annotasyonsuz-kapanis siniri). */
            if (d->veri.cagri.hedef &&
                d->veri.cagri.hedef->tip == DUGUM_INDEKS) {
                IfadeSonuc hedef = ifade_uret(g, d->veri.cagri.hedef, NULL);
                if (hedef.tip && strcmp(hedef.tip, "{ ptr, ptr }") == 0) {
                    int n2 = d->veri.cagri.sayi;
                    IfadeSonuc *ia = (IfadeSonuc *)arena_ayir(g->arena,
                        sizeof(IfadeSonuc) * (size_t)(n2 > 0 ? n2 : 1));
                    for (int i = 0; i < n2; i++)
                        ia[i] = ifade_uret(g, d->veri.cagri.argumanlar[i], NULL);
                    const char *dn = (beklenen && *beklenen) ? beklenen : "i32";
                    return fat_cagri_uret(g, hedef.reg, dn, ia, n2);
                }
                return hata(g, "dizi elemani cagrilabilir degil (kapanis bekleniyor)");
            }
            if (!d->veri.cagri.hedef ||
                d->veri.cagri.hedef->tip != DUGUM_TANIMLAYICI) {
                return hata(g, "cagri hedefi tanimlayici degil");
            }
            /* C2.5: sonuç/seçimlik yapıcıları — tamam(x)/hata(e)/değer(x).
             * Beklenen yapısal tip sonuç/seçimlik ise generic call yerine
             * tagged-union inşası → @tamam/@hata tanımsız sembolleri kalkar. */
            {
                const char *ca = d->veri.cagri.hedef->veri.tanimlayici.metin;
                int cuz = d->veri.cagri.hedef->veri.tanimlayici.uzunluk;
                int ctor = (cuz == 5 && memcmp(ca, "tamam", 5) == 0) ||
                           (cuz == 4 && memcmp(ca, "hata", 4) == 0) ||
                           (cuz == 6 && memcmp(ca, "de\xc4\x9f" "er", 6) == 0);
                if (ctor && g->beklenen_tip &&
                    (g->beklenen_tip->tip == DUGUM_TIP_SONUC ||
                     g->beklenen_tip->tip == DUGUM_TIP_SECIMLIK) &&
                    d->veri.cagri.sayi >= 1) {
                    return yapici_uret(g, ca, cuz,
                                       d->veri.cagri.argumanlar[0],
                                       g->beklenen_tip);
                }
            }
            /* Sabitsüre Spec V1 intrinsics: sabitsure_olustur (16 byte) ve
             * ifsa (5 byte). Argümanı pass-through, sonra speculation
             * barrier (x86 lfence) emit ederiz. Zero-overhead — IR seviyesi
             * tipleri T (iç tip) ile aynı. */
            {
                const char *_ca = d->veri.cagri.hedef->veri.tanimlayici.metin;
                int _uz = d->veri.cagri.hedef->veri.tanimlayici.uzunluk;
                int _is_olustur = (_uz == 18 &&
                    memcmp(_ca, "sabits\xc3\xbc" "re_olustur", 18) == 0);
                int _is_ifsa = (_uz == 5 &&
                    memcmp(_ca, "if\xc5\x9f" "a", 5) == 0);
                if ((_is_olustur || _is_ifsa) && d->veri.cagri.sayi == 1) {
                    IfadeSonuc inner = ifade_uret(g,
                        d->veri.cagri.argumanlar[0], beklenen);
                    /* [D-468] SPEKULASYON BARIYERI — MIMARIYE GORE.
                     *
                     * ONCEDEN x86 `lfence` KOSULSUZ yayiliyordu; `--mimari
                     * aarch64`te bile. `llvm.x86.sse2.lfence` ARM64 hedefinde
                     * GECERSIZDIR -> sabit-sure disiplini kullanan her program
                     * ARM'da derlenmezdi. Simdi gizli kaliyor cunku ARM
                     * kapilari `sabitsure` KULLANMIYOR (D-453'te olculdu:
                     * sha256_selfhost_arm 86 dtam32, 0 sabitsure) -- yani
                     * kusur LATENT. ARM64'e (DGX Spark) tasinirken host
                     * testleri de ARM derlenecegi icin YUZEYE CIKARDI.
                     *
                     * ARM64 karsiligi `csdb` (Consumption of Speculative Data
                     * Barrier) -- ARM'in Spectre-v1 icin RESMI onerisi ve
                     * `lfence`in bu koddaki amaciyla birebir ayni. Adaylar
                     * OLCULDU (aarch64-unknown-none-elf ile derlenerek):
                     *   csdb (inline asm)      -> `csdb`      ✅ SECILDI
                     *   llvm.aarch64.isb(15)   -> `isb`       komut senk., agir
                     *   llvm.aarch64.dsb(15)   -> `dsb sy`    tam veri bariyeri
                     *   sb (inline asm)        -> ARMv8.5 GEREKIR, REDDEDILDI
                     * `csdb` hint uzayindadir -> destegi olmayan eski
                     * cekirdeklerde NOP'a duser (guvenli bozulma). */
                    /* ⚠ ETIKET "arm64"dur, "aarch64" DEGIL (ana.c
                     * `llvm_hedef_ayarla("arm64", "aarch64-unknown-none-elf")`
                     * -- ilki ETIKET, ikincisi TRIPLE). Ilk yazimda "aarch64"
                     * ile karsilastirmistim: kosul HIC TUTMAZDI ve ARM64'te
                     * yine x86 lfence yayilirdi. Iki ad da kabul edilir. */
                    if (strcmp(llvm_hedef_mimari(), "arm64") == 0 ||
                        strcmp(llvm_hedef_mimari(), "aarch64") == 0) {
                        fputs("  call void asm sideeffect \"csdb\", \"\"()\n",
                              g->out);
                    } else {
                        /* [D-947] C36-004: intrinsic `llvm.x86.sse2.lfence` SSE2 hedef özelliği ister;
                         * bare-metal çekirdek `-mgeneral-regs-only` ile derlenince "Cannot select" (ölçüldü,
                         * Clang 18). LFENCE SSE yazmacı kullanmaz → satır içi asm (ARM `csdb` ile aynı biçim). */
                        fputs("  call void asm sideeffect \"lfence\", \"~{memory}\"()\n", g->out);
                    }
                    return inner;
                }
                /* Linear Types V1: tekkez_olustur(e) -> tekkez<T>.
                 * IR'da zero-overhead sarmalayici: tekkez<T> = T
                 * (ast_tip_to_ir ic tipi acar) -> arg pass-through.
                 * Audit gap #4: onceden generic call yoluna dusup
                 * TANIMSIZ @tekkez_olustur sembolu uretiyordu (link
                 * hatasi — lineer kod hic calistirilamiyordu). */
                if (_uz == 14 &&
                    memcmp(_ca, "tekkez_olustur", 14) == 0 &&
                    d->veri.cagri.sayi == 1) {
                    return ifade_uret(g, d->veri.cagri.argumanlar[0],
                                      beklenen);
                }
                /* v1 bölge-container: bölge_al(böl: yetki<R>, n) -> *T.
                 * v1 malloc-VEKALETEN (gerçek arena V2, AYNI imza).
                 * T: g->beklenen_tip kanali (degisken annot *T) —
                 * tip kontrol BL001 ile annot'u zaten garanti eder.
                 * sizeof(T): GEP-null + ptrtoint idiomu (datalayout-
                 * dogru; struct padding/align dahil). Yetki argumani
                 * compile-time ispat — mmio deseni gibi IR'a GECMEZ. */
                if (_uz == 9 &&
                    memcmp(_ca, "b\xc3\xb6lge_al", 9) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    const char *pointee_ir = "i32";
                    if (g->beklenen_tip &&
                        g->beklenen_tip->tip == DUGUM_TIP_POINTER) {
                        const char *pp = ast_tip_to_ir(g,
                            g->beklenen_tip->veri.tip_pointer.hedef_tip);
                        if (pp) pointee_ir = pp;
                    }
                    IfadeSonuc n = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int n64 = int_donustur(g, n.reg, n.tip, "i64");
                    int szp = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = getelementptr %s, ptr null, i64 1\n",
                        szp, pointee_ir);
                    int szi = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = ptrtoint ptr %%%d to i64\n", szi, szp);
                    int tot = yeni_reg(g);
                    fprintf(g->out, "  %%%d = mul i64 %%%d, %%%d\n",
                            tot, n64, szi);
                    int buf = yeni_reg(g);
                    /* [D-494] F4.4 ILK ADIMI — "gercek arena V2" (kodun kendi
                     * yorumu). ONCEDEN KOSULSUZ ham `malloc` yayiliyordu ve
                     * SONUC HIC SERBEST EDILMIYORDU (LeakSanitizer D-483'te
                     * gorunur kildi; Windows'ta LSan YOKTU, sizinti 3 yildir
                     * oradaydi).
                     *
                     * ⚠ SAGLAMLIK: ρ_yerel YALNIZ POZITIF hapsedilme kaniti
                     * varken kullanilir (D-309/D-488 deseni). Kanit yoksa ESKI
                     * yol (malloc) AYNEN korunur -> sizar ama UAF YOK.
                     * "sizinti bir hata, UAF bir felaket" (escape.c'nin kendi
                     * takasi). Kanit `ky_confined` ile kurulur ve `&p` KACIS
                     * sayilir, `*p` sayilmaz (D-494 deref ayrimi). */
                    if (g->aktif_escape && g->rho_yerel
                        && escape_kesin_yerel(g->aktif_escape, d)) {
                        fprintf(g->out,
                            "  %%%d = call ptr @kdl_bolge_ayir(ptr %s, i64 %%%d)\n",
                            buf, g->rho_yerel, tot);
                    } else {
                        fprintf(g->out,
                            "  %%%d = call ptr @malloc(i64 %%%d)\n", buf, tot);
                    }
                    IfadeSonuc s = { buf, "ptr", 0, 0};
                    return s;
                }
            }
            /* Capability Spec V1 intrinsics — yetki_olustur, delege, geri_al */
            {
                const char *_ca = d->veri.cagri.hedef->veri.tanimlayici.metin;
                int _uz = d->veri.cagri.hedef->veri.tanimlayici.uzunluk;
                /* yetki_olustur(kt, izin) -> %kdl_yetki */
                if (_uz == 13 && memcmp(_ca, "yetki_olustur", 13) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    IfadeSonuc arg_kt = ifade_uret(g,
                        d->veri.cagri.argumanlar[0], "i16");
                    IfadeSonuc arg_izin = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i16");
                    /* int_donustur tasiyici varsayim — trunc to i16 */
                    int r_kt = arg_kt.reg;
                    int r_izin = arg_izin.reg;
                    if (strcmp(arg_kt.tip, "i16") != 0) {
                        int t = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = trunc %s %%%d to i16\n",
                            t, arg_kt.tip, r_kt);
                        r_kt = t;
                    }
                    if (strcmp(arg_izin.tip, "i16") != 0) {
                        int t = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = trunc %s %%%d to i16\n",
                            t, arg_izin.tip, r_izin);
                        r_izin = t;
                    }
                    /* D-268 OUT-PTR ABI: %kdl_yetki dönüşü AÇIK out-pointer ile
                     * (düz `ptr` ilk arg, aarch64 x0 — sret DEĞİL/x8 DEĞİL). Çağıran
                     * slot ayırır, sağlayıcı struct'ı slot'a yazar, çağıran geri yükler.
                     * Böylece .kem sağlayıcı (`çıplak fn(out: *KdlYetki,...)`) call-site
                     * ile BİREBİR eşleşir (Yasa-4: yetki saf-.kem'e göç edebilir).
                     * ESKİ sret formu clang C provider'ın register-return'ü (16B ≤ eşik)
                     * ile bare-metal'de zaten uyuşmuyordu (yetki değeri kullanılmadığı
                     * için maskeliydi). Host Win64: düz ptr = RCX = sret ile aynı reg. */
                    int sret = yeni_reg(g);
                    fprintf(g->out, "  %%%d = alloca %%kdl_yetki\n", sret);
                    fprintf(g->out,
                        "  call void @kdl_yetki_olustur("
                        "ptr %%%d, "
                        "i16 %%%d, i16 %%%d)\n", sret, r_kt, r_izin);
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = load %%kdl_yetki, ptr %%%d\n", r, sret);
                    IfadeSonuc s = { r, "%kdl_yetki", 0, 0};
                    return s;
                }
                /* delege(y, izin) -> %kdl_yetki */
                if (_uz == 6 && memcmp(_ca, "delege", 6) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    IfadeSonuc arg_y = ifade_uret(g,
                        d->veri.cagri.argumanlar[0], "%kdl_yetki");
                    IfadeSonuc arg_izin = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i16");
                    int r_izin = arg_izin.reg;
                    if (strcmp(arg_izin.tip, "i16") != 0) {
                        int t = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = trunc %s %%%d to i16\n",
                            t, arg_izin.tip, r_izin);
                        r_izin = t;
                    }
                    /* D-268 OUT-PTR ABI: dönüş out-ptr (düz `ptr`, x0) + yetki
                     * argümanı da pointer (temp alloca'ya yaz, adresi geç). Böylece
                     * .kem sağlayıcı `çıplak fn(out: *KdlYetki, y: *KdlYetki, izin)`
                     * ile eşleşir. (Eski sret formu bare-metal register-return C
                     * provider ile uyuşmuyordu — bkz. olustur açıklaması.) */
                    /* Ödünç &yetki zaten sahibin %kdl_yetki adresidir. */
                    int y_slot = arg_y.reg;
                    if (strcmp(arg_y.tip, "ptr") != 0) {
                        y_slot = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca %%kdl_yetki\n", y_slot);
                        fprintf(g->out,
                            "  store %%kdl_yetki %%%d, ptr %%%d\n",
                            arg_y.reg, y_slot);
                    }
                    int sret = yeni_reg(g);
                    fprintf(g->out, "  %%%d = alloca %%kdl_yetki\n", sret);
                    fprintf(g->out,
                        "  call void @kdl_yetki_delege("
                        "ptr %%%d, "
                        "ptr %%%d, i16 %%%d)\n",
                        sret, y_slot, r_izin);
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = load %%kdl_yetki, ptr %%%d\n", r, sret);
                    IfadeSonuc s = { r, "%kdl_yetki", 0, 0};
                    return s;
                }
                /* geri_al(y) -> void — y bir tanimlayici ise alloca'ya pointer ver */
                if (_uz == 7 && memcmp(_ca, "geri_al", 7) == 0 &&
                    d->veri.cagri.sayi == 1) {
                    const Dugum *arg0 = d->veri.cagri.argumanlar[0];
                    int ptr_reg = -1;
                    if (arg0->tip == DUGUM_TANIMLAYICI) {
                        LlvmIsim *vi = isim_bul(g,
                            arg0->veri.tanimlayici.metin,
                            arg0->veri.tanimlayici.uzunluk);
                        if (vi) {
                            ptr_reg = vi->reg_no;
                        }
                    }
                    if (ptr_reg < 0) {
                        /* Geçici alloca + store + ptr — sub-optimal ama doğru */
                        IfadeSonuc y_val = ifade_uret(g, arg0, "%kdl_yetki");
                        int alloc = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca %%kdl_yetki\n", alloc);
                        fprintf(g->out,
                            "  store %%kdl_yetki %%%d, ptr %%%d\n",
                            y_val.reg, alloc);
                        ptr_reg = alloc;
                    }
                    fprintf(g->out,
                        "  call void @kdl_yetki_geri_al(ptr %%%d)\n",
                        ptr_reg);
                    /* Donus: void/i32 0 (geri_al donus tipi bos) */
                    IfadeSonuc s = { 0, "void", 0, 0};
                    return s;
                }
                /* [D-466] soket_baglan(y, host, port) -> ptr (opak handle).
                 * ⚠ YETKI ARGUMANI IR'A GECMEZ: derleme-zamani ispatidir
                 * (mmio deseni). Onek-tabanli eslemeye BIRAKILAMAZ -- o,
                 * ucunu de gecirirdi ve `kdl_soket_baglan(host, port)` ile
                 * arite uyusmazligi olusurdu; LLVM bunu SESSIZCE kabul eder
                 * (D-295) ve cagri yanlis registerlardan okurdu. */
                if (_uz == 12 && memcmp(_ca, "soket_baglan", 12) == 0 &&
                    d->veri.cagri.sayi == 3) {
                    IfadeSonuc h = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "ptr");
                    IfadeSonuc pt = ifade_uret(g,
                        d->veri.cagri.argumanlar[2], "i32");
                    int p32 = int_donustur(g, pt.reg, pt.tip, "i32");
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call ptr @kdl_soket_baglan(ptr %%%d, i32 %%%d)\n",
                        r, h.reg, p32);
                    /* ⚠ metin_mi = 0: handle OPAK ISARETCIDIR, dizgi DEGIL.
                     * 1 verseydik `==` icerik karsilastirmasina donerdi ve
                     * `kdl_metin_esit(FILE*-benzeri, ...)` isaretciyi dizgi
                     * gibi okurdu -- D-459'un kurate listesi handle'lari tam
                     * bu yuzden disarida birakiyor. */
                    IfadeSonuc s = { r, "ptr", 0, 0 };
                    return s;
                }
                /* MMIO Foundation: mmio_oku32(y, adres) -> i32.
                 * y compile-time yetki ispati (runtime'a gecmez — WCET).
                 * adres i64'e genisletilir; kdl_mmio_oku32 cagrilir
                 * (host: mock tampon, bare-metal: volatile load — pl011 idiomu). */
                if (_uz == 10 && memcmp(_ca, "mmio_oku32", 10) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    IfadeSonuc adr = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int adr64 = int_donustur(g, adr.reg, adr.tip, "i64");
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call i32 @kdl_mmio_oku32(i64 %%%d)\n",
                        r, adr64);
                    IfadeSonuc s = { r, "i32", 0, 0};
                    return s;
                }
                /* mmio_yaz32(y, adres, deger) -> void (volatile store) */
                if (_uz == 10 && memcmp(_ca, "mmio_yaz32", 10) == 0 &&
                    d->veri.cagri.sayi == 3) {
                    IfadeSonuc adr = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int adr64 = int_donustur(g, adr.reg, adr.tip, "i64");
                    IfadeSonuc val = ifade_uret(g,
                        d->veri.cagri.argumanlar[2], "i32");
                    int val32 = int_donustur(g, val.reg, val.tip, "i32");
                    fprintf(g->out,
                        "  call void @kdl_mmio_yaz32(i64 %%%d, i32 %%%d)\n",
                        adr64, val32);
                    IfadeSonuc s = { 0, "void", 0, 0};
                    return s;
                }
                /* mmio_oku16(y, adres) -> i16 (volatile 16-bit load — le16
                 * ring alanlari: avail/used idx, descriptor flags/next). */
                if (_uz == 10 && memcmp(_ca, "mmio_oku16", 10) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    IfadeSonuc adr = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int adr64 = int_donustur(g, adr.reg, adr.tip, "i64");
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call i16 @kdl_mmio_oku16(i64 %%%d)\n",
                        r, adr64);
                    IfadeSonuc s = { r, "i16", 0, 0};
                    return s;
                }
                /* mmio_yaz16(y, adres, deger) -> void (volatile 16-bit store) */
                if (_uz == 10 && memcmp(_ca, "mmio_yaz16", 10) == 0 &&
                    d->veri.cagri.sayi == 3) {
                    IfadeSonuc adr = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int adr64 = int_donustur(g, adr.reg, adr.tip, "i64");
                    IfadeSonuc val = ifade_uret(g,
                        d->veri.cagri.argumanlar[2], "i16");
                    int val16 = int_donustur(g, val.reg, val.tip, "i16");
                    fprintf(g->out,
                        "  call void @kdl_mmio_yaz16(i64 %%%d, i16 %%%d)\n",
                        adr64, val16);
                    IfadeSonuc s = { 0, "void", 0, 0};
                    return s;
                }
                /* mmio_oku64(y, adres) -> i64 (volatile 64-bit load — le64
                 * descriptor addr alani). */
                if (_uz == 10 && memcmp(_ca, "mmio_oku64", 10) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    IfadeSonuc adr = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int adr64 = int_donustur(g, adr.reg, adr.tip, "i64");
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call i64 @kdl_mmio_oku64(i64 %%%d)\n",
                        r, adr64);
                    IfadeSonuc s = { r, "i64", 0, 0};
                    return s;
                }
                /* mmio_yaz64(y, adres, deger) -> void (volatile 64-bit store) */
                if (_uz == 10 && memcmp(_ca, "mmio_yaz64", 10) == 0 &&
                    d->veri.cagri.sayi == 3) {
                    IfadeSonuc adr = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i64");
                    int adr64 = int_donustur(g, adr.reg, adr.tip, "i64");
                    IfadeSonuc val = ifade_uret(g,
                        d->veri.cagri.argumanlar[2], "i64");
                    int val64 = int_donustur(g, val.reg, val.tip, "i64");
                    fprintf(g->out,
                        "  call void @kdl_mmio_yaz64(i64 %%%d, i64 %%%d)\n",
                        adr64, val64);
                    IfadeSonuc s = { 0, "void", 0, 0};
                    return s;
                }
            }

            /* === SIMD Spec V1 intrinsicleri === */
            {
                const char *fn = d->veri.cagri.hedef->veri.tanimlayici.metin;
                int fn_uz = d->veri.cagri.hedef->veri.tanimlayici.uzunluk;

                /* vektor_doldur(s) — beklenen "<N x T>" ise splat üret */
                if (fn_uz == 13 && memcmp(fn, "vektor_doldur", 13) == 0 &&
                    d->veri.cagri.sayi == 1) {
                    /* Beklenen vektör IR tipinden N ve T çıkar */
                    if (beklenen && tip_vektor_ir_mi(beklenen)) {
                        /* "<N x T>" formatı: N ve T parse */
                        int N = 0;
                        const char *p = beklenen + 1;
                        while (*p >= '0' && *p <= '9') {
                            N = N * 10 + (*p - '0');
                            p++;
                        }
                        /* Element tipini ayır */
                        const char *t_start = strstr(beklenen, " x ");
                        char eleman_buf[32] = "i32";
                        if (t_start) {
                            t_start += 3;
                            const char *t_end = strchr(t_start, '>');
                            if (t_end && (t_end - t_start) < 31) {
                                int len = (int)(t_end - t_start);
                                memcpy(eleman_buf, t_start, (size_t)len);
                                eleman_buf[len] = '\0';
                            }
                        }
                        IfadeSonuc s = ifade_uret(g,
                            d->veri.cagri.argumanlar[0], eleman_buf);
                        /* insertelement <N x T> undef, T s, i32 0 */
                        int r1 = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = insertelement %s undef, %s %%%d, i32 0\n",
                            r1, beklenen, eleman_buf, s.reg);
                        /* shufflevector <N x T> %r1, <N x T> undef, <N x i32> zeroinitializer */
                        int r2 = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = shufflevector %s %%%d, %s undef, <%d x i32> zeroinitializer\n",
                            r2, beklenen, r1, beklenen, N);
                        IfadeSonuc res = { r2, beklenen, 0, 0};
                        /* beklenen mevcut hafıza yapısından kopyalanmalı çünkü
                         * stable ptr şart — alıcı zaten arena'da tutuyor */
                        return res;
                    }
                    /* Beklenen yoksa default <4 x i32> */
                    IfadeSonuc s = ifade_uret(g,
                        d->veri.cagri.argumanlar[0], "i32");
                    int r1 = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = insertelement <4 x i32> undef, i32 %%%d, i32 0\n",
                        r1, s.reg);
                    int r2 = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = shufflevector <4 x i32> %%%d, <4 x i32> undef, <4 x i32> zeroinitializer\n",
                        r2, r1);
                    IfadeSonuc res = { r2, "<4 x i32>", 0, 0};
                    return res;
                }

                /* vektor_eleman(v, i) -> T (extractelement) */
                if (fn_uz == 13 && memcmp(fn, "vektor_eleman", 13) == 0 &&
                    d->veri.cagri.sayi == 2) {
                    IfadeSonuc vs = ifade_uret(g,
                        d->veri.cagri.argumanlar[0], NULL);
                    IfadeSonuc is = ifade_uret(g,
                        d->veri.cagri.argumanlar[1], "i32");
                    /* Element tipini IR'dan çıkar */
                    const char *t_start = strstr(vs.tip, " x ");
                    char eleman_buf[32] = "i32";
                    if (t_start) {
                        t_start += 3;
                        const char *t_end = strchr(t_start, '>');
                        if (t_end && (t_end - t_start) < 31) {
                            int len = (int)(t_end - t_start);
                            memcpy(eleman_buf, t_start, (size_t)len);
                            eleman_buf[len] = '\0';
                        }
                    }
                    /* [D-546] LANE INDEKSI KORUYUCUSU — cokmezlik degismezi.
                     * TEK KARSILASTIRMA YETER: `icmp uge` ISARETSIZDIR, yani negatif
                     * indeks (0-1 -> 0xFFFFFFFF) ayni dala duser.
                     * SABIT ve ARALIKTA olan indekste kontrol YAYILMAZ (yaygin durum,
                     * gereksiz dal); aralik disi SABITTE yayilir ki vektor_eleman(v, 99)
                     * da temiz dursun. */
                    int lane = 0;
                    if (vs.tip && vs.tip[0] == '<') lane = atoi(vs.tip + 1);
                    {
                        const Dugum *ix = d->veri.cagri.argumanlar[1];
                        int sabit_guvenli = (ix && ix->tip == DUGUM_TAM
                                             && ix->veri.tam.deger >= 0
                                             && ix->veri.tam.deger < lane);
                        if (lane > 0 && !sabit_guvenli) {
                            int k_r = yeni_reg(g);
                            fprintf(g->out, "  %%%d = icmp uge i32 %%%d, %d\n",
                                    k_r, is.reg, lane);
                            int L_k = yeni_label(g);
                            int L_ko = yeni_label(g);
                            fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                                    k_r, L_k, L_ko);
                            fprintf(g->out, "bb%d:\n", L_k);
                            fprintf(g->out,
                                "  call void @kdl_panik(ptr @.str.vektor_panik)\n");
                            fprintf(g->out, "  unreachable\n");
                            fprintf(g->out, "bb%d:\n", L_ko);
                        }
                    }
                    int r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = extractelement %s %%%d, i32 %%%d\n",
                        r, vs.tip, vs.reg, is.reg);
                    /* Eleman IR string'i arena'da kalıcı kopya */
                    char *kalici = (char *)arena_ayir(g->arena,
                                                      strlen(eleman_buf) + 1);
                    if (kalici) strcpy(kalici, eleman_buf);
                    IfadeSonuc res = { r, kalici ? kalici : "i32", 0, 0};
                    return res;
                }

                /* vektor_topla(v) -> T (llvm.vector.reduce.add or fadd) */
                if (fn_uz == 12 && memcmp(fn, "vektor_topla", 12) == 0 &&
                    d->veri.cagri.sayi == 1) {
                    IfadeSonuc vs = ifade_uret(g,
                        d->veri.cagri.argumanlar[0], NULL);
                    /* N + element tipini parse */
                    int N = 0;
                    const char *p = vs.tip + 1;
                    while (*p >= '0' && *p <= '9') {
                        N = N * 10 + (*p - '0'); p++;
                    }
                    const char *t_start = strstr(vs.tip, " x ");
                    char eleman_buf[32] = "i32";
                    if (t_start) {
                        t_start += 3;
                        const char *t_end = strchr(t_start, '>');
                        if (t_end && (t_end - t_start) < 31) {
                            int len = (int)(t_end - t_start);
                            memcpy(eleman_buf, t_start, (size_t)len);
                            eleman_buf[len] = '\0';
                        }
                    }
                    int kesirli_elem = (strcmp(eleman_buf, "float") == 0 ||
                                         strcmp(eleman_buf, "double") == 0);
                    /* LLVM intrinsic abbreviation: float→f32, double→f64,
                     * i8/i16/i32/i64 olduğu gibi. */
                    const char *abbr = eleman_buf;
                    if (strcmp(eleman_buf, "float") == 0)  abbr = "f32";
                    if (strcmp(eleman_buf, "double") == 0) abbr = "f64";
                    int r = yeni_reg(g);
                    if (kesirli_elem) {
                        const char *start = "0.0";
                        fprintf(g->out,
                            "  %%%d = call %s @llvm.vector.reduce.fadd.v%d%s(%s %s, %s %%%d)\n",
                            r, eleman_buf, N, abbr,
                            eleman_buf, start,
                            vs.tip, vs.reg);
                    } else {
                        fprintf(g->out,
                            "  %%%d = call %s @llvm.vector.reduce.add.v%d%s(%s %%%d)\n",
                            r, eleman_buf, N, abbr,
                            vs.tip, vs.reg);
                    }
                    char *kalici = (char *)arena_ayir(g->arena,
                                                      strlen(eleman_buf) + 1);
                    if (kalici) strcpy(kalici, eleman_buf);
                    IfadeSonuc res = { r, kalici ? kalici : "i32", 0, 0};
                    return res;
                }
            }
            int n = d->veri.cagri.sayi;
            /* Madde B: dizi_ekle / dizi_al ic context — eleman tipi
             * arg[0]'in (dizi degiskeni) eleman_llvm_tip'inden alinir.
             * Beklenen arg[1] icin set edilir. */
            const char *dizi_eleman_beklenen = NULL;
            /* Eleman-değeri argümanının indeksi: dizi_ekle(d,e)→1, dizi_al(d,i)
             * →1 (indeks), dizi_yaz(d,i,e)→2 (değer). dizi_eleman_beklenen bu
             * argümana forward edilir (literal eleman tip çıkarsaması). */
            int dizi_deger_arg = 1;
            /* [F-dizi-arg] Çıplak `[..]` literali doğrudan bir dizi_* built-in'e
             * argüman olunca HEAP zorlamak için (args döngüsünde kullanılır):
             *   dizi_built_in      — eleman-değeri arg'ı olan (ekle/al/yaz)
             *   dizi_desc_built_in — arg0'ı KdlDizi* descriptor olan tüm dizi_*
             *   dizi_al_mi         — dizi_al (arg0 eleman tipi = dönüş beklenen)
             *   dizi_deger_eleman_ast — iç-içe Dizi<Dizi<T>>'de değer-arg'ın
             *                            tam AST tipi (Dizi<T>); nested literal
             *                            heap çözümü için. */
            int dizi_built_in = 0;
            int dizi_desc_built_in = 0;
            int dizi_al_mi = 0;
            const Dugum *dizi_deger_eleman_ast = NULL;
            {
                const char *adi = d->veri.cagri.hedef
                    ? d->veri.cagri.hedef->veri.tanimlayici.metin : NULL;
                int adi_uz = d->veri.cagri.hedef
                    ? d->veri.cagri.hedef->veri.tanimlayici.uzunluk : 0;
                dizi_built_in =
                    (adi_uz == 9 && memcmp(adi, "dizi_ekle", 9) == 0) ||
                    (adi_uz == 7 && memcmp(adi, "dizi_al", 7) == 0) ||
                    (adi_uz == 8 && memcmp(adi, "dizi_yaz", 8) == 0);
                dizi_al_mi = (adi_uz == 7 && memcmp(adi, "dizi_al", 7) == 0);
                /* arg0 = descriptor olan tüm dizi_* (dizi_olustur HARİÇ — onun
                 * arg0'ı eleman sayısı N, descriptor değil). */
                dizi_desc_built_in = dizi_built_in ||
                    (adi_uz == 10 && memcmp(adi, "dizi_boyut", 10) == 0) ||
                    (adi_uz == 13 && memcmp(adi, "dizi_kapasite", 13) == 0) ||
                    (adi_uz == 20 &&
                     memcmp(adi, "dizi_kapasite_ayarla", 20) == 0);
                if (adi_uz == 8 && memcmp(adi, "dizi_yaz", 8) == 0) {
                    dizi_deger_arg = 2;  /* dizi_yaz: değer = arg[2] */
                }
                /* [D-451] `dizi_al(d, i)`de arg[1] INDEKStir, ELEMAN DEGERI
                 * DEGIL. Eleman tipini oraya forward etmek indeksi eleman
                 * tipinde degerlendirir. Tamsayi elemanda MASKELI kalir
                 * (int_donustur i64->i32 cevirir) ama `Dizi<kesirli64>`de
                 * indeks literali `fadd double 0.0, 0.0` olarak dogar ve
                 * `int_donustur` float->int cevirmedigi icin `i32 %<double>`
                 * yayilir = LLVM-RED. Olculdu. */
                if (dizi_al_mi) {
                    dizi_deger_arg = -1;   /* eleman-degeri argumani YOK */
                }
                if (dizi_built_in && n >= 1) {
                    const Dugum *arg0 = d->veri.cagri.argumanlar[0];
                    if (arg0 && arg0->tip == DUGUM_TANIMLAYICI) {
                        LlvmIsim *vi = isim_bul(g,
                            arg0->veri.tanimlayici.metin,
                            arg0->veri.tanimlayici.uzunluk);
                        if (vi && vi->eleman_llvm_tip) {
                            dizi_eleman_beklenen = vi->eleman_llvm_tip;
                        }
                        if (vi) dizi_deger_eleman_ast = vi->eleman_tip_ast;
                    } else if (arg0 && arg0->tip == DUGUM_ERISIM) {
                        /* D-029 fix (2): dizi struct-alani (s.ad) -> alan
                         * tipinden eleman IR cikar (yoksa metin ptr i32
                         * okunup SEGFAULT). */
                        const char *et = dizi_alan_eleman_ir(g, arg0);
                        if (et) dizi_eleman_beklenen = et;
                        dizi_deger_eleman_ast = dizi_alan_eleman_ast(g, arg0);
                    } else if (arg0) {
                        /* [D-438] TANIMLAYICI/ERISIM disi arg0: ic ice
                         * dizi_al, indeksleme ya da islev donusu. Ortak
                         * heap_dizi_eleman_ast makinesinden cozulur.
                         * Bu dal YOKTU -> eleman tipi kaybolup i32'ye
                         * dusuyordu; Dizi<Dizi<metin>> icin ic elemani
                         * ptr yerine i32 okuyup SEGFAULT veriyordu.
                         * D-437 ile AYNI SINIF, AYRI kaynak. */
                        const Dugum *ea = heap_dizi_eleman_ast(g, arg0);
                        if (ea) {
                            const char *et = ast_tip_to_ir(g, ea);
                            if (et) dizi_eleman_beklenen = et;
                            dizi_deger_eleman_ast = ea;
                        }
                    }
                }
            }

            /* === Tek-gecis ad cozumu (bkz. ast.h CozumKategorisi) ===
             * Resolver binding'i varsa arama ANAHTARINI o belirler —
             * string'le yeniden cozum YOK; tip kontrol ile codegen insa
             * geregi ayni sembole baglanir. Binding yoksa (COZUM_YOK:
             * built-in'ler, resolver kosmamis AST'ler) eski global-first
             * + aktif-onek-fallback yolu korunur (graceful degradation). */
            const Dugum *cg_hedef = d->veri.cagri.hedef;
            IslevKayit *ik = NULL;
            if (cg_hedef->cozum_kategori == COZUM_MODUL_UYESI &&
                cg_hedef->cozum_modul_onek) {
                /* Modul uyesi: resolver'in yazdigi onekle mangle et —
                 * ayni adli global VARSA BILE ona dusulmez. */
                int muz = 0;
                const char *mangled = modul_mangle(g,
                    cg_hedef->cozum_modul_onek,
                    cg_hedef->cozum_modul_onek_uz,
                    cg_hedef->veri.tanimlayici.metin,
                    cg_hedef->veri.tanimlayici.uzunluk, &muz);
                if (mangled) ik = islev_bul(g, mangled, muz);
            } else if (cg_hedef->cozum_kategori == COZUM_GLOBAL) {
                ik = islev_bul(g,
                    cg_hedef->veri.tanimlayici.metin,
                    cg_hedef->veri.tanimlayici.uzunluk);
            } else if (cg_hedef->cozum_kategori == COZUM_YOK) {
                ik = islev_bul(g,
                    cg_hedef->veri.tanimlayici.metin,
                    cg_hedef->veri.tanimlayici.uzunluk);
                /* D-001: modul govdesi icinden kardes islev ciplak-ad
                 * cagrisi — duz ad bulunamadiysa aktif onekle
                 * ("<modul>.<ad>") dene. Built-in'ler kayitli olmadigi
                 * icin etkilenmez. */
                if (!ik && g->aktif_modul_onek) {
                    int muz = 0;
                    const char *mangled = modul_mangle(g,
                        g->aktif_modul_onek, g->aktif_modul_onek_uz,
                        cg_hedef->veri.tanimlayici.metin,
                        cg_hedef->veri.tanimlayici.uzunluk, &muz);
                    if (mangled) ik = islev_bul(g, mangled, muz);
                }
            }
            /* COZUM_YEREL: ik NULL kalir — asagidaki indirect-call yolu
             * (function pointer lokali/parametresi) devralir. */

            /* Adim 7: Indirect call — hedef bir parametre/lokal degisken
             * (function pointer) ise call ptr ile ara. Args burada erken
             * evaluate edilir (dizi_eleman_beklenen icin arg[1] context). */
            if (!ik) {
                LlvmIsim *vi = isim_bul(g,
                    d->veri.cagri.hedef->veri.tanimlayici.metin,
                    d->veri.cagri.hedef->veri.tanimlayici.uzunluk);
                if (vi) {
                    IfadeSonuc *iargs = NULL;
                    if (n > 0) {
                        iargs = (IfadeSonuc *)arena_ayir(g->arena,
                            sizeof(IfadeSonuc) * (size_t)n);
                        for (int i = 0; i < n; i++) {
                            const char *ab = NULL;
                            if (i == dizi_deger_arg && dizi_eleman_beklenen) ab = dizi_eleman_beklenen;
                            /* D-625: closure parametre tipi biliniyorsa argüman
                             * O tiple doğar (literal genişliği) ve tamsayıda o
                             * genişliğe uyarlanır — yoksa i64 parametreye kırpılmış
                             * i32 geçer (LLVM dolaylı çağrıda imza denetlemez). */
                            const Dugum *ptd = kapanis_param_tip(
                                vi ? vi->kapanis_imza : NULL, i);
                            const char *pir = ptd ? ast_tip_to_ir(g, ptd) : NULL;
                            if (!ab && pir) ab = pir;
                            iargs[i] = ifade_uret(g,
                                d->veri.cagri.argumanlar[i], ab);
                            if (pir) {
                                iargs[i].reg = int_donustur_im(g, iargs[i].reg,
                                    iargs[i].tip, pir, ast_tip_isaretsiz_mi(ptd));
                                if (tip_genisligi(iargs[i].tip) &&
                                    tip_genisligi(pir))
                                    iargs[i].tip = pir;
                            }
                        }
                    }
                    /* D-293: dönüş tipini önce BİLDİRİLEN closure tipinden al
                     * (`işlev(...) -> T`). Fat value ("{ ptr, ptr }") T'yi
                     * sildiği için burası eskiden `beklenen ? beklenen : "i32"`
                     * TAHMİN ediyordu. Lambda dönüşü sabit i32 iken bu (yanlış
                     * ama) tutarlıydı; dönüş gövdeden çıkarsanınca tahmin kırıldı:
                     * beklenen'in yayılmadığı bağlamlarda (örn. `metin_uzunluk(f())`
                     * — built-in argümanı) ptr dönen lambda i32 olarak çağrılıp
                     * SEGFAULT üretiyordu. Bildirilen tip otoriter → önce o.
                     *
                     * D-295 (BLOKER onarımı): son çare "i32" DEĞİL, "i64".
                     * D-293 yalnız BİLDİRİLEN tipi kurtardı; ANNOTASYONSUZ
                     * closure (`değişken f = || "selam";`) hâlâ i32'ye düşüyor
                     * ve ptr dönen lambda i32 olarak çağrılıp SEGFAULT veriyordu
                     * (ölçüldü). i64 son çare, hedeflerimizde (x86_64/aarch64)
                     * işaretçi ve tamsayı dönüşünün AYNI yazmaçta (rax/x0)
                     * gelmesinden yararlanır → kırpma yok.
                     * KALAN AÇIK (dürüstçe): gövdesi kesirli dönen ANNOTASYONSUZ
                     * closure, beklenen de yoksa hâlâ yanlış yazmaçtan okur
                     * (double v0/xmm0'da). Bu vaka bugün de aşağı akışta LLVM
                     * tarafından GÜRÜLTÜLÜ reddediliyor (ölçüldü) — i64 onu
                     * sessizleştirmiyor; tam çözüm lambda dönüşünün çağrı
                     * yerinden önce bilinmesini ister (ayrı iş). */
                    const char *donus_indirect =
                        (vi && vi->kapanis_donus_ir) ? vi->kapanis_donus_ir
                        : (beklenen ? beklenen : "i64");
                    /* === V2-F1 fat-value dispatch === (D-940: ortak yol, üç kol) */
                    int fv = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = load { ptr, ptr }, ptr %%%d\n", fv, vi->reg_no);
                    return fat_cagri_uret(g, fv, donus_indirect, iargs, n);
                }
            }

            const char *cagri_adi = d->veri.cagri.hedef->veri.tanimlayici.metin;
            int cagri_adi_uz = d->veri.cagri.hedef->veri.tanimlayici.uzunluk;
            /* [D-459] `cagri_adi` asagida `kdl_*`e YENIDEN YAZILIR; yerlesigin
             * ORIJINAL adini metin-lik sorgusu icin sakla (bkz. 5482). */
            const char *ozgun_cagri_adi = cagri_adi;
            int ozgun_cagri_adi_uz = cagri_adi_uz;
            /* D-001: ik onek-fallback ile farkli (mangled) ad altinda
             * bulunduysa cagri adini ona cevir (@modul.ad). */
            if (ik && (ik->ad_uz != cagri_adi_uz ||
                       memcmp(ik->ad, cagri_adi, (size_t)cagri_adi_uz) != 0)) {
                cagri_adi = ik->ad;
                cagri_adi_uz = ik->ad_uz;
            }

            /* === Katman 2 (Concurrency / DRF V1) intrinsic emisyonu ===
             * Bu üçü aşağıdaki generic built-in şeridine SIĞMAZ: şerit yalnız
             * ad→kdl_ad yeniden-eşlemesi yapar ve KEMGU argümanlarını birebir
             * IR argümanına çevirir. Oysa görev_başlat'ın TEK argümanı bir fat
             * value'dur ve ÜÇ IR argümanına açılır; dondur ise hiç talimat
             * üretmez. Bu yüzden şeritten ÖNCE, kendi emisyonuyla erken döner.
             *
             * `!ik` (kullanıcı işlevi çözülmediyse) koşulu şeritteki D2/bug#3
             * dersinin aynısı: kullanıcı aynı adda bir işlev tanımlarsa çağrı
             * intrinsic'e KAÇIRILMAMALI. */
            if (!ik && n == 1 && cagri_adi_uz == 14 &&
                memcmp(cagri_adi, "g\xc3\xb6rev_ba\xc5\x9f" "lat", 14) == 0) {
                /* görev_başlat(c: işlev() -> T) -> görev<T>
                 * c = { ptr fn, ptr env } (V2-F1 fat value). Runtime ρ-ABI
                 * dispatch'ini env-null'a bakarak yapar; fn AYNI değer olarak
                 * her iki tipli parametreye de geçilir — böylece C tarafında
                 * fn-ptr cast'i (dolayısıyla -Wcast-function-type / -Wpedantic
                 * uyarısı) gerekmez. Bkz. kdl_runtime.c KdlGorevBare notu. */
                /* D-624: BLOK-form kapanış doğrudan buraya verilirse lifted
                 * lambda'nın dönüşü bağlamdan gelmeli — gelmezse emit i32'ye
                 * düşer ve `görev<tam64>` sonucu SESSİZCE KIRPILIR (ölçüldü:
                 * host -O2 exit 1, ARM64 `mov w0,#42`; -O0 x86'da rax'ın üst
                 * yarısı TESADÜFEN korunduğu için doğru GÖRÜNÜYORDU). Runtime
                 * ABI'si i64 taşır (KdlGorevBare) → tamsayı/bilinmeyen gövde
                 * i64 döner (self-host D-300 ile aynı); ptr/double tahmini
                 * korunur (metin T; kesirli T zaten DRF001 ile reddedilir).
                 * İfade-form DOKUNULMAZ: o yol doğal tipi kullanır ve doğrudur. */
                const char *eski_lbd_g = g->lambda_beklenen_donus;
                const Dugum *g_arg = d->veri.cagri.argumanlar[0];
                if (g_arg && g_arg->tip == DUGUM_LAMBDA &&
                    g_arg->veri.lambda.govde &&
                    g_arg->veri.lambda.govde->tip == DUGUM_BLOK) {
                    const char *tah = lambda_donus_tahmin_l(g, g_arg);
                    g->lambda_beklenen_donus =
                        (tah && (strcmp(tah, "ptr") == 0 ||
                                 strcmp(tah, "double") == 0 ||
                                 strcmp(tah, "float") == 0 ||
                                 strcmp(tah, "void") == 0)) ? tah : "i64";
                }
                IfadeSonuc c = ifade_uret(g, d->veri.cagri.argumanlar[0],
                                          "{ ptr, ptr }");
                g->lambda_beklenen_donus = eski_lbd_g;
                int fnr = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = extractvalue { ptr, ptr } %%%d, 0\n", fnr, c.reg);
                int envr = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = extractvalue { ptr, ptr } %%%d, 1\n", envr, c.reg);
                /* D-940: çıplak işaretli env (1) runtime'a OLDUĞU GİBİ gider: runtime env'i yalnız fn'e fazladan
                 * yazmaç argümanı olarak iletir (kdl_runtime.c fn_kapanis(ρ, env); bare-metal kg_dil_cagir) ve
                 * görev gövdesi DAİMA sıfır parametrelidir (DRF001) → çıplak gövde ρ ve env'i yok sayar (çağıran
                 * temizler: SysV, AAPCS64, Win64). Ayırt edilemeyen ek dal eklenmedi (cg_ciplak_islev_degeri ölçer). */
                /* D-309: ρ_sahip POZİTİF hapsedilme kanıtı — kanıtlanırsa
                 * runtime join'de ρ_sahip'i serbest bırakır; kanıtlanamazsa
                 * (0) eski davranış: sızdır. Kanıt gövde AST'sinden üretilir
                 * (gorev_rho_confined); escape DFA'ya GÜVENMEZ. */
                int rho_ok = gorev_rho_confined(g, d->veri.cagri.argumanlar[0]);
                int r = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call ptr @kdl_gorev_basla_kapanis"
                    "(ptr %%%d, ptr %%%d, ptr %%%d, i32 %d)\n",
                    r, fnr, fnr, envr, rho_ok);
                /* Karar 1 (D-30x): görev_başlat → sonuç<görev<T>, metin>.
                 * görev<T> ve metin İKİSİ de IR'de ptr → aggregate T'den BAĞIMSIZ
                 * olarak DAİMA { i8, ptr, ptr }. Sarma DALLANMASIZ:
                 *   tag = (handle == null) ? 1(hata) : 0(tamam)
                 * ve üç alan da koşulsuz doldurulur — okuyucu (eşleş) tag'e göre
                 * alan 1'i (görev handle) ya da alan 2'yi (hata metni) okur,
                 * diğerini yok sayar. Başarısızlıkta handle zaten null'dır ama
                 * tag=1 olduğundan okunmaz; başarıda hata metni yok sayılır.
                 * Runtime spawn başarısızsa NULL döndürür (panik YOK, D-296 çözümü). */
                int r_isnull = yeni_reg(g);
                fprintf(g->out, "  %%%d = icmp eq ptr %%%d, null\n", r_isnull, r);
                int r_tag = yeni_reg(g);
                fprintf(g->out, "  %%%d = zext i1 %%%d to i8\n", r_tag, r_isnull);
                int r_slot = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca { i8, ptr, ptr }\n", r_slot);
                int r_g0 = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = getelementptr { i8, ptr, ptr }, ptr %%%d, i32 0, i32 0\n",
                    r_g0, r_slot);
                fprintf(g->out, "  store i8 %%%d, ptr %%%d\n", r_tag, r_g0);
                int r_g1 = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = getelementptr { i8, ptr, ptr }, ptr %%%d, i32 0, i32 1\n",
                    r_g1, r_slot);
                fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", r, r_g1);
                int r_emsg = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = getelementptr [20 x i8], ptr @.gorev_hata_str, i32 0, i32 0\n",
                    r_emsg);
                int r_g2 = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = getelementptr { i8, ptr, ptr }, ptr %%%d, i32 0, i32 2\n",
                    r_g2, r_slot);
                fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", r_emsg, r_g2);
                int r_load = yeni_reg(g);
                fprintf(g->out, "  %%%d = load { i8, ptr, ptr }, ptr %%%d\n",
                    r_load, r_slot);
                IfadeSonuc s = { r_load, "{ i8, ptr, ptr }", 0, 0 };
                return s;
            }
            if (!ik && n == 1 && cagri_adi_uz == 17 &&
                memcmp(cagri_adi, "g\xc3\xb6rev_birle\xc5\x9f" "tir", 17) == 0) {
                /* görev_birleştir(g: görev<T>) -> T  (R-BİRLEŞTİR: join)
                 * D-294: runtime i64 taşır (metin/&T gibi işaretçi T'ler için;
                 * i32 taşıma işaretçiyi kırpardı). Sonuç burada T'ye daraltılır.
                 * T'nin IR'i BİLDİRİLEN `görev<T>`den gelir (gorev_ic_ir) —
                 * görev<T> IR'de opak `ptr` olduğu için T başka türlü bilinemez.
                 * Annotasyonsuz görev → gorev_ic_ir NULL → beklenen'e düşülür.
                 * KESİRLİ T tip kontrolünde reddedilir (wrapper x0/rax okur,
                 * float v0/xmm0'dadır → bitcast SESSİZ çöp olurdu). */
                IfadeSonuc gv = ifade_uret(g, d->veri.cagri.argumanlar[0],
                                           "ptr");
                LlvmIsim *gi = NULL;
                if (d->veri.cagri.argumanlar[0]->tip == DUGUM_TANIMLAYICI) {
                    gi = isim_bul(g,
                        d->veri.cagri.argumanlar[0]->veri.tanimlayici.metin,
                        d->veri.cagri.argumanlar[0]->veri.tanimlayici.uzunluk);
                }
                /* D-295 (BLOKER onarımı): son çare "i32" DEĞİL, "i64".
                 * Eski zincir `... : (beklenen ? beklenen : "i32")` idi ve
                 * annotasyonsuz görev + beklenen-yok durumunda i64 runtime
                 * sonucunu SESSİZCE kırpıyordu:
                 *   `değişken c = görev_başlat(|| buyuk_tam64);`
                 *   `değişken s = görev_birleştir(c);`   -> trunc i64->i32
                 * --check OK, LLVM OK, program YANLIŞ cevap veriyordu (ölçüldü:
                 * 2^32 için exit 99, doğrusu 1); T=metin'de segfault. Yani D-291
                 * öncesindeki GÜRÜLTÜLÜ hatayı (tanımsız sembol) SESSİZ yanlışa
                 * çeviriyordu — projenin loud>silent ilkesinin ihlali.
                 * i64 son çare taşıyıcının tam genişliğidir: kırpma YOK. Gerçek T
                 * dar bir tamsayıysa daraltmayı aşağı akıştaki int_donustur
                 * beklenen tiple yapar; T işaretçi ise i64'ü ptr yerine kullanmak
                 * LLVM'de tip hatasıdır (GÜRÜLTÜLÜ) — sessiz bozulma değil. */
                const char *t_ir = (gi && gi->gorev_ic_ir) ? gi->gorev_ic_ir
                                 : (beklenen ? beklenen : "i64");
                int r64 = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call i64 @kdl_gorev_birlestir(ptr %%%d)\n",
                    r64, gv.reg);
                if (strcmp(t_ir, "i64") == 0) {
                    IfadeSonuc s = { r64, "i64", 0, 0};
                    return s;
                }
                int r = yeni_reg(g);
                if (strcmp(t_ir, "ptr") == 0) {
                    fprintf(g->out, "  %%%d = inttoptr i64 %%%d to ptr\n",
                            r, r64);
                } else if (strcmp(t_ir, "void") == 0) {
                    /* görev<boş>: sonuç yok — çağıran yine de bir IfadeSonuc
                     * bekler (built-in void-call desenindeki placeholder). */
                    fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
                    IfadeSonuc s = { r, "i32", 0, 0};
                    return s;
                } else {
                    /* i1/i8/i16/i32 → trunc (i32 dönen lambda'nın üst 32 biti
                     * ÇÖP olduğu için bu daraltma ŞART, kozmetik değil). */
                    fprintf(g->out, "  %%%d = trunc i64 %%%d to %s\n",
                            r, r64, t_ir);
                }
                IfadeSonuc s = { r, t_ir, 0, 0};
                return s;
            }
            if (!ik && n == 1 && cagri_adi_uz == 14 &&
                memcmp(cagri_adi, "kanal_olu\xc5\x9ftur", 14) == 0) {
                /* kanal_oluştur(kapasite: tam32) -> kanal<T>  (IR: ptr)
                 * T yalnız tip-kontrolde yaşar; runtime kanal monomorfik i32
                 * taşır (bkz. görev_birleştir'deki T=tam32 notu — aynı sınır). */
                IfadeSonuc kap = ifade_uret(g, d->veri.cagri.argumanlar[0],
                                            "i32");
                int r = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call ptr @kdl_kanal_olustur(i32 %%%d)\n",
                    r, kap.reg);
                IfadeSonuc s = { r, "ptr", 0, 0};
                return s;
            }
            if (!ik && n == 2 && cagri_adi_uz == 13 &&
                memcmp(cagri_adi, "kanal_g\xc3\xb6nder", 13) == 0) {
                /* kanal_gönder(k: kanal<T>, v: T) -> boş  (R-KANAL gönderim)
                 * Runtime kanal DOLUYSA BLOKLAR (akış denetimi).
                 *
                 * D-295: değer i32'ye ZORLANMIYOR, T'nin doğal tipiyle üretilip
                 * i64'e genişletiliyor. Eskiden `ifade_uret(v, "i32")` idi ve
                 * `kanal<tam64>`de değeri SESSİZCE kırpıyordu (ölçüldü: 2^33
                 * gönderilip alındığında eşit çıkmıyordu). `--check` bunu DRF006
                 * ile reddediyordu ama `--llvm` tip kontrolünü ÇALIŞTIRMAZ →
                 * o yol sessiz veri kaybına açıktı. Artık taşıyıcı i64. */
                IfadeSonuc kv = ifade_uret(g, d->veri.cagri.argumanlar[0],
                                           "ptr");
                LlvmIsim *ki = NULL;
                if (d->veri.cagri.argumanlar[0]->tip == DUGUM_TANIMLAYICI) {
                    ki = isim_bul(g,
                        d->veri.cagri.argumanlar[0]->veri.tanimlayici.metin,
                        d->veri.cagri.argumanlar[0]->veri.tanimlayici.uzunluk);
                }
                const char *kt = (ki && ki->kanal_ic_ir) ? ki->kanal_ic_ir
                                                         : "i64";
                IfadeSonuc vv = ifade_uret(g, d->veri.cagri.argumanlar[1], kt);
                int v64 = vv.reg;
                if (strcmp(vv.tip, "i64") != 0) {
                    v64 = yeni_reg(g);
                    if (strcmp(vv.tip, "ptr") == 0) {
                        fprintf(g->out, "  %%%d = ptrtoint ptr %%%d to i64\n",
                                v64, vv.reg);
                    } else {
                        /* i1/i8/i16/i32 → sext (KEMGU tamsayıları işaretli;
                         * dtamN işaretsiz yolu alım tarafında trunc ile geri
                         * daraltıldığı için bit deseni korunur). */
                        fprintf(g->out, "  %%%d = sext %s %%%d to i64\n",
                                v64, vv.tip, vv.reg);
                    }
                }
                fprintf(g->out,
                    "  call void @kdl_kanal_gonder(ptr %%%d, i64 %%%d)\n",
                    kv.reg, v64);
                /* Çağıran bir IfadeSonuc bekliyor — void yerine placeholder
                 * (built-in şeridindeki void-call deseninin aynısı). */
                int r = yeni_reg(g);
                fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
                IfadeSonuc s = { r, "i32", 0, 0};
                return s;
            }
            if (!ik && n == 1 && cagri_adi_uz == 8 &&
                memcmp(cagri_adi, "kanal_al", 8) == 0) {
                /* kanal_al(k: kanal<T>) -> T  (R-KANAL alım)
                 * Runtime kanal BOŞSA BLOKLAR — böylece "henüz gönderilmedi"
                 * ile "0 gönderildi" karışmaz (eski non-blocking sürümün
                 * sessiz-yanlış-cevabı). */
                /* D-295: runtime i64 taşır; sonuç T'ye daraltılır
                 * (görev_birleştir ile birebir aynı desen). T bildirilen
                 * `kanal<T>`den gelir; kurtarılamazsa i64 (kırpma YOK). */
                IfadeSonuc kv = ifade_uret(g, d->veri.cagri.argumanlar[0],
                                           "ptr");
                LlvmIsim *ki = NULL;
                if (d->veri.cagri.argumanlar[0]->tip == DUGUM_TANIMLAYICI) {
                    ki = isim_bul(g,
                        d->veri.cagri.argumanlar[0]->veri.tanimlayici.metin,
                        d->veri.cagri.argumanlar[0]->veri.tanimlayici.uzunluk);
                }
                const char *kt = (ki && ki->kanal_ic_ir) ? ki->kanal_ic_ir
                               : (beklenen ? beklenen : "i64");
                int a64 = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call i64 @kdl_kanal_al(ptr %%%d)\n", a64, kv.reg);
                if (strcmp(kt, "i64") == 0) {
                    IfadeSonuc s = { a64, "i64", 0, 0};
                    return s;
                }
                int r = yeni_reg(g);
                if (strcmp(kt, "ptr") == 0) {
                    fprintf(g->out, "  %%%d = inttoptr i64 %%%d to ptr\n",
                            r, a64);
                } else {
                    fprintf(g->out, "  %%%d = trunc i64 %%%d to %s\n",
                            r, a64, kt);
                }
                IfadeSonuc s = { r, kt, 0, 0};
                return s;
            }
            if (!ik && n == 1 && cagri_adi_uz == 6 &&
                memcmp(cagri_adi, "dondur", 6) == 0) {
                /* dondur(v: &değişken T) -> &T  (R-PAYLAŞ)
                 * V1'de bu YALNIZ bir tip-seviyesi işlemi: mutable referansı
                 * immutable'a daraltır. Runtime temsili aynı ptr → identity,
                 * sıfır talimat. Gerçek frozen-flag zorlaması V2 (tip_kontrol.c
                 * DRF005 notu). Bu dal olmadan `call ptr @dondur(...)` üretilip
                 * TANIMSIZ SEMBOL link hatası veriyordu. */
                return ifade_uret(g, d->veri.cagri.argumanlar[0], "ptr");
            }
            if (!ik && n == 1 &&
                ((cagri_adi_uz == 9 &&
                  memcmp(cagri_adi, "g\xc3\xb6nderen", 9) == 0) ||
                 (cagri_adi_uz == 4 &&
                  memcmp(cagri_adi, "alan", 4) == 0))) {
                /* D-303: gönderen(k)/alan(k) — kanal yön ucu projeksiyonu.
                 * Runtime-free IDENTITY (dondur gibi): gönderen<T>/alan<T>
                 * uçları aynı KdlKanal* ptr'ına type-level görünümdür; codegen
                 * hiç talimat üretmez, argümanı aynen döndürür. Yön güvenliği
                 * tamamen tip kontrolünde (DRF007). `!ik` guard: kullanıcının
                 * `alan` adlı işlevi varsa ONA düşer (isim gaspı yok). */
                return ifade_uret(g, d->veri.cagri.argumanlar[0], "ptr");
            }

            /* Built-in libc / kdl mapping */
            const char *kdl_donus = NULL;  /* override (NULL ise auto) */
            /* src-bugfix'ten: param_beklenen + builtin_donus (genis tasarim) */
            const char *param_beklenen[8] = { NULL, NULL, NULL, NULL,
                                              NULL, NULL, NULL, NULL };
            const char *builtin_donus = NULL;
            (void)param_beklenen; (void)builtin_donus;
            /* D2 (bug #3): builtin ad-eslestirme zinciri yalniz KULLANICI islevi
             * COZULMEDIYSE (ik==NULL) calismali. Aksi halde kullanici-tanimli
             * `yazdir`/`yaz_*`/`metin_*`/`dizi_*` islevleri builtin'e kacirilir
             * (hijack). Kullanıcı kolu zincirin tamamını atlamalı: yalnız ilk
             * koşula !ik eklemek sonraki else-if dallarını korumaz (C009). */
            if (ik) {
                /* Kullanıcı işlevinin adı ve imzası korunur. */
            } else if (cagri_adi_uz == 6 && memcmp(cagri_adi, "yazdir", 6) == 0) {
                cagri_adi = "puts"; cagri_adi_uz = 4;
            } else if (cagri_adi_uz == 9 && memcmp(cagri_adi, "bellek_al", 9) == 0) {
                cagri_adi = "malloc"; cagri_adi_uz = 6;
            } else if (cagri_adi_uz == 14 &&
                       memcmp(cagri_adi, "bellek_serbest", 14) == 0) {
                cagri_adi = "free"; cagri_adi_uz = 4;
            } else if (cagri_adi_uz == 14 &&
                       memcmp(cagri_adi, "bellek_kopyala", 14) == 0) {
                cagri_adi = "memcpy"; cagri_adi_uz = 6;
            } else if (cagri_adi_uz == 10 &&
                       memcmp(cagri_adi, "yazdir_tam", 10) == 0) {
                cagri_adi = "kdl_yazdir_tam"; cagri_adi_uz = 14;
                param_beklenen[0] = "i32"; builtin_donus = "void";
            } else if (cagri_adi_uz == 12 &&
                       memcmp(cagri_adi, "yazdir_tam64", 12) == 0) {
                cagri_adi = "kdl_yazdir_tam64"; cagri_adi_uz = 16;
                param_beklenen[0] = "i64"; builtin_donus = "void";
            } else if (cagri_adi_uz == 12 &&
                       memcmp(cagri_adi, "yazdir_satir", 12) == 0) {
                cagri_adi = "kdl_yazdir_satir"; cagri_adi_uz = 16;
                builtin_donus = "void";
            } else if (cagri_adi_uz == 7 &&
                       memcmp(cagri_adi, "yaz_tam", 7) == 0) {
                cagri_adi = "kdl_yaz_tam"; cagri_adi_uz = 11;
                param_beklenen[0] = "i32"; builtin_donus = "void";
            } else if (cagri_adi_uz == 8 &&
                       memcmp(cagri_adi, "yaz_bayt", 8) == 0) {
                cagri_adi = "kdl_yaz_bayt"; cagri_adi_uz = 12;
                param_beklenen[0] = "i32"; builtin_donus = "void";
            } else if (cagri_adi_uz == 15 &&
                       memcmp(cagri_adi, "ondalik_bicimle", 15) == 0) {
                cagri_adi = "kdl_ondalik_bicimle"; cagri_adi_uz = 19;
                param_beklenen[0] = "ptr"; builtin_donus = "ptr";
            } else if (cagri_adi_uz == 9 &&
                       memcmp(cagri_adi, "yaz_tam64", 9) == 0) {
                cagri_adi = "kdl_yaz_tam64"; cagri_adi_uz = 13;
                param_beklenen[0] = "i64"; builtin_donus = "void";
            /* [D-459] tam_metin `i64` alir -> eslemesi BU (ERKEN) merdivende
             * OLMALI: `param_beklenen` argumanlar DEGERLENDIRILMEDEN once
             * okunur (bkz. ~5082). Asagidaki gec merdivene koyunca deger
             * `i32` olarak gecti ve LLVM bunu SESSIZCE kabul etti (D-295) ->
             * `tam_metin(0 - 4207)` yanlis dizgi uretti. Iki merdiven var ve
             * hangisine yazdigin ONEMLI. */
            } else if (cagri_adi_uz == 11 &&
                       memcmp(cagri_adi, "os_rastgele", 11) == 0) {
                cagri_adi = "kdl_os_rastgele"; cagri_adi_uz = 15;   /* [D-713] */
                builtin_donus = "i64";
            } else if (cagri_adi_uz == 9 &&
                       memcmp(cagri_adi, "tam_metin", 9) == 0) {
                cagri_adi = "kdl_tam_metin"; cagri_adi_uz = 13;
                param_beklenen[0] = "i64"; builtin_donus = "ptr";
            } else if (cagri_adi_uz == 12 &&
                       memcmp(cagri_adi, "yazdir_metin", 12) == 0) {
                /* Bare-metal hedef icin: yazdir_metin -> kdl_yazdir_metin
                 * (UART backend). Host hedefte ayni isim runtime/kdl_runtime.c
                 * fputs yoluna gider. */
                cagri_adi = "kdl_yazdir_metin"; cagri_adi_uz = 16;
                param_beklenen[0] = "ptr"; builtin_donus = "void";
            } else if (cagri_adi_uz == 11 &&
                       memcmp(cagri_adi, "yazdir_hata", 11) == 0) {
                /* [D-450] STDERR — tanilar stdout'u kirletmemeli. */
                cagri_adi = "kdl_yazdir_hata"; cagri_adi_uz = 15;
                param_beklenen[0] = "ptr"; builtin_donus = "void";
            } else if (cagri_adi_uz == 20 &&
                       memcmp(cagri_adi, "yazdir_isaretsiz_tam", 20) == 0) {
                cagri_adi = "kdl_yazdir_isaretsiz_tam"; cagri_adi_uz = 24;
                param_beklenen[0] = "i32"; builtin_donus = "void";
            } else if (cagri_adi_uz == 22 &&
                       memcmp(cagri_adi, "yazdir_isaretsiz_tam64", 22) == 0) {
                cagri_adi = "kdl_yazdir_isaretsiz_tam64"; cagri_adi_uz = 26;
                param_beklenen[0] = "i64"; builtin_donus = "void";
            } else if (cagri_adi_uz == 16 &&
                       memcmp(cagri_adi, "yazdir_onaltilik", 16) == 0) {
                cagri_adi = "kdl_yazdir_onaltilik"; cagri_adi_uz = 20;
                param_beklenen[0] = "i64"; builtin_donus = "void";
            } else if (cagri_adi_uz == 13 &&
                       memcmp(cagri_adi, "yaz_onaltilik", 13) == 0) {
                cagri_adi = "kdl_yaz_onaltilik"; cagri_adi_uz = 17;
                param_beklenen[0] = "i64"; builtin_donus = "void";
            } else if (cagri_adi_uz == 15 &&
                       memcmp(cagri_adi, "yazdir_karakter", 15) == 0) {
                cagri_adi = "kdl_yazdir_karakter"; cagri_adi_uz = 19;
                param_beklenen[0] = "i32"; builtin_donus = "void";
            } else if (cagri_adi_uz == 12 &&
                       memcmp(cagri_adi, "yaz_karakter", 12) == 0) {
                cagri_adi = "kdl_yaz_karakter"; cagri_adi_uz = 16;
                param_beklenen[0] = "i32"; builtin_donus = "void";
            } else if (cagri_adi_uz == 12 &&
                       memcmp(cagri_adi, "oku_karakter", 12) == 0) {
                cagri_adi = "kdl_oku_karakter"; cagri_adi_uz = 16;
                builtin_donus = "i32";
            }
            /* Not: `yaz_metin` built-in olarak register edilmiyor — bkz.
             * tip_kontrol.c'deki cakisma aciklamasi (stdlib/dosya.kem). */

            IfadeSonuc *args = NULL;
            if (n > 0) {
                args = (IfadeSonuc *)arena_ayir(g->arena,
                    sizeof(IfadeSonuc) * (size_t)n);
                for (int i = 0; i < n; i++) {
                    /* [F-dizi-arg] Çıplak `[..]` literali doğrudan bir dizi_*
                     * built-in'e descriptor (arg0) ya da iç-içe değer argümanı
                     * olarak geçiyorsa HEAP KdlDizi* zorla — aksi halde stack
                     * [N×T] alloca runtime'da KdlDizi* sanılıp stack çöpü
                     * okunur (ASan misaligned / access-violation; repro:
                     * dizi_al([5,6,7],1) ve dizi_ekle(dis,[40,50,60])). Yalnız
                     * built-in'de (!ik); kullanıcı `Dizi<T>` paramı aşağıdaki
                     * D-070 yolundan geçer. */
                    const Dugum *argi = d->veri.cagri.argumanlar[i];
                    if (!ik && argi && argi->tip == DUGUM_DIZI_OLUSTUR) {
                        if (i == 0 && dizi_desc_built_in) {
                            /* descriptor arg0: dizi_al'da eleman tipi = dönüş
                             * beklenen; diğerlerinde (boyut/kapasite/temp ekle)
                             * eleman tipi işlemi etkilemez → i32 varsayılan. */
                            const char *eb = (dizi_al_mi && beklenen && *beklenen)
                                ? beklenen : "i32";
                            args[i] = dizi_literal_heap_emit(g, argi, eb, NULL);
                            continue;
                        }
                        if (i == dizi_deger_arg && dizi_built_in &&
                            dizi_deger_eleman_ast &&
                            dizi_deger_eleman_ast->tip == DUGUM_TIP_DIZI) {
                            /* iç-içe Dizi<Dizi<T>>: değer-arg literali Dizi<T>;
                             * elemanı (T) recursive bağlam olarak ver. */
                            args[i] = dizi_literal_heap_emit(g, argi, NULL,
                                dizi_deger_eleman_ast->veri.tip_dizi.eleman_tip);
                            continue;
                        }
                    }
                    /* HEAD: dizi_ekle/al icin arg[1] dizi_eleman_beklenen.
                     * src-bugfix: I/O built-in icin param_beklenen[i]. */
                    const char *bekle = (i < 8) ? param_beklenen[i] : NULL;
                    if (!bekle && i == dizi_deger_arg && dizi_eleman_beklenen) {
                        bekle = dizi_eleman_beklenen;
                    }
                    /* Liste<T> BUG-3 fix (probe pF): ciplak literal arg
                     * callee'nin tam64 paramina i32 emit ediliyordu ->
                     * imza-uyumsuz IR -> SEGFAULT. Generic islevde yalniz
                     * SOMUT paramlara beklenen verilir — generic-param
                     * iceren paramlar atlanir (T inference arg'in dogal
                     * tipinden). generic_param_beklenen ile tek-kaynak
                     * (YOL yolu da ayni helper'i kullanir). */
                    if (!bekle && ik && ik->ast) {
                        bekle = generic_param_beklenen(g, d, ik->ast, i);
                    }
                    /* D-070 (Sınıf A): arg `Dizi<T>` parametresine gidiyorsa
                     * beklenen_tip=Dizi<T> AST düğümü ver → `[..]` literal HEAP
                     * KdlDizi olur (stack [N x T] değil). Aksi: callee xs'i KdlDizi*
                     * sanıp stack-array'i okur → misaligned UB/SEGFAULT. D-044'ün
                     * "tüm Dizi<T> bağlamları heap" amacını çağrı-arg'a tamamlar. */
                    const Dugum *cagri_eski_bt = g->beklenen_tip;
                    if (ik && ik->ast && ik->ast->tip == DUGUM_ISLEV &&
                        i < ik->ast->veri.islev.param_sayi) {
                        const Dugum *pp = ik->ast->veri.islev.parametreler[i];
                        /* [D-465] `seçimlik<T>` / `sonuç<T,H>` parametreleri de
                         * beklenen_tip kurmali. Oncesinde SADECE Dizi<T> vardi
                         * (D-070) -> `f(hiç)` ve `f(değer(42))` yapicilari
                         * cozulemiyordu: C "tanimsiz tanimlayici" ile durur,
                         * self-host `@değer` tanimsiz IR yayar. Mekanizma
                         * ZATEN VARDI (yapici_uret + beklenen_tip), yalnizca
                         * kapisi dardi. */
                        if (pp && pp->veri.parametre.tip &&
                            (pp->veri.parametre.tip->tip == DUGUM_TIP_DIZI ||
                             pp->veri.parametre.tip->tip == DUGUM_TIP_SECIMLIK ||
                             pp->veri.parametre.tip->tip == DUGUM_TIP_SONUC)) {
                            g->beklenen_tip = pp->veri.parametre.tip;
                        }
                    }
                    /* [C30-001] `dizi_ekle(xs, değer(..))` / `dizi_yaz(xs, i, hiç)`:
                     * eleman `seçimlik<T>`/`sonuç<T,H>` ise yapıcı beklenen tipi
                     * ELEMAN AST'inden almalı (D-465 yalnız kullanıcı işlevi
                     * parametresini kapsıyordu) — yoksa `@değer` tanımsız (LLVM-RED). */
                    if (!ik && i == dizi_deger_arg && dizi_built_in && dizi_deger_eleman_ast &&
                        (dizi_deger_eleman_ast->tip == DUGUM_TIP_SECIMLIK ||
                         dizi_deger_eleman_ast->tip == DUGUM_TIP_SONUC)) {
                        g->beklenen_tip = dizi_deger_eleman_ast;
                    }
                    /* [D-711 turbofish] `ilk::<tam64>([8589934592])`: literal dizi
                     * argumani beklenen `Dizi<T>` ile kurulur; T acik argumanla
                     * IKAME edilmeli, yoksa eleman genisligi ikamesiz `T`den
                     * (i32) gelir ve 2^33 SESSIZCE KIRPILIR (olculdu: exit 1).
                     * DAR: yalniz literal dizi argumani — baska ifadeler
                     * cagiranin ikame baglaminda kalmali. */
                    TipSubst *tf_eski = g->substler;
                    if (ik && ik->ast && ik->ast->tip == DUGUM_ISLEV &&
                        d->veri.cagri.argumanlar[i] &&
                        d->veri.cagri.argumanlar[i]->tip == DUGUM_DIZI_OLUSTUR) {
                        tf_eski = turbofish_subst_it(g, d, ik->ast);
                        /* [D-717] turbofish YOKSA literalin dogal eleman tipi. */
                        if (g->substler == tf_eski && d->veri.cagri.tip_arg_sayi == 0) {
                            tf_eski = literal_dizi_subst_it(g, ik->ast, i,
                                d->veri.cagri.argumanlar[i]);
                        }
                    }
                    args[i] = ifade_uret(g, d->veri.cagri.argumanlar[i], bekle);
                    g->substler = tf_eski;
                    g->beklenen_tip = cagri_eski_bt;
                    if (bekle && strcmp(args[i].tip, bekle) != 0 &&
                        (strcmp(bekle, "i64") == 0 ||
                         strcmp(bekle, "i32") == 0 ||
                         strcmp(bekle, "i16") == 0 ||
                         strcmp(bekle, "i8") == 0) &&
                        (strcmp(args[i].tip, "i64") == 0 ||
                         strcmp(args[i].tip, "i32") == 0 ||
                         strcmp(args[i].tip, "i16") == 0 ||
                         strcmp(args[i].tip, "i8") == 0)) {
                        int nr = int_donustur(g, args[i].reg, args[i].tip, bekle);
                        args[i].reg = nr;
                        args[i].tip = bekle;
                    }
                }
            }
            /* Konsolidasyon: args sonrasi mapping ve intrinsicler.
             * `if/else if` chain artik bağimsiz, args alloc'tan sonra. */
            if (ik) {
                /* C009: kullanıcı işlevi tüm yerleşik öneklerinden önce gelir. */
            } else if (cagri_adi_uz >= 6 && memcmp(cagri_adi, "metin_", 6) == 0) {
                /* Madde A: metin_* yerleşiği -> kdl_metin_*. */
                static char kdl_buf[64];
                int n = cagri_adi_uz < 56 ? cagri_adi_uz : 56;
                memcpy(kdl_buf, "kdl_", 4);
                memcpy(kdl_buf + 4, cagri_adi, (size_t)n);
                kdl_buf[4 + n] = '\0';
                cagri_adi = kdl_buf; cagri_adi_uz = 4 + n;
                if (n == 13 && memcmp(kdl_buf + 4, "metin_uzunluk", 13) == 0) {
                    kdl_donus = "i32";
                } else if (n == 10 && memcmp(kdl_buf + 4, "metin_bayt", 10) == 0) {
                    kdl_donus = "i8";
                } else if ((n == 12 && memcmp(kdl_buf + 4, "metin_icerir", 12) == 0) ||
                           (n == 12 && memcmp(kdl_buf + 4, "metin_baslar", 12) == 0) ||
                           (n == 11 && memcmp(kdl_buf + 4, "metin_biter", 11) == 0) ||
                           (n == 10 && memcmp(kdl_buf + 4, "metin_esit", 10) == 0) ||
                           /* [D-459] yuklem: gecerli bir tamsayi metni mi */
                           (n == 17 && memcmp(kdl_buf + 4, "metin_tam_gecerli", 17) == 0) ||
                           /* [D-460] */
                           (n == 21 && memcmp(kdl_buf + 4, "metin_kesirli_gecerli", 21) == 0)) {
                    kdl_donus = "i1";
                } else if (n == 9 && memcmp(kdl_buf + 4, "metin_tam", 9) == 0) {
                    kdl_donus = "i64";   /* [D-459] tam64 doner */
                } else if (n == 13 && memcmp(kdl_buf + 4, "metin_kesirli", 13) == 0) {
                    kdl_donus = "double";   /* [D-460] */
                } else {
                    kdl_donus = "ptr";
                }
            }
            /* Madde G: dosya_* built-in -> kdl_dosya_* */
            /* [D-455] kilit_* -> kdl_kilit_* (dosya_* ile ayni onek deseni). */
            else if (cagri_adi_uz >= 6 && memcmp(cagri_adi, "kilit_", 6) == 0) {
                static char kdl_kilit_buf[64];
                int n = cagri_adi_uz < 56 ? cagri_adi_uz : 56;
                memcpy(kdl_kilit_buf, "kdl_", 4);
                memcpy(kdl_kilit_buf + 4, cagri_adi, (size_t)n);
                kdl_kilit_buf[4 + n] = '\0';
                cagri_adi = kdl_kilit_buf; cagri_adi_uz = 4 + n;
                if (n == 13 && memcmp(kdl_kilit_buf + 4, "kilit_olustur", 13) == 0) {
                    kdl_donus = "ptr";
                } else {
                    /* al / birak / yok: void, tek opak handle argumani */
                    param_beklenen[0] = "ptr";
                    kdl_donus = "void";
                }
            }
            /* [D-458] kod_metin / kod_gecerli -> kdl_* (i32 alir) */
            else if (cagri_adi_uz == 9 &&
                     memcmp(cagri_adi, "kod_metin", 9) == 0) {
                cagri_adi = "kdl_kod_metin"; cagri_adi_uz = 13;
                param_beklenen[0] = "i32";
                kdl_donus = "ptr";
            }
            else if (cagri_adi_uz == 11 &&
                     memcmp(cagri_adi, "kod_gecerli", 11) == 0) {
                cagri_adi = "kdl_kod_gecerli"; cagri_adi_uz = 15;
                param_beklenen[0] = "i32";
                /* `dosya_gecerli` (D-449) ile AYNI desen: runtime `int32_t`
                 * doner (deger kesin 0/1), IR `i1` bildirir. */
                kdl_donus = "i1";
            }
            /* [D-457] kesirli_metin -> kdl_kesirli_metin (double alir, ptr doner) */
            else if (cagri_adi_uz == 13 &&
                     memcmp(cagri_adi, "kesirli_metin", 13) == 0) {
                cagri_adi = "kdl_kesirli_metin"; cagri_adi_uz = 17;
                param_beklenen[0] = "double";
                kdl_donus = "ptr";
            }
            /* [D-466] soket_* -> kdl_soket_*. `soket_baglan` YETKI argumani
             * alir ama IR'da yetki TASINMAZ (checker'da tuketilmis bir
             * kontroldur) -> runtime imzasi (host, port). */
            /* ⚠ ONEK DEGIL TAM ESLESME: `memcmp(cagri_adi, "soket_", 6)`
             * yazmistim ve derleyicinin KENDI yardimcisi `soket_kontrol`u
             * (selfhost/codegen.kem icinde) de yakaladi -> `@kdl_soket_kontrol`
             * tanimsiz (olculdu: self-host derlenemedi). Onek eslemesi
             * ad-YAKALAYICIDIR; kapali bir kume icin tam eslesme sart. */
            else if ((cagri_adi_uz == 12 &&
                      memcmp(cagri_adi, "soket_baglan", 12) == 0) ||
                     (cagri_adi_uz == 12 &&
                      memcmp(cagri_adi, "soket_gonder", 12) == 0) ||
                     (cagri_adi_uz == 8 &&
                      memcmp(cagri_adi, "soket_al", 8) == 0) ||
                     (cagri_adi_uz == 11 &&
                      memcmp(cagri_adi, "soket_kapat", 11) == 0) ||
                     (cagri_adi_uz == 13 &&
                      memcmp(cagri_adi, "soket_gecerli", 13) == 0) ||
                     (cagri_adi_uz == 17 &&
                      memcmp(cagri_adi, "soket_zaman_asimi", 17) == 0) ||
                     (cagri_adi_uz == 16 &&
                      memcmp(cagri_adi, "soket_zaman_asti", 16) == 0)) {
                static char kdl_sok_buf[64];
                int n = cagri_adi_uz < 56 ? cagri_adi_uz : 56;
                memcpy(kdl_sok_buf, "kdl_", 4);
                memcpy(kdl_sok_buf + 4, cagri_adi, (size_t)n);
                kdl_sok_buf[4 + n] = '\0';
                cagri_adi = kdl_sok_buf; cagri_adi_uz = 4 + n;
                /* NOT: `soket_baglan` buraya ULASMAZ — yukaridaki intrinsic
                 * onu daha once yakalar (yetki argumanini dusurmek icin). */
                if (n == 8 && memcmp(kdl_sok_buf + 4, "soket_al", 8) == 0) {
                    param_beklenen[0] = "ptr"; param_beklenen[1] = "i32";
                    kdl_donus = "ptr";
                } else if (n == 13 && memcmp(kdl_sok_buf + 4, "soket_gecerli", 13) == 0) {
                    param_beklenen[0] = "ptr";
                    kdl_donus = "i1";
                } else if (n == 16 &&
                           memcmp(kdl_sok_buf + 4, "soket_zaman_asti", 16) == 0) {
                    kdl_donus = "i1";   /* [D-470] argumansiz yuklem */
                } else if (n == 17 &&
                           memcmp(kdl_sok_buf + 4, "soket_zaman_asimi", 17) == 0) {
                    param_beklenen[0] = "ptr"; param_beklenen[1] = "i32";
                    kdl_donus = "i32";
                } else {
                    /* gonder / kapat -> i32 */
                    param_beklenen[0] = "ptr";
                    kdl_donus = "i32";
                }
            }
            /* [D-456] semafor_* / bariyer_* -> kdl_* (kilit_* ile ayni desen).
             * `_olustur` tam32 alir + opak ptr doner; digerleri ptr alir, void. */
            else if ((cagri_adi_uz >= 8 && memcmp(cagri_adi, "semafor_", 8) == 0) ||
                     (cagri_adi_uz >= 8 && memcmp(cagri_adi, "bariyer_", 8) == 0)) {
                static char kdl_snk_buf[64];
                int n = cagri_adi_uz < 56 ? cagri_adi_uz : 56;
                memcpy(kdl_snk_buf, "kdl_", 4);
                memcpy(kdl_snk_buf + 4, cagri_adi, (size_t)n);
                kdl_snk_buf[4 + n] = '\0';
                cagri_adi = kdl_snk_buf; cagri_adi_uz = 4 + n;
                if (n == 15 && memcmp(kdl_snk_buf + 4 + 8, "olustur", 7) == 0) {
                    param_beklenen[0] = "i32";
                    kdl_donus = "ptr";
                } else {
                    param_beklenen[0] = "ptr";
                    kdl_donus = "void";
                }
            }
            else if (cagri_adi_uz >= 6 && memcmp(cagri_adi, "dosya_", 6) == 0) {
                static char kdl_dosya_buf[64];
                int n = cagri_adi_uz < 56 ? cagri_adi_uz : 56;
                memcpy(kdl_dosya_buf, "kdl_", 4);
                memcpy(kdl_dosya_buf + 4, cagri_adi, (size_t)n);
                kdl_dosya_buf[4 + n] = '\0';
                cagri_adi = kdl_dosya_buf; cagri_adi_uz = 4 + n;
                if (n == 8 && memcmp(kdl_dosya_buf + 4, "dosya_ac", 8) == 0) {
                    kdl_donus = "ptr";
                } else if (n == 9 && memcmp(kdl_dosya_buf + 4, "dosya_oku", 9) == 0) {
                    kdl_donus = "ptr";
                } else if ((n == 9 && memcmp(kdl_dosya_buf + 4, "dosya_yaz", 9) == 0) ||
                           (n == 9 && memcmp(kdl_dosya_buf + 4, "dosya_sil", 9) == 0) ||
                           (n == 22 && memcmp(kdl_dosya_buf + 4,
                                              "dosya_yeniden_adlandir", 22) == 0)) {
                    kdl_donus = "i32";
                } else if (n == 11 && memcmp(kdl_dosya_buf + 4, "dosya_kapat", 11) == 0) {
                    kdl_donus = "void";
                } else if (n == 12 && memcmp(kdl_dosya_buf + 4, "dosya_var_mi", 12) == 0) {
                    kdl_donus = "i1";
                } else if (n == 13 &&
                           memcmp(kdl_dosya_buf + 4, "dosya_gecerli", 13) == 0) {
                    kdl_donus = "i1";   /* [D-449] opak handle null-sorgusu */
                } else if (n == 14 &&
                           memcmp(kdl_dosya_buf + 4, "dosya_gecersiz", 14) == 0) {
                    kdl_donus = "ptr";  /* [D-449] NULL sentinel */
                } else if (n == 11 && memcmp(kdl_dosya_buf + 4, "dosya_boyut", 11) == 0) {
                    kdl_donus = "i64";
                } else if ((n == 14 && memcmp(kdl_dosya_buf + 4, "dosya_bayt_oku", 14) == 0) ||
                           (n == 14 && memcmp(kdl_dosya_buf + 4, "dosya_bayt_yaz", 14) == 0) ||
                           (n == 19 && memcmp(kdl_dosya_buf + 4, "dosya_dizin_olustur", 19) == 0) ||
                           (n == 15 && memcmp(kdl_dosya_buf + 4, "dosya_dizin_sil", 15) == 0)) {
                    kdl_donus = "i32";   /* [D-804] */
                } else if (n == 18 && memcmp(kdl_dosya_buf + 4, "dosya_dizin_var_mi", 18) == 0) {
                    kdl_donus = "i1";    /* [D-804] */
                } else {
                    kdl_donus = "ptr";
                }
            }
            /* Madde B: dinamik dizi intrinsicleri (dizi_olustur/ekle/al/boyut)
             * — element tipi arg/return inference ile belirlenir. */
            else if (cagri_adi_uz == 12 &&
                     memcmp(cagri_adi, "dizi_olustur", 12) == 0) {
                /* dizi_olustur(N) -> ptr (KdlDizi*). D-030 fix: element_byte
                 * ptr/i64 elemanlar icin 8 OLMALI. Sabit 4 degeri,
                 * kapasite_ayarla'da ptr/tam64 dizisini YARI boyutta reserve
                 * edip dizi_ekle_ptr/tam64'te (boyut<kapasite iken) HEAP-BUFFER-
                 * OVERFLOW'a yol aciyordu (ASan: kdl_dizi_ekle_ptr container
                 * overflow; Dizi<metin> 32 reserve -> yalniz 16 ptr). Eleman
                 * tipi degisken annotasyonundan (g->beklenen_tip = Dizi<T>);
                 * bilinmiyorsa (struct-alan inşası vb.) 8 = guvenli max (i32'yi
                 * 2x reserve eder ama tasma imkansiz). */
                int eb = 8;
                /* [D-509] ELEMAN IR'i AYRICA TASINIR. D-506 yonlendirmeyi
                 * `(eb == 8) ? "i64" : "i32"` ile besliyordu; bu, BAYT
                 * GENISLIGINE indirgeme yaptigi icin ISARETCI-LIGI SILIYORDU:
                 * `tam64` (gercek skaler, guvenli) ile `metin`/`&Yapi`/
                 * `Dizi<T>` (ptr eleman, GUVENSIZ) ayni kovaya dusuyor ve
                 * ikisi de "skaler" sayilip rho_yerel'e gidiyordu — oysa
                 * `bolge_yerel_yonlendir`in kendi kosulu ptr elemani REDDEDER
                 * (ic heap-ref `dizi_al` ile kacabilir). Self-host DOGRUYDU,
                 * oracle YANLISTI (D-442 sinifi); sertlestirilen bolge_operand
                 * kapisi ortaya cikardi. Bilinmeyen eleman -> "ptr" = DENY. */
                const char *dz_elem = "ptr";
                {
                    const Dugum *bt = g->beklenen_tip;
                    if (bt && bt->tip == DUGUM_TIP_REFERANS)
                        bt = bt->veri.tip_referans.hedef_tip;
                    if (bt && bt->tip == DUGUM_TIP_DIZI) {
                        const char *eir = ast_tip_to_ir(g,
                            bt->veri.tip_dizi.eleman_tip);
                        if (eir) {
                            dz_elem = eir;
                            if (strcmp(eir, "ptr") != 0 &&
                                strcmp(eir, "i64") != 0) {
                                eb = 4;  /* i32 (ve bilinmeyen skaler) -> 4 byte */
                                /* [D-778] dar eleman: eleman_byte_yaz ile ayni kural */
                                if (strcmp(eir, "i8") == 0) eb = 1;
                                else if (strcmp(eir, "i16") == 0) eb = 2;
                            }
                        }
                    }
                }
                int rr = yeni_reg(g);
                int kap = args[0].reg;
                int kap_i32 = int_donustur(g, kap, args[0].tip, "i32");
                /* [D-506] BOLGE YONLENDIRMESI. Onceden `g->rho_ref` SABIT
                 * KODLUYDU: `dizi_olustur(N)` DAIMA cagiran bolgesine gidiyordu,
                 * oysa dizi LITERALI yonlendiriliyordu. Olculdu: ayni govde
                 * literalle rho_yerel, `dizi_olustur` ile rho_global; 200K
                 * cagrida zirve bellek 100 MB (sabit olmasi gerekirken).
                 * `dizi_olustur` boyutlu dizi kurmanin DEYIMSEL yoludur.
                 * SAGLAMLIK AYNEN: `bolge_yerel_yonlendir` iki POZITIF kosul
                 * arar (skaler eleman + hapsedilme kaniti); kanit yoksa
                 * rho_caller doner = ESKI davranis. */
                const char *dz_rho = bolge_yerel_yonlendir(g, d, dz_elem);
                fprintf(g->out,
                    "  %%%d = call ptr @kdl_dizi_olustur(ptr %s, i32 ",
                    rr, dz_rho);
                /* C002: yapı elemanını skalerin 4 baytına indirme. Literal dizi
                 * yoluyla aynı LLVM sizeof ifadesi hizalama ve dolguyu korur.
                 * Self-host zaten bu yolu kullanır; skaler ABI değişmez. */
                if (dizi_eleman_struct_mi(dz_elem))
                    kdl_eleman_byte_yaz(g->out, dz_elem);
                else
                    fprintf(g->out, "%d", eb);
                fputs(")\n", g->out);
                /* Adim 6: kapasiteyi pre-reserve et (kullanici N istiyor) */
                fprintf(g->out,
                    "  call void @kdl_dizi_kapasite_ayarla(ptr %s, ptr %%%d, i32 %%%d)\n",
                    dz_rho, rr, kap_i32);   /* [D-506] AYNI rho */   /* V2-F4.2a: ρ */
                IfadeSonuc s = { rr, "ptr", 0, 0};
                return s;
            }
            else if (cagri_adi_uz == 9 &&
                     memcmp(cagri_adi, "dizi_ekle", 9) == 0) {
                /* dizi_ekle(d, e) -> void. T = dizi_eleman_beklenen ya da
                 * e'in tipinden tahmin */
                const char *et = dizi_eleman_beklenen
                    ? dizi_eleman_beklenen
                    : (n > 1 ? args[1].tip : "i32");
                /* D-087: struct eleman → by-value kdl_dizi_ekle_yapi. */
                if (dizi_eleman_struct_mi(et) && n > 1) {
                    dizi_struct_ekle_emit(g, args[0].reg, args[1].reg, et);
                    int rr = yeni_reg(g);
                    fprintf(g->out, "  %%%d = add i32 0, 0\n", rr);
                    IfadeSonuc s = { rr, "i32", 0, 0};
                    return s;
                }
                const char *fn;
                const char *cast_tip = et;
                /* [D-451] kesirli eleman → bit-deseni tasiyici tamsayiya
                 * bitcast et; erisimci sonegi tasiyiciya gore secilir. */
                const char *kes_tas = dizi_kesirli_tasiyici(et);
                int ev;
                if (kes_tas) {
                    fn = (strcmp(kes_tas, "i64") == 0)
                         ? "kdl_dizi_ekle_tam64" : "kdl_dizi_ekle_tam";
                    cast_tip = kes_tas;
                    ev = (n > 1) ? dizi_bitcast_emit(g, args[1].reg,
                                                     et, kes_tas) : 0;
                } else {
                if (strcmp(et, "i64") == 0) fn = "kdl_dizi_ekle_tam64";
                else if (strcmp(et, "ptr") == 0) fn = "kdl_dizi_ekle_ptr";
                else { fn = "kdl_dizi_ekle_tam"; cast_tip = "i32"; }
                if (dizi_dar_mi(et)) {   /* [D-708] eleman isaretine gore genislet */
                    ev = (n > 1) ? dizi_dar_yaz(g, args[1].reg, args[1].tip, et,
                             ast_tip_isaretsiz_mi(dizi_deger_eleman_ast)) : 0;
                } else {
                ev = (n > 1) ? int_donustur(g, args[1].reg,
                                                 args[1].tip, cast_tip)
                                 : 0;
                }
                }
                fprintf(g->out,
                    "  call void @%s(ptr %s, ptr %%%d, %s %%%d)\n",
                    fn, g->rho_ref, args[0].reg, cast_tip, ev);   /* V2-F4.2a: ρ */
                /* void donus — placeholder i32 0 */
                int rr = yeni_reg(g);
                fprintf(g->out, "  %%%d = add i32 0, 0\n", rr);
                IfadeSonuc s = { rr, "i32", 0, 0};
                return s;
            }
            else if (cagri_adi_uz == 7 &&
                     memcmp(cagri_adi, "dizi_al", 7) == 0) {
                /* dizi_al(d, i) -> T. T: dizi_eleman_beklenen > beklenen > i32 */
                const char *et = dizi_eleman_beklenen
                    ? dizi_eleman_beklenen
                    : ((beklenen && *beklenen) ? beklenen : "i32");
                int idx_i32 = (n > 1) ? int_donustur(g, args[1].reg,
                                                      args[1].tip, "i32") : 0;
                /* D-087: struct eleman → by-value kdl_dizi_al_yapi + load. */
                if (dizi_eleman_struct_mi(et)) {
                    return dizi_struct_al_emit(g, args[0].reg, idx_i32, et);
                }
                const char *fn;
                /* [D-451] kesirli eleman → tasiyici tamsayi olarak OKU, sonra
                 * bitcast ile kesirliye don. Bitler korunur. */
                const char *kes_tas_al = dizi_kesirli_tasiyici(et);
                if (kes_tas_al) {
                    fn = (strcmp(kes_tas_al, "i64") == 0)
                         ? "kdl_dizi_al_tam64" : "kdl_dizi_al_tam";
                    int raw = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                        raw, kes_tas_al, fn, args[0].reg, idx_i32);
                    int fr = dizi_bitcast_emit(g, raw, kes_tas_al, et);
                    IfadeSonuc sf = { fr, et, 0, 0};
                    return sf;
                }
                if (dizi_dar_mi(et)) {   /* [D-708] i32 oku + daralt, isaret eleman tipinden */
                    int dr = dizi_dar_oku(g, "kdl_dizi_al_tam", args[0].reg,
                                          idx_i32, et);
                    IfadeSonuc sd = { dr, et,
                                      ast_tip_isaretsiz_mi(dizi_deger_eleman_ast), 0};
                    return sd;
                }
                if (strcmp(et, "i64") == 0) fn = "kdl_dizi_al_tam64";
                else if (strcmp(et, "ptr") == 0) fn = "kdl_dizi_al_ptr";
                else { fn = "kdl_dizi_al_tam"; et = "i32"; }
                int rr = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                    rr, et, fn, args[0].reg, idx_i32);
                /* [D-951] C37-001: `dizi_al` yerlesiginde de (yukaridaki indeks yolunun ikizi). */
                IfadeSonuc s = { rr, et,
                    strcmp(et, "ptr") != 0 ? ast_tip_isaretsiz_mi(dizi_deger_eleman_ast) : 0, 0};
                return s;
            }
            else if (cagri_adi_uz == 8 &&
                     memcmp(cagri_adi, "dizi_yaz", 8) == 0) {
                /* dizi_yaz(d, i, v) -> void. i. elemanı yerinde yaz.
                 * Eleman tipi: dizi_eleman_beklenen > args[2].tip > i32. */
                const char *et = dizi_eleman_beklenen
                    ? dizi_eleman_beklenen
                    : (n > 2 ? args[2].tip : "i32");
                int idx_i32 = (n > 1) ? int_donustur(g, args[1].reg,
                                                      args[1].tip, "i32") : 0;
                /* D-087: struct eleman → by-value kdl_dizi_yaz_yapi. */
                if (dizi_eleman_struct_mi(et) && n > 2) {
                    dizi_struct_yaz_emit(g, args[0].reg, idx_i32,
                                         args[2].reg, et);
                    int rr = yeni_reg(g);
                    fprintf(g->out, "  %%%d = add i32 0, 0\n", rr);
                    IfadeSonuc s = { rr, "i32", 0, 0};
                    return s;
                }
                const char *fn;
                const char *cast_tip = et;
                const char *kes_tas_y = dizi_kesirli_tasiyici(et);   /* [D-451] */
                int ev;
                if (kes_tas_y) {
                    fn = (strcmp(kes_tas_y, "i64") == 0)
                         ? "kdl_dizi_yaz_tam64" : "kdl_dizi_yaz_tam";
                    cast_tip = kes_tas_y;
                    ev = (n > 2) ? dizi_bitcast_emit(g, args[2].reg,
                                                     et, kes_tas_y) : 0;
                } else {
                if (strcmp(et, "i64") == 0) fn = "kdl_dizi_yaz_tam64";
                else if (strcmp(et, "ptr") == 0) fn = "kdl_dizi_yaz_ptr";
                else { fn = "kdl_dizi_yaz_tam"; cast_tip = "i32"; }
                if (dizi_dar_mi(et)) {   /* [D-708] eleman isaretine gore genislet */
                    ev = (n > 2) ? dizi_dar_yaz(g, args[2].reg, args[2].tip, et,
                             ast_tip_isaretsiz_mi(dizi_deger_eleman_ast)) : 0;
                } else {
                ev = (n > 2) ? int_donustur(g, args[2].reg,
                                                 args[2].tip, cast_tip) : 0;
                }
                }
                fprintf(g->out,
                    "  call void @%s(ptr %%%d, i32 %%%d, %s %%%d)\n",
                    fn, args[0].reg, idx_i32, cast_tip, ev);
                int rr = yeni_reg(g);
                fprintf(g->out, "  %%%d = add i32 0, 0\n", rr);
                IfadeSonuc s = { rr, "i32", 0, 0};
                return s;
            }
            /* [D-938] bölge_bu(): bu işlevin ρ_ref'i (çıplakta null). Çağrı DEĞİL değer yayılır. */
            else if (cagri_adi_uz == 9 && memcmp(cagri_adi, "b\xc3\xb6" "lge_bu", 9) == 0) {
                int rr = yeni_reg(g);
                fprintf(g->out, "  %%%d = getelementptr i8, ptr %s, i64 0\n", rr,
                        g->rho_ref ? g->rho_ref : "null");
                IfadeSonuc s = { rr, "ptr", 0, 0};
                return s;
            }
            /* [D-454] bir() / sıfır() — birim deger intrinsic'leri.
             * Tip kontrolu donus tipini BEKLENEN'den verir; codegen burada o
             * IR tipinde SABIT yayar. Generic govdede beklenen `T`dir ve
             * monomorfizasyonda somutlasir, dolayisiyla dogru genislik/kind
             * (i32/i64/float/double) kendiliginden gelir.
             * Cagri DEGIL sabit yayilir: `@bir` diye bir sembol YOKTUR. */
            else if ((cagri_adi_uz == 3 && memcmp(cagri_adi, "bir", 3) == 0) ||
                     (cagri_adi_uz == 7 &&
                      memcmp(cagri_adi, "s\xc4\xb1" "f\xc4\xb1" "r", 7) == 0)) {
                int bir_mi = (cagri_adi_uz == 3);
                const char *bt = (beklenen && *beklenen) ? beklenen : "i32";
                int rr = yeni_reg(g);
                if (tip_kesirli_mi(bt)) {
                    fprintf(g->out, "  %%%d = fadd %s 0.0, %s\n",
                            rr, bt, bir_mi ? "1.0" : "0.0");
                } else {
                    fprintf(g->out, "  %%%d = add %s 0, %d\n",
                            rr, bt, bir_mi ? 1 : 0);
                }
                IfadeSonuc s = { rr, bt, 0, 0};
                return s;
            }
            else if (cagri_adi_uz == 10 &&
                     memcmp(cagri_adi, "dizi_boyut", 10) == 0) {
                int rr = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call i32 @kdl_dizi_boyut(ptr %%%d)\n",
                    rr, args[0].reg);
                IfadeSonuc s = { rr, "i32", 0, 0};
                return s;
            }
            /* Adim 6: dizi_kapasite + dizi_kapasite_ayarla */
            else if (cagri_adi_uz == 13 &&
                     memcmp(cagri_adi, "dizi_kapasite", 13) == 0) {
                int rr = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = call i32 @kdl_dizi_kapasite(ptr %%%d)\n",
                    rr, args[0].reg);
                IfadeSonuc s = { rr, "i32", 0, 0};
                return s;
            }
            else if (cagri_adi_uz == 20 &&
                     memcmp(cagri_adi, "dizi_kapasite_ayarla", 20) == 0) {
                int yk = (n > 1) ? int_donustur(g, args[1].reg,
                                                 args[1].tip, "i32") : 0;
                fprintf(g->out,
                    "  call void @kdl_dizi_kapasite_ayarla(ptr %s, ptr %%%d, i32 %%%d)\n",
                    g->rho_ref, args[0].reg, yk);   /* V2-F4.2a: ρ */
                int rr = yeni_reg(g);
                fprintf(g->out, "  %%%d = add i32 0, 0\n", rr);
                IfadeSonuc s = { rr, "i32", 0, 0};
                return s;
            }
            /* Adim 1: CLI args + OTP yardimcilari */
            else if (cagri_adi_uz == 8 &&
                     memcmp(cagri_adi, "arg_sayi", 8) == 0) {
                cagri_adi = "kdl_arg_sayi"; cagri_adi_uz = 12;
                kdl_donus = "i32";
            }
            else if (cagri_adi_uz == 6 &&
                     memcmp(cagri_adi, "arg_al", 6) == 0) {
                cagri_adi = "kdl_arg_al"; cagri_adi_uz = 10;
                kdl_donus = "ptr";
            }
            else if (cagri_adi_uz == 16 &&
                     memcmp(cagri_adi, "otp_anahtar_uret", 16) == 0) {
                cagri_adi = "kdl_otp_anahtar_uret"; cagri_adi_uz = 20;
                kdl_donus = "i32";
            }
            else if (cagri_adi_uz == 14 &&
                     memcmp(cagri_adi, "otp_xor_uygula", 14) == 0) {
                cagri_adi = "kdl_otp_xor_uygula"; cagri_adi_uz = 18;
                kdl_donus = "i32";
            }

            const char *donus = kdl_donus ? kdl_donus
                              : builtin_donus ? builtin_donus
                              : (ik ? ik->donus_tip
                                    : (beklenen ? beklenen : "i32"));

            /* Generic islev: ortak instantiation makinesine yonlendir
             * (capraz-modul YOL yolu da ayni helper'i kullanir). */
            if (ik && ik->generic_mi && ik->ast) {
                return generic_islev_cagri_uret(g, d, ik->ast, args, n, donus, NULL, NULL);
            }

            /* V2-F4.2a: kullanıcı-fn (ik!=NULL) ρ ilk arg alır; built-in (ik==NULL:
             * yazdir/metin/dosya/...) ρ ALMAZ. D-257: çıplak user-fn → C-ABI, ρ YOK. */
            int u_rho = (ik != NULL) && !(ik->ast && ik->ast->veri.islev.ciplak_mi);
            /* [D-774] E4k-B: dönüş-saf çağrılana ρ_yerel (çağıranın dönüşünde serbest). */
            const char *u_rho_arg = cagri_rho_sec(g, d);
            /* [D-833] E4k-A2a: --tahliye → metin üreten yerleşik çağıranın bölgesine (rho_ref; yerleşikte
             * çağrılan-özel ρ_yerel seçimi YOK — muhafazakâr). */
            static char tahliye_r_ad[96];
            if (!ik && g_tahliye_bolge && tahliye_metin_uretir(cagri_adi, cagri_adi_uz) &&
                cagri_adi_uz < (int)sizeof(tahliye_r_ad) - 3) {
                memcpy(tahliye_r_ad, cagri_adi, (size_t)cagri_adi_uz);
                memcpy(tahliye_r_ad + cagri_adi_uz, "_r", 3);
                cagri_adi = tahliye_r_ad;
                cagri_adi_uz += 2;
                u_rho = 1;
                u_rho_arg = g->rho_ref;
            }
            if (strcmp(donus, "void") == 0) {
                /* void-returning call: register atama yok */
                fputs("  call void @", g->out);
                yerel_ad_yaz(g->out, cagri_adi, cagri_adi_uz);
                fputs("(", g->out);
                if (u_rho) fprintf(g->out, "ptr %s", u_rho_arg);
                for (int i = 0; i < n; i++) {
                    if (i > 0 || u_rho) fputs(", ", g->out);
                    fprintf(g->out, "%s %%%d", args[i].tip, args[i].reg);
                }
                fputs(")\n", g->out);
                /* Caller bir IfadeSonuc bekliyor — placeholder i32 0 */
                int r = yeni_reg(g);
                fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
                IfadeSonuc s = { r, "i32", 0, 0};
                return s;
            }
            int r = yeni_reg(g);
            fprintf(g->out, "  %%%d = call %s @", r, donus);
            yerel_ad_yaz(g->out, cagri_adi, cagri_adi_uz);
            fputs("(", g->out);
            if (u_rho) fprintf(g->out, "ptr %s", u_rho_arg);   /* V2-F4.2a: ρ (kullanıcı-fn) */
            for (int i = 0; i < n; i++) {
                if (i > 0 || u_rho) fputs(", ", g->out);
                fprintf(g->out, "%s %%%d", args[i].tip, args[i].reg);
            }
            fputs(")\n", g->out);
            /* [D-459] Yerlesikte `ik == NULL` oldugu icin metin-lik BILGISI
             * KAYBOLUYORDU: `metin_birlestir("","b") == "b"` `icmp eq ptr`
             * yayip C'de exit 7 veriyordu (self-host DOGRU yapiyordu, parite
             * ters yonde). Annotasyonlu bir baglama (`degisken a: metin = ...`)
             * bilgiyi tasidigi icin kusur yalnizca DOGRUDAN cagri ve
             * ANNOTASYONSUZ baglama seklinde gorunuyordu -- bu yuzden D-449'un
             * korpusundan kacmisti. */
            IfadeSonuc s = { r, donus, ik ? ik->donus_isaretsiz : 0,
                             ik ? ik->donus_metin
                                : builtin_metin_donus_mu(ozgun_cagri_adi,
                                                         ozgun_cagri_adi_uz) };
            return s;
        }

        /* Linear Types V1 — IR'da zero-overhead (tekkez<T> = T):
         * Audit gap #5: kullan(e) lineer unwrap — onceden default'a
         * dusup ('ifade tipi 33 desteklenmiyor') SESSIZ 0 donerdi.
         * Lineer muhasebe tamamen tip kontrolde; IR pass-through. */
        case DUGUM_KULLAN_IFADE:
            return ifade_uret(g, d->veri.kullan_ifade.operand, beklenen);

        /* Audit gap #6: imha(e) — linear dispose. Operand yan etkileri
         * icin degerlendirilir, deger dusurulur (primitif/transparent
         * tipler icin runtime is yok). Onceden sessiz 0 + yorum. */
        case DUGUM_IMHA_IFADE: {
            (void)ifade_uret(g, d->veri.imha_ifade.operand, NULL);
            int r = yeni_reg(g);
            fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
            IfadeSonuc s = { r, "i32", 0, 0};
            return s;
        }

        case DUGUM_TIP_DONUSTUR: {
            /* Madde E: x olarak T — explicit cast */
            const char *hedef = ast_tip_to_ir(g, d->veri.tip_donustur.hedef_tip);
            if (!hedef) hedef = "i32";
            /* D-005: hedef tip isaretsizligi sonuca tasinir */
            int hedef_isz = ast_tip_isaretsiz_mi(
                d->veri.tip_donustur.hedef_tip);
            /* D-248 (GAP-1): int <-> ptr cast. hedef ptr ise kaynağı i64 (adres
             * genişliği) olarak üret; inttoptr/ptrtoint emit. tip_kontrol
             * güvensiz-scope garanti eder (raw pointer güvensiz-only). */
            int hedef_ptr = (strcmp(hedef, "ptr") == 0);
            const char *kaynak_bekle = hedef_ptr ? "i64" : hedef;
            IfadeSonuc kaynak = ifade_uret(g, d->veri.tip_donustur.kaynak,
                                            kaynak_bekle);
            if (strcmp(kaynak.tip, hedef) == 0) {
                kaynak.isaretsiz = hedef_isz;
                return kaynak;
            }
            int kaynak_ptr = (strcmp(kaynak.tip, "ptr") == 0);
            if (hedef_ptr && !kaynak_ptr) {
                int rp = yeni_reg(g);
                fprintf(g->out, "  %%%d = inttoptr %s %%%d to ptr\n",
                        rp, kaynak.tip, kaynak.reg);
                IfadeSonuc s = { rp, "ptr", 0, 0};
                return s;
            }
            if (kaynak_ptr && !hedef_ptr) {
                int rp = yeni_reg(g);
                fprintf(g->out, "  %%%d = ptrtoint ptr %%%d to %s\n",
                        rp, kaynak.reg, hedef);
                IfadeSonuc s = { rp, hedef, hedef_isz, 0};
                return s;
            }
            int k_kesirli = tip_kesirli_mi(kaynak.tip);
            int h_kesirli = tip_kesirli_mi(hedef);
            int r = yeni_reg(g);
            if (!k_kesirli && !h_kesirli) {
                /* int -> int: zext/sext/trunc — kaynak isaretsizse zext */
                int rr = int_donustur_im(g, kaynak.reg, kaynak.tip, hedef,
                                         kaynak.isaretsiz);
                IfadeSonuc s = { rr, hedef, hedef_isz, 0};
                return s;
            }
            if (!k_kesirli && h_kesirli) {
                /* int -> float/double: sitofp */
                fprintf(g->out, "  %%%d = sitofp %s %%%d to %s\n",
                        r, kaynak.tip, kaynak.reg, hedef);
                IfadeSonuc s = { r, hedef, 0, 0};
                return s;
            }
            if (k_kesirli && !h_kesirli) {
                /* float/double -> int: fptosi */
                fprintf(g->out, "  %%%d = fptosi %s %%%d to %s\n",
                        r, kaynak.tip, kaynak.reg, hedef);
                IfadeSonuc s = { r, hedef, 0, 0};
                return s;
            }
            /* float <-> double */
            if (strcmp(kaynak.tip, "float") == 0 &&
                strcmp(hedef, "double") == 0) {
                fprintf(g->out, "  %%%d = fpext float %%%d to double\n",
                        r, kaynak.reg);
            } else {
                fprintf(g->out, "  %%%d = fptrunc double %%%d to float\n",
                        r, kaynak.reg);
            }
            IfadeSonuc s = { r, hedef, 0, 0};
            return s;
        }

        case DUGUM_LAMBDA: {
            /* D-071 + V2-F1/F2: closure değeri = fat value { ptr fn, ptr env }
             * (by-value). Capture by-value. env F2'den itibaren HEAP (@malloc) →
             * closure kaçabilir (env yaşar). Lifted @lambda_N(ptr env, params)
             * DEFERRED emit (bekleyen_lambdalar). */
            int np = d->veri.lambda.param_sayi;
            const char **p_ad = (const char **)arena_ayir(g->arena,
                sizeof(char *) * (size_t)(np > 0 ? np : 1));
            int *p_uz = (int *)arena_ayir(g->arena,
                sizeof(int) * (size_t)(np > 0 ? np : 1));
            for (int i = 0; i < np; i++) {
                p_ad[i] = d->veri.lambda.parametreler[i]->veri.parametre.ad;
                p_uz[i] = d->veri.lambda.parametreler[i]->veri.parametre.ad_uzunluk;
            }
            CaptureCtx cc;
            cc.g = g; cc.param_adlar = p_ad; cc.param_uzlar = p_uz;
            cc.param_sayi = np; cc.sayi = 0;
            lambda_serbest_tara(&cc, d->veri.lambda.govde);
            char *mang = (char *)arena_ayir(g->arena, 24);
            snprintf(mang, 24, "lambda_%d", g->lambda_sayaci++);
            /* env struct tip string: { ir0, ir1, ... } (capture yoksa kullanılmaz) */
            char envtip[512]; int eo = 0;
            eo += snprintf(envtip + eo, sizeof(envtip) - eo, "{ ");
            for (int i = 0; i < cc.sayi; i++)
                eo += snprintf(envtip + eo, sizeof(envtip) - eo, "%s%s",
                               i ? ", " : "", cc.irler[i]);
            snprintf(envtip + eo, sizeof(envtip) - eo, " }");
            int env_reg = -1;
            if (cc.sayi > 0) {
                env_reg = yeni_reg(g);
                /* V2-F2: env STACK alloca yerine HEAP (@malloc — dizi/metin ile
                 * AYNI allokatör; F4 region-dealloc buraya bağlanır). Closure
                 * frame'i aşsa bile env yaşar → kaçış UAF'i ortadan kalkar.
                 * SERBEST BIRAKMA YOK (leak — dizi/metin status-quo; F4 sonra).
                 * Boyut = sizeof(envtip): LLVM constexpr GEP-null idiomu (D-087);
                 * padding/alignment LLVM layout'uyla birebir. */
                /* [D-507] KAPANIS ENV BOLGE YONLENDIRMESI. Onceden KOSULSUZ
                 * `@malloc` idi ve HIC serbest edilmiyordu (bu blogun kendi
                 * yorumu: "SERBEST BIRAKMA YOK (leak ...); F4 sonra").
                 * Kapanis bagi HAPSEDILMISSE (escape.c ky_isaretle LAMBDA
                 * dali) env ρ_yerel den alinir -> islev sonunda TOPLU serbest.
                 * Kanit YOKSA `@malloc` AYNEN kalir = ESKI davranis (sizar
                 * ama UAF yok). D-494/D-506 ile ayni default-DENY deseni.
                 * ⚠ SAGLAMLIK G006 YA DAYANIR: lifted govde env e isaretci
                 *   donduremez (`|| &a` reddediliyor). */
                if (g->rho_yerel && escape_kesin_yerel(g->aktif_escape, d)) {
                    fprintf(g->out,
                        "  %%%d = call ptr @kdl_bolge_ayir(ptr %s, i64 ptrtoint "
                        "(ptr getelementptr (%s, ptr null, i32 1) to i64))\n",
                        env_reg, g->rho_yerel, envtip);
                } else {
                    fprintf(g->out,
                        "  %%%d = call ptr @malloc(i64 ptrtoint "
                        "(ptr getelementptr (%s, ptr null, i32 1) to i64))\n",
                        env_reg, envtip);
                }
                for (int i = 0; i < cc.sayi; i++) {
                    LlvmIsim *vi = isim_bul(g, cc.adlar[i], cc.uzlar[i]);
                    int lv = yeni_reg(g);
                    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n",
                            lv, cc.irler[i], vi ? vi->reg_no : 0);
                    int gp = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = getelementptr %s, ptr %%%d, i32 0, i32 %d\n",
                        gp, envtip, env_reg, i);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                            cc.irler[i], lv, gp);
                }
            }
            /* Lifted fn'i her durumda kuyruğa al (deferred emit). */
            BekleyenLambda *bl = (BekleyenLambda *)arena_ayir(g->arena,
                sizeof(BekleyenLambda));
            bl->dugum = d; bl->mangled = mang; bl->capture_sayi = cc.sayi;
            bl->beklenen_donus_ir = g->lambda_beklenen_donus;   /* D-304 */
            if (cc.sayi > 0) {
                bl->capture_adlar = (const char **)arena_ayir(g->arena,
                    sizeof(char *) * (size_t)cc.sayi);
                bl->capture_uzlar = (int *)arena_ayir(g->arena,
                    sizeof(int) * (size_t)cc.sayi);
                bl->capture_irler = (const char **)arena_ayir(g->arena,
                    sizeof(char *) * (size_t)cc.sayi);
                bl->capture_isim = (const LlvmIsim **)arena_ayir(g->arena,
                    sizeof(LlvmIsim *) * (size_t)cc.sayi);
                for (int i = 0; i < cc.sayi; i++) {
                    bl->capture_adlar[i] = cc.adlar[i];
                    bl->capture_uzlar[i] = cc.uzlar[i];
                    bl->capture_irler[i] = cc.irler[i];
                    /* [D-881] Kapsam emit anında YOK (deferred) → kaydı ŞİMDİ kopyala. */
                    LlvmIsim *vi = isim_bul(g, cc.adlar[i], cc.uzlar[i]);
                    LlvmIsim *kp = NULL;
                    if (vi) {
                        kp = (LlvmIsim *)arena_ayir(g->arena, sizeof(LlvmIsim));
                        *kp = *vi;
                    }
                    bl->capture_isim[i] = kp;
                }
            } else {
                bl->capture_adlar = NULL; bl->capture_uzlar = NULL;
                bl->capture_irler = NULL; bl->capture_isim = NULL;
            }
            bl->sonraki = g->bekleyen_lambdalar;
            g->bekleyen_lambdalar = bl;
            /* V2-F1/F2 fat-value temsil: fn değeri = { ptr fn, ptr env } (by-value
             * SSA aggregate). Yakalama YOK → {@lambda_N, null} (bare; env yok).
             * Yakalama VAR → {@lambda_N, %env} (env F2'den itibaren HEAP malloc).
             * closure_mu/son_closure derleme-zamanı tag'i kalktı: çağrı yerinde
             * env==null runtime dispatch (stack/heap fark etmez). */
            if (cc.sayi == 0) {
                int t0 = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = insertvalue { ptr, ptr } undef, ptr @%s, 0\n",
                    t0, mang);
                int r = yeni_reg(g);
                fprintf(g->out,
                    "  %%%d = insertvalue { ptr, ptr } %%%d, ptr null, 1\n",
                    r, t0);
                IfadeSonuc s = { r, "{ ptr, ptr }", 0, 0 };
                return s;
            }
            int t0 = yeni_reg(g);
            fprintf(g->out,
                "  %%%d = insertvalue { ptr, ptr } undef, ptr @%s, 0\n", t0, mang);
            int r = yeni_reg(g);
            fprintf(g->out,
                "  %%%d = insertvalue { ptr, ptr } %%%d, ptr %%%d, 1\n",
                r, t0, env_reg);
            IfadeSonuc s = { r, "{ ptr, ptr }", 0, 0 };
            return s;
        }

        default: {
            int r = yeni_reg(g);
            fprintf(g->out, "  ; ifade tipi %d desteklenmiyor\n", d->tip);
            fprintf(g->out, "  %%%d = add i32 0, 0\n", r);
            IfadeSonuc s = { r, "i32", 0, 0};
            return s;
        }
    }
}

/* Kosul ifadesini i1'e indirge (eger/iken icin) */
static int kosul_i1(LlvmGen *g, const Dugum *d) {
    IfadeSonuc s = ifade_uret(g, d, "i1");
    if (strcmp(s.tip, "i1") == 0) return s.reg;
    /* int -> i1: kosul != 0 */
    int r = yeni_reg(g);
    fprintf(g->out, "  %%%d = icmp ne %s %%%d, 0\n", r, s.tip, s.reg);
    return r;
}

/* F004: sonuç/seçimlik desen bağı yalnız LLVM ptr değil, bildirilen
 * payload AST tipini de taşır. İfade yeniden üretilmez; çağrı tek kez yürür. */
static const Dugum *esles_deger_tip_ast(LlvmGen *g, const Dugum *d) {
    if (!d) return NULL;
    if (d->tip == DUGUM_TANIMLAYICI) {
        LlvmIsim *i = isim_bul(g, d->veri.tanimlayici.metin,
                              d->veri.tanimlayici.uzunluk);
        return i ? i->tip_ast : NULL;
    }
    if (d->tip != DUGUM_CAGRI || !d->veri.cagri.hedef) return NULL;
    const Dugum *h = d->veri.cagri.hedef;
    const Sembol *s = (const Sembol *)h->cozum_sembol;
    if (s && s->ast_dugumu && s->ast_dugumu->tip == DUGUM_ISLEV)
        return s->ast_dugumu->veri.islev.donus_tipi;
    /* --tip-atla yolu da mevcut işlev kaydından aynı bildirimi bulur. */
    char ad[256];
    int uz = yol_noktali_ad(h, ad, sizeof(ad));
    IslevKayit *ik = uz > 0 ? islev_bul(g, ad, uz) : NULL;
    if (!ik && uz > 0 && h->tip == DUGUM_TANIMLAYICI && g->aktif_modul_onek) {
        int muz = 0;
        const char *m = modul_mangle(g, g->aktif_modul_onek,
                                    g->aktif_modul_onek_uz, ad, uz, &muz);
        if (m) ik = islev_bul(g, m, muz);
    }
    return ik && ik->ast ? ik->ast->veri.islev.donus_tipi : NULL;
}

/* === Deyim IR === */

/* Donus: blok 'ver' (terminator) ile bitti mi? */
static int deyim_uret_terminated(LlvmGen *g, const Dugum *d,
                                  const char *donus_tip) {
    if (!d) return 0;

    switch (d->tip) {
        case DUGUM_VER: {
            if (d->veri.ver.deger) {
                /* C2.5: ver tamam(x)/hata(e)/değer(x)/hiç — beklenen yapısal
                 * tip = aktif islevin dönüş tipi. */
                const Dugum *eski_bt = g->beklenen_tip;
                g->beklenen_tip = g->aktif_donus_dugum;
                IfadeSonuc s = ifade_uret(g, d->veri.ver.deger, donus_tip);
                g->beklenen_tip = eski_bt;
                int rr = int_donustur(g, s.reg, s.tip, donus_tip);
                /* [D-875] G20: görev lambdası (runtime i64 ABI) iç içe blokta İŞARETÇİ döndürünce `ret i64 %<ptr>`
                 * yazılıyordu (geçersiz IR). Üst düzey `ver`de dönüş tipi gövdeden ptr çıkarsanır; iç içe kolda
                 * çıkarım düşer ve dönüş i64 kalır → burada adres tamsayıya çevrilir (birleştir inttoptr yapar). */
                if (s.tip && strcmp(s.tip, "ptr") == 0 && donus_tip && donus_tip[0] == 'i' &&
                    strcmp(donus_tip, "i1") != 0) {
                    rr = yeni_reg(g);
                    fprintf(g->out, "  %%%d = ptrtoint ptr %%%d to %s\n", rr, s.reg, donus_tip);
                }
                rho_tur_serbest_emit(g);     /* [D-775] döngü içi ver: önce tur bölgesi */
                rho_yerel_serbest_emit(g);   /* F4.2b (d): dönüş değeri (rr) materyalize sonrası */
                fprintf(g->out, "  ret %s %%%d\n", donus_tip, rr);
            } else {
                rho_tur_serbest_emit(g);     /* [D-775] */
                rho_yerel_serbest_emit(g);   /* F4.2b (d) */
                if (donus_tip && strcmp(donus_tip, "void") == 0) {
                    fputs("  ret void\n", g->out);
                } else {
                    fprintf(g->out, "  ret %s 0\n",
                            donus_tip ? donus_tip : "i32");
                }
            }
            return 1;
        }

        case DUGUM_DEGISKEN: {
            const char *annot = NULL;
            /* Madde B: Dizi<T> annot ise eleman tipini de yakala */
            const char *eleman_tip = NULL;
            /* D-088: iç-içe Dizi<Dizi<T>> için eleman AST tipi (iç dizi heap
             * üretimi + m[i][j] recursive çözümü). */
            const Dugum *eleman_tip_ast_d = NULL;
            if (d->veri.degisken.tip) {
                annot = ast_tip_to_ir(g, d->veri.degisken.tip);
                if (d->veri.degisken.tip->tip == DUGUM_TIP_DIZI) {
                    eleman_tip_ast_d =
                        d->veri.degisken.tip->veri.tip_dizi.eleman_tip;
                    eleman_tip = ast_tip_to_ir(g, eleman_tip_ast_d);
                }
            }
            const char *tip = annot;

            /* Adim 3 (B v2): değişken d: Dizi<T> = [e1, ...] heap allocate
             * Pattern: annot Dizi<T> + deger DIZI_OLUSTUR literal -> heap.
             * Stack davranisi: annot yok veya &Dizi<T> ise (referans). */
            if (d->veri.degisken.deger &&
                d->veri.degisken.tip &&
                d->veri.degisken.tip->tip == DUGUM_TIP_DIZI &&
                d->veri.degisken.deger->tip == DUGUM_DIZI_OLUSTUR &&
                eleman_tip) {
                const Dugum *lit = d->veri.degisken.deger;
                int n = lit->veri.dizi_olustur.sayi;
                /* F4.2b: `değişken xs: Dizi<T> = [...]` — dizi-literali `lit`
                 * escape'te kayıtlı; kaçmıyorsa ρ_yerel'e yönlendir (ret'te serbest). */
                const char *dizi_rho = bolge_yerel_yonlendir(g, lit, eleman_tip);
                int kdl_reg = yeni_reg(g);
                /* kdl_dizi_olustur(eleman_byte) — D-087: struct → sizeof const-expr */
                fprintf(g->out, "  %%%d = call ptr @kdl_dizi_olustur(ptr %s, i32 ",
                        kdl_reg, dizi_rho);   /* F4.2b: yönlendirilmiş ρ */
                kdl_eleman_byte_yaz(g->out, eleman_tip);
                fputs(")\n", g->out);
                (void)n;
                /* D-088: iç-içe Dizi<Dizi<T>> — iç eleman (`[1,2]`) üretilirken
                 * beklenen_tip'i İÇ dizi AST tipine (Dizi<T>) ayarla ki
                 * DUGUM_DIZI_OLUSTUR HEAP yolunu seçsin (aksi halde stack [N x T]
                 * düşer, dış heap dizi uzunluk-metadata'sız stack ptr tutardı). */
                const Dugum *eski_bt = g->beklenen_tip;
                g->beklenen_tip = eleman_tip_ast_d;
                /* Her elemani ekle */
                for (int i = 0; i < n; i++) {
                    IfadeSonuc v = ifade_uret(g, lit->veri.dizi_olustur.elemanlar[i],
                                              eleman_tip);
                    if (dizi_eleman_struct_mi(eleman_tip)) {
                        dizi_struct_ekle_emit(g, kdl_reg, v.reg, eleman_tip);
                        continue;
                    }
                    /* [D-451] kesirli eleman → tasiyici tamsayiya bitcast.
                     * Bu, ANNOTASYONLU `değişken xs: Dizi<kesirli64> = [..]`
                     * yolunun KENDI emisyon noktasi — `dizi_literal_heap_emit`
                     * ile AYRI. Yalniz digerleri onarilinca literal dizi
                     * `_tam`e `double` geciriyordu ve LLVM bunu SESSIZCE kabul
                     * edip 0 uretiyordu (olculdu; D-295 sinifi). */
                    const char *kt_l2 = dizi_kesirli_tasiyici(eleman_tip);
                    const char *e_tip2 = eleman_tip;
                    int vr;
                    const char *fn;
                    if (kt_l2) {
                        vr = dizi_bitcast_emit(g, v.reg, eleman_tip, kt_l2);
                        e_tip2 = kt_l2;
                        fn = (strcmp(kt_l2, "i64") == 0)
                             ? "kdl_dizi_ekle_tam64" : "kdl_dizi_ekle_tam";
                    /* [D-708] dar eleman: tasiyici i32'ye genislet, ekle_tam cagir. */
                    } else if (dizi_dar_mi(eleman_tip)) {
                        vr = dizi_dar_yaz(g, v.reg, v.tip, eleman_tip,
                                          ast_tip_isaretsiz_mi(eleman_tip_ast_d));
                        e_tip2 = "i32";
                        fn = "kdl_dizi_ekle_tam";
                    } else {
                        vr = int_donustur(g, v.reg, v.tip, eleman_tip);
                        fn = "kdl_dizi_ekle_tam";
                        if (strcmp(eleman_tip, "i64") == 0) fn = "kdl_dizi_ekle_tam64";
                        else if (strcmp(eleman_tip, "ptr") == 0) fn = "kdl_dizi_ekle_ptr";
                    }
                    fprintf(g->out,
                        "  call void @%s(ptr %s, ptr %%%d, %s %%%d)\n",
                        fn, dizi_rho, kdl_reg, e_tip2, vr);   /* F4.2b: aynı ρ */
                }
                g->beklenen_tip = eski_bt;
                /* alloca ptr + store kdl_reg */
                int alloca_reg = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca ptr\n", alloca_reg);
                fprintf(g->out, "  store ptr %%%d, ptr %%%d\n",
                        kdl_reg, alloca_reg);
                isim_ekle(g, d->veri.degisken.ad,
                          d->veri.degisken.ad_uzunluk,
                          1, alloca_reg, "ptr");
                g->isimler->eleman_llvm_tip = eleman_tip;
                g->isimler->eleman_tip_ast = eleman_tip_ast_d;
                g->isimler->dinamik_dizi_mi = 1;
                return 0;
            }

            /* Eger annot yoksa, deger ifadesini once degerlendirip
             * tipini cikariyoruz, sonra alloca'yi dogru tipte yapiyoruz.
             * Bu sira hatasi onler (ozellikle yapi_olustur -> ptr donus). */
            if (d->veri.degisken.deger) {
                IfadeSonuc dv;
                if (annot) {
                    /* Annot var: dogrudan alloca, sonra store */
                    int alloca_reg = yeni_reg(g);
                    fprintf(g->out, "  %%%d = alloca %s\n", alloca_reg, tip);
                    /* C2.5: değişken r: sonuç/seçimlik = tamam(x)/hiç — beklenen
                     * yapısal tip = değişkenin annotasyonu. */
                    const Dugum *eski_bt = g->beklenen_tip;
                    g->beklenen_tip = d->veri.degisken.tip;
                    /* D-304: blok-form lambda dönüş tipi — annotasyon işlev()->T
                     * ise T'nin IR'ini lambda queue'suna aktar (gövde ön-taraması
                     * yerine bağlamdan). NULL (işlev değil) → ifade-form davranışı. */
                    const char *eski_lbd = g->lambda_beklenen_donus;
                    g->lambda_beklenen_donus =
                        kapanis_donus_ir_al(g, d->veri.degisken.tip);
                    dv = ifade_uret(g, d->veri.degisken.deger, tip);
                    g->lambda_beklenen_donus = eski_lbd;
                    g->beklenen_tip = eski_bt;
                    int rr = int_donustur_im(g, dv.reg, dv.tip, tip,
                                             dv.isaretsiz);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                            tip, rr, alloca_reg);
                    isim_ekle(g, d->veri.degisken.ad,
                              d->veri.degisken.ad_uzunluk,
                              1, alloca_reg, tip);
                    /* D-005: dtamN annot -> isaretsiz isim */
                    g->isimler->isaretsiz =
                        ast_tip_isaretsiz_mi(d->veri.degisken.tip);
                    g->isimler->metin_mi =
                        ast_tip_metin_mi(d->veri.degisken.tip);   /* [D-449] */
                    g->isimler->tip_ast = d->veri.degisken.tip;    /* [D-465] */
                    /* D-293: `değişken f: işlev() -> T = || ...` → T'nin IR'i.
                     * Fat value ("{ ptr, ptr }") T'yi siler; closure çağrı yeri
                     * dönüş tipini BURADAN alır (bkz. kapanis_donus_ir). */
                    g->isimler->kapanis_donus_ir =
                        kapanis_donus_ir_al(g, d->veri.degisken.tip);
                    g->isimler->kapanis_imza =
                        kapanis_imza_al(d->veri.degisken.tip);     /* D-625 */
                    /* D-294: `değişken g: görev<T> = ...` → T'nin IR'i
                     * (görev<T> IR'de opak ptr; birleştir i64→T daraltması). */
                    g->isimler->gorev_ic_ir =
                        gorev_ic_ir_al(g, d->veri.degisken.tip);
                    g->isimler->kanal_ic_ir =
                        kanal_ic_ir_al(g, d->veri.degisken.tip);
                    /* v1 bölge-container: *T annot -> pointee kaydi */
                    g->isimler->pointee_llvm_tip =
                        pointee_ir_al(g, d->veri.degisken.tip);
                    g->isimler->pointee_isaretsiz =
                        pointee_isaretsiz_al(d->veri.degisken.tip);
                    /* D-029 fix: &Yapi, *Yapi veya Yapi annot -> yapi IR kaydi */
                    g->isimler->ref_yapi_ir =
                        ref_yapi_ir_al(g, d->veri.degisken.tip);
                    /* Liste<T> BUG-2: Kullanici<X> annot -> X IR kaydi */
                    g->isimler->generic_arg_ir =
                        generic_arg_ir_al(g, d->veri.degisken.tip);
                    if (eleman_tip) {
                        g->isimler->eleman_llvm_tip = eleman_tip;
                        /* D-088: iç-içe `m[i][j]` recursive çözümü için iç dizi
                         * AST tipi. `inner: Dizi<tam32> = m[0]` gibi türetilmiş
                         * heap dizi de buradan işaretlenir. */
                        g->isimler->eleman_tip_ast = eleman_tip_ast_d;
                        /* D-085: Dizi<T> annotasyonlu ama değeri literal-DEĞİL
                         * (örn. `= yap()` çağrı dönüşü, `= başka_dizi`) değişken
                         * de heap KdlDizi* tutar → `xs[i]` heap-route edilmeli.
                         * (Literal değer ayrı dedicated heap path'te işaretlenir.)
                         * Tip kontrolü Dizi<T> annotasyonunu zaten heap garanti
                         * eder (stack dizi → G003 reddi). */
                        g->isimler->dinamik_dizi_mi = 1;
                    }
                } else {
                    /* Annot yok: deger once, sonra alloca */
                    /* D-325: deger LAMBDA ise donus IR'ini govdeden tahmin et ve
                     * AYNI degeri hem define'a (lambda_beklenen_donus) hem cagri
                     * yerine (kapanis_donus_ir) ver — yoksa define double / call
                     * i32 sessiz uyusmazligi olusur (olculdu). */
                    const char *lam_tahmin = NULL;
                    const char *eski_lbd2 = g->lambda_beklenen_donus;
                    if (d->veri.degisken.deger->tip == DUGUM_LAMBDA) {
                        lam_tahmin = lambda_donus_tahmin_l(
                            g, d->veri.degisken.deger);
                        if (lam_tahmin) g->lambda_beklenen_donus = lam_tahmin;
                    }
                    dv = ifade_uret(g, d->veri.degisken.deger, NULL);
                    g->lambda_beklenen_donus = eski_lbd2;
                    tip = dv.tip;
                    int alloca_reg = yeni_reg(g);
                    fprintf(g->out, "  %%%d = alloca %s\n", alloca_reg, tip);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                            tip, dv.reg, alloca_reg);
                    isim_ekle(g, d->veri.degisken.ad,
                              d->veri.degisken.ad_uzunluk,
                              1, alloca_reg, tip);
                    g->isimler->isaretsiz = dv.isaretsiz;  /* D-005 */
                    /* [D-459] ANNOTASYONSUZ dal: metin-ligi de DEGERDEN devral
                     * (`isaretsiz` ile birebir ayni gerekce -- IR'in sildigi bir
                     * KEMGU tip ozelligi yan kanalda tasinir). Eksikligi:
                     * `degisken a = metin_birlestir("","b"); a == "b"` ->
                     * `icmp eq ptr` (C exit 7; self-host 42 -- parite TERS
                     * yonde). Annotasyonlu dal zaten `ast_tip_metin_mi` ile
                     * dogruydu, bu yuzden kusur yalnizca annotasyonsuz sekilde
                     * gorunuyordu ve D-449'un korpusundan kacmisti. */
                    g->isimler->metin_mi = dv.metin_mi;
                    /* D-325: tahmin varsa cagri yeri de AYNI donusu gorsun. */
                    if (lam_tahmin) g->isimler->kapanis_donus_ir = lam_tahmin;
                    /* D-625: annotasyonsuz lambda → parametre tipleri lambdadan. */
                    if (d->veri.degisken.deger->tip == DUGUM_LAMBDA)
                        g->isimler->kapanis_imza = d->veri.degisken.deger;
                    /* D-293 NOT: kapanis_donus_ir burada AYARLANMAZ (tahmin yoksa) — bu dal
                     * "annot yok" yolu (d->veri.degisken.tip == NULL), yani
                     * bildirilen closure dönüş tipi zaten YOK. Annotasyonsuz
                     * closure değişkeni (`değişken f = || "selam"`) çağrıldığında
                     * dönüş tipi bilinemez → beklenen'e düşer (mevcut davranış). */
                    /* D-069 Kat.2: değer sabit stack dizisi [N x T] ise N kaydet
                     * (arr[i] sınır-kontrolü için). Annot yok → stack yolu. */
                    if (d->veri.degisken.deger->tip == DUGUM_DIZI_OLUSTUR) {
                        g->isimler->dizi_uzunluk =
                            d->veri.degisken.deger->veri.dizi_olustur.sayi;
                        g->isimler->stack_eleman_ir = g->son_stack_eleman_ir;      /* [D-749] */
                        g->isimler->stack_eleman_metin = g->son_stack_eleman_metin;
                        g->isimler->stack_eleman_isz = g->son_stack_eleman_isz;   /* [D-951] */
                    }
                    /* [D-442] ANNOTASYONSUZ heap dizi baglamasi.
                     * `degisken a = yap();` (yap -> Dizi<T>) icin eleman tipi
                     * ve heap-lik HIC KAYDEDILMIYORDU. Sonuclari:
                     *   a[0]  -> `getelementptr i32, ptr` ile KdlDizi BASLIGI
                     *            veri gibi okunuyordu = SESSIZ YANLIS CEVAP,
                     *            ve heap yolunun RUNTIME SINIR KONTROLU
                     *            ATLANIYORDU (a[1000] tek elemanli dizide
                     *            sessizce okundu, exit 0 — olculdu). Bu,
                     *            "buffer overflow imkansiz" invaryantinin
                     *            ihlaliydi. Self-host DOGRU davraniyordu
                     *            (panik: dizi sinir ihlali) -> parite de
                     *            bu onarimla saglanir.
                     *   dizi_al(a,i) -> yalnizca CAGRI BAGLAMI beklenen tipi
                     *            verdiginde dogru cikiyordu (tesadüf).
                     * Kok TEK: bagliligi bildirim yerinde kaydet -> INDEKS,
                     * dizi_al/dizi_yaz ve `icin` dongusu HEPSI ayni bilgiyi
                     * gorur (D-407: ayni soruyu iki yerde ayri yanitlama).
                     * Yigin dizi literali (DUGUM_DIZI_OLUSTUR) bu yola GIRMEZ:
                     * heap_dizi_eleman_ast onun icin NULL doner. */
                    if (!g->isimler->eleman_llvm_tip) {
                        const Dugum *hea = heap_dizi_eleman_ast(
                            g, d->veri.degisken.deger);
                        if (hea) {
                            const char *het = ast_tip_to_ir(g, hea);
                            g->isimler->eleman_llvm_tip = het ? het : "i32";
                            g->isimler->eleman_tip_ast = hea;
                            g->isimler->dinamik_dizi_mi = 1;
                        }
                    }
                    /* V2-F1: lambda değeri artık fat value { ptr, ptr } (dv.tip)
                     * → alloca/store/load yukarıda jenerik. closure_mu set'i KALKTI
                     * (closure'luk env!=null ile, değerin parçası). */
                }
            } else {
                /* Deger yok, sadece annot ile alloca */
                if (!tip) tip = "i32";
                int alloca_reg = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca %s\n", alloca_reg, tip);
                isim_ekle(g, d->veri.degisken.ad,
                          d->veri.degisken.ad_uzunluk,
                          1, alloca_reg, tip);
                g->isimler->isaretsiz =
                    ast_tip_isaretsiz_mi(d->veri.degisken.tip);  /* D-005 */
                g->isimler->metin_mi =
                    ast_tip_metin_mi(d->veri.degisken.tip);        /* [D-449] */
                g->isimler->tip_ast = d->veri.degisken.tip;         /* [D-465] */
                g->isimler->kapanis_donus_ir =
                    kapanis_donus_ir_al(g, d->veri.degisken.tip);   /* D-293 */
                g->isimler->kapanis_imza =
                    kapanis_imza_al(d->veri.degisken.tip);          /* D-625 */
                g->isimler->gorev_ic_ir =
                    gorev_ic_ir_al(g, d->veri.degisken.tip);        /* D-294 */
                g->isimler->kanal_ic_ir =
                    kanal_ic_ir_al(g, d->veri.degisken.tip);
                g->isimler->pointee_llvm_tip =
                    pointee_ir_al(g, d->veri.degisken.tip);
                g->isimler->pointee_isaretsiz =
                    pointee_isaretsiz_al(d->veri.degisken.tip);
                g->isimler->ref_yapi_ir =
                    ref_yapi_ir_al(g, d->veri.degisken.tip);
                g->isimler->generic_arg_ir =
                    generic_arg_ir_al(g, d->veri.degisken.tip);
                if (eleman_tip) {
                    g->isimler->eleman_llvm_tip = eleman_tip;
                    g->isimler->eleman_tip_ast = eleman_tip_ast_d;  /* D-088 */
                }
            }
            return 0;
        }

        case DUGUM_ATAMA: {
            if (d->veri.atama.hedef &&
                d->veri.atama.hedef->tip == DUGUM_TANIMLAYICI) {
                LlvmIsim *i = isim_bul(g,
                    d->veri.atama.hedef->veri.tanimlayici.metin,
                    d->veri.atama.hedef->veri.tanimlayici.uzunluk);
                if (i) {
                    /* [D-092] xs = [..]  (xs: Dizi<T> heap) — init yoluyla AYNI
                     * heap-promote. beklenen_tip'i hedefin Dizi<T> AST'sine
                     * ayarla → DUGUM_DIZI_OLUSTUR heap KdlDizi* üretir; aksi
                     * halde stack [N x T] ptr KdlDizi* slot'a store edilir →
                     * dizi_ekle/dizi_boyut SEGFAULT (accept-but-crash). */
                    if (i->dinamik_dizi_mi && i->eleman_tip_ast &&
                        d->veri.atama.deger->tip == DUGUM_DIZI_OLUSTUR) {
                        const Dugum *eski_bt = g->beklenen_tip;
                        g->beklenen_tip = dizi_tip_sar(g, i->eleman_tip_ast);
                        IfadeSonuc v = ifade_uret(g, d->veri.atama.deger, "ptr");
                        g->beklenen_tip = eski_bt;
                        fprintf(g->out, "  store ptr %%%d, ptr %%%d\n",
                                v.reg, i->reg_no);
                    } else {
                        /* [D-465] `o = değer(k)` / `r = hata(m)`: hedefin
                         * BILDIRILEN tipi yapicinin beklenen_tip'ini kurmali.
                         * Oncesinde ATAMA yolu beklenen_tip'i YALNIZ dinamik
                         * dizi icin kuruyordu (D-092) -> yapici cozulemiyor ve
                         * `@değer` tanimsiz kaliyordu (LINK-RED). Ayni sinif,
                         * ayni cozum: mekanizma vardi, kapisi dardi. */
                        const Dugum *at_eski_bt = g->beklenen_tip;
                        if (i->tip_ast &&
                            (i->tip_ast->tip == DUGUM_TIP_SECIMLIK ||
                             i->tip_ast->tip == DUGUM_TIP_SONUC ||
                             i->tip_ast->tip == DUGUM_TIP_DIZI)) {   /* [C42-003] */
                            g->beklenen_tip = i->tip_ast;
                        } else if (i->dinamik_dizi_mi && i->eleman_tip_ast) {
                            /* [C42-003] literalle kurulan Dizi<T> yereli tip_ast
                             * tasimaz; eleman AST'sinden sar (D-092 ile ayni). */
                            g->beklenen_tip = dizi_tip_sar(g, i->eleman_tip_ast);
                        }
                        IfadeSonuc v = ifade_uret(g, d->veri.atama.deger,
                                                   i->llvm_tip);
                        g->beklenen_tip = at_eski_bt;
                        int rr = int_donustur(g, v.reg, v.tip, i->llvm_tip);
                        fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                                i->llvm_tip, rr, i->reg_no);
                    }
                } else {
                    /* D-252: küresel değişken atama → store @ad (local DEĞİL;
                     * checker güvensiz-only enforce etti). */
                    SabitKayit *ku = kuresel_coz(g, d->veri.atama.hedef);   /* [D-893] */
                    if (ku) {
                        const char *ir = ku->tip ? ast_tip_to_ir(g, ku->tip) : "i32";
                        if (!ir) ir = "i32";
                        IfadeSonuc v = ifade_uret(g, d->veri.atama.deger, ir);
                        int rr = int_donustur(g, v.reg, v.tip, ir);
                        fprintf(g->out, "  store %s %%%d, ptr @", ir, rr);
                        yerel_ad_yaz(g->out, ku->ad, ku->ad_uz);
                        fputc('\n', g->out);
                    }
                }
            } else if (d->veri.atama.hedef &&
                       d->veri.atama.hedef->tip == DUGUM_INDEKS) {
                /* Audit fix #2: arr[i] = v — onceden SESSIZCE dusurulurdu.
                 * D-085 [YÜKSEK]: heap dizi (TANIMLAYICI heap VEYA türetilmiş
                 * yapı-alanı/işlev-dönüşü) → kdl_dizi_yaz (runtime sınır-kontrollü).
                 * Önceki durum: TANIMLAYICI heap yazma SESSİZCE DÜŞÜRÜLÜYORDU
                 * (yorum, kdl_dizi_yaz_eleman yok varsayımı — artık var); türetilmiş
                 * heap yazma KdlDizi*'ı düz veri sanıp GEP+store → SEGFAULT.
                 * Stack dizi: GEP aynası + store + D-069 sınır-kontrol. */
                const Dugum *hedef = d->veri.atama.hedef;
                int heap_dizi = 0;
                const char *heap_et = NULL;   /* heap ise eleman IR tipi */
                const char *pointee_elem = NULL;
                int stack_uz = 0;   /* D-069 Kat.2: sabit stack dizi N (>0 → sınır-kontrol) */
                if (hedef->veri.indeks.nesne &&
                    hedef->veri.indeks.nesne->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *vi = isim_bul(g,
                        hedef->veri.indeks.nesne->veri.tanimlayici.metin,
                        hedef->veri.indeks.nesne->veri.tanimlayici.uzunluk);
                    if (vi && vi->dinamik_dizi_mi) {
                        heap_dizi = 1;
                        heap_et = vi->eleman_llvm_tip
                            ? vi->eleman_llvm_tip : "i32";
                    }
                    /* v1 bölge-container: *T tabani — eleman tipi
                     * POINTEE'den (RHS tipi tam8/tam64 hedefte yanlis
                     * genislik uretirdi). */
                    else if (vi && vi->pointee_llvm_tip) {
                        pointee_elem = vi->pointee_llvm_tip;
                    }
                    /* D-069 Kat.2: sabit stack dizi [N x T] → sınır-kontrol için N */
                    if (vi && !heap_dizi) stack_uz = vi->dizi_uzunluk;
                } else if (hedef->veri.indeks.nesne) {
                    /* D-085 + D-088: türetilmiş/iç-içe heap dizi tabanı (k.xs /
                     * yap() / m[i]). AST resolver eleman tipini verir; nested
                     * `m[i][j] = v` için `m[i]` heap KdlDizi* → kdl_dizi_yaz. */
                    const Dugum *elem_ast = heap_dizi_eleman_ast(g,
                        hedef->veri.indeks.nesne);
                    if (elem_ast) {
                        const char *et = ast_tip_to_ir(g, elem_ast);
                        if (!et) et = "i32";
                        heap_dizi = 1; heap_et = et;
                    }
                }
                if (heap_dizi && heap_et) {
                    /* D-085/D-087: kdl_dizi_yaz(descriptor, i32 idx, T v).
                     * Descriptor = ifade_uret(taban) (TANIMLAYICI heap → load
                     * KdlDizi*; ERISIM/CAGRI → KdlDizi*). Runtime OOB → PANIC. */
                    IfadeSonuc base = ifade_uret(g,
                        hedef->veri.indeks.nesne, NULL);
                    IfadeSonuc idx = ifade_uret(g,
                        hedef->veri.indeks.indeks, "i32");
                    int idx_r = int_donustur(g, idx.reg, idx.tip, "i32");
                    if (dizi_eleman_struct_mi(heap_et)) {
                        /* F002: xs[i] = yapici(...) hedef eleman tipini kullanir. */
                        const Dugum *eski_bt = g->beklenen_tip;
                        const Dugum *eleman_ast = heap_dizi_eleman_ast(g,
                            hedef->veri.indeks.nesne);
                        if (eleman_ast) g->beklenen_tip = eleman_ast;
                        /* D-087: by-value yapı eleman — kdl_dizi_yaz_yapi. */
                        IfadeSonuc v = ifade_uret(g, d->veri.atama.deger,
                                                  heap_et);
                        g->beklenen_tip = eski_bt;
                        dizi_struct_yaz_emit(g, base.reg, idx_r, v.reg, heap_et);
                    } else {
                        const char *cast =
                            (strcmp(heap_et, "i64") == 0 ||
                             strcmp(heap_et, "ptr") == 0) ? heap_et : "i32";
                        /* [D-878] G25: eleman tipi `Dizi<T>` ise değere BEKLENEN tipi geçir — yoksa bağlamsız
                         * `[..]` literali DUGUM_DIZI_OLUSTUR'un YIĞIN `[N x T]` yoluna düşer ve heap dizisine yığın
                         * işaretçisi yazılır (`dd[0] = [40, 2]` → okuma SEGV, ölçüldü). D-572'nin indeks-atama
                         * karşılığı; `dizi_yaz(dd, 0, [..])` yolu zaten bağlam veriyordu. DAR: yalnız dizi eleman. */
                        const Dugum *eski_bt2 = g->beklenen_tip;
                        const Dugum *el_ast2 = heap_dizi_eleman_ast(g, hedef->veri.indeks.nesne);
                        if (el_ast2 && el_ast2->tip == DUGUM_TIP_DIZI) g->beklenen_tip = el_ast2;
                        IfadeSonuc v = ifade_uret(g, d->veri.atama.deger, cast);
                        g->beklenen_tip = eski_bt2;
                        int vr = int_donustur_im(g, v.reg, v.tip, cast,
                                                 v.isaretsiz);
                        fprintf(g->out,
                            "  call void @%s(ptr %%%d, i32 %%%d, %s %%%d)\n",
                            kdl_yaz_fn(heap_et), base.reg, idx_r, cast, vr);
                    }
                } else {
                    IfadeSonuc nesne = ifade_uret(g,
                        hedef->veri.indeks.nesne, NULL);
                    IfadeSonuc idx = ifade_uret(g,
                        hedef->veri.indeks.indeks, "i64");
                    int idx_r = int_donustur(g, idx.reg, idx.tip, "i64");
                    /* D-069 Kat.2: sabit stack dizi sınır-kontrolü (GEP/store'dan
                     * ÖNCE). Okuma yolunun (DUGUM_INDEKS) aynası — yazma yolu
                     * eskiden kontrolsüzdü: `xs[10]=9` SESSİZ buffer-overflow
                     * (exit 0). `icmp uge` unsigned → negatif + i>=N tek seferde.
                     * OOB → kdl_panik. güvensiz blok içinde ATLANIR (opt-out). */
                    if (stack_uz > 0 && g->guvensiz_derinlik == 0) {
                        int c_r = yeni_reg(g);
                        fprintf(g->out, "  %%%d = icmp uge i64 %%%d, %d\n",
                                c_r, idx_r, stack_uz);
                        int L_oob = yeni_label(g);
                        int L_ok = yeni_label(g);
                        fprintf(g->out,
                            "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                            c_r, L_oob, L_ok);
                        fprintf(g->out, "bb%d:\n", L_oob);
                        fprintf(g->out,
                            "  call void @kdl_panik(ptr @.str.dizi_sinir_panik)\n");
                        fprintf(g->out, "  unreachable\n");
                        fprintf(g->out, "bb%d:\n", L_ok);
                    }
                    IfadeSonuc v = ifade_uret(g, d->veri.atama.deger,
                                              pointee_elem);
                    const char *elem_ir = pointee_elem ? pointee_elem
                                                       : v.tip;
                    int vr = v.reg;
                    if (pointee_elem) {
                        vr = int_donustur_im(g, v.reg, v.tip, pointee_elem,
                                             v.isaretsiz);
                    }
                    int gep_r = yeni_reg(g);
                    fprintf(g->out,
                        "  %%%d = getelementptr %s, ptr %%%d, i64 %%%d\n",
                        gep_r, elem_ir, nesne.reg, idx_r);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                            elem_ir, vr, gep_r);
                }
            } else if (d->veri.atama.hedef &&
                       d->veri.atama.hedef->tip == DUGUM_ERISIM) {
                /* C-track fix (init-test koku #3): `x.alan = v` daha once
                 * SESSIZCE DUSURULUYORDU (yalniz tanimlayici hedef vardi;
                 * if'e girmeden return 0). Sonuc: blk_yapilandirma_oku
                 * cfg alanlari hep 0 kaldi (D4/D5 config testinin exit 1
                 * nedeni). Simdi: alan adresi (GEP) + store — hem lokal
                 * struct hem &Struct referans param hedefi calisir. */
                const char *alan_ir = NULL;
                const Dugum *alan_ast = NULL;
                int adr = erisim_lvalue(g, d->veri.atama.hedef, &alan_ir, &alan_ast);
                /* [D-092] k.xs = [..]  (alan Dizi<T> heap) — TANIMLAYICI ile
                 * aynı delik: dizi-literali stack ÜRETME, heap KdlDizi yap ve
                 * alan adresine KdlDizi* store et. lvalue'dan gelen alan_ast
                 * Dizi<T> elemanını verir (NULL → normal skaler alan). */
                const Dugum *alan_eleman_ast = NULL;
                if (d->veri.atama.deger->tip == DUGUM_DIZI_OLUSTUR &&
                    alan_ast && alan_ast->tip == DUGUM_TIP_DIZI) {
                    /* C6-002: lvalue çözümü iç içe alanın tipini zaten taşır;
                     * tek katmanlı ad sorgusu [] değerini stack dizisine düşürüyordu. */
                    alan_eleman_ast = alan_ast->veri.tip_dizi.eleman_tip;
                }
                if (adr >= 0 && alan_eleman_ast) {
                    const Dugum *eski_bt = g->beklenen_tip;
                    g->beklenen_tip = dizi_tip_sar(g, alan_eleman_ast);
                    IfadeSonuc v = ifade_uret(g, d->veri.atama.deger, "ptr");
                    g->beklenen_tip = eski_bt;
                    fprintf(g->out, "  store ptr %%%d, ptr %%%d\n",
                            v.reg, adr);
                } else if (adr >= 0 && alan_ir) {
                    /* F002: alan lvalue da yapicinin bildirilen hedef tipini tasir. */
                    const Dugum *eski_bt = g->beklenen_tip;
                    /* [C42-003] Dizi<T> alani da hedef tipi tasir: `k.xs =
                     * dizi_olustur(N)` beklenen tipsiz kalinca eleman genisligi
                     * varsayilan 8'e dusuyordu; 16 baytlik yapi elemaninda
                     * 8 baytlik gozeler = sessiz yanlis cevap / tasma. */
                    if (alan_ast && (alan_ast->tip == DUGUM_TIP_SECIMLIK ||
                                     alan_ast->tip == DUGUM_TIP_SONUC ||
                                     alan_ast->tip == DUGUM_TIP_DIZI))
                        g->beklenen_tip = alan_ast;
                    IfadeSonuc v = ifade_uret(g, d->veri.atama.deger,
                                               alan_ir);
                    g->beklenen_tip = eski_bt;
                    int rr = int_donustur(g, v.reg, v.tip, alan_ir);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                            alan_ir, rr, adr);
                } else {
                    fprintf(g->out,
                        "  ; atama: erisim hedefi cozulemedi\n");
                }
            } else if (d->veri.atama.hedef &&
                       d->veri.atama.hedef->tip == DUGUM_TEKLI &&
                       d->veri.atama.hedef->veri.tekli.op == OP_DEREFERANS) {
                /* D-248 (GAP-2): *p = v — güvensiz ham pointer üzerinden yazma.
                 * tip_kontrol güvensiz-scope kontrol etti. p'yi ptr üret, değeri
                 * doğal tipinde store et. güvensiz blokta VOLATILE (MMIO
                 * side-effect korunur; clang elemez/sıralamaz). */
                IfadeSonuc p = ifade_uret(g,
                    d->veri.atama.hedef->veri.tekli.operand, "ptr");
                /* [D-757] C11-001: deger POINTEE genisliginde uretilir (okuma
                 * yolu D-265/D-347 ile ayni kaynak). Eskiden beklenen YOKTU →
                 * `p: *tam64; *p = 0` literali i32 dogup `store i32` = 8 baytlik
                 * nesnenin yalniz alt yarisi yaziliyordu (sessiz yanlis cevap). */
                const char *yaz_pointee = NULL;
                int yaz_isz = 0;
                const Dugum *yo = d->veri.atama.hedef->veri.tekli.operand;
                if (yo->tip == DUGUM_TANIMLAYICI) {
                    LlvmIsim *yvi = isim_bul(g, yo->veri.tanimlayici.metin,
                                             yo->veri.tanimlayici.uzunluk);
                    if (yvi && yvi->pointee_llvm_tip) {
                        yaz_pointee = yvi->pointee_llvm_tip;
                        yaz_isz = yvi->pointee_isaretsiz;
                    }
                }
                IfadeSonuc v = ifade_uret(g, d->veri.atama.deger, yaz_pointee);
                if (yaz_pointee && yaz_pointee[0] == 'i' && v.tip &&
                    v.tip[0] == 'i' && strcmp(v.tip, yaz_pointee) != 0) {
                    v.reg = int_donustur_im(g, v.reg, v.tip, yaz_pointee, yaz_isz);
                    v.tip = yaz_pointee;
                }
                if (g_tahliye_bolge) tahliye_yukselt_emit(g, d->veri.atama.deger, &v, p.reg);   /* [D-840] */
                const char *vol = (g->guvensiz_derinlik > 0) ? "volatile " : "";
                fprintf(g->out, "  store %s%s %%%d, ptr %%%d\n",
                        vol, v.tip, v.reg, p.reg);
            }
            return 0;
        }

        case DUGUM_EGER: {
            int i1r = kosul_i1(g, d->veri.eger.kosul);
            int L_then = yeni_label(g);
            int L_else = yeni_label(g);
            int L_end = yeni_label(g);
            fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                    i1r, L_then, L_else);
            fprintf(g->out, "bb%d:\n", L_then);
            ScopeMarker m1 = scope_gir(g);
            int then_term = 0;
            if (d->veri.eger.gozdoldur) {
                then_term = blok_uret(g, d->veri.eger.gozdoldur);
            }
            scope_cik(g, m1);
            if (!then_term) fprintf(g->out, "  br label %%bb%d\n", L_end);
            fprintf(g->out, "bb%d:\n", L_else);
            int else_term = 0;
            if (d->veri.eger.yan) {
                if (d->veri.eger.yan->tip == DUGUM_BLOK) {
                    ScopeMarker m2 = scope_gir(g);
                    else_term = blok_uret(g, d->veri.eger.yan);
                    scope_cik(g, m2);
                } else if (d->veri.eger.yan->tip == DUGUM_EGER) {
                    else_term = deyim_uret_terminated(g, d->veri.eger.yan,
                                                       donus_tip);
                }
            }
            if (!else_term) fprintf(g->out, "  br label %%bb%d\n", L_end);
            if (then_term && else_term) return 1;
            fprintf(g->out, "bb%d:\n", L_end);
            return 0;
        }

        case DUGUM_IKEN: {
            /* [D-834] E4k-A2b: `--tahliye` + en dış `iken doğru` + bölgeli işlev → döngü bölgesi R. */
            const Dugum *ik_k = d->veri.iken.kosul;
            if (g_tahliye_bolge && g->rho_yerel && g->tur_derinlik == 0 && !g->tahliye_R &&
                ik_k && ik_k->tip == DUGUM_MANTIKSAL && ik_k->veri.mantiksal.deger) {
                TahliyeKok kok[256];
                char sebep[160] = "";
                int kn = tahliye_kok_topla(g, kok, 256, sebep, sizeof(sebep));
                if (kn < 0) {
                    fprintf(g->out, "  ; [D-834] tahliye: dongu kapali (%s)\n", sebep);
                } else {
                    tahliye_kanal_say(g, d->veri.iken.govde);   /* [D-839] ölçüm notu */
                    int r_slot = yeni_reg(g), e_slot = yeni_reg(g), r0 = yeni_reg(g), e0 = yeni_reg(g);
                    fprintf(g->out, "  %%%d = alloca ptr\n  %%%d = alloca i64\n", r_slot, e_slot);
                    fputs("  call void @kdl_tahliye_etkinlestir()\n", g->out);   /* [D-838] elle başlık → küresel */
                    /* [D-840] iç içe tahliye döngüsü: önceki etkin bölge/çerçeve `ver`de geri yüklenir */
                    int on_r = yeni_reg(g), on_u = yeni_reg(g);
                    fprintf(g->out, "  %%%d = call ptr @kdl_tahliye_aktif_al()\n  %%%d = call ptr @kdl_tahliye_ust_al()\n", on_r, on_u);
                    fprintf(g->out, "  %%%d = call ptr @kdl_bolge_olustur()\n", r0);
                    fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", r0, r_slot);
                    fprintf(g->out, "  %%%d = call i64 @kdl_tahliye_esik_ilk()\n", e0);
                    fprintf(g->out, "  store i64 %%%d, ptr %%%d\n", e0, e_slot);
                    int L_head = yeni_label(g), L_body = yeni_label(g), L_done = yeni_label(g);
                    fprintf(g->out, "  br label %%bb%d\nbb%d:\n", L_head, L_head);
                    fprintf(g->out, "  br label %%bb%d\nbb%d:\n", L_body, L_body);
                    int rc = yeni_reg(g);
                    fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n", rc, r_slot);
                    char *rcs = (char *)arena_ayir(g->arena, 16);
                    snprintf(rcs, 16, "%%%d", rc);
                    int fa = yeni_reg(g);   /* [D-840] döngü çerçevesi: ham yazım hedefinin yığın üst sınırı */
                    fprintf(g->out, "  %%%d = call ptr @llvm.frameaddress.p0(i32 0)\n", fa);
                    fprintf(g->out, "  call void @kdl_tahliye_dongu_gir(ptr %s, ptr %%%d)\n", rcs, fa);
                    g->tahliye_onceki_r = on_r; g->tahliye_onceki_u = on_u;
                    const char *eski_ref = g->rho_ref, *eski_yerel = g->rho_yerel;
                    g->tahliye_R = rcs; g->tahliye_ust = eski_ref; g->tahliye_gercek_yerel = eski_yerel;
                    g->rho_ref = rcs; g->rho_yerel = rcs;
                    ScopeMarker m = scope_gir(g);
                    rho_tur_gir(g, d->veri.iken.govde);
                    int body_term = blok_uret(g, d->veri.iken.govde);
                    rho_tur_cik(g, body_term);
                    scope_cik(g, m);
                    g->rho_ref = eski_ref; g->rho_yerel = eski_yerel;
                    g->tahliye_R = NULL; g->tahliye_ust = NULL; g->tahliye_gercek_yerel = NULL;
                    if (!body_term) {
                        /* geri dönüş kenarı: kullanım eşiği aştıysa kökleri R''ye taşı, R'yi bırak */
                        int u = yeni_reg(g), e = yeni_reg(g), c = yeni_reg(g);
                        int L_tah = yeni_label(g);
                        fprintf(g->out, "  %%%d = call i64 @kdl_bolge_kullanim(ptr %s)\n", u, rcs);
                        fprintf(g->out, "  %%%d = load i64, ptr %%%d\n", e, e_slot);
                        fprintf(g->out, "  %%%d = icmp ugt i64 %%%d, %%%d\n", c, u, e);
                        fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\nbb%d:\n", c, L_tah, L_head, L_tah);
                        int r2 = yeni_reg(g), t = yeni_reg(g);
                        fprintf(g->out, "  %%%d = call ptr @kdl_bolge_olustur()\n", r2);
                        fprintf(g->out, "  %%%d = call ptr @kdl_tahliye_basla(ptr %s, ptr %%%d)\n", t, rcs, r2);
                        char ts[16];
                        snprintf(ts, sizeof(ts), "%%%d", t);
                        for (int ki = 0; ki < kn; ki++) tahliye_kok_yuru(g, ts, &kok[ki]);
                        fprintf(g->out, "  call void @\"kdl.tasi.isle\"(ptr %s)\n", ts);   /* [D-841] */
                        fprintf(g->out, "  call void @kdl_tahliye_bitir(ptr %s)\n", ts);
                        fprintf(g->out, "  call void @kdl_bolge_serbest(ptr %s)\n", rcs);
                        fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", r2, r_slot);
                        int e2 = yeni_reg(g);
                        fprintf(g->out, "  %%%d = call i64 @kdl_tahliye_esik_sonra(ptr %%%d)\n", e2, r2);
                        fprintf(g->out, "  store i64 %%%d, ptr %%%d\n", e2, e_slot);
                        fprintf(g->out, "  br label %%bb%d\n", L_head);
                    }
                    fprintf(g->out, "bb%d:\n", L_done);
                    return 0;
                }
            }
            int L_head = yeni_label(g);
            int L_body = yeni_label(g);
            int L_done = yeni_label(g);
            fprintf(g->out, "  br label %%bb%d\n", L_head);
            fprintf(g->out, "bb%d:\n", L_head);
            int i1r = kosul_i1(g, d->veri.iken.kosul);
            fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                    i1r, L_body, L_done);
            fprintf(g->out, "bb%d:\n", L_body);
            ScopeMarker m = scope_gir(g);
            rho_tur_gir(g, d->veri.iken.govde);               /* [D-775] */
            int body_term = blok_uret(g, d->veri.iken.govde);
            rho_tur_cik(g, body_term);
            scope_cik(g, m);
            if (!body_term) fprintf(g->out, "  br label %%bb%d\n", L_head);
            fprintf(g->out, "bb%d:\n", L_done);
            return 0;
        }

        case DUGUM_BLOK: {
            ScopeMarker m = scope_gir(g);
            int term = blok_uret(g, d);
            scope_cik(g, m);
            return term;
        }

        case DUGUM_IFADE_DEYIMI:
            (void)ifade_uret(g, d->veri.ifade_deyimi.ifade, NULL);
            return 0;

        /* Adim 7: için x: xs { govde } — heap dizi iteration
         * (KdlDizi*'a dizi_boyut + dizi_al). Yerel dizi veya yapı alanı;
         * stack dizi iteration v2'de. */
        case DUGUM_ICIN: {
            const Dugum *koleksiyon = d->veri.icin.koleksiyon;
            if (!koleksiyon) return 0;
            const char *et = NULL;
            int kol_adres = -1, eleman_metin = 0, eleman_isz = 0;
            int stack_n = 0;   /* [D-749] >0: [N x T] stack dizi (GEP yolu), 0: heap */
            if (koleksiyon->tip == DUGUM_TANIMLAYICI) {
                LlvmIsim *kol_isim = isim_bul(g,
                    koleksiyon->veri.tanimlayici.metin,
                    koleksiyon->veri.tanimlayici.uzunluk);
                if (!kol_isim) { (void)hata(g, "icin: koleksiyon adi bulunamadi"); return 0; }
                if (!kol_isim->dinamik_dizi_mi) {
                    /* [D-749] annotasyonsuz STACK dizi `[N x T]`: onceden dongu
                     * SESSIZCE atlaniyordu (olculdu: 42 yerine 0). N ve eleman IR'i
                     * baglamada kaydedildiyse GEP yolu; yoksa GURULTULU hata. */
                    if (kol_isim->dizi_uzunluk > 0 && kol_isim->stack_eleman_ir) {
                        stack_n = kol_isim->dizi_uzunluk;
                        kol_adres = kol_isim->reg_no;
                        et = kol_isim->stack_eleman_ir;
                        eleman_metin = kol_isim->stack_eleman_metin;
                        eleman_isz = kol_isim->stack_eleman_isz;   /* [D-951] */
                    } else {
                        (void)hata(g, "icin: stack dizi koleksiyonu desteklenmiyor (Dizi<T> annotasyonu ekleyin)");
                        return 0;
                    }
                } else {
                kol_adres = kol_isim->reg_no;
                et = kol_isim->eleman_llvm_tip ? kol_isim->eleman_llvm_tip : "i32";
                eleman_metin = kol_isim->eleman_metin_mi;
                eleman_isz = ast_tip_isaretsiz_mi(kol_isim->eleman_tip_ast);
                }
            } else if (koleksiyon->tip == DUGUM_ERISIM) {
                /* C6-003: iç içe ve referans köklü alanı bir kez çöz;
                 * eleman genişliği, metin ve işaretsizlik bilgisi kaybolmasın. */
                const Dugum *alan_tip = NULL;
                kol_adres = erisim_lvalue(g, koleksiyon, NULL, &alan_tip);
                if (kol_adres < 0 || !alan_tip || alan_tip->tip != DUGUM_TIP_DIZI) {
                    /* [D-749] lvalue olmayan alan (`f().xs`): genel deger yoluna dus. */
                    kol_adres = -1;
                } else {
                    const Dugum *eleman_tip = alan_tip->veri.tip_dizi.eleman_tip;
                    et = ast_tip_to_ir(g, eleman_tip);
                    eleman_metin = ast_tip_metin_mi(eleman_tip);
                    eleman_isz = ast_tip_isaretsiz_mi(eleman_tip);
                }
            }
            if (kol_adres < 0) {
                /* [D-749] GENEL KOLEKSIYON: heap Dizi<T> degeri ureten her ifade
                 * (kullanici cagrisi sonucu, `dizi_al(ic, i)`, `f().alan`). Onceden
                 * `; icin: desteklenmeyen koleksiyon` YORUMU yazilip dongu SESSIZCE
                 * atlaniyordu: program derleniyor, calisiyor ve YANLIS cevap
                 * veriyordu (olculdu: 18182618 yerine 600). Deger BIR KEZ
                 * degerlendirilir ve gecici yuvaya konur; eleman tipi AST'den. */
                const Dugum *eat = heap_dizi_eleman_ast(g, koleksiyon);
                /* [D-749] `için x: [a, b]` LITERAL: eleman tipi ilk LITERAL elemandan
                 * (tamsayi/karakter -> i32, kesirli -> double, metin -> ptr); heap'e
                 * zorlanir (self-host heap-uniform ile ayni sonuc). Ilk eleman literal
                 * degilse asagidaki gurultulu hata. */
                if (!eat && koleksiyon->tip == DUGUM_DIZI_OLUSTUR
                    && koleksiyon->veri.dizi_olustur.sayi > 0) {
                    const Dugum *e0 = koleksiyon->veri.dizi_olustur.elemanlar[0];
                    const char *lir = NULL; int lmet = 0;
                    if (e0 && (e0->tip == DUGUM_TAM || e0->tip == DUGUM_KARAKTER)) lir = "i32";
                    else if (e0 && e0->tip == DUGUM_KESIRLI) lir = "double";
                    else if (e0 && e0->tip == DUGUM_METIN) { lir = "ptr"; lmet = 1; }
                    if (lir) {
                        IfadeSonuc lv = dizi_literal_heap_emit(g, koleksiyon, lir, NULL);
                        kol_adres = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca ptr\n", kol_adres);
                        fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", lv.reg, kol_adres);
                        et = lir; eleman_metin = lmet; eleman_isz = 0;
                    }
                }
                if (kol_adres >= 0) {
                    /* literal yolu tamamlandi */
                } else if (!eat) {
                    (void)hata(g, "icin: koleksiyon heap Dizi<T> degil (once Dizi<T> annotasyonlu degiskene baglayin)");
                    return 0;
                } else {
                IfadeSonuc kv = ifade_uret(g, koleksiyon, "ptr");
                if (kv.reg < 0 || strcmp(kv.tip, "ptr") != 0) {
                    (void)hata(g, "icin: koleksiyon degeri isaretci degil");
                    return 0;
                }
                kol_adres = yeni_reg(g);
                fprintf(g->out, "  %%%d = alloca ptr\n", kol_adres);
                fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", kv.reg, kol_adres);
                et = ast_tip_to_ir(g, eat);
                eleman_metin = ast_tip_metin_mi(eat);
                eleman_isz = ast_tip_isaretsiz_mi(eat);
                }
            }
            const char *fn_al = "kdl_dizi_al_tam";
            if (strcmp(et, "i64") == 0) fn_al = "kdl_dizi_al_tam64";
            else if (strcmp(et, "ptr") == 0) fn_al = "kdl_dizi_al_ptr";
            /* Load koleksiyon ptr (kdl_dizi*) */
            int kdl_ptr = yeni_reg(g);
            fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n",
                    kdl_ptr, kol_adres);
            /* Boyut al */
            int n_reg = yeni_reg(g);
            if (stack_n > 0)   /* [D-749] stack dizi: boyut derleme zamaninda bilinir */
                fprintf(g->out, "  %%%d = add i32 0, %d\n", n_reg, stack_n);
            else
                fprintf(g->out, "  %%%d = call i32 @kdl_dizi_boyut(ptr %%%d)\n",
                        n_reg, kdl_ptr);
            /* Index i alloca (i32) */
            int i_alloca = yeni_reg(g);
            fprintf(g->out, "  %%%d = alloca i32\n", i_alloca);
            fprintf(g->out, "  store i32 0, ptr %%%d\n", i_alloca);
            /* Eleman x alloca */
            int x_alloca = yeni_reg(g);
            fprintf(g->out, "  %%%d = alloca %s\n", x_alloca, et);
            /* Loop labels */
            int L_head = yeni_label(g);
            int L_body = yeni_label(g);
            int L_done = yeni_label(g);
            fprintf(g->out, "  br label %%bb%d\n", L_head);
            fprintf(g->out, "bb%d:\n", L_head);
            int i_load = yeni_reg(g);
            fprintf(g->out, "  %%%d = load i32, ptr %%%d\n", i_load, i_alloca);
            int cmp = yeni_reg(g);
            fprintf(g->out, "  %%%d = icmp slt i32 %%%d, %%%d\n",
                    cmp, i_load, n_reg);
            fprintf(g->out, "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                    cmp, L_body, L_done);
            fprintf(g->out, "bb%d:\n", L_body);
            /* x = dizi_al(kdl_ptr, i_load)
             * D-342: BY-VALUE eleman (%Yapi / kapanis fat value) skaler
             * `kdl_dizi_al_tam` ile OKUNAMAZ. Onceki kod donus tipine `et`
             * yazip `@kdl_dizi_al_tam`i cagiriyordu: declare i32 vs call
             * %Nokta. **LLVM bunu SESSIZCE kabul ediyor** (D-295/D-334
             * dersinin tekrari) → cop okunuyordu (olculdu: `için` ile
             * 2-elemanli Nokta dizisi toplaminda exit 14, dogrusu 42).
             * Diger dizi yollarindaki (INDEKS/dizi_al/ekle/yaz) by-value
             * yonlendirmesi VARDI; yalniz `için` dalinda eksikti. */
            int el_reg;
            const char *kt_dg = dizi_kesirli_tasiyici(et);   /* [D-451] */
            if (stack_n > 0) {
                /* [D-749] stack [N x T]: GEP + load (heap erisimcisi DEGIL). */
                int gp = yeni_reg(g);
                fprintf(g->out, "  %%%d = getelementptr [%d x %s], ptr %%%d, i32 0, i32 %%%d\n",
                        gp, stack_n, et, kdl_ptr, i_load);
                el_reg = yeni_reg(g);
                fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", el_reg, et, gp);
            } else if (dizi_eleman_struct_mi(et)) {
                IfadeSonuc es = dizi_struct_al_emit(g, kdl_ptr, i_load, et);
                el_reg = es.reg;
            } else if (kt_dg) {
                /* [D-451] kesirli eleman: tasiyici tamsayi oku + bitcast.
                 * `için` dali INDEKS/dizi_al'dan AYRI bir kod noktasidir;
                 * yalniz digerleri onarilinca bu dal `Dizi<kesirli64>`de
                 * toplami 0 veriyordu (olculdu). */
                fn_al = (strcmp(kt_dg, "i64") == 0)
                        ? "kdl_dizi_al_tam64" : "kdl_dizi_al_tam";
                int raw = yeni_reg(g);
                fprintf(g->out, "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                        raw, kt_dg, fn_al, kdl_ptr, i_load);
                el_reg = dizi_bitcast_emit(g, raw, kt_dg, et);
            /* [D-708] dar eleman: tasiyici i32 oku + trunc. */
            } else if (dizi_dar_mi(et)) {
                el_reg = dizi_dar_oku(g, fn_al, kdl_ptr, i_load, et);
            } else {
                el_reg = yeni_reg(g);
                fprintf(g->out, "  %%%d = call %s @%s(ptr %%%d, i32 %%%d)\n",
                        el_reg, et, fn_al, kdl_ptr, i_load);
            }
            fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                    et, el_reg, x_alloca);
            /* Govde scope: x isim olarak ekle */
            ScopeMarker m = scope_gir(g);
            isim_ekle(g, d->veri.icin.degisken_adi,
                      d->veri.icin.degisken_adi_uzunluk,
                      1, x_alloca, et);
            /* [D-449] eleman metin ise dongu degiskeni de metin. */
            g->isimler->metin_mi = eleman_metin;
            /* [D-708] eleman dtamN ise dongu degiskeni de isaretsiz (genisletme zext). */
            g->isimler->isaretsiz = eleman_isz;
            rho_tur_gir(g, d->veri.icin.govde);               /* [D-775] */
            int body_term = blok_uret(g, d->veri.icin.govde);
            rho_tur_cik(g, body_term);
            scope_cik(g, m);
            if (!body_term) {
                /* i++ + br */
                int yeni_i = yeni_reg(g);
                fprintf(g->out, "  %%%d = add i32 %%%d, 1\n", yeni_i, i_load);
                fprintf(g->out, "  store i32 %%%d, ptr %%%d\n",
                        yeni_i, i_alloca);
                fprintf(g->out, "  br label %%bb%d\n", L_head);
            }
            fprintf(g->out, "bb%d:\n", L_done);
            return 0;
        }

        /* C1: esles deyimi lowering — switch-with-fall-out.
         * Onceki durum: bu case yoktu -> default -> "; desteklenmiyor"
         * yorumu, tum esles govdesi dusurulurdu (driver'lar magic-number
         * eger zincirine inmek zorunda kaldi). Simdi her kol kendi
         * BB'sinde uretilir ve her BB tam bir terminator (ret/br) ile biter.
         *
         * Sema:
         *     <scrut'u bir kez degerlendir>          ; acik blok
         *     %c = icmp eq <sty> %s, <lit0>
         *     br i1 %c, label %body0, label %test1
         *   body0: <govde0>   -> 'ver' ise 'ret', degilse 'br L_end'
         *   test1: %c = icmp eq <sty> %s, <lit1> ; br body1, test2
         *     ...
         *   testN: br L_end                         ; hicbiri eslesmedi
         *   L_end: <sonraki deyimler / islev epilogu>
         *
         * Joker '_' veya tanimlayici desen = catch-all: kosulsuz dal;
         * sonraki kollar erisilemez. v1 codegen literal + catch-all
         * destekler (driver ihtiyaci: tamsayi literalleri). */
        case DUGUM_ESLES: {
            const Dugum *deger_ast = esles_deger_tip_ast(g, d->veri.esles.deger);
            IfadeSonuc s = ifade_uret(g, d->veri.esles.deger, NULL);
            const char *sty = s.tip ? s.tip : "i32";
            const IfadeSonuc s_ham = s;   /* [D-990] `x => ..` skrutininin KENDISINE baglanir (deref'siz) */
            /* C3: &Cesit referansı (ptr) üzerinde eşleş — struct'ı yükle
             * (recursive AST: ağaç referansla gezilir). Desenlerden payload
             * çeşit'i çöz; scrutinee ptr ise load %Cesit. */
            if (strcmp(sty, "ptr") == 0) {
                const Dugum *cd = NULL;
                for (int ki = 0; ki < d->veri.esles.kol_sayi && !cd; ki++) {
                    const Dugum *kol = d->veri.esles.kollar[ki];
                    if (!kol || kol->tip != DUGUM_ESLES_KOLU) continue;
                    const Dugum *ds = kol->veri.esles_kolu.desen;
                    if (ds && ds->tip == DUGUM_DESEN_YOL) {
                        YapiKayit *yk = yapi_bul(g,
                            ds->veri.desen_yol.cesit_ad,
                            ds->veri.desen_yol.cesit_uz);
                        if (yk && yk->ast && yk->ast->tip == DUGUM_CESIT) {
                            cd = yk->ast;
                        }
                    }
                }
                if (cd && cesit_payload_var(cd)) {
                    const char *agg = cesit_struct_ir(g, cd);
                    int lr = yeni_reg(g);
                    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n",
                            lr, agg, s.reg);
                    s.reg = lr;
                    sty = agg;
                }
            }
            int kesirli = (strcmp(sty, "float") == 0 ||
                           strcmp(sty, "double") == 0);
            const char *cmpop = kesirli ? "fcmp oeq" : "icmp eq";
            int L_end = yeni_label(g);
            int n = d->veri.esles.kol_sayi;
            int acik = 1;  /* testler icin acik bir blok mevcut mu */

            for (int i = 0; i < n && acik; i++) {
                const Dugum *kol = d->veri.esles.kollar[i];
                if (!kol || kol->tip != DUGUM_ESLES_KOLU) continue;
                const Dugum *desen = kol->veri.esles_kolu.desen;
                const Dugum *govde = kol->veri.esles_kolu.govde;
                int is_ctor = yapici_desen_mi(desen);
                /* D-318: `YapiAdi { alan }` — yapinin TEK "varyanti" oldugu icin
                 * desen DAIMA eslesir → catchall (kosul dali YOK). Baglamalar
                 * govde basinda extractvalue ile kurulur (asagida). */
                int catchall = !is_ctor && desen &&
                    (desen->tip == DUGUM_DESEN_JOKER ||
                     desen->tip == DUGUM_DESEN_YAPI ||
                     desen->tip == DUGUM_DESEN_TANIMLAYICI);
                int L_body = yeni_label(g);
                int L_next = -1;
                int ctor_pf = -1;               /* payload alan indeksi (>=0) */
                const Dugum *ctor_bind = NULL;  /* bağlanacak alt-desen */
                const Dugum *cesit_match_cd = NULL;  /* C3: payload çeşit cd */
                int cesit_match_vi = 0;              /* C3: eşleşen varyant idx */

                if (catchall) {
                    fprintf(g->out, "  br label %%bb%d\n", L_body);
                } else {
                    L_next = yeni_label(g);
                    if (is_ctor) {
                        /* C2.5/C2.7: sonuç/seçimlik destructuring — tag oku +
                         * dallan. tamam/değer=0, hata/hiç=1. Alt-desen DESEN_YOL
                         * ise (hata(Cesit::V)) payload disc'ini de kontrol et
                         * (D6 bir-seviye nesting: tag==hata AND disc==idx). */
                        const char *yad; int yuz;
                        const Dugum *sub = NULL;
                        if (desen->tip == DUGUM_DESEN_YAPICI) {
                            yad = desen->veri.desen_yapici.ad;
                            yuz = desen->veri.desen_yapici.ad_uzunluk;
                            if (desen->veri.desen_yapici.sayi > 0) {
                                sub = desen->veri.desen_yapici.alt_desenler[0];
                            }
                        } else {
                            yad = desen->veri.desen_tanimlayici.ad;
                            yuz = desen->veri.desen_tanimlayici.ad_uzunluk;
                        }
                        ctor_bind = sub;
                        int tag;
                        if (yuz == 4 && memcmp(yad, "hata", 4) == 0) {
                            tag = 1; ctor_pf = 2;
                        } else if (yuz == 4 &&
                                   memcmp(yad, "hi\xc3\xa7", 4) == 0) {
                            tag = 1; ctor_pf = -1;
                        } else {  /* tamam / değer */
                            tag = 0; ctor_pf = 1;
                        }
                        int tr = yeni_reg(g);
                        fprintf(g->out, "  %%%d = extractvalue %s %%%d, 0\n",
                                tr, sty, s.reg);
                        int c1 = yeni_reg(g);
                        fprintf(g->out, "  %%%d = icmp eq i8 %%%d, %d\n",
                                c1, tr, tag);
                        int cr = c1;
                        if (sub && sub->tip == DUGUM_DESEN_YOL && ctor_pf >= 0) {
                            char ftype[160];
                            if (agg_alan_ir(sty, ctor_pf, ftype, sizeof(ftype))) {
                                int idx = -1;
                                YapiKayit *yk = yapi_bul(g,
                                    sub->veri.desen_yol.cesit_ad,
                                    sub->veri.desen_yol.cesit_uz);
                                if (yk && yk->ast &&
                                    yk->ast->tip == DUGUM_CESIT) {
                                    idx = cesit_varyant_indeksi(yk->ast,
                                        sub->veri.desen_yol.varyant_ad,
                                        sub->veri.desen_yol.varyant_uz);
                                }
                                if (idx < 0) idx = 0;
                                int pr = yeni_reg(g);
                                fprintf(g->out,
                                    "  %%%d = extractvalue %s %%%d, %d\n",
                                    pr, sty, s.reg, ctor_pf);
                                int c2 = yeni_reg(g);
                                fprintf(g->out,
                                    "  %%%d = icmp eq %s %%%d, %d\n",
                                    c2, ftype, pr, idx);
                                int cand = yeni_reg(g);
                                fprintf(g->out, "  %%%d = and i1 %%%d, %%%d\n",
                                        cand, c1, c2);
                                cr = cand;
                            }
                        }
                        fprintf(g->out,
                                "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                                cr, L_body, L_next);
                    } else if (desen && desen->tip == DUGUM_DESEN_YOL) {
                        /* C2.7/C3: Cesit::Variant[(a,b)] — payloadsuz çeşit:
                         * scrutinee bare iN disc; payload çeşit: struct, alan
                         * 0'dan disc çıkar. Payload bağlama için cd/vi kaydet. */
                        int idx = -1;
                        const Dugum *cd = NULL;
                        YapiKayit *yk = yapi_bul(g,
                            desen->veri.desen_yol.cesit_ad,
                            desen->veri.desen_yol.cesit_uz);
                        if (yk && yk->ast && yk->ast->tip == DUGUM_CESIT) {
                            cd = yk->ast;
                            idx = cesit_varyant_indeksi(cd,
                                desen->veri.desen_yol.varyant_ad,
                                desen->veri.desen_yol.varyant_uz);
                        }
                        if (idx < 0) idx = 0;
                        int disc_reg = s.reg;
                        const char *disc_ty = sty;
                        if (cd && cesit_payload_var(cd)) {
                            disc_ty = cesit_disc_ir(cd);
                            int dr = yeni_reg(g);
                            fprintf(g->out,
                                "  %%%d = extractvalue %s %%%d, 0\n",
                                dr, sty, s.reg);
                            disc_reg = dr;
                            cesit_match_cd = cd;
                            cesit_match_vi = idx;
                        }
                        int cr = yeni_reg(g);
                        fprintf(g->out, "  %%%d = icmp eq %s %%%d, %d\n",
                                cr, disc_ty, disc_reg, idx);
                        fprintf(g->out,
                                "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                                cr, L_body, L_next);
                    } else if (desen && desen->tip == DUGUM_DESEN_LITERAL) {
                        IfadeSonuc lit = ifade_uret(g,
                            desen->veri.desen_literal.deger, sty);
                        int cr;
                        if (lit.metin_mi && strcmp(sty, "ptr") == 0) {
                            /* [D-990] metin deseni ICERIK karsilastirir (D-449 `==` ile ayni). */
                            cr = yeni_reg(g);
                            fprintf(g->out, "  %%%d = call i1 @kdl_metin_esit(ptr %%%d, ptr %%%d)\n",
                                    cr, s.reg, lit.reg);
                        } else if (strcmp(sty, "ptr") == 0 || sty[0] == '{' || sty[0] == '%') {
                            hata(g, "esles: bu tipte literal desen");
                            cr = yeni_reg(g);
                            fprintf(g->out, "  %%%d = icmp eq i32 0, 1\n", cr);
                        } else {
                            int litr = int_donustur(g, lit.reg, lit.tip, sty);
                            cr = yeni_reg(g);
                            fprintf(g->out, "  %%%d = %s %s %%%d, %%%d\n",
                                    cr, cmpop, sty, s.reg, litr);
                        }
                        fprintf(g->out,
                                "  br i1 %%%d, label %%bb%d, label %%bb%d\n",
                                cr, L_body, L_next);
                    } else {
                        /* Desteklenmeyen desen: [D-990] sessizce "asla eşleşmez" sayılmaz → codegen hatası.
                         * Govde BB yine de geçerli (terminator'lu) IR olarak üretilir. */
                        hata(g, "esles: desen sekli");
                        fprintf(g->out, "  br label %%bb%d\n", L_next);
                    }
                }

                /* Govde BB */
                fprintf(g->out, "bb%d:\n", L_body);
                ScopeMarker m = scope_gir(g);
                /* D-318: yapi destructuring — her bagli alan icin extractvalue
                 * + alloca + store, sonra isim tablosuna kaydet. Scrutinee bir
                 * struct DEGERI (%Yapi) olarak `dr`de; alan indeksi yapi
                 * kaydindan cozulur. */
                if (desen && desen->tip == DUGUM_DESEN_YAPI) {
                    YapiKayit *yk = yapi_bul(g, desen->veri.desen_yapi.yapi_ad,
                                             desen->veri.desen_yapi.yapi_uz);
                    for (int fi = 0; yk && fi < desen->veri.desen_yapi.alan_sayi;
                         fi++) {
                        const char *fad = desen->veri.desen_yapi.alan_adlar[fi];
                        int fuz = desen->veri.desen_yapi.alan_uzlar[fi];
                        const Dugum *ftip_d = NULL;
                        int fidx = yapi_alan_indeksi(yk, fad, fuz, &ftip_d);
                        if (fidx < 0) continue;
                        const char *fir = ast_tip_to_ir(g, ftip_d);
                        if (!fir) fir = "i32";
                        int er = yeni_reg(g);
                        fprintf(g->out, "  %%%d = extractvalue %s %%%d, %d\n",
                                er, sty, s.reg, fidx);
                        int ar = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca %s\n", ar, fir);
                        fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                                fir, er, ar);
                        isim_ekle(g, fad, fuz, 0, ar, fir);
                    }
                }
                /* [D-990] `x => ..`: skrutini degeri x'e baglanir. Oncesinde ad KAYITSIZDI ("tanimsiz
                 * tanimlayici"). Skrutini bir degiskense butun yan kanallari (eleman tipi, isaret,
                 * metin, kapanis imzasi ..) onun kaydindan kopyalanir. */
                if (catchall && desen && desen->tip == DUGUM_DESEN_TANIMLAYICI) {
                    const Dugum *da = d->veri.esles.deger;
                    const LlvmIsim *kay = da && da->tip == DUGUM_TANIMLAYICI
                        ? isim_bul(g, da->veri.tanimlayici.metin, da->veri.tanimlayici.uzunluk) : NULL;
                    const char *bt = s_ham.tip ? s_ham.tip : "i32";
                    int ar = yeni_reg(g);
                    fprintf(g->out, "  %%%d = alloca %s\n", ar, bt);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n", bt, s_ham.reg, ar);
                    size_t bl = strlen(bt);
                    char *btk = (char *)arena_ayir(g->arena, bl + 1);
                    if (btk) {
                        memcpy(btk, bt, bl + 1);
                        isim_ekle(g, desen->veri.desen_tanimlayici.ad,
                                  desen->veri.desen_tanimlayici.ad_uzunluk, 1, ar, btk);
                        LlvmIsim *y = g->isimler;
                        if (kay) {
                            LlvmIsim yeni = *kay;
                            yeni.ad = y->ad; yeni.ad_uz = y->ad_uz;
                            yeni.kategori = 1; yeni.reg_no = ar; yeni.llvm_tip = btk;
                            yeni.sonraki = y->sonraki;
                            *y = yeni;
                        } else {
                            y->isaretsiz = s_ham.isaretsiz;
                            y->metin_mi = s_ham.metin_mi;
                            y->tip_ast = deger_ast;
                            if (deger_ast && deger_ast->tip == DUGUM_TIP_DIZI) {
                                y->eleman_tip_ast = deger_ast->veri.tip_dizi.eleman_tip;
                                y->eleman_llvm_tip = ast_tip_to_ir(g, y->eleman_tip_ast);
                                y->dinamik_dizi_mi = 1;
                            }
                        }
                    }
                }
                /* C2.5: ctor payload'ını çıkar + bağlı değişkene ata
                 * (tamam(v)/hata(e)/değer(s)). 'tanimsiz tanimlayici' kalkar. */
                if (is_ctor && ctor_pf >= 0 && ctor_bind &&
                    ctor_bind->tip == DUGUM_DESEN_TANIMLAYICI) {
                    char ftype[160];
                    if (agg_alan_ir(sty, ctor_pf, ftype, sizeof(ftype))) {
                        int pr = yeni_reg(g);
                        fprintf(g->out, "  %%%d = extractvalue %s %%%d, %d\n",
                                pr, sty, s.reg, ctor_pf);
                        int ar = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca %s\n", ar, ftype);
                        fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                                ftype, pr, ar);
                        size_t fl = strlen(ftype);
                        char *ftcopy = (char *)arena_ayir(g->arena, fl + 1);
                        if (ftcopy) {
                            memcpy(ftcopy, ftype, fl + 1);
                            isim_ekle(g,
                                ctor_bind->veri.desen_tanimlayici.ad,
                                ctor_bind->veri.desen_tanimlayici.ad_uzunluk,
                                1, ar, ftcopy);
                            /* F004: self C003 ve çeşit D-437 bağlarıyla aynı
                             * eleman bilgisi; dizi_al artık i32'ye düşmez. */
                            const Dugum *pt = NULL;
                            if (deger_ast && deger_ast->tip == DUGUM_TIP_SONUC)
                                pt = ctor_pf == 1
                                    ? deger_ast->veri.tip_sonuc.deger_tip
                                    : deger_ast->veri.tip_sonuc.hata_tip;
                            else if (deger_ast &&
                                     deger_ast->tip == DUGUM_TIP_SECIMLIK)
                                pt = deger_ast->veri.tip_secimlik.ic_tip;
                            g->isimler->tip_ast = pt;
                            if (pt && pt->tip == DUGUM_TIP_DIZI) {
                                const Dugum *ea = pt->veri.tip_dizi.eleman_tip;
                                g->isimler->eleman_llvm_tip = ast_tip_to_ir(g, ea);
                                g->isimler->eleman_tip_ast = ea;
                                g->isimler->dinamik_dizi_mi = 1;
                            }
                        }
                    }
                }
                /* C3: çeşit payload deseni Cesit::V(a, b) — varyant alanlarını
                 * extractvalue ile çıkar + bağlı değişkenlere ata. */
                if (cesit_match_cd && desen &&
                    desen->tip == DUGUM_DESEN_YOL &&
                    desen->veri.desen_yol.alt_sayi > 0) {
                    const Dugum *cd = cesit_match_cd;
                    int vi = cesit_match_vi;
                    int ofs = cesit_varyant_alan_ofset(cd, vi);
                    int pn = cesit_varyant_payload_n(cd, vi);
                    int an = desen->veri.desen_yol.alt_sayi;
                    for (int j = 0; j < an && j < pn; j++) {
                        const Dugum *alt = desen->veri.desen_yol.alt_desenler[j];
                        if (!alt || alt->tip != DUGUM_DESEN_TANIMLAYICI) {
                            continue;  /* joker (_) vb. — bind yok */
                        }
                        /* D-307: generic çeşit → payload tipini scrutinee'nin
                         * INLINE agg'inden ({i8, ptr}) oku; base T ast_tip_to_ir'da
                         * çözülemez (i32'ye düşer → ptr payload ile uyumsuz). */
                        const char *pir;
                        char pbuf[160];
                        if (sty && sty[0] == '{' &&
                            agg_alan_ir(sty, ofs + j, pbuf, sizeof(pbuf))) {
                            pir = pbuf;
                        } else {
                            pir = ast_tip_to_ir(g,
                                cd->veri.cesit.varyant_payload_tipleri[vi][j]);
                        }
                        if (!pir) pir = "i32";
                        if (strcmp(pir, "void") == 0) pir = "i8";   /* [D-863] E4r-b: birim yük yuvası */
                        int pr = yeni_reg(g);
                        fprintf(g->out,
                            "  %%%d = extractvalue %s %%%d, %d\n",
                            pr, sty, s.reg, ofs + j);
                        int ar = yeni_reg(g);
                        fprintf(g->out, "  %%%d = alloca %s\n", ar, pir);
                        fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                                pir, pr, ar);
                        size_t pl = strlen(pir);
                        char *pcopy = (char *)arena_ayir(g->arena, pl + 1);
                        if (pcopy) {
                            memcpy(pcopy, pir, pl + 1);
                            isim_ekle(g,
                                alt->veri.desen_tanimlayici.ad,
                                alt->veri.desen_tanimlayici.ad_uzunluk,
                                1, ar, pcopy);
                            /* [D-437] Payload `Dizi<T>` ise ELEMAN TİPİNİ de
                             * bağlamaya taşı. Aksi halde `dizi_al(a, i)`
                             * `vi->eleman_llvm_tip == NULL` görüp i32'ye düşer
                             * → `kdl_dizi_al_tam` route eder → `Dizi<metin>`de
                             * ptr'i i32 okuyup `metin_esit`e i32 geçirir →
                             * SEGFAULT. LLVM `declare` uyuşmazlığını SESSİZCE
                             * kabul ettiği için (D-295) derleme temiz kalıyor,
                             * çökme çalışma anında oluyordu.
                             * D-029'un yapı-alanı (`s.xs`) düzeltmesiyle AYNI
                             * sınıf; üçüncü kaynak olan payload bağlaması
                             * atlanmıştı. `Dizi<kesirli64>` de aynı aile ama o
                             * yalnız yanlış DEĞER veriyor, bu ÇÖKÜYOR. */
                            const Dugum *pt =
                                cd->veri.cesit.varyant_payload_tipleri[vi][j];
                            if (pt && pt->tip == DUGUM_TIP_DIZI) {
                                const Dugum *ea = pt->veri.tip_dizi.eleman_tip;
                                const char *eir = ea ? ast_tip_to_ir(g, ea) : NULL;
                                if (eir) {
                                    g->isimler->eleman_llvm_tip = eir;
                                    g->isimler->eleman_tip_ast = ea;
                                    g->isimler->dinamik_dizi_mi = 1;
                                }
                            }
                        }
                    }
                }
                int body_term = 0;
                if (govde && govde->tip == DUGUM_BLOK) {
                    body_term = blok_uret(g, govde);
                } else if (govde) {
                    (void)ifade_uret(g, govde, NULL);
                }
                scope_cik(g, m);
                if (!body_term) {
                    fprintf(g->out, "  br label %%bb%d\n", L_end);
                }

                if (catchall) {
                    acik = 0;  /* sonraki kollar erisilemez */
                } else {
                    fprintf(g->out, "bb%d:\n", L_next);
                }
            }

            /* Hicbir kol eslesmezse acik test blogu L_end'e duser. */
            if (acik) {
                fprintf(g->out, "  br label %%bb%d\n", L_end);
            }
            fprintf(g->out, "bb%d:\n", L_end);
            return 0;
        }

        /* C5 on-kosul #1: guvensiz blogu — codegen acisindan duz blok.
         * Onceki durum: bu case yoktu -> default -> "; desteklenmiyor"
         * yorumu, ic blok TAMAMEN dusurulurdu (latent miscompile).
         * Statik kapi tip kontrolunde; burada ic blok aynen uretilir. */
        case DUGUM_GUVENSIZ: {
            ScopeMarker m = scope_gir(g);
            g->guvensiz_derinlik++;   /* D-069 Kat.2: içeride stack sınır-kontrolü atlanır */
            int term = blok_uret(g, d->veri.guvensiz.blok);
            g->guvensiz_derinlik--;
            scope_cik(g, m);
            return term;
        }

        /* === C5: satirici_asm lowering ===
         * call [ret] asm sideeffect "sablon", "kisitlar"(girdiler)
         * 'sideeffect' HER ZAMAN (DCE asm'i silemesin — MMIO/privileged
         * asm icin zorunlu; saf-hesap istisnasi v2). Kisit sirasi LLVM
         * kurali: ciktilar, girdiler, bozulanlar (clobber).
         * Cikti baglama GCC-tarzi lvalue: 0 cikti → void; 1 cikti →
         * dogrudan tip + store; N cikti → {T0,T1,...} agregat +
         * extractvalue + store'lar. Tuple tipi ICAT EDILMEZ (KEMGU
         * yuzeyinde cikti zaten &degisken'lere yazilir). */
        case DUGUM_SATIRICI_ASM: {
            /* C5 AS001: arch-tag, hedef mimariyle uyusmali. Uyusmazsa
             * asm EMIT EDILMEZ (bozuk IR yasak) + olumcul hata sayilir;
             * cagiran (ana.c) derlemeyi hata koduyla bitirir. */
            {
                const char *hm = llvm_hedef_mimari();   /* D-269: çalışma-zamanı hedef */
                int hm_uz = (int)strlen(hm);
                if (!d->veri.satirici_asm.mimari ||
                    d->veri.satirici_asm.mimari_uz != hm_uz ||
                    memcmp(d->veri.satirici_asm.mimari, hm,
                           (size_t)hm_uz) != 0) {
                    fprintf(stderr,
                        "hata[AS001]: satirici_asm mimari etiketi '%.*s' "
                        "hedef mimariyle uyusmuyor (hedef: %s) — "
                        "satir %d\n",
                        d->veri.satirici_asm.mimari_uz,
                        d->veri.satirici_asm.mimari
                            ? d->veri.satirici_asm.mimari : "",
                        hm, d->satir);
                    g->hata_sayisi++;
                    fprintf(g->out,
                        "  ; AS001: mimari uyusmazligi — asm emit edilmedi\n");
                    return 0;
                }
            }
            int n_out = d->veri.satirici_asm.cikti_sayi;
            int n_in = d->veri.satirici_asm.girdi_sayi;
            int n_clb = d->veri.satirici_asm.bozulan_sayi;

            /* Cikti hedef ADRESLERI + IR tipleri. [D-722] TANIMLAYICI ->
             * isim tablosundaki alloca; ERISIM (`&r.deger`) -> erisim_lvalue
             * (DUGUM_ATAMA'nin alan yolu ile AYNI fonksiyon; ikinci bir alan
             * cozucu YAZILMADI — D-407). */
            int *h_reg = NULL;
            const char **h_tip = NULL;
            if (n_out > 0) {
                h_reg = (int *)arena_ayir_sifir(g->arena, sizeof(int) * (size_t)n_out);
                h_tip = (const char **)arena_ayir_sifir(g->arena,
                    sizeof(const char *) * (size_t)n_out);
                if (!h_reg || !h_tip) return 0;
                for (int i = 0; i < n_out; i++) {
                    const Dugum *hn = d->veri.satirici_asm.cikti_hedefler
                        ? d->veri.satirici_asm.cikti_hedefler[i] : NULL;
                    if (hn && hn->tip == DUGUM_ERISIM) {
                        const char *ai = NULL;
                        int ar = erisim_lvalue(g, hn, &ai, NULL);
                        if (ar < 0) {
                            fprintf(g->out,
                                "  ; satirici_asm: cikti alan hedefi cozulemedi\n");
                            return 0;
                        }
                        h_reg[i] = ar;
                        h_tip[i] = ai ? ai : "i32";
                        continue;
                    }
                    LlvmIsim *hv = isim_bul(g,
                        d->veri.satirici_asm.cikti_adlar[i],
                        d->veri.satirici_asm.cikti_ad_uzlar[i]);
                    if (!hv) {
                        fprintf(g->out,
                            "  ; satirici_asm: cikti hedefi bulunamadi\n");
                        return 0;
                    }
                    h_reg[i] = hv->reg_no;
                    h_tip[i] = hv->llvm_tip ? hv->llvm_tip : "i32";
                }
            }

            /* Girdi ifadelerini degerlendir (asm cagrisindan ONCE) */
            IfadeSonuc *girdiler = NULL;
            if (n_in > 0) {
                girdiler = (IfadeSonuc *)arena_ayir_sifir(g->arena,
                    sizeof(IfadeSonuc) * (size_t)n_in);
                if (!girdiler) return 0;
                for (int i = 0; i < n_in; i++) {
                    girdiler[i] = ifade_uret(g,
                        d->veri.satirici_asm.girdi_ifadeler[i], NULL);
                }
            }

            /* Donus tipi: void / T0 / {T0, T1, ...} */
            char rett[256];
            if (n_out == 0) {
                snprintf(rett, sizeof(rett), "void");
            } else if (n_out == 1) {
                snprintf(rett, sizeof(rett), "%s", h_tip[0]);
            } else {
                int off = snprintf(rett, sizeof(rett), "{ ");
                for (int i = 0; i < n_out && off < (int)sizeof(rett) - 8;
                     i++) {
                    off += snprintf(rett + off, sizeof(rett) - (size_t)off,
                                    "%s%s", i ? ", " : "", h_tip[i]);
                }
                snprintf(rett + off, sizeof(rett) - (size_t)off, " }");
            }

            /* call satiri */
            int r = -1;
            if (n_out == 0) {
                fputs("  call void asm sideeffect \"", g->out);
            } else {
                r = yeni_reg(g);
                fprintf(g->out, "  %%%d = call %s asm sideeffect \"",
                        r, rett);
            }
            /* Sablon — IR string escape (global metin sabitleriyle ayni) */
            {
                const char *m = d->veri.satirici_asm.sablon;
                int uz = d->veri.satirici_asm.sablon_uz;
                for (int i = 0; i < uz; i++) {
                    unsigned char ch = (unsigned char)m[i];
                    if (ch == '\\' || ch == '"' || ch < 0x20 || ch >= 0x7F) {
                        fprintf(g->out, "\\%02X", ch);
                    } else {
                        fputc(ch, g->out);
                    }
                }
            }
            fputs("\", \"", g->out);
            /* Kisit listesi: ciktilar, girdiler, bozulanlar */
            {
                int ilk = 1;
                for (int i = 0; i < n_out; i++) {
                    if (!ilk) fputc(',', g->out);
                    ilk = 0;
                    fwrite(d->veri.satirici_asm.cikti_kisitlar[i], 1,
                           (size_t)d->veri.satirici_asm.cikti_kisit_uzlar[i],
                           g->out);
                }
                for (int i = 0; i < n_in; i++) {
                    if (!ilk) fputc(',', g->out);
                    ilk = 0;
                    fwrite(d->veri.satirici_asm.girdi_kisitlar[i], 1,
                           (size_t)d->veri.satirici_asm.girdi_kisit_uzlar[i],
                           g->out);
                }
                for (int i = 0; i < n_clb; i++) {
                    if (!ilk) fputc(',', g->out);
                    ilk = 0;
                    fwrite(d->veri.satirici_asm.bozulanlar[i], 1,
                           (size_t)d->veri.satirici_asm.bozulan_uzlar[i],
                           g->out);
                }
            }
            fputs("\"(", g->out);
            for (int i = 0; i < n_in; i++) {
                if (i > 0) fputs(", ", g->out);
                fprintf(g->out, "%s %%%d", girdiler[i].tip, girdiler[i].reg);
            }
            fputs(")\n", g->out);

            /* Cikti(lar)i hedef alloca'lara yaz */
            if (n_out == 1) {
                fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                        rett, r, h_reg[0]);
            } else if (n_out > 1) {
                for (int i = 0; i < n_out; i++) {
                    const char *ti = h_tip[i];
                    int er = yeni_reg(g);
                    fprintf(g->out, "  %%%d = extractvalue %s %%%d, %d\n",
                            er, rett, r, i);
                    fprintf(g->out, "  store %s %%%d, ptr %%%d\n",
                            ti, er, h_reg[i]);
                }
            }
            return 0;
        }

        default:
            fprintf(g->out, "  ; deyim tipi %d desteklenmiyor\n", d->tip);
            return 0;
    }
}

/* Active function's return type — global state for blok_uret */
static const char *g_donus_tip = "i32";

static int blok_uret(LlvmGen *g, const Dugum *blok) {
    if (!blok || blok->tip != DUGUM_BLOK) return 0;
    ScopeMarker m = scope_gir(g);
    for (int i = 0; i < blok->veri.blok.sayi; i++) {
        int term = deyim_uret_terminated(g, blok->veri.blok.deyimler[i],
                                          g_donus_tip);
        if (term) {
            scope_cik(g, m);
            return 1;
        }
    }
    scope_cik(g, m);
    return 0;
}

/* === Islev IR === */

static int mono_emitlendi(LlvmGen *g, const char *mangled) {
    for (MonoKayit *m = g->monolar; m; m = m->sonraki) {
        if (strcmp(m->mangled, mangled) == 0) return 1;
    }
    return 0;
}

static void mono_ekle(LlvmGen *g, const char *mangled) {
    MonoKayit *m = (MonoKayit *)arena_ayir(g->arena, sizeof(MonoKayit));
    if (!m) return;
    int uz = (int)strlen(mangled);
    char *kopya = (char *)arena_ayir(g->arena, (size_t)uz + 1);
    memcpy(kopya, mangled, (size_t)uz + 1);
    m->mangled = kopya;
    m->sonraki = g->monolar;
    g->monolar = m;
}

/* Mangled isim: "ad$T1$T2..." — arena'da */
static const char *mangle_et(LlvmGen *g, const char *ad, int ad_uz,
                              const char **tipler, int tip_sayi) {
    int toplam = ad_uz;
    for (int i = 0; i < tip_sayi; i++) {
        toplam += 1 + (int)strlen(tipler[i]);
    }
    char *buf = (char *)arena_ayir(g->arena, (size_t)toplam + 1);
    if (!buf) return ad;
    int o = 0;
    memcpy(buf, ad, (size_t)ad_uz); o += ad_uz;
    for (int i = 0; i < tip_sayi; i++) {
        buf[o++] = '$';
        int tu = (int)strlen(tipler[i]);
        memcpy(buf + o, tipler[i], (size_t)tu);
        o += tu;
        /* '%' karakteri LLVM IR'da gecersiz olabilir mangling'de — '.'ile degistir */
        for (int k = o - tu; k < o; k++) {
            if (buf[k] == '%') buf[k] = '_';
        }
    }
    buf[o] = '\0';
    return buf;
}

/* Generic islev'i belirli tip arglariyla specialize et + emit */
static void islev_uret(LlvmGen *g, const Dugum *islev);

static void specialize_emit(LlvmGen *g, const Dugum *islev,
                            const char **tip_args,
                            const int *tip_args_metin,   /* [D-449] */
                            int tip_arg_sayi,
                            const char *mangled) {
    if (mono_emitlendi(g, mangled)) return;
    mono_ekle(g, mangled);

    /* Subst push */
    TipSubst *eski_substler = g->substler;
    for (int i = 0; i < islev->veri.islev.tip_param_sayi && i < tip_arg_sayi; i++) {
        TipSubst *s = (TipSubst *)arena_ayir(g->arena, sizeof(TipSubst));
        if (!s) continue;
        s->ad = islev->veri.islev.tip_paramlar[i];
        s->ad_uz = (int)strlen(s->ad);
        s->ir = tip_args[i];
        s->metin_mi = tip_args_metin ? tip_args_metin[i] : 0;   /* [D-449] */
        s->sonraki = g->substler;
        g->substler = s;
    }

    /* Geçici olarak islev'in adini mangled ile degistirip emit */
    Dugum sahte = *islev;
    sahte.veri.islev.ad = mangled;
    sahte.veri.islev.ad_uzunluk = (int)strlen(mangled);
    sahte.veri.islev.tip_param_sayi = 0;  /* artik generic degil */

    /* Liste<T> stdlib fix: generic MODUL uyesi bekleyenler kuyrugundan
     * (modul emisyon baglami DISINDA) specialize edilir — govdedeki
     * kardes ciplak-ad cagrilarinin (örn. buyu) cozulmesi icin islev
     * adindaki "modul." onekini aktif_modul_onek olarak kur.
     * "dizi.ekle" -> onek "dizi"; ic ice "a.b.f" -> "a.b". */
    const char *eski_onek = g->aktif_modul_onek;
    int eski_onek_uz = g->aktif_modul_onek_uz;
    {
        const char *iad = islev->veri.islev.ad;
        int iuz = islev->veri.islev.ad_uzunluk;
        int son_nokta = -1;
        for (int i = 0; i < iuz; i++) {
            if (iad[i] == '.') son_nokta = i;
        }
        if (son_nokta > 0) {
            g->aktif_modul_onek = iad;
            g->aktif_modul_onek_uz = son_nokta;
        }
    }
    /* [D-820] örnek, içe aktarılan modülün bildirim bağlamında doğsa da
     * gövdesi BU birimde yayılır (somutlaştırma içe aktaranda, K4). */
    int eski_bildir = g->yalniz_bildir, eski_spec = g->spec_icinde;
    g->yalniz_bildir = 0;
    g->spec_icinde = 1;
    islev_uret(g, &sahte);
    g->yalniz_bildir = eski_bildir;
    g->spec_icinde = eski_spec;
    g->aktif_modul_onek = eski_onek;
    g->aktif_modul_onek_uz = eski_onek_uz;

    /* Subst pop */
    g->substler = eski_substler;
}

/* Bir IR satiri "  %<rakam> = alloca " kalibinda mi? (entry blok'a tasinacak) */
static int alloca_satiri_mi(const char *s, int len) {
    if (len < 4 || s[0] != ' ' || s[1] != ' ' || s[2] != '%') return 0;
    int i = 3;
    if (i >= len || s[i] < '0' || s[i] > '9') return 0;
    while (i < len && s[i] >= '0' && s[i] <= '9') i++;
    return (i + 10 <= len) && strncmp(s + i, " = alloca ", 10) == 0;
}

/* [D-041 YÜKSEK] Fonksiyon govdesini src'den oku; TÜM alloca'lari entry blok
 * basina tasi (LLVM yalniz entry-blok alloca'sini bir kez tahsis eder; diger
 * blok'taki alloca her CALISMADA stack ayirir -> uzun dongude stack overflow).
 * Tasima SSA numara sirasini bozdugu icin tum numarali degerleri (%<rakam>,
 * %bb<ad> ve %<ad> haric) ardisik yeniden numarala. dst'ye yaz. phi YOK
 * (codegen alloca/load-store kullanir) -> ileri-referans yok -> tek-gecis guvenli. */
/* D-293: src'nin TAMAMINI dst'ye ekle (src başa sarılır, kapatılmaz).
 * lambda_emit'te gövde ayrı tampona yazılıp dönüş tipi öğrenildikten sonra
 * `define` satırının ARDINA eklemek için. */
static void dosya_kopyala(FILE *src, FILE *dst) {
    if (!src || !dst) return;
    fseek(src, 0, SEEK_SET);
    char tampon[4096];
    size_t n;
    while ((n = fread(tampon, 1, sizeof(tampon), src)) > 0) {
        fwrite(tampon, 1, n, dst);
    }
}

/* [D-827] E4e: `reg` (örn. "%7") satırda BELİRTEÇ olarak kaç kez geçiyor? ("%7" "%71"de geçmez.) */
static int reg_gecis(const char *s, int len, const char *reg) {
    int rl = (int)strlen(reg), n = 0;
    for (int i = 0; i + rl <= len; i++) {
        if (memcmp(s + i, reg, (size_t)rl) == 0) {
            int sonra = i + rl;
            if (sonra < len && s[sonra] >= '0' && s[sonra] <= '9') continue;
            n++;
        }
    }
    return n;
}

static void hoist_renumber(FILE *src, FILE *dst, const char *olu_bolge) {
    fseek(src, 0, SEEK_END);
    long n = ftell(src);
    fseek(src, 0, SEEK_SET);
    if (n <= 0) return;
    char *buf = (char *)malloc((size_t)n + 1);
    if (!buf) return;
    size_t got = fread(buf, 1, (size_t)n, src);
    buf[got] = '\0';

    /* Satirlara ayir ('\n' her satira dahil) */
    size_t kapasite = 64, sc = 0;
    char **satir = (char **)malloc(sizeof(char *) * kapasite);
    int *suz = (int *)malloc(sizeof(int) * kapasite);
    size_t bas = 0;
    for (size_t i = 0; i <= got; i++) {
        if (i == got || buf[i] == '\n') {
            if (i == got && bas == i) break;
            if (sc + 1 >= kapasite) {
                kapasite *= 2;
                satir = (char **)realloc(satir, sizeof(char *) * kapasite);
                suz = (int *)realloc(suz, sizeof(int) * kapasite);
            }
            satir[sc] = buf + bas;
            suz[sc] = (int)(i - bas) + (i < got ? 1 : 0);  /* '\n' dahil */
            sc++;
            bas = i + 1;
        }
    }

    /* entry: satirini bul */
    int entry_idx = -1;
    for (size_t i = 0; i < sc; i++)
        if (strncmp(satir[i], "entry:", 6) == 0) { entry_idx = (int)i; break; }
    if (entry_idx < 0) { fwrite(buf, 1, got, dst);  /* beklenmedik: oldugu gibi */
        free(suz); free(satir); free(buf); return; }

    /* [D-827] E4e: işlev ρ_yerel'i (`olu_bolge`, örn. "%7") gövdede HİÇ kullanılmadıysa —
     * yalnız kendi tanımında (`= call ptr @kdl_bolge_olustur()`) ve serbest satırlarında
     * (`call void @kdl_bolge_serbest(ptr %7)`) geçiyorsa — o satırlar DÜŞER: tahsis etmeyen
     * işlev çağrı başına bölge açıp kapatmaz (Codex profili D-739: `oku_le32` 9,3 M çağrı).
     * Kullanılmayan bölgeyi açmamak sağlamlığı etkilemez; karar belirteç sayımıyla KESİN
     * (başka TEK bir geçiş varsa hiçbir satıra dokunulmaz). Sonraki yeniden numaralama
     * boşluğu kapatır. */
    char *dus = (char *)calloc(sc ? sc : 1, 1);
    if (olu_bolge && dus) {
        char tanim[48], serbest[64];
        snprintf(tanim, sizeof(tanim), "  %s = call ptr @kdl_bolge_olustur()", olu_bolge);
        snprintf(serbest, sizeof(serbest), "  call void @kdl_bolge_serbest(ptr %s)", olu_bolge);
        size_t tl = strlen(tanim), sl = strlen(serbest);
        int toplam = 0, kalip = 0, tanim_var = 0;
        for (size_t i = 0; i < sc; i++) {
            int g2 = reg_gecis(satir[i], suz[i], olu_bolge);
            if (!g2) continue;
            toplam += g2;
            int satir_uz = suz[i] - (satir[i][suz[i] - 1] == '\n' ? 1 : 0);
            if (g2 == 1 && satir_uz == (int)tl && memcmp(satir[i], tanim, tl) == 0) {
                dus[i] = 1; kalip++; tanim_var = 1;
            } else if (g2 == 1 && satir_uz == (int)sl && memcmp(satir[i], serbest, sl) == 0) {
                dus[i] = 1; kalip++;
            }
        }
        if (!tanim_var || kalip != toplam) memset(dus, 0, sc);   /* kullanılıyor → dokunma */
    }

    /* Yeni sira: [0..entry] + alloca'lar + digerleri */
    int *sira = (int *)malloc(sizeof(int) * sc);
    size_t so = 0;
    for (int i = 0; i <= entry_idx; i++) sira[so++] = i;
    for (size_t i = (size_t)(entry_idx + 1); i < sc; i++)
        if (!dus[i] && alloca_satiri_mi(satir[i], suz[i])) sira[so++] = (int)i;
    for (size_t i = (size_t)(entry_idx + 1); i < sc; i++)
        if (!dus[i] && !alloca_satiri_mi(satir[i], suz[i])) sira[so++] = (int)i;

    /* En buyuk reg numarasi -> map boyutu */
    long maxreg = -1;
    /* [D-872] G17: ÇİFT TIRNAK İÇİ SSA DEĞİLDİR (asm şablonu, c"..." sabiti, tırnaklı ad). Önceden şablondaki
     * `#(101%1)` yazmaç sanılıp `#(101%2)` oluyordu → derleme temiz, cevap YANLIŞ (ölçüldü, arm64; self doğru).
     * IR tırnağı `\22` ile kaçışlar → tırnak sayarak açık/kapalı izlenir; satır sonu sıfırlar. */
    int tirnak = 0;
    for (size_t i = 0; i + 1 < got; ) {
        if (buf[i] == '"') { tirnak = !tirnak; i++; continue; }
        if (buf[i] == '\n') { tirnak = 0; i++; continue; }
        if (!tirnak && buf[i] == '%' && buf[i+1] >= '0' && buf[i+1] <= '9') {
            long v = 0; size_t j = i + 1;
            while (j < got && buf[j] >= '0' && buf[j] <= '9') { v = v*10 + (buf[j]-'0'); j++; }
            if (v > maxreg) maxreg = v;
            i = j;
        } else i++;
    }
    long *map = (long *)malloc(sizeof(long) * (size_t)(maxreg + 2));
    for (long i = 0; i <= maxreg + 1; i++) map[i] = -1;
    long sonraki = 0;

    /* Yeni sirada gez; %<rakam> -> %<map>; DEF (sonrasi " = ") -> map ata */
    for (size_t k = 0; k < so; k++) {
        const char *s = satir[sira[k]];
        int len = suz[sira[k]];
        int tr = 0;   /* [D-872] satır içi çift tırnak durumu */
        for (int i = 0; i < len; ) {
            if (s[i] == '"') tr = !tr;
            if (!tr && s[i] == '%' && i + 1 < len && s[i+1] >= '0' && s[i+1] <= '9') {
                long v = 0; int j = i + 1;
                while (j < len && s[j] >= '0' && s[j] <= '9') { v = v*10 + (s[j]-'0'); j++; }
                int def = (j + 2 < len && s[j] == ' ' && s[j+1] == '=' && s[j+2] == ' ');
                if (def && v <= maxreg && map[v] < 0) map[v] = sonraki++;
                long nv = (v <= maxreg && map[v] >= 0) ? map[v] : v;
                fprintf(dst, "%%%ld", nv);
                i = j;
            } else {
                fputc(s[i], dst);
                i++;
            }
        }
    }

    free(map); free(sira); free(suz); free(satir); free(buf); free(dus);
}

/* [D-704] Bare-metal x86_64 hedefinde her `define`a `noredzone` işlev özniteliği.
 * SysV x86-64 yaprak işlevlere RSP'nin ALTINDAKİ 128 B'ı ("kırmızı bölge") yerel
 * için kullandırır. Çekirdekte ring0 kesmesi (IRQ0, int 0x80, istisna) çerçevesini
 * AYNI yığına, tam RSP'nin altına iter → oradaki yereller SESSİZCE bozulur (D-700:
 * x86 kem_os'ta ölçüldü). clang `-mno-red-zone` IR girdisinde ETKİSİZ; LLVM politikayı
 * yalnız bu öznitelikten okur → derleyici yaymalı. Yalnız `x86_64-unknown-none-elf`:
 * barındırılan x86 (Linux kullanıcı alanı / Win64) kırmızı bölgeyi güvenle kullanır,
 * AArch64 SysV'de kırmızı bölge YOK. selfhost/codegen.kem `fn_oznitelik_eki` aynası. */
static const char *fn_oznitelik_eki(void) {
    return strcmp(llvm_hedef_triple(), "x86_64-unknown-none-elf") == 0 ? " noredzone" : "";
}

void llvm_birim_ayarla(int birim) { g_birim_kipi = birim ? 1 : 0; }   /* [D-820] */
void llvm_tahliye_ayarla(int a) { g_tahliye_uret = a ? 1 : 0; }  /* [D-829] */
void llvm_tahliye_bolge_ayarla(int a) { g_tahliye_bolge = a ? 1 : 0; }  /* [D-833] */

static void islev_uret(LlvmGen *g, const Dugum *islev) {
    /* Generic islev: tek basina emit etme — instantiation'lar cagri sirasinda */
    if (islev->veri.islev.tip_param_sayi > 0) return;

    /* F4.2b (a): C-tarafı escape analizi — per-fn çalışır, g->aktif_escape'de saklanır; ρ_yerel
     * yönlendirmesi onu `escape_kesin_yerel` ile okur. [D-894] Eskiden yanında `bolge_atama` da kurulup
     * hiç okunmuyordu (ölü hesaplama) — kaldırıldı. */
    g->aktif_escape = NULL;
    g->rho_yerel = NULL;
    {
        EscapeAnaliz *ea = (EscapeAnaliz *)arena_ayir_sifir(g->arena, sizeof(EscapeAnaliz));
        if (ea) {
            escape_baslat(ea, g->arena);
            escape_analiz_islev(ea, islev);
            g->aktif_escape = ea;
        }
    }

    const char *donus = islev->veri.islev.donus_tipi
        ? ast_tip_to_ir(g, islev->veri.islev.donus_tipi)
        : "void";
    if (!donus) donus = "void";
    g_donus_tip = donus;
    g->aktif_donus_dugum = islev->veri.islev.donus_tipi;  /* C2.5: ver yapıcısı için */

    /* [D-041 YÜKSEK] Govdeyi gecici buffer'a yaz; sonra alloca hoist + renumber. */
    FILE *gercek_out = g->out;
    FILE *govde_tmp = tmpfile();
    if (govde_tmp) g->out = govde_tmp;

    /* Realtime Spec V1: gercekzamanli isleve metadata yorumu (V1 minimal;
     * V2'de gercek LLVM metadata: !realtime !N). */
    if (islev->veri.islev.gercekzamanli_mi) {
        fputs("; @kemgu.realtime\n", g->out);
    }

    /* V2-F4.2a: region-passing ABI. main HARİÇ her fonksiyon ilk param `ptr %rho`.
     * main'in çağıranı (libc) ρ geçirmez → main ρ param ALMAZ; gövde başında
     * global bölgeden seed eder. */
    int main_mi = (islev->veri.islev.ad_uzunluk == 4 &&
                   memcmp(islev->veri.islev.ad, "main", 4) == 0);

    /* D-257 çıplak işlev: TRUE C-ABI bare fonksiyon — ρ param ALMAZ (main gibi).
     * Böylece @malloc(i64) / interrupt / syscall gibi C-ABI sembolleri .kem'de
     * çıplak fn olarak ifade edilebilir. Çağrı yerleri de çıplak-callee'ye ρ
     * geçmez (aşağıda cagrilan_ciplak_mi). Sonuç: çıplak yalnız çıplak/extern
     * çağırabilir (verilecek ρ yok → çıplak-call-rule, checker E013). */
    int ciplak = islev->veri.islev.ciplak_mi;
    int rho_var = (!main_mi && !ciplak);   /* bu fn `ptr %rho` param alır mı */

    /* [D-820] D7e1: içe aktarılan modülün işlevi bu birimde yalnız BİLDİRİLİR;
     * gövde (ve gövdenin lambdaları) modülün kendi biriminde yayılır. İmza
     * define'ınkiyle aynı kuraldan (ρ + parametre IR tipleri) basılır. */
    if (g->yalniz_bildir) {
        fprintf(gercek_out, "declare %s @", donus);
        yerel_ad_yaz(gercek_out, islev->veri.islev.ad, islev->veri.islev.ad_uzunluk);
        fputs("(", gercek_out);
        if (rho_var) fputs("ptr", gercek_out);
        for (int i = 0; i < islev->veri.islev.param_sayi; i++) {
            const Dugum *bp = islev->veri.islev.parametreler[i];
            const char *bt = ast_tip_to_ir(g, bp->veri.parametre.tip);
            if (i > 0 || rho_var) fputs(", ", gercek_out);
            fputs(bt ? bt : "i32", gercek_out);
        }
        fputs(")\n", gercek_out);
        g->out = gercek_out;
        if (govde_tmp) fclose(govde_tmp);
        return;
    }
    fprintf(g->out, "define %s%s @",
            (g_birim_kipi && g->spec_icinde) ? "linkonce_odr " : "", donus);
    yerel_ad_yaz(g->out, islev->veri.islev.ad, islev->veri.islev.ad_uzunluk);
    fputs("(", g->out);
    if (rho_var) fputs("ptr %rho", g->out);   /* V2-F4.2a: ρ ilk param (çıplak/main hariç) */

    /* Parametre listesi */
    int n = islev->veri.islev.param_sayi;
    const char **param_tipler = NULL;
    if (n > 0) {
        param_tipler = (const char **)arena_ayir(g->arena,
            sizeof(const char *) * (size_t)n);
    }
    for (int i = 0; i < n; i++) {
        const Dugum *p = islev->veri.islev.parametreler[i];
        const char *tip = ast_tip_to_ir(g, p->veri.parametre.tip);
        if (!tip) tip = "i32";
        param_tipler[i] = tip;
        if (i > 0 || rho_var) fputs(", ", g->out);   /* ρ'dan sonra virgül */
        fprintf(g->out, "%s %%", tip);
        param_ad_yaz(g->out, p->veri.parametre.ad,
                     p->veri.parametre.ad_uzunluk);
    }
    fprintf(g->out, ")%s {\nentry:\n", fn_oznitelik_eki());   /* [D-704] */

    g->reg = 0;
    g->label = 0;
    g->isimler = NULL;
    g->rho_tur = NULL; g->tur_derinlik = 0;   /* [D-775] */
    g->tahliye_R = NULL; g->tahliye_ust = NULL; g->tahliye_gercek_yerel = NULL;   /* [D-834] */

    /* D-254/D-257 çıplak işlev: region-prologue EMIT EDİLMEZ (WALL-2 / bootstrap
     * circularity çözümü). @kdl_global_bolge_al + @kdl_bolge_olustur çağrısı YOK
     * → çıplak fn'in IR'ında sıfır region-symbol referansı (K1 allocator hedefi:
     * malloc→region→malloc döngüsü kırılır). D-257: ρ param HİÇ alınmaz (true C-ABI)
     * → gövdede ρ yok, rho_ref = "null" (çıplak-call-rule gereği zaten kullanılmaz;
     * çıplak yalnız çıplak/extern çağırır). rho_yerel = NULL → ret'lerde serbest no-op. */
    if (ciplak) {
        g->rho_ref = "null";
        g->rho_yerel = NULL;
    } else {
        /* V2-F4.2a: ρ referansı. Normal fn → "%rho" (param). main → global bölge
         * seed (gövdenin İLK komutu; provizyonel reg, hoist_renumber tutarlı yeniler). */
        if (main_mi) {
            int rr = yeni_reg(g);
            fprintf(g->out, "  %%%d = call ptr @kdl_global_bolge_al()\n", rr);
            char *rs = (char *)arena_ayir(g->arena, 16);
            snprintf(rs, 16, "%%%d", rr);
            g->rho_ref = rs;
        } else {
            g->rho_ref = "%rho";
        }

        /* F4.2b (c): ρ_yerel — scope-yerel bölge aç (gövde ilk komutlarından; hoist
         * reg'leri tutarlı yeniler). Kaçmayan (BOLGE_YEREL) tahsisler buraya yönlenir,
         * her ret'ten önce kdl_bolge_serbest. main dahil her fn (main'in GLOBAL %rho'su
         * serbest EDİLMEZ; ρ_yerel ayrı + serbest). Bu commit: makine kuruldu, yönlendirme
         * (c-d routing) sonraki commit'te — şimdilik ρ_yerel BOŞ (sound: serbest no-op). */
        int yr = yeni_reg(g);
        fprintf(g->out, "  %%%d = call ptr @kdl_bolge_olustur()\n", yr);
        char *ys = (char *)arena_ayir(g->arena, 16);
        snprintf(ys, 16, "%%%d", yr);
        g->rho_yerel = ys;
        /* [D-936] G52: bölge-kapalı işlev → ρ_ref = ρ_yerel (dönüşte tüm tahsisler serbest). */
        if (!main_mi && bolge_kapali_islev(g, islev, donus)) {
            g->rho_ref = g->rho_yerel;
            if (getenv("KEMGU_BOLGE_KAPALI_IZ"))
                fprintf(stderr, "BOLGE_KAPALI %.*s\n", islev->veri.islev.ad_uzunluk, islev->veri.islev.ad);
        }
    }
    kanal_kanit_kur(g, islev);   /* [D-543] */
    {
    }

    /* D-254: çıplak gövde örtük güvensiz-bağlam — ham pointer deref-write + küresel
     * yazımı explicit `güvensiz {}` gerektirmez (çıplak = güvensiz-tier primitive). */
    int ciplak_onceki_guvensiz = g->guvensiz_derinlik;
    if (ciplak) g->guvensiz_derinlik++;

    /* Parametreleri alloca'ya kopyala */
    for (int i = 0; i < n; i++) {
        const Dugum *p = islev->veri.islev.parametreler[i];
        const char *tip = param_tipler[i];
        /* D-086: &Dizi<T> / &değişken Dizi<T> param. Çağıran `&a` ile dizi
         * değişkeninin SLOT adresini (KdlDizi**) geçer; bunu girişte BİR KEZ
         * deref edip alloca'ya KdlDizi* yazarız → sonrası normal heap dizi
         * (dizi_al/yaz/[] ek deref gerektirmez). Önceki durum: çift-pointer
         * descriptor gibi indekslenip çöp/PANIK. */
        const Dugum *ptip = p->veri.parametre.tip;
        int dizi_ref = (ptip && ptip->tip == DUGUM_TIP_REFERANS &&
                        ptip->veri.tip_referans.hedef_tip &&
                        ptip->veri.tip_referans.hedef_tip->tip == DUGUM_TIP_DIZI);
        int alloca_reg = yeni_reg(g);
        fprintf(g->out, "  %%%d = alloca %s\n", alloca_reg, tip);
        if (dizi_ref) {
            int deref = yeni_reg(g);
            fprintf(g->out, "  %%%d = load ptr, ptr %%", deref);
            param_ad_yaz(g->out, p->veri.parametre.ad,
                         p->veri.parametre.ad_uzunluk);
            fputs("\n", g->out);
            fprintf(g->out, "  store ptr %%%d, ptr %%%d\n", deref, alloca_reg);
        } else {
            fprintf(g->out, "  store %s %%", tip);
            param_ad_yaz(g->out, p->veri.parametre.ad,
                         p->veri.parametre.ad_uzunluk);
            fprintf(g->out, ", ptr %%%d\n", alloca_reg);
        }
        isim_ekle(g, p->veri.parametre.ad, p->veri.parametre.ad_uzunluk,
                  0, alloca_reg, tip);
        /* D-293: `işlev(...) -> T` tipli parametre (closure argüman) → T'nin IR'i */
        g->isimler->kapanis_donus_ir =
            kapanis_donus_ir_al(g, p->veri.parametre.tip);
        g->isimler->kapanis_imza =
            kapanis_imza_al(p->veri.parametre.tip);                 /* D-625 */
        /* D-294: `görev<T>` tipli parametre → T'nin IR'i (birleştir daraltması) */
        g->isimler->gorev_ic_ir =
            gorev_ic_ir_al(g, p->veri.parametre.tip);
        g->isimler->kanal_ic_ir =
            kanal_ic_ir_al(g, p->veri.parametre.tip);
        /* D-005: dtamN parametre -> isaretsiz isim */
        g->isimler->isaretsiz =
            ast_tip_isaretsiz_mi(p->veri.parametre.tip);
        /* [D-449] parametre KEMGU `metin` mi? Once dogrudan annotasyondan.
         * Degilse generic param (`hedef: T`) olabilir: tip dugumu "T" adli
         * TIP_BASIT'tir ve `metin` DEGILDIR — metin-lik AKTIF SUBSTITUSYONDAN
         * gelir. Instantiation `T=metin` ise generic govdedeki `x == hedef`
         * ICERIK karsilastirmali olmali; bu olmadan `icerir<metin>` isaretci
         * karsilastirir (`dizi.kem` aramalari tam bu yoldan geciyor). */
        g->isimler->metin_mi = ast_tip_metin_mi(p->veri.parametre.tip);
        if (!g->isimler->metin_mi && p->veri.parametre.tip &&
            p->veri.parametre.tip->tip == DUGUM_TIP_BASIT) {
            const char *pa = p->veri.parametre.tip->veri.tip_basit.ad;
            int pu = p->veri.parametre.tip->veri.tip_basit.ad_uzunluk;
            for (TipSubst *ss = g->substler; ss; ss = ss->sonraki) {
                if (ss->ad_uz == pu && memcmp(ss->ad, pa, (size_t)pu) == 0) {
                    g->isimler->metin_mi = ss->metin_mi;
                    break;
                }
            }
        }
        /* v1 bölge-container: *T parametre -> pointee kaydi */
        g->isimler->pointee_llvm_tip =
            pointee_ir_al(g, p->veri.parametre.tip);
        g->isimler->pointee_isaretsiz =
            pointee_isaretsiz_al(p->veri.parametre.tip);
        /* D-029 fix: &Yapi, *Yapi veya Yapi parametre -> yapi IR kaydi (field
         * erisiminde dogru yapi cozumu) */
        g->isimler->ref_yapi_ir =
            ref_yapi_ir_al(g, p->veri.parametre.tip);
        /* Liste<T> BUG-2: &Kullanici<X> param -> X IR kaydi (subst
         * aktifken X=T dogru cozulur -> ic generic-cagri zinciri) */
        g->isimler->generic_arg_ir =
            generic_arg_ir_al(g, p->veri.parametre.tip);
        /* [D-725] parametrenin BILDIRILEN tip dugumu (yerel `degisken` icin
         * D-465 zaten yaziyordu; parametrelerde YOKTU) -> `k: &Kare` alicisinda
         * metot "<Kare>.m" olarak cozulebilsin. */
        g->isimler->tip_ast = p->veri.parametre.tip;
        /* Adim 7: Eger parametre Dizi<T> ise heap dizi olarak isaretle
         * (caller'dan gelen ptr KdlDizi*). Eleman tipi de yakala. */
        if (p->veri.parametre.tip &&
            p->veri.parametre.tip->tip == DUGUM_TIP_DIZI) {
            const Dugum *elem_ast =
                p->veri.parametre.tip->veri.tip_dizi.eleman_tip;
            const char *et = ast_tip_to_ir(g, elem_ast);
            if (et) g->isimler->eleman_llvm_tip = et;
            g->isimler->eleman_tip_ast = elem_ast;  /* D-088: iç-içe m[i][j] */
            g->isimler->eleman_metin_mi = tip_metin_mi_subst(g, elem_ast); /* [D-449] */
            g->isimler->dinamik_dizi_mi = 1;
        }
        /* D-086: &Dizi<T> param girişte deref edildi → normal heap dizi gibi
         * işaretle (eleman tipi referans hedefinden). */
        if (dizi_ref) {
            const Dugum *iz = ptip->veri.tip_referans.hedef_tip;
            const Dugum *elem_ast = iz->veri.tip_dizi.eleman_tip;
            const char *et = ast_tip_to_ir(g, elem_ast);
            if (et) g->isimler->eleman_llvm_tip = et;
            g->isimler->eleman_tip_ast = elem_ast;  /* D-088: iç-içe m[i][j] */
            g->isimler->eleman_metin_mi = tip_metin_mi_subst(g, elem_ast); /* [D-449] */
            g->isimler->dinamik_dizi_mi = 1;
        }
        /* V2-F1: işlev(...)→R parametresi artık fat value { ptr, ptr } (tip
         * ast_tip_to_ir'den jenerik). Çağrı yerinde env==null runtime dispatch
         * → bare fn(args) / closure fn(env,args). Yakalamalı lambda'yı param'a
         * geçmek de çalışır (D-071 KAPSAM-DIŞI item kapandı). */
    }

    int term = 0;
    if (islev->veri.islev.govde) {
        term = blok_uret(g, islev->veri.islev.govde);
    }
    if (!term) {
        rho_yerel_serbest_emit(g);   /* F4.2b (d): örtük fn-sonu dönüşünden önce */
        if (strcmp(donus, "void") == 0) {
            fputs("  ret void\n", g->out);
        } else {
            /* [D-464] Tipe UYGUN sifir deger. `ret ptr 0` ve `ret double 0`
             * GECERSIZ IR'dir ("integer constant must have integer type").
             * Bu mantik D-304'te LIFTED LAMBDA yolunda ZATEN vardi (asagida,
             * `!term` dali) ama SIRADAN islev yoluna hic uygulanmamisti --
             * D-407 deseni: ayni soruyu iki yerde ayri yanitlayan kod ayrisir.
             * Tetikleyen sekil: govdesi KAPSAYICI bir `esles` olan ve `metin`
             * donen islev (dusus yolu ULASILAMAZ ama yine de yayilir). KEMGU'da
             * `sonuc`/`secimlik` uzerine kurulu kodda cok dogal bir sekildir;
             * hicbir korpus dosyasi icermedigi icin kacmisti. */
            const char *sifir = "0";
            if (strcmp(donus, "ptr") == 0) sifir = "null";
            else if (strcmp(donus, "float") == 0 || strcmp(donus, "double") == 0)
                sifir = "0.0";
            /* C008: sonuc/yapi gibi aggregate turlerde tamsayi 0 GECERSIZDIR. */
            else if (donus[0] == '{' || donus[0] == '%' ||
                     donus[0] == '[' || donus[0] == '<')
                sifir = "zeroinitializer";
            fprintf(g->out, "  ret %s %s\n", donus, sifir);
        }
    }
    fputs("}\n\n", g->out);

    /* [D-041] Govdeyi gercek cikti'ya alloca-hoist + renumber ile aktar. */
    if (govde_tmp) {
        g->out = gercek_out;
        hoist_renumber(govde_tmp, gercek_out, g->rho_yerel);   /* [D-827] ölü ρ_yerel düşer */
        fclose(govde_tmp);
    }

    /* F4.2b (a): escape malloc tablolarını serbest bırak (per-fn temizlik). */
    if (g->aktif_escape) {
        escape_serbest(g->aktif_escape);
        g->aktif_escape = NULL;
    }
    g->rho_yerel = NULL;   /* F4.2b: sonraki fn'e sızmasın */
    g->guvensiz_derinlik = ciplak_onceki_guvensiz;   /* D-254: çıplak güvensiz-grant geri al */
}

/* D-071 (Sınıf B lambda V2): lifted lambda — `define <ret> @lambda_N(ptr %env,
 * <params>)`. islev_uret deseni + (a) env ilk param, (b) capture'lar %env'den
 * load → lokal. DEFERRED çağrılır (çevre fn gövdesi emit edildikten sonra).
 * v1: ifade-form gövde, dönüş i32 (4 örnek). */
static void lambda_emit(LlvmGen *g, BekleyenLambda *bl) {
    /* [D-543] KANAL LISTESINI SIFIRLA — ÖLÇÜLDÜ VE ZORUNLU.
     * Lifted lambda gövdesindeki `ver` de `rho_yerel_serbest_emit`ten geçer;
     * liste ÇAĞIRAN işlevden (main) devralınırsa `isim_bul` lambda kapsamında
     * BAŞKA bir yuvayı bulur ve ÇÖP İŞARETÇİ serbest bırakılır.
     * Belirti: `drf_gorunurluk` -> SEGV in __asan free, adres 0x000100000004.
     * D-515'in uyardığı sınıfın ta kendisi; ASan avı olmadan SESSİZ kalırdı. */
    g->kanal_ad = NULL; g->kanal_uz = NULL; g->kanal_sayi = 0;
    const Dugum *d = bl->dugum;
    /* F4.2b: lambda bu fazda ρ_yerel ALMAZ (yönlendirme yok) → VER ret'leri
     * serbest emit etmesin (NULL). Kuşatan fn'in ρ_yerel'ini serbest etme. */
    g->rho_yerel = NULL;
    g->rho_tur = NULL; g->tur_derinlik = 0;   /* [D-775] kuşatan döngünün tur bölgesi lambda'ya sızmaz */
    g->tahliye_R = NULL; g->tahliye_ust = NULL; g->tahliye_gercek_yerel = NULL;   /* [D-834] */
    int np = d->veri.lambda.param_sayi;
    char envtip[512]; int eo = 0;
    eo += snprintf(envtip + eo, sizeof(envtip) - eo, "{ ");
    for (int i = 0; i < bl->capture_sayi; i++)
        eo += snprintf(envtip + eo, sizeof(envtip) - eo, "%s%s",
                       i ? ", " : "", bl->capture_irler[i]);
    snprintf(envtip + eo, sizeof(envtip) - eo, " }");

    /* D-293: dönüş tipi artık SABİT i32 DEĞİL — ifade-form gövdenin kendi DOĞAL
     * IR tipinden çıkarsanır. Eskiden `donus = "i32"` sabitti; `|| "selam"`
     * (işlev() -> metin) ve `|| 3.5` (işlev() -> kesirli64) tip kontrolünden
     * GEÇİP LLVM'de patlıyordu ("'%0' defined with type 'ptr' but expected
     * 'i32'"). Bu, görev/kanal'dan BAĞIMSIZ, düz lambda kullanımını kıran
     * gerçek bir bug'dı.
     *
     * `define` satırı dönüş tipini BİLMEDEN yazılamaz; gövdenin tipi ise ancak
     * emit edilince belli olur. Bu yüzden İKİ tampon: gövde önce `ic_tmp`'ye,
     * tip öğrenilince `define` satırı `govde_tmp`'ye, sonra gövde eklenir.
     * hoist_renumber zaten TÜM fonksiyon metnini tutarlı yeniden numaralandırır
     * (define satırında numaralı register yok — paramlar adlı: %rho/%env/%x),
     * dolayısıyla bu sıralama değişikliği güvenli. */
    const char *donus = "i32";
    g_donus_tip = donus;
    g->aktif_donus_dugum = NULL;

    FILE *gercek_out = g->out;
    FILE *govde_tmp = tmpfile();
    FILE *ic_tmp = tmpfile();
    /* tmpfile() başarısızsa: eski davranışa (sabit i32, tek tampon) düş —
     * çıkarsama kaybolur ama üretim bozulmaz. */
    if (!ic_tmp || !govde_tmp) {
        if (ic_tmp) fclose(ic_tmp);
        ic_tmp = NULL;
        if (govde_tmp) g->out = govde_tmp;
    } else {
        g->out = ic_tmp;
    }

    int has_env = bl->capture_sayi > 0;
    /* Param IR tipleri define satırında da, prologda da lazım → önce hesapla. */
    const char **ptip = NULL;
    if (np > 0) ptip = (const char **)arena_ayir(g->arena,
        sizeof(const char *) * (size_t)np);
    for (int i = 0; i < np; i++) {
        const Dugum *p = d->veri.lambda.parametreler[i];
        const char *t = ast_tip_to_ir(g, p->veri.parametre.tip);
        if (!t) t = "i32";
        ptip[i] = t;
    }
    /* ic_tmp yoksa (fallback) define satırını ŞİMDİ yaz — tip i32 kalır. */
    if (!ic_tmp) {
        fprintf(g->out, "define %s%s @%s(ptr %%rho",
                g_birim_kipi ? "internal " : "", donus, bl->mangled);   /* [D-820] */
        if (has_env) fputs(", ptr %env", g->out);
        for (int i = 0; i < np; i++) {
            const Dugum *p = d->veri.lambda.parametreler[i];
            fputs(", ", g->out);
            fprintf(g->out, "%s %%", ptip[i]);
            param_ad_yaz(g->out, p->veri.parametre.ad,
                         p->veri.parametre.ad_uzunluk);
        }
        fprintf(g->out, ")%s {\nentry:\n", fn_oznitelik_eki());   /* [D-704] */
    }

    g->reg = 0; g->label = 0; g->isimler = NULL;
    /* V2-F4.2a: lambda ρ'yu param olarak alır (dispatch geçirir) → gövde
     * tahsis/kullanıcı-fn-çağrısı geçirilen ρ_caller'ı kullanır. */
    g->rho_ref = "%rho";

    for (int i = 0; i < np; i++) {
        const Dugum *p = d->veri.lambda.parametreler[i];
        const char *t = ptip[i];
        int ar = yeni_reg(g);
        fprintf(g->out, "  %%%d = alloca %s\n", ar, t);
        fprintf(g->out, "  store %s %%", t);
        param_ad_yaz(g->out, p->veri.parametre.ad, p->veri.parametre.ad_uzunluk);
        fprintf(g->out, ", ptr %%%d\n", ar);
        isim_ekle(g, p->veri.parametre.ad, p->veri.parametre.ad_uzunluk, 0, ar, t);
        g->isimler->isaretsiz = ast_tip_isaretsiz_mi(p->veri.parametre.tip);
        g->isimler->metin_mi  = ast_tip_metin_mi(p->veri.parametre.tip);   /* [D-449] */
        /* [D-449] Generic param (`hedef: T`): tip dugumu "T" adli TIP_BASIT'tir,
         * `metin` degildir. Metin-lik AKTIF SUBSTITUSYONDAN gelir — instantiation
         * `T=metin` ise generic govdedeki `x == hedef` icerik karsilastirmali
         * olmali. Bu olmadan `icerir<metin>` isaretci karsilastirir (olculdu). */
        if (!g->isimler->metin_mi && p->veri.parametre.tip &&
            p->veri.parametre.tip->tip == DUGUM_TIP_BASIT) {
            const char *pa = p->veri.parametre.tip->veri.tip_basit.ad;
            int pu = p->veri.parametre.tip->veri.tip_basit.ad_uzunluk;
            for (TipSubst *ss = g->substler; ss; ss = ss->sonraki) {
                if (ss->ad_uz == pu && memcmp(ss->ad, pa, (size_t)pu) == 0) {
                    g->isimler->metin_mi = ss->metin_mi;
                    break;
                }
            }
        }
        /* V2-F1: lifted lambda'nın işlev-tipli paramı da fat value { ptr, ptr }
         * (ast_tip_to_ir jenerik) → çağrıda env==null runtime dispatch. */
    }
    for (int i = 0; i < bl->capture_sayi; i++) {
        const char *t = bl->capture_irler[i];
        int gp = yeni_reg(g);
        fprintf(g->out,
            "  %%%d = getelementptr %s, ptr %%env, i32 0, i32 %d\n", gp, envtip, i);
        int lv = yeni_reg(g);
        fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", lv, t, gp);
        int ar = yeni_reg(g);
        fprintf(g->out, "  %%%d = alloca %s\n", ar, t);
        fprintf(g->out, "  store %s %%%d, ptr %%%d\n", t, lv, ar);
        isim_ekle(g, bl->capture_adlar[i], bl->capture_uzlar[i], 1, ar, t);
        /* [D-881] G24: oluşturma anındaki kaydın tip yan kanallarını geri yükle (eleman tipi,
         * heap-lik, işaretsizlik, metin-lik, kapanış/görev/kanal iç tipleri). Ad, kategori,
         * yazmaç ve IR tipi YENİ yuvanınkidir; zincir bağı korunur. */
        if (bl->capture_isim && bl->capture_isim[i]) {
            LlvmIsim *y = g->isimler;
            LlvmIsim k = *bl->capture_isim[i];
            k.ad = y->ad; k.ad_uz = y->ad_uz; k.kategori = y->kategori;
            k.reg_no = y->reg_no; k.llvm_tip = y->llvm_tip; k.sonraki = y->sonraki;
            *y = k;
        }
    }

    const Dugum *govde = d->veri.lambda.govde;
    int term = 0;
    if (govde && govde->tip == DUGUM_BLOK) {
        /* Blok-form gövde: son-`ver` çıkarsaması gövde ön-taramasını gerektirir
         * (döngüsel: `ver` emit'i g_donus_tip ister). D-304: bağlamdan gelen
         * BİLDİRİLEN dönüş IR'ı (işlev()->T annotasyonu, bl->beklenen_donus_ir)
         * varsa onu kullan → blok içindeki `ver` doğru tiple ret eder ve define
         * imzası eşleşir. Yoksa i32 kalır (eski davranış; annotasyonsuz blok-form
         * hâlâ çıkarsayamaz — o gerçek gövde ön-taraması ister). */
        if (bl->beklenen_donus_ir && *bl->beklenen_donus_ir) {
            donus = bl->beklenen_donus_ir;
            g_donus_tip = donus;
        }
        term = blok_uret(g, govde);
    } else if (govde) {
        /* İfade-form: beklenen tip VERME (NULL) → gövdenin DOĞAL IR tipi.
         * Eskiden burada `donus`("i32") beklenen olarak geçilip int_donustur
         * ile i32'ye zorlanıyordu; ptr/double gövdelerde bu, define'ın i32
         * imzasıyla çelişen bir değer üretiyordu (LLVM reddi). */
        IfadeSonuc r = ifade_uret(g, govde, NULL);
        if (ic_tmp && r.tip && *r.tip) donus = r.tip;   /* çıkarsanan dönüş */
        g_donus_tip = donus;
        int rr = int_donustur(g, r.reg, r.tip, donus);  /* eş tipte no-op */
        fprintf(g->out, "  ret %s %%%d\n", donus, rr);
        term = 1;
    }
    if (!term) {
        /* Terminatörsüz (blok-form ver'siz düşer). D-304: donus artık ptr/float
         * de olabilir (bildirilen tip) → tipe uygun sıfır-değer emit et
         * (`ret ptr 0` / `ret double 0` GEÇERSİZ olurdu). */
        const char *sifir = "0";
        if (strcmp(donus, "ptr") == 0) sifir = "null";
        else if (strcmp(donus, "float") == 0 || strcmp(donus, "double") == 0)
            sifir = "0.0";
        fprintf(g->out, "  ret %s %s\n", donus, sifir);
    }

    if (ic_tmp) {
        /* Tip artık BİLİNİYOR → define satırını yaz, sonra gövdeyi ekle. */
        g->out = govde_tmp;
        fprintf(g->out, "define %s%s @%s(ptr %%rho",
                g_birim_kipi ? "internal " : "", donus, bl->mangled);   /* [D-820] */
        if (has_env) fputs(", ptr %env", g->out);
        for (int i = 0; i < np; i++) {
            const Dugum *p = d->veri.lambda.parametreler[i];
            fputs(", ", g->out);
            fprintf(g->out, "%s %%", ptip[i]);
            param_ad_yaz(g->out, p->veri.parametre.ad,
                         p->veri.parametre.ad_uzunluk);
        }
        fprintf(g->out, ")%s {\nentry:\n", fn_oznitelik_eki());   /* [D-704] */
        dosya_kopyala(ic_tmp, govde_tmp);
        fclose(ic_tmp);
    }
    fputs("}\n\n", g->out);

    if (govde_tmp) {
        g->out = gercek_out;
        hoist_renumber(govde_tmp, gercek_out, NULL);
        fclose(govde_tmp);
    }
}

/* === Public API === */

/* ========================================================================
 * [D-829] E4k-A1b — TAHLİYE YÜRÜYÜCÜ ÜRETİMİ (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md §9.5, §10.3).
 * Yalnız `--tahliye-uret` ile; varsayılan çıktı DEĞİŞMEZ. İç yürüyüşü olan her tip T için bir
 * DEĞER yürüyücüsü `kdl.tasi.<anahtar(T)>(t, yer)` üretilir (yer = bir T değerinin adresi):
 *   - yapı K      → `y.K`: alan alan (durağan özyineleme; dinamik derinlik runtime iş listesinde)
 *   - Dizi<V> yuva → `d.<anahtar(V)>`: kdl_tahliye_dizi(t, yer, <V yürüyücüsü>)
 *   - [D-831] payloadlı çeşit → `c.Ad`: etikete (varyant sırası) göre YALNIZ etkin varyantın yükü
 *   - [D-831] seçimlik<T> → `o(<anahtar(T)>)`: etiket 0 (`değer`) ise yük
 *   - [D-831] sonuç<T,H>  → `r(<T>,<H>)`: etiket 0 (`tamam`) → T, 1 (`hata`) → H
 *   - metin → runtime kdl_tahliye_metin
 * Yerleşim C kod üretimiyle aynıdır (ölçüldü): seçimlik {i8, T}, sonuç {i8, T, H}, çeşit
 * {iDISC, tüm varyantların yükleri art arda} (cesit_varyant_alan_ofset). Skaler (ve `boş`) iç
 * yürüyüş istemez; iç yürüyüşsüz tip yürüyücü ALMAZ.
 * DESTEKSİZ: generic (mono) yapı/çeşit ve işlev/görev/kanal/yetki/tekkez/referans/ham işaretçi
 * içeren yapı — yürüyücüsü üretilmez, IR'a `; [D-829] tahliye: ... desteklenmiyor` notu düşer. */
enum { TS_DESTEKSIZ = -1, TS_SKALER = 0, TS_METIN = 1, TS_DIZI = 2, TS_YAPI = 3,
       TS_CESIT = 4, TS_SECIMLIK = 5, TS_SONUC = 6 };

static int tahliye_sinif(LlvmGen *g, const Dugum *td, YapiKayit **yko) {
    *yko = NULL;
    if (!td) return TS_DESTEKSIZ;
    if (td->tip == DUGUM_TIP_SABITSURE) return tahliye_sinif(g, td->veri.tip_sabitsure.ic_tip, yko);
    if (td->tip == DUGUM_TIP_DIZI) return TS_DIZI;
    if (td->tip == DUGUM_TIP_SECIMLIK) return TS_SECIMLIK;
    if (td->tip == DUGUM_TIP_SONUC) return TS_SONUC;
    const char *a = NULL;
    int u = 0, argli = 0;
    if (td->tip == DUGUM_TIP_BASIT) {
        a = td->veri.tip_basit.ad;
        u = td->veri.tip_basit.ad_uzunluk;
    } else if (td->tip == DUGUM_TIP_KULLANICI && td->veri.tip_kullanici.yol) {
        const Dugum *y = td->veri.tip_kullanici.yol;
        if (y->tip == DUGUM_TANIMLAYICI) {
            a = y->veri.tanimlayici.metin;
            u = y->veri.tanimlayici.uzunluk;
        } else if (y->tip == DUGUM_YOL) {
            a = y->veri.yol.sag_ad;
            u = y->veri.yol.sag_ad_uzunluk;
        }
        argli = td->veri.tip_kullanici.tip_arg_sayi > 0;
    }
    if (!a) return TS_DESTEKSIZ;
    if (!argli) {
        #define ESLES(s) (u == (int)(sizeof(s) - 1) && memcmp(a, s, sizeof(s) - 1) == 0)
        if (ESLES("tam8") || ESLES("tam16") || ESLES("tam32") || ESLES("tam64") ||
            ESLES("dtam8") || ESLES("dtam16") || ESLES("dtam32") || ESLES("dtam64") ||
            ESLES("kesirli32") || ESLES("kesirli64") || ESLES("karakter") ||
            ESLES("mant" "\xc4\xb1" "ksal") || ESLES("bo" "\xc5\x9f") || ESLES("bos"))
            return TS_SKALER;
        if (ESLES("metin")) return TS_METIN;
        #undef ESLES
    }
    YapiKayit *yk = yapi_bul(g, a, u);
    if (!yk || !yk->ast) return TS_DESTEKSIZ;
    if (yk->ast->tip == DUGUM_CESIT) {
        if (argli || yk->ast->veri.cesit.tip_param_sayi > 0) return TS_DESTEKSIZ;
        if (!cesit_payload_var(yk->ast)) return TS_SKALER;
        *yko = yk;
        return TS_CESIT;
    }
    if (yk->ast->tip != DUGUM_YAPI || argli || yk->ast->veri.yapi.tip_param_sayi > 0)
        return TS_DESTEKSIZ;
    *yko = yk;
    return TS_YAPI;
}

static int tahliye_yapi_sira(LlvmGen *g, const YapiKayit *yk) {
    int i = 0;
    for (YapiKayit *y = g->yapilar; y; y = y->sonraki, i++)
        if (y == yk) return i;
    return -1;
}

/* Bir yapının alanları / payloadlı çeşidin tüm yükleri: (tip, GEP indeksi, varyant | -1). */
typedef struct { const Dugum *td; int idx; int varyant; } TahliyeUye;

static int tahliye_uyeler(const Dugum *ast, TahliyeUye *u, int kap) {
    int n = 0;
    if (ast->tip == DUGUM_YAPI) {
        for (int a = 0; a < ast->veri.yapi.alan_sayi && n < kap; a++, n++) {
            u[n].td = ast->veri.yapi.alanlar[a]->veri.alan.tip;
            u[n].idx = a;
            u[n].varyant = -1;
        }
    } else if (ast->tip == DUGUM_CESIT) {
        for (int vi = 0; vi < ast->veri.cesit.varyant_sayi; vi++) {
            int pn = cesit_varyant_payload_n(ast, vi), of = cesit_varyant_alan_ofset(ast, vi);
            for (int j = 0; j < pn && n < kap; j++, n++) {
                u[n].td = ast->veri.cesit.varyant_payload_tipleri[vi][j];
                u[n].idx = of + j;
                u[n].varyant = vi;
            }
        }
    }
    return n;
}
#define TAHLIYE_UYE_KAP 512

static int tahliye_tip_destekli(LlvmGen *g, const Dugum *td, const int *destek, int derinlik) {
    YapiKayit *yk;
    if (derinlik > 64) return 0;
    switch (tahliye_sinif(g, td, &yk)) {
        case TS_SKALER: case TS_METIN: return 1;
        case TS_DIZI: return tahliye_tip_destekli(g, td->veri.tip_dizi.eleman_tip, destek, derinlik + 1);
        case TS_SECIMLIK: return tahliye_tip_destekli(g, td->veri.tip_secimlik.ic_tip, destek, derinlik + 1);
        case TS_SONUC: return tahliye_tip_destekli(g, td->veri.tip_sonuc.deger_tip, destek, derinlik + 1) &&
                              tahliye_tip_destekli(g, td->veri.tip_sonuc.hata_tip, destek, derinlik + 1);
        case TS_YAPI: case TS_CESIT: return destek[tahliye_yapi_sira(g, yk)];
        default: return 0;
    }
}

static int tahliye_tip_ic(LlvmGen *g, const Dugum *td, const int *ic) {
    YapiKayit *yk;
    switch (tahliye_sinif(g, td, &yk)) {
        case TS_METIN: case TS_DIZI: return 1;
        case TS_SECIMLIK: return tahliye_tip_ic(g, td->veri.tip_secimlik.ic_tip, ic);
        case TS_SONUC: return tahliye_tip_ic(g, td->veri.tip_sonuc.deger_tip, ic) ||
                              tahliye_tip_ic(g, td->veri.tip_sonuc.hata_tip, ic);
        case TS_YAPI: case TS_CESIT: return ic[tahliye_yapi_sira(g, yk)];
        default: return 0;
    }
}

/* Anahtar: metin "m", yapı "y.<ad>", çeşit "c.<ad>", Dizi<V> "d." + anahtar(V), seçimlik<T>
 * "o(" anahtar(T) ")", sonuç<T,H> "r(" anahtar(T) "," anahtar(H) ")", iç yürüyüşsüz "s". Önekler ad
 * uzaylarını ayırır (`dizi` modülündeki `K` = "dizi.K" hiçbir anahtarla çakışmaz). */
static void tahliye_anahtar(LlvmGen *g, const Dugum *td, const int *ic, char *buf, size_t n) {
    YapiKayit *yk;
    int s = tahliye_sinif(g, td, &yk);
    char a1[256], a2[256];
    if (s == TS_METIN) { snprintf(buf, n, "m"); return; }
    if ((s == TS_YAPI || s == TS_CESIT) && ic[tahliye_yapi_sira(g, yk)]) {
        snprintf(buf, n, "%s.%.*s", s == TS_YAPI ? "y" : "c", yk->ad_uz, yk->ad);
        return;
    }
    if (s == TS_DIZI) {
        tahliye_anahtar(g, td->veri.tip_dizi.eleman_tip, ic, a1, sizeof(a1));
        snprintf(buf, n, "d.%s", a1);
        return;
    }
    if (s == TS_SECIMLIK && tahliye_tip_ic(g, td, ic)) {
        tahliye_anahtar(g, td->veri.tip_secimlik.ic_tip, ic, a1, sizeof(a1));
        snprintf(buf, n, "o(%s)", a1);
        return;
    }
    if (s == TS_SONUC && tahliye_tip_ic(g, td, ic)) {
        tahliye_anahtar(g, td->veri.tip_sonuc.deger_tip, ic, a1, sizeof(a1));
        tahliye_anahtar(g, td->veri.tip_sonuc.hata_tip, ic, a2, sizeof(a2));
        snprintf(buf, n, "r(%s,%s)", a1, a2);
        return;
    }
    snprintf(buf, n, "s");
}

typedef struct TahliyeDiziKayit {
    char anahtar[256];
    const Dugum *tip;           /* yürüyücüsü üretilecek tip (Dizi / seçimlik / sonuç) */
    int yayildi;
    struct TahliyeDiziKayit *sonraki;
} TahliyeDiziKayit;

/* td tipindeki bir DEĞERİN yürüyücüsünü (IR işlev değeri) yazar; iç yürüyüş yoksa `null`.
 * Dizi / seçimlik / sonuç için kdl.tasi.<anahtar> kaydı (yoksa) eklenir; yapı ve çeşit
 * yürüyücüleri YapiKayit döngüsünde üretilir. */
static void tahliye_yuruyucu_yaz(LlvmGen *g, FILE *out, const Dugum *td, const int *ic,
                                 TahliyeDiziKayit **kayitlar) {
    YapiKayit *yk;
    int s = tahliye_sinif(g, td, &yk);
    if (!tahliye_tip_ic(g, td, ic)) { fputs("null", out); return; }
    if (s == TS_METIN) { fputs("@kdl_tahliye_metin", out); return; }
    char an[256];
    tahliye_anahtar(g, td, ic, an, sizeof(an));
    if (s == TS_DIZI || s == TS_SECIMLIK || s == TS_SONUC) {
        TahliyeDiziKayit *k = *kayitlar;
        while (k && strcmp(k->anahtar, an) != 0) k = k->sonraki;
        if (!k) {
            k = (TahliyeDiziKayit *)arena_ayir_sifir(g->arena, sizeof(TahliyeDiziKayit));
            if (!k) { fputs("null", out); return; }
            snprintf(k->anahtar, sizeof(k->anahtar), "%s", an);
            k->tip = td;
            k->sonraki = *kayitlar;
            *kayitlar = k;
        }
    }
    fprintf(out, "@\"kdl.tasi.%s\"", an);
}

/* `%p` adresindeki td değerini yürüyen çağrı (iç yürüyüş yoksa hiçbir şey). Dizi alanı doğrudan
 * kdl_tahliye_dizi ile (eleman yürüyücüsüyle) çağrılır — ayrı bir yuva yürüyücüsü gerekmez. */
static void tahliye_uye_cagri_t(LlvmGen *g, FILE *out, const Dugum *td, const char *t, const char *p,
                                const int *ic, TahliyeDiziKayit **kayitlar) {
    YapiKayit *yk;
    if (!tahliye_tip_ic(g, td, ic)) return;
    if (tahliye_sinif(g, td, &yk) == TS_DIZI) {
        fprintf(out, "  call void @kdl_tahliye_dizi(ptr %s, ptr %s, ptr ", t, p);
        tahliye_yuruyucu_yaz(g, out, td->veri.tip_dizi.eleman_tip, ic, kayitlar);
        fputs(")\n", out);
        return;
    }
    fputs("  call void ", out);
    tahliye_yuruyucu_yaz(g, out, td, ic, kayitlar);
    fprintf(out, "(ptr %s, ptr %s)\n", t, p);
}
static void tahliye_uye_cagri(LlvmGen *g, FILE *out, const Dugum *td, const char *p, const int *ic,
                              TahliyeDiziKayit **kayitlar) {
    tahliye_uye_cagri_t(g, out, td, "%t", p, ic, kayitlar);
}

/* [D-834] İki sabit nokta (destek + iç yürüyüş) yapı kaydı tamamlanınca BİR KEZ hesaplanır ve
 * önbelleğe alınır: döngü kökleri işlev üretimi sırasında (modül sonundan ÖNCE) sınıflandırılır. */
static void tahliye_hazirla(LlvmGen *g) {
    if (g->tahliye_hazir) return;
    g->tahliye_hazir = 1;
    int n = 0;
    for (YapiKayit *y = g->yapilar; y; y = y->sonraki) n++;
    int *destek = (int *)arena_ayir_sifir(g->arena, sizeof(int) * (size_t)(n ? n : 1));
    int *ic = (int *)arena_ayir_sifir(g->arena, sizeof(int) * (size_t)(n ? n : 1));
    TahliyeUye *uye = (TahliyeUye *)arena_ayir_sifir(g->arena, sizeof(TahliyeUye) * TAHLIYE_UYE_KAP);
    g->tahliye_destek = destek; g->tahliye_ic = ic;
    if (!destek || !ic || !uye) return;
    int i = 0;
    for (YapiKayit *y = g->yapilar; y; y = y->sonraki, i++) {
        const Dugum *ast = y->ast;
        destek[i] = ast && ((ast->tip == DUGUM_YAPI && ast->veri.yapi.tip_param_sayi == 0) ||
                            (ast->tip == DUGUM_CESIT && ast->veri.cesit.tip_param_sayi == 0 &&
                             cesit_payload_var(ast)));
    }
    /* Sabit nokta 1 — destek: desteksiz üyesi olan yapı/çeşit desteksiz (iç içe yayılır). */
    for (int degisti = 1; degisti; ) {
        degisti = 0;
        i = 0;
        for (YapiKayit *y = g->yapilar; y; y = y->sonraki, i++) {
            if (!destek[i]) continue;
            int un = tahliye_uyeler(y->ast, uye, TAHLIYE_UYE_KAP);
            for (int a = 0; a < un; a++) {
                if (!tahliye_tip_destekli(g, uye[a].td, destek, 0)) { destek[i] = 0; degisti = 1; break; }
            }
        }
    }
    /* Sabit nokta 2 — iç yürüyüş: metin/Dizi üyesi ya da iç yürüyüşlü bileşik üye. */
    for (int degisti = 1; degisti; ) {
        degisti = 0;
        i = 0;
        for (YapiKayit *y = g->yapilar; y; y = y->sonraki, i++) {
            if (!destek[i] || ic[i]) continue;
            int un = tahliye_uyeler(y->ast, uye, TAHLIYE_UYE_KAP);
            for (int a = 0; a < un; a++) {
                if (tahliye_tip_ic(g, uye[a].td, ic)) { ic[i] = 1; degisti = 1; break; }
            }
        }
    }
}

/* [D-834] Döngü kökleri: döngüye girişte kapsamdaki her parametre/yerel yuvası. Tip AST'den;
 * annotasyonsuz yerelde bağlama bilgisinden kurulur (dinamik dizi → Dizi<eleman>, `%Yapı` → yapı,
 * metin bayrağı → metin). Skaler IR tipi atlanır. Tipi bilinmeyen işaretçi taşıyıcı, kapanış,
 * yetki, ham işaretçi (*T — gizli kanal, A3) ya da desteksiz tip → -1 (döngüde tahliye KAPALI,
 * sebep IR'a not). `&T`/`&değişken T` dolaylıdır: değer yuvanın gösterdiği yerde. */
static const Dugum *tahliye_sentetik_basit(LlvmGen *g, const char *ad, int uz) {
    Dugum *d = (Dugum *)arena_ayir_sifir(g->arena, sizeof(Dugum));
    if (!d) return NULL;
    d->tip = DUGUM_TIP_BASIT;
    d->veri.tip_basit.ad = ad;
    d->veri.tip_basit.ad_uzunluk = uz;
    return d;
}
static int tahliye_kok_topla(LlvmGen *g, TahliyeKok *k, int kap, char *sebep, size_t sebep_n) {
    tahliye_hazirla(g);
    int n = 0;
    for (LlvmIsim *i = g->isimler; i; i = i->sonraki) {
        if (i->kategori != 0 && i->kategori != 1) continue;
        const Dugum *td = i->tip_ast;
        int dolayli = 0;
        if (td && td->tip == DUGUM_TIP_REFERANS) {
            td = td->veri.tip_referans.hedef_tip;
            /* [D-835] `&Dizi<T>` parametresi girişte BİR KEZ çözülür (D-086): yuva doğrudan dizi
             * BAŞLIĞINI tutar → dolaylı DEĞİL (yuva kendisi bir Dizi yuvasıdır). Dolaylı sayılınca
             * başlık "yuva adresi" diye okunuyordu (ölçüldü: ASan, çöp boyutlu tahsis). */
            dolayli = !(td && td->tip == DUGUM_TIP_DIZI);
        }
        if (!td) {
            const char *lt = i->llvm_tip ? i->llvm_tip : "";
            if (i->dinamik_dizi_mi && i->eleman_tip_ast) td = dizi_tip_sar(g, i->eleman_tip_ast);
            else if (i->metin_mi) td = tahliye_sentetik_basit(g, "metin", 5);
            else if (lt[0] == '%' && strcmp(lt, "%kdl_yetki") != 0) {
                YapiKayit *yk = yapi_bul_ir(g, lt);
                if (yk) td = tahliye_sentetik_basit(g, yk->ad, yk->ad_uz);
            } else if (lt[0] == 'i' || strcmp(lt, "float") == 0 || strcmp(lt, "double") == 0 ||
                       lt[0] == '<') {
                continue;   /* skaler / vektör: referans taşımaz */
            }
            if (!td) {
                snprintf(sebep, sebep_n, "%.*s: tipi bilinmeyen deger (%s)", i->ad_uz, i->ad, lt);
                return -1;
            }
        }
        YapiKayit *yk;
        if (tahliye_sinif(g, td, &yk) == TS_DESTEKSIZ ||
            !tahliye_tip_destekli(g, td, g->tahliye_destek, 0)) {
            snprintf(sebep, sebep_n, "%.*s: desteksiz tip", i->ad_uz, i->ad);
            return -1;
        }
        if (!tahliye_tip_ic(g, td, g->tahliye_ic)) continue;
        if (n >= kap) { snprintf(sebep, sebep_n, "kok sayisi > %d", kap); return -1; }
        k[n].reg = i->reg_no; k[n].dolayli = dolayli; k[n].td = td;
        n++;
    }
    return n;
}
static void tahliye_kok_yuru(LlvmGen *g, const char *t, const TahliyeKok *k) {
    char p[24];
    if (k->dolayli) {
        int r = yeni_reg(g);
        fprintf(g->out, "  %%%d = load ptr, ptr %%%d\n", r, k->reg);
        snprintf(p, sizeof(p), "%%%d", r);
    } else {
        snprintf(p, sizeof(p), "%%%d", k->reg);
    }
    tahliye_uye_cagri_t(g, g->out, k->td, t, p, g->tahliye_ic, &g->tahliye_kayitlar);
}

/* [D-839] E4k-A3b — GİZLİ KANAL SAYIMI (tasarım §9.4-1). Tahliye döngüsünün ÇAĞRI AĞACINDA (döngü
 * gövdesinden ulaşılan kullanıcı işlevleri) bölge referansı taşıyan bir değerin BİTLERİNİ başka tipe
 * çeviren `olarak` dönüşümlerini sayar: `x olarak tamN|*U` ya da `(&x) olarak *U` (U ≠ x'in tipi; aynı
 * tipe dönüşüm serbest — §10.2-4), x'in tipi metin / Dizi / iç yürüyüşlü bileşik. Sınıf: sonuç doğrudan
 * çağrı argümanıysa GEÇİCİ (güvenli noktada ölü), aksi hâlde (değişken/alan/`ver`) SAKLANAN — izleyicinin
 * göremediği bir R işaretçisi olabilir. Yalnız ÖLÇÜM: IR'a not düşer, davranış değişmez (politika A3c). */
typedef struct { const Dugum **ziyaret; int n, kap; int gecici, saklanan, islev, ham_yazim; } TahliyeKanal;

static int tahliye_tipbilgi_ref(LlvmGen *g, const TipBilgisi *t, int derinlik) {
    if (!t || derinlik > 32) return 0;
    switch (t->kategori) {
        case TIP_METIN: case TIP_DIZI: return 1;
        case TIP_SECIMLIK: return tahliye_tipbilgi_ref(g, t->veri.secimlik.ic, derinlik + 1);
        case TIP_SONUC: return tahliye_tipbilgi_ref(g, t->veri.sonuc.deger, derinlik + 1) ||
                               tahliye_tipbilgi_ref(g, t->veri.sonuc.hata, derinlik + 1);
        case TIP_YAPI: {
            const Dugum *td = tahliye_sentetik_basit(g, t->veri.yapi.ad, t->veri.yapi.ad_uzunluk);
            YapiKayit *yk;
            int s = tahliye_sinif(g, td, &yk);
            if (s == TS_DESTEKSIZ) return 1;   /* bilinmeyen/generic: muhafazakâr — taşıyor say */
            return tahliye_tip_ic(g, td, g->tahliye_ic);
        }
        default: return 0;
    }
}

static int tahliye_ayni_tip(LlvmGen *g, const TipBilgisi *t, const Dugum *hedef) {
    if (!t || !hedef) return 0;
    if (t->kategori == TIP_DIZI) return hedef->tip == DUGUM_TIP_DIZI;
    if (t->kategori == TIP_METIN)
        return hedef->tip == DUGUM_TIP_BASIT && hedef->veri.tip_basit.ad_uzunluk == 5 &&
               memcmp(hedef->veri.tip_basit.ad, "metin", 5) == 0;
    if (t->kategori == TIP_YAPI) {
        YapiKayit *yk;
        if (tahliye_sinif(g, hedef, &yk) != TS_YAPI || !yk) return 0;
        return yk->ad_uz == t->veri.yapi.ad_uzunluk && memcmp(yk->ad, t->veri.yapi.ad, (size_t)yk->ad_uz) == 0;
    }
    return 0;
}

static void tahliye_kanal_yuru(LlvmGen *g, TahliyeKanal *k, const Dugum *d, int arg_mi, int derinlik);
static void tahliye_kanal_islev(LlvmGen *g, TahliyeKanal *k, const Dugum *hedef) {
    if (!hedef || hedef->tip != DUGUM_TANIMLAYICI) return;
    IslevKayit *ik = cagri_hedef_kaydi(g, hedef);
    if (!ik || !ik->ast || ik->ast->tip != DUGUM_ISLEV || !ik->ast->veri.islev.govde) return;
    for (int i = 0; i < k->n; i++) if (k->ziyaret[i] == ik->ast) return;
    if (k->n == k->kap) {
        int yk = k->kap ? k->kap * 2 : 64;
        const Dugum **yz = (const Dugum **)arena_ayir_sifir(g->arena, sizeof(Dugum *) * (size_t)yk);
        if (!yz) return;
        if (k->n) memcpy(yz, k->ziyaret, sizeof(Dugum *) * (size_t)k->n);
        k->ziyaret = yz; k->kap = yk;
    }
    k->ziyaret[k->n++] = ik->ast;
    k->islev++;
    tahliye_kanal_yuru(g, k, ik->ast->veri.islev.govde, 0, 0);
}

static void tahliye_kanal_yuru(LlvmGen *g, TahliyeKanal *k, const Dugum *d, int arg_mi, int derinlik) {
    if (!d || derinlik > 512) return;
    int dr = derinlik + 1;
    switch (d->tip) {
        case DUGUM_BLOK:
            for (int i = 0; i < d->veri.blok.sayi; i++) tahliye_kanal_yuru(g, k, d->veri.blok.deyimler[i], 0, dr);
            return;
        case DUGUM_DEGISKEN: tahliye_kanal_yuru(g, k, d->veri.degisken.deger, 0, dr); return;
        case DUGUM_ATAMA: {
            tahliye_kanal_yuru(g, k, d->veri.atama.hedef, 0, dr);
            tahliye_kanal_yuru(g, k, d->veri.atama.deger, 0, dr);
            /* [D-839] §9.4-2: bölge referansı taşıyan değerin HAM İŞARETÇİ üzerinden yazımı (`*p = v`,
             * `p.alan = v` / `p.a.b = v` — p: *T). Hedef yığında olabilir (D-781: o zaman güvenli); sayım
             * hedefi ayırt etmez, üst sınırdır. */
            const Dugum *h = d->veri.atama.hedef, *v = d->veri.atama.deger;
            int ham = 0;
            if (h && h->tip == DUGUM_TEKLI && h->veri.tekli.op == OP_DEREFERANS) ham = 1;
            while (h && h->tip == DUGUM_ERISIM) h = h->veri.erisim.nesne;
            if (h && h->tip == DUGUM_TANIMLAYICI && h->cozum_sembol && h->cozum_sembol->tip &&
                h->cozum_sembol->tip->kategori == TIP_POINTER) ham = 1;
            if (ham && v && v->tip == DUGUM_TANIMLAYICI && v->cozum_sembol &&
                tahliye_tipbilgi_ref(g, v->cozum_sembol->tip, 0)) {
                k->ham_yazim++;
                fprintf(g->out, "  ; [D-839] tahliye: ham isaretci yazimi %d:%d %.*s\n", d->satir, d->sutun,
                        v->veri.tanimlayici.uzunluk, v->veri.tanimlayici.metin);
            }
            return;
        }
        case DUGUM_IFADE_DEYIMI: tahliye_kanal_yuru(g, k, d->veri.ifade_deyimi.ifade, 1, dr); return;
        case DUGUM_VER: tahliye_kanal_yuru(g, k, d->veri.ver.deger, 0, dr); return;
        case DUGUM_EGER:
            tahliye_kanal_yuru(g, k, d->veri.eger.kosul, 1, dr);
            tahliye_kanal_yuru(g, k, d->veri.eger.gozdoldur, 0, dr);
            tahliye_kanal_yuru(g, k, d->veri.eger.yan, 0, dr);
            return;
        case DUGUM_IKEN:
            tahliye_kanal_yuru(g, k, d->veri.iken.kosul, 1, dr);
            tahliye_kanal_yuru(g, k, d->veri.iken.govde, 0, dr);
            return;
        case DUGUM_ICIN:
            tahliye_kanal_yuru(g, k, d->veri.icin.koleksiyon, 1, dr);
            tahliye_kanal_yuru(g, k, d->veri.icin.govde, 0, dr);
            return;
        case DUGUM_GUVENSIZ: tahliye_kanal_yuru(g, k, d->veri.guvensiz.blok, 0, dr); return;
        case DUGUM_ESLES:
            tahliye_kanal_yuru(g, k, d->veri.esles.deger, 1, dr);
            for (int i = 0; i < d->veri.esles.kol_sayi; i++) {
                const Dugum *kol = d->veri.esles.kollar[i];
                if (kol && kol->tip == DUGUM_ESLES_KOLU) tahliye_kanal_yuru(g, k, kol->veri.esles_kolu.govde, 0, dr);
            }
            return;
        case DUGUM_CAGRI:
            tahliye_kanal_yuru(g, k, d->veri.cagri.hedef, 1, dr);
            for (int i = 0; i < d->veri.cagri.sayi; i++) tahliye_kanal_yuru(g, k, d->veri.cagri.argumanlar[i], 1, dr);
            tahliye_kanal_islev(g, k, d->veri.cagri.hedef);
            return;
        case DUGUM_IKILI:
            tahliye_kanal_yuru(g, k, d->veri.ikili.sol, 1, dr);
            tahliye_kanal_yuru(g, k, d->veri.ikili.sag, 1, dr);
            return;
        case DUGUM_TEKLI: tahliye_kanal_yuru(g, k, d->veri.tekli.operand, arg_mi, dr); return;
        case DUGUM_ERISIM: tahliye_kanal_yuru(g, k, d->veri.erisim.nesne, arg_mi, dr); return;
        case DUGUM_INDEKS:
            tahliye_kanal_yuru(g, k, d->veri.indeks.nesne, arg_mi, dr);
            tahliye_kanal_yuru(g, k, d->veri.indeks.indeks, 1, dr);
            return;
        case DUGUM_YAPI_OLUSTUR:
            for (int i = 0; i < d->veri.yapi_olustur.alan_sayi; i++) {
                const Dugum *aa = d->veri.yapi_olustur.alanlar[i];
                if (aa && aa->tip == DUGUM_ALAN_ATAMA) tahliye_kanal_yuru(g, k, aa->veri.alan_atama.deger, 0, dr);
            }
            return;
        case DUGUM_DIZI_OLUSTUR:
            for (int i = 0; i < d->veri.dizi_olustur.sayi; i++)
                tahliye_kanal_yuru(g, k, d->veri.dizi_olustur.elemanlar[i], 0, dr);
            return;
        case DUGUM_TIP_DONUSTUR: {
            const Dugum *kay = d->veri.tip_donustur.kaynak, *hedef = d->veri.tip_donustur.hedef_tip;
            tahliye_kanal_yuru(g, k, kay, 1, dr);
            int adres = 0;
            const Dugum *x = kay;
            if (x && x->tip == DUGUM_TEKLI && (x->veri.tekli.op == OP_REF || x->veri.tekli.op == OP_REF_DEGISKEN)) {
                adres = 1; x = x->veri.tekli.operand;
            }
            if (!x || x->tip != DUGUM_TANIMLAYICI || !x->cozum_sembol || !hedef) return;
            const TipBilgisi *t = x->cozum_sembol->tip;
            if (!tahliye_tipbilgi_ref(g, t, 0)) return;
            int hedef_pointer = hedef->tip == DUGUM_TIP_POINTER;
            YapiKayit *yk;
            int hedef_skaler = tahliye_sinif(g, hedef, &yk) == TS_SKALER;
            int aday = 0;
            if (adres && hedef_pointer && !tahliye_ayni_tip(g, t, hedef->veri.tip_pointer.hedef_tip)) aday = 1;
            if (adres && hedef_skaler) aday = 1;
            if (!adres && (hedef_pointer || hedef_skaler)) aday = 1;
            if (!aday) return;
            if (arg_mi) k->gecici++; else k->saklanan++;
            fprintf(g->out, "  ; [D-839] tahliye: gizli kanal adayi (%s) %d:%d %.*s\n",
                    arg_mi ? "gecici" : "saklanan", d->satir, d->sutun,
                    x->veri.tanimlayici.uzunluk, x->veri.tanimlayici.metin);
            return;
        }
        default: return;
    }
}

static void tahliye_kanal_say(LlvmGen *g, const Dugum *govde) {
    TahliyeKanal k;
    memset(&k, 0, sizeof(k));
    tahliye_kanal_yuru(g, &k, govde, 0, 0);
    fprintf(g->out, "  ; [D-839] tahliye: cagri agaci %d islev, gizli kanal adayi: %d saklanan, %d gecici, "
            "%d ham isaretci yazimi\n", k.islev, k.saklanan, k.gecici, k.ham_yazim);
}

/* [D-840] E4k-A3c: `*p = v` ham yazımında v bölge referansı taşıyorsa (tanımlayıcı; tip bağlamadan)
 * değer geçici yuvaya yazılır, `kdl_tahliye_yukselt` yuvayı yürüyerek R nesnelerini KÜRESELE kopyalar (hedef
 * yığındaysa runtime atlar), sonra değer yuvadan yeniden yüklenir. Tipi kurulamayan değer → IR notu (V1). */
static int tahliye_yukselt_emit(LlvmGen *g, const Dugum *deger, IfadeSonuc *v, int hedef_reg) {
    if (!deger || deger->tip != DUGUM_TANIMLAYICI) return 0;
    LlvmIsim *vi = isim_bul(g, deger->veri.tanimlayici.metin, deger->veri.tanimlayici.uzunluk);
    if (!vi) return 0;
    tahliye_hazirla(g);
    const Dugum *td = vi->tip_ast;
    if (td && td->tip == DUGUM_TIP_REFERANS) return 0;
    if (!td) {
        const char *lt = vi->llvm_tip ? vi->llvm_tip : "";
        if (vi->dinamik_dizi_mi && vi->eleman_tip_ast) td = dizi_tip_sar(g, vi->eleman_tip_ast);
        else if (vi->metin_mi) td = tahliye_sentetik_basit(g, "metin", 5);
        else if (lt[0] == '%') {
            YapiKayit *yk = yapi_bul_ir(g, lt);
            if (yk) td = tahliye_sentetik_basit(g, yk->ad, yk->ad_uz);
        }
    }
    YapiKayit *yk;
    if (!td || tahliye_sinif(g, td, &yk) == TS_DESTEKSIZ) {
        if (v->tip && (strcmp(v->tip, "ptr") == 0 || v->tip[0] == '%' || v->tip[0] == '{'))
            fprintf(g->out, "  ; [D-840] tahliye: ham yazim yukseltmesi atlandi (%.*s: tip bilinmiyor)\n",
                    vi->ad_uz, vi->ad);
        return 0;
    }
    if (!tahliye_tip_ic(g, td, g->tahliye_ic)) return 0;
    int slot = yeni_reg(g), sp = yeni_reg(g);
    fprintf(g->out, "  %%%d = alloca %s\n  store %s %%%d, ptr %%%d\n", slot, v->tip, v->tip, v->reg, slot);
    /* [D-841] A4a-1: runtime dolaylı çağrı yapmaz — başla / yürüyücü + kdl.tasi.isle / bitir burada */
    int t = yeni_reg(g), z = yeni_reg(g), L_yap = yeni_label(g), L_son = yeni_label(g);
    fprintf(g->out, "  %%%d = call ptr @llvm.stacksave.p0()\n", sp);
    fprintf(g->out, "  %%%d = call ptr @kdl_tahliye_yukselt_basla(ptr %%%d, ptr %%%d)\n", t, hedef_reg, sp);
    fprintf(g->out, "  %%%d = icmp eq ptr %%%d, null\n  br i1 %%%d, label %%bb%d, label %%bb%d\nbb%d:\n",
            z, t, z, L_son, L_yap, L_yap);
    fputs("  call void ", g->out);
    tahliye_yuruyucu_yaz(g, g->out, td, g->tahliye_ic, &g->tahliye_kayitlar);
    fprintf(g->out, "(ptr %%%d, ptr %%%d)\n  call void @\"kdl.tasi.isle\"(ptr %%%d)\n", t, slot, t);
    fprintf(g->out, "  call void @kdl_tahliye_yukselt_bitir(ptr %%%d)\n  br label %%bb%d\nbb%d:\n", t, L_son, L_son);
    int yeni = yeni_reg(g);
    fprintf(g->out, "  %%%d = load %s, ptr %%%d\n", yeni, v->tip, slot);
    v->reg = yeni;
    return 1;
}

static void tahliye_yuruyuculeri_emit(LlvmGen *g, FILE *out) {
    tahliye_hazirla(g);
    int *destek = g->tahliye_destek, *ic = g->tahliye_ic;
    TahliyeUye *uye = (TahliyeUye *)arena_ayir_sifir(g->arena, sizeof(TahliyeUye) * TAHLIYE_UYE_KAP);
    if (!destek || !ic || !uye) return;
    int i = 0;
    fputs("\n; [D-829] E4k-A1b tahliye yuruyuculeri (--tahliye-uret)\n", out);
    fputs("declare void @kdl_tahliye_metin(ptr, ptr)\n", out);
    fputs("declare void @kdl_tahliye_dizi(ptr, ptr, ptr)\n", out);
    /* [D-841] E4k-A4a-1: iş listesini boşaltan döngü ÜRETİLİR (runtime'da dolaylı çağrı yok — çekirdek .kem
     * runtime'ı ham işlev işaretçisinden çağıramaz). Eleman adresi / bitiş runtime'dan (KdlDizi düzeni orada). */
    fputs("declare i32 @kdl_tahliye_is_al(ptr, ptr, ptr)\ndeclare ptr @kdl_tahliye_dizi_eleman(ptr, i32)\n", out);
    /* [D-862] üretilen tahliye işlevleri de `noredzone` taşır (D-704 değişmezi; baremetal_diff (6) ölçtü) */
    fprintf(out, "define internal void @\"kdl.tasi.isle\"(ptr %%t)%s {\n", fn_oznitelik_eki());
    fputs("giris:\n  %fs = alloca ptr\n  %ns = alloca ptr\n"
          "  br label %al\nal:\n  %ok = call i32 @kdl_tahliye_is_al(ptr %t, ptr %fs, ptr %ns)\n"
          "  %bos = icmp eq i32 %ok, 0\n  br i1 %bos, label %son, label %is\nis:\n  %f = load ptr, ptr %fs\n"
          "  %d = load ptr, ptr %ns\n  br label %el\nel:\n  %i = phi i32 [ 0, %is ], [ %i2, %cagir ]\n"
          "  %e = call ptr @kdl_tahliye_dizi_eleman(ptr %d, i32 %i)\n  %z = icmp eq ptr %e, null\n"
          "  br i1 %z, label %al, label %cagir\ncagir:\n  call void %f(ptr %t, ptr %e)\n  %i2 = add i32 %i, 1\n"
          "  br label %el\nson:\n  ret void\n}\n", out);
    TahliyeDiziKayit *kayitlar = g->tahliye_kayitlar;   /* [D-834] döngü köklerinin istedikleri */
    char p[64];
    i = 0;
    for (YapiKayit *y = g->yapilar; y; y = y->sonraki, i++) {
        const Dugum *ast = y->ast;
        int cesit_mi = ast && ast->tip == DUGUM_CESIT;
        if (!ast || (ast->tip != DUGUM_YAPI && !cesit_mi)) continue;
        if (cesit_mi && !cesit_payload_var(ast)) continue;     /* payloadsız çeşit = skaler */
        if (!destek[i]) {
            int gen = cesit_mi ? ast->veri.cesit.tip_param_sayi > 0 : ast->veri.yapi.tip_param_sayi > 0;
            fprintf(out, "; [D-829] tahliye: %.*s desteklenmiyor%s\n", y->ad_uz, y->ad,
                    gen ? " (generic)" : "");
            continue;
        }
        if (!ic[i]) continue;
        const char *tir = yapi_ad_ir(g, y->ad, y->ad_uz);
        fprintf(out, "define void @\"kdl.tasi.%s.", cesit_mi ? "c" : "y");
        fwrite(y->ad, 1, (size_t)y->ad_uz, out);
        fprintf(out, "\"(ptr %%t, ptr %%yer)%s {\ngiris:\n", fn_oznitelik_eki());   /* [D-862] */
        int un = tahliye_uyeler(ast, uye, TAHLIYE_UYE_KAP);
        if (!cesit_mi) {
            for (int a = 0; a < un; a++) {
                if (!tahliye_tip_ic(g, uye[a].td, ic)) continue;
                fprintf(out, "  %%a%d = getelementptr %s, ptr %%yer, i32 0, i32 %d\n", a, tir, uye[a].idx);
                snprintf(p, sizeof(p), "%%a%d", a);
                tahliye_uye_cagri(g, out, uye[a].td, p, ic, &kayitlar);
            }
            fputs("  ret void\n}\n", out);
            continue;
        }
        /* [D-831] çeşit: etiket = varyant sırası; yalnız iç yürüyüşlü yükü olan varyantlar dallanır. */
        const char *disc = cesit_disc_ir(ast);
        fprintf(out, "  %%e = load %s, ptr %%yer\n  switch %s %%e, label %%son [", disc, disc);
        for (int vi = 0; vi < ast->veri.cesit.varyant_sayi; vi++) {
            for (int a = 0; a < un; a++) {
                if (uye[a].varyant == vi && tahliye_tip_ic(g, uye[a].td, ic)) {
                    fprintf(out, " %s %d, label %%v%d", disc, vi, vi);
                    break;
                }
            }
        }
        fputs(" ]\n", out);
        for (int vi = 0; vi < ast->veri.cesit.varyant_sayi; vi++) {
            int var = 0;
            for (int a = 0; a < un; a++) {
                if (uye[a].varyant != vi || !tahliye_tip_ic(g, uye[a].td, ic)) continue;
                if (!var) { fprintf(out, "v%d:\n", vi); var = 1; }
                fprintf(out, "  %%a%d = getelementptr %s, ptr %%yer, i32 0, i32 %d\n", a, tir, uye[a].idx);
                snprintf(p, sizeof(p), "%%a%d", a);
                tahliye_uye_cagri(g, out, uye[a].td, p, ic, &kayitlar);
            }
            if (var) fputs("  br label %son\n", out);
        }
        fputs("son:\n  ret void\n}\n", out);
    }
    /* Dizi / seçimlik / sonuç yürüyücüleri — yayarken yenileri (başa) eklenebilir → işlenene dek. */
    for (int degisti = 1; degisti; ) {
        degisti = 0;
        for (TahliyeDiziKayit *k = kayitlar; k; k = k->sonraki) {
            if (k->yayildi) continue;
            k->yayildi = 1;
            degisti = 1;
            YapiKayit *yk;
            int s = tahliye_sinif(g, k->tip, &yk);
            fprintf(out, "define void @\"kdl.tasi.%s\"(ptr %%t, ptr %%yer)%s {\ngiris:\n", k->anahtar, fn_oznitelik_eki());   /* [D-862] */
            if (s == TS_DIZI) {
                fputs("  call void @kdl_tahliye_dizi(ptr %t, ptr %yer, ptr ", out);
                tahliye_yuruyucu_yaz(g, out, k->tip->veri.tip_dizi.eleman_tip, ic, &kayitlar);
                fputs(")\n  ret void\n}\n", out);
                continue;
            }
            /* [D-831] seçimlik {i8, T}: 0 = değer · sonuç {i8, T, H}: 0 = tamam (T), 1 = hata (H). */
            const char *tir = ast_tip_to_ir(g, k->tip);
            const Dugum *yuk[2] = { NULL, NULL };
            if (s == TS_SECIMLIK) yuk[0] = k->tip->veri.tip_secimlik.ic_tip;
            else { yuk[0] = k->tip->veri.tip_sonuc.deger_tip; yuk[1] = k->tip->veri.tip_sonuc.hata_tip; }
            fputs("  %e = load i8, ptr %yer\n  switch i8 %e, label %son [", out);
            for (int e = 0; e < 2; e++)
                if (yuk[e] && tahliye_tip_ic(g, yuk[e], ic)) fprintf(out, " i8 %d, label %%e%d", e, e);
            fputs(" ]\n", out);
            for (int e = 0; e < 2; e++) {
                if (!yuk[e] || !tahliye_tip_ic(g, yuk[e], ic)) continue;
                fprintf(out, "e%d:\n  %%p%d = getelementptr %s, ptr %%yer, i32 0, i32 %d\n", e, e, tir, e + 1);
                snprintf(p, sizeof(p), "%%p%d", e);
                tahliye_uye_cagri(g, out, yuk[e], p, ic, &kayitlar);
                fputs("  br label %son\n", out);
            }
            fputs("son:\n  ret void\n}\n", out);
        }
    }
}

int llvm_ir_uret(const Dugum *program, FILE *out) {
    if (!out) return 0;
    fputs("; KEMGU LLVM IR (text uretici, ADIM 18 v2 — yapi/metin/multi-int)\n",
          out);
    fputs("; `clang -x ir - -o cikti.exe` ile derlenebilir.\n", out);
    /* C5/D-269: triple çalışma-zamanı hedeften (varsayılan makro; --mimari ile aarch64) */
    fprintf(out, "target triple = \"%s\"\n\n", llvm_hedef_triple());
    /* Capability Spec V1 — yetki<R> 16-byte struct (CP.6.1)
     * Layout: { i64 id, i16 kaynak_tipi, i16 izin, i8 iptal, [3 x i8] rezerv } */
    fputs("%kdl_yetki = type { i64, i16, i16, i8, [3 x i8] }\n\n", out);
    /* Built-in extern (libc) bildirimleri */
    fputs("declare i32 @puts(ptr)\n", out);
    fputs("declare ptr @malloc(i64)\n", out);
    fputs("declare void @free(ptr)\n", out);
    fputs("declare ptr @memcpy(ptr, ptr, i64)\n", out);

    /* Madde A: Metin runtime primitifleri (kdl_metin_*) */
    fputs("declare i32 @kdl_metin_uzunluk(ptr)\n", out);
    fputs("declare i8 @kdl_metin_bayt(ptr, i32)\n", out);
    fputs("declare i1 @kdl_metin_esit(ptr, ptr)\n", out);
    fputs("declare ptr @kdl_metin_birlestir(ptr, ptr)\n", out);
    fputs("declare ptr @kdl_metin_kes(ptr, i32, i32)\n", out);
    fputs("declare ptr @kdl_metin_baytlari(ptr)\n", out);              /* [H0] */
    fputs("declare ptr @kdl_metin_baytlardan(ptr, i32, i32)\n", out);  /* [H0] */
    fputs("declare ptr @kdl_metin_kucuk(ptr)\n", out);
    fputs("declare ptr @kdl_metin_buyuk(ptr)\n", out);
    fputs("declare i1 @kdl_metin_icerir(ptr, ptr)\n", out);
    fputs("declare i1 @kdl_metin_baslar(ptr, ptr)\n", out);
    fputs("declare i1 @kdl_metin_biter(ptr, ptr)\n", out);
    fputs("declare ptr @kdl_metin_kirp(ptr)\n", out);
    fputs("declare ptr @kdl_metin_yer_degistir(ptr, ptr, ptr)\n", out);
    fputs("declare ptr @kdl_metin_kucuk_tr(ptr)\n", out);
    fputs("declare ptr @kdl_metin_buyuk_tr(ptr)\n", out);
    fputs("declare ptr @kdl_metin_kucuk_ascii(ptr)\n", out);
    fputs("declare ptr @kdl_metin_buyuk_ascii(ptr)\n", out);

    /* Madde G: Dosya syscall primitifleri (kdl_dosya_*) */
    fputs("declare ptr @kdl_dosya_ac(ptr, ptr)\n", out);
    fputs("declare ptr @kdl_dosya_oku(ptr)\n", out);
    fputs("declare i32 @kdl_dosya_yaz(ptr, ptr)\n", out);
    fputs("declare void @kdl_dosya_kapat(ptr)\n", out);
    fputs("declare i1 @kdl_dosya_var_mi(ptr)\n", out);
    fputs("declare i1 @kdl_dosya_gecerli(ptr)\n", out);   /* [D-449] */
    fputs("declare ptr @kdl_dosya_gecersiz()\n", out);   /* [D-449] */
    fputs("declare ptr @kdl_kilit_olustur()\n", out);    /* [D-455] */
    fputs("declare void @kdl_kilit_al(ptr)\n", out);     /* [D-455] */
    fputs("declare void @kdl_kilit_birak(ptr)\n", out);  /* [D-455] */
    fputs("declare void @kdl_kilit_yok(ptr)\n", out);    /* [D-455] */
    fputs("declare ptr @kdl_tam_metin(i64)\n", out);        /* [D-459] */
    fputs("declare i64 @kdl_metin_tam(ptr)\n", out);        /* [D-459] */
    fputs("declare i1 @kdl_metin_tam_gecerli(ptr)\n", out); /* [D-459] */
    fputs("declare i64 @kdl_os_rastgele()\n", out);   /* [D-713] */
    fputs("declare double @kdl_metin_kesirli(ptr)\n", out);      /* [D-460] */
    fputs("declare i1 @kdl_metin_kesirli_gecerli(ptr)\n", out);  /* [D-460] */
    fputs("declare ptr @kdl_kod_metin(i32)\n", out);        /* [D-458] */
    fputs("declare i1 @kdl_kod_gecerli(i32)\n", out);       /* [D-458] */
    fputs("declare ptr @kdl_kesirli_metin(double)\n", out); /* [D-457] */
    fputs("declare ptr @kdl_semafor_olustur(i32)\n", out);  /* [D-456] */
    fputs("declare void @kdl_semafor_al(ptr)\n", out);      /* [D-456] */
    fputs("declare void @kdl_semafor_birak(ptr)\n", out);   /* [D-456] */
    fputs("declare void @kdl_semafor_yok(ptr)\n", out);     /* [D-456] */
    fputs("declare ptr @kdl_bariyer_olustur(i32)\n", out);  /* [D-456] */
    fputs("declare void @kdl_bariyer_bekle(ptr)\n", out);   /* [D-456] */
    fputs("declare void @kdl_bariyer_yok(ptr)\n", out);     /* [D-456] */
    fputs("declare ptr @kdl_soket_baglan(ptr, i32)\n", out);  /* [D-466] */
    fputs("declare i32 @kdl_soket_gonder(ptr, ptr)\n", out);  /* [D-466] */
    fputs("declare ptr @kdl_soket_al(ptr, i32)\n", out);      /* [D-466] */
    if (g_tahliye_bolge) {   /* [D-834] döngü bölgesi + tahliye */
        fputs("declare i64 @kdl_bolge_kullanim(ptr)\ndeclare void @kdl_bolge_ekle(ptr, ptr)\n"
              "declare i64 @kdl_tahliye_esik_ilk()\ndeclare i64 @kdl_tahliye_esik_sonra(ptr)\n"
              "declare ptr @kdl_tahliye_basla(ptr, ptr)\n"
              "declare void @kdl_tahliye_bitir(ptr)\ndeclare void @kdl_tahliye_etkinlestir()\n"
              "declare void @kdl_tahliye_dongu_gir(ptr, ptr)\ndeclare ptr @kdl_tahliye_aktif_al()\n"
              "declare ptr @kdl_tahliye_ust_al()\ndeclare ptr @kdl_tahliye_yukselt_basla(ptr, ptr)\n"
              "declare void @kdl_tahliye_yukselt_bitir(ptr)\n"
              "declare ptr @llvm.frameaddress.p0(i32)\ndeclare ptr @llvm.stacksave.p0()\n", out);
    }
    if (g_tahliye_bolge) {   /* [D-833] bölgeli metin varyantları */
        for (size_t i = 0; i < sizeof(TAHLIYE_METIN_R) / sizeof(TAHLIYE_METIN_R[0]); i++)
            fprintf(out, "declare ptr @%s_r(ptr, %s)\n", TAHLIYE_METIN_R[i][0], TAHLIYE_METIN_R[i][1]);
    }
    fputs("declare i32 @kdl_soket_kapat(ptr)\n", out);        /* [D-466] */
    fputs("declare i1 @kdl_soket_gecerli(ptr)\n", out);       /* [D-466] */
    fputs("declare i32 @kdl_soket_zaman_asimi(ptr, i32)\n", out); /* [D-470] */
    fputs("declare i1 @kdl_soket_zaman_asti()\n", out);           /* [D-470] */
    /* ============================================================
     * [D-475] LLVM INTRINSIC BILDIRIMLERI — EKSIKTILER.
     *
     * ⚠ ONCEKI YORUM YANLISTI: "Modern LLVM intrinsic; declare gerekmez
     * (built-in)" yaziyordu. OLCUM CURUTTU -- WSL'de Clang 15 ile:
     *     error: use of undefined value '@llvm.x86.sse2.lfence'
     *     error: use of undefined value '@llvm.vector.reduce.add.v4i32'
     * Clang 22 (Windows) bunlari HOSGORUYORDU; Clang 15 gormuyor. Yani
     * urettigimiz IR KENDI KENDINE YETERLI DEGILDI ve bu yalnizca yeni
     * araç zincirinin hosgorusuyle gizlenmisti.
     *
     * Kullanilmayan `declare` LLVM'de ZARARSIZDIR -> desteklenen matris
     * bir kerede yayilir. Alternatif (kullanilanlari toplayip sonda yazmak)
     * akis yapisini degistirirdi; kazanci yok.
     * ============================================================ */
    /* ⚠ YALNIZ x86 HEDEFINDE: bunu KOSULSUZ yaydigimda ARM64 ciktisina bir
     * x86 intrinsic'i SIZDI ve `ct_bariyer` kapisi ANINDA yakaladi (13/13 ->
     * 6/13, "ARM64 bariyer sayisi x86'dan FARKLI: x86=N+1 arm64=N" -- fazladan
     * 1 tam bu declare satiriydi). Kapinin D-468'deki var olus gerekcesi
     * buydu; kendi hatami kendi kapim buldu. */
    /* ⚠⚠ ETIKET "arm64", "aarch64" DEGIL (`ana.c`:
     * `llvm_hedef_ayarla("arm64", "aarch64-unknown-none-elf")` -- ilki ETIKET,
     * ikincisi TRIPLE). Ilk yazimda "aarch64" ile karsilastirdim: kosul HIC
     * TUTMADI ve declare ARM64 ciktisina SIZMAYA DEVAM ETTI.
     * ⚠ BU TUZAK D-468'DE ZATEN KAYITLIYDI ve ayni oturumda IKINCI KEZ isirdi
     * -- yazili olmasi uygulamaya yetmiyor. Kapi yine yakaladi. */
    /* [D-947] x86 bariyeri artık satır içi asm (intrinsic declare'i gereksiz). */
    {
        static const char *ie[] = { "i8", "i16", "i32", "i64" };
        static const char *fe[] = { "float", "double" };
        static const char *fm[] = { "f32", "f64" };
        static const int   nw[] = { 2, 4, 8, 16 };
        size_t a, b;
        for (a = 0; a < sizeof(nw) / sizeof(nw[0]); a++) {
            for (b = 0; b < sizeof(ie) / sizeof(ie[0]); b++) {
                fprintf(out,
                    "declare %s @llvm.vector.reduce.add.v%d%s(<%d x %s>)\n",
                    ie[b], nw[a], ie[b], nw[a], ie[b]);
            }
            for (b = 0; b < sizeof(fe) / sizeof(fe[0]); b++) {
                fprintf(out,
                    "declare %s @llvm.vector.reduce.fadd.v%d%s(%s, <%d x %s>)\n",
                    fe[b], nw[a], fm[b], fe[b], nw[a], fe[b]);
            }
        }
    }
    fputs("declare i32 @kdl_dosya_sil(ptr)\n", out);
    fputs("declare i32 @kdl_dosya_yeniden_adlandir(ptr, ptr)\n", out);
    fputs("declare i64 @kdl_dosya_boyut(ptr)\n", out);
    /* [D-804] D5g: bayt G/C + dizin. */
    fputs("declare i32 @kdl_dosya_bayt_oku(ptr)\n", out);
    fputs("declare i32 @kdl_dosya_bayt_yaz(ptr, i32)\n", out);
    fputs("declare i32 @kdl_dosya_dizin_olustur(ptr)\n", out);
    fputs("declare i32 @kdl_dosya_dizin_sil(ptr)\n", out);
    fputs("declare i1 @kdl_dosya_dizin_var_mi(ptr)\n", out);
    fputs("declare ptr @kdl_dosya_dizin_listele(ptr)\n", out);

    /* V2-F4.2a: region-passing — main/lambda ρ-seed bu global bölgeyi kullanır. */
    fputs("declare ptr @kdl_global_bolge_al()\n", out);
    fputs("declare ptr @kdl_bolge_olustur()\n", out);       /* F4.2b: ρ_yerel aç */
    fputs("declare void @kdl_bolge_serbest(ptr)\n", out);   /* F4.2b: ρ_yerel serbest */
    fputs("declare void @kdl_kanal_serbest(ptr)\n", out);   /* [D-543] */
    /* [D-494] F4.4: `bölge_al` artık kanıtlıysa bölgeden tahsis eder.
     * Bildirim ŞART — yoksa LINK-RED (D-475: üretilen IR KENDİ KENDİNE
     * YETMELİ; orada da eksik declare'ler aynı biçimde yakalanmıştı). */
    fputs("declare ptr @kdl_bolge_ayir(ptr, i64)\n", out);
    /* Katman 2 (Concurrency / DRF V1): görev_başlat / görev_birleştir hedefleri.
     * basla_kapanis(fn, fn, env): fn BİLEREK iki kez — C tarafında iki farklı
     * tipli fn-ptr parametresi (bare/kapanış), cast-siz dispatch için. */
    /* D-309: 4. param = rho_serbest (codegen confinement kanıtı). declare ve
     * call AYNI commit'te değişir — D-295 dersi: LLVM declare/call imza
     * uyuşmazlığını SESSİZCE kabul eder, "LLVM reddeder" bir savunma değildir. */
    fputs("declare ptr @kdl_gorev_basla_kapanis(ptr, ptr, ptr, i32)\n", out);
    /* D-294: i64 taşıma (işaretçi T'ler için); çağrı yerinde T'ye daraltılır. */
    fputs("declare i64 @kdl_gorev_birlestir(ptr)\n", out);
    /* Karar 1 (D-30x): görev_başlat başarısızlığında sonuç'un hata(metin)
     * payload'u. Sabit, preamble'da bir kez emit edilir (metin ön-geçişinden
     * BAĞIMSIZ) — "gorev baslatilamadi" = 19 bayt + \00 = 20. */
    fputs("@.gorev_hata_str = private constant [20 x i8] "
          "c\"gorev baslatilamadi\\00\"\n", out);
    /* R-KANAL hedefleri. Bu imza host (kdl_runtime.c) ve bare-metal
     * (kdl_kanal.c) sürümlerinde AYNI — tek çağrı iki backend'e de bağlanır. */
    fputs("declare ptr @kdl_kanal_olustur(i32)\n", out);
    /* D-295: kanal da i64 taşır (görev ile simetrik) — `kanal<tam64>` /
     * `kanal<metin>` sessizce kırpılmasın. */
    fputs("declare void @kdl_kanal_gonder(ptr, i64)\n", out);
    fputs("declare i64 @kdl_kanal_al(ptr)\n", out);
    /* Madde B: Dinamik dizi (KdlDizi*) — V2-F4.2a: allokasyon helper'ları ρ ilk param */
    fputs("declare ptr @kdl_dizi_olustur(ptr, i32)\n", out);
    fputs("declare void @kdl_dizi_ekle_tam(ptr, ptr, i32)\n", out);
    fputs("declare void @kdl_dizi_ekle_tam64(ptr, ptr, i64)\n", out);
    fputs("declare void @kdl_dizi_ekle_ptr(ptr, ptr, ptr)\n", out);
    fputs("declare i32 @kdl_dizi_al_tam(ptr, i32)\n", out);
    fputs("declare i64 @kdl_dizi_al_tam64(ptr, i32)\n", out);
    fputs("declare ptr @kdl_dizi_al_ptr(ptr, i32)\n", out);
    fputs("declare void @kdl_dizi_yaz_tam(ptr, i32, i32)\n", out);
    fputs("declare void @kdl_dizi_yaz_tam64(ptr, i32, i64)\n", out);
    fputs("declare void @kdl_dizi_yaz_ptr(ptr, i32, ptr)\n", out);
    /* D-087: by-value yapı (struct) elemanlı dizi — memcpy tabanlı */
    fputs("declare void @kdl_dizi_ekle_yapi(ptr, ptr, ptr)\n", out);  /* V2-F4.2a: ρ */
    fputs("declare void @kdl_dizi_al_yapi(ptr, i32, ptr)\n", out);
    fputs("declare void @kdl_dizi_yaz_yapi(ptr, i32, ptr)\n", out);
    fputs("declare i32 @kdl_dizi_boyut(ptr)\n", out);
    /* Adim 6: capacity API */
    fputs("declare i32 @kdl_dizi_kapasite(ptr)\n", out);
    fputs("declare void @kdl_dizi_kapasite_ayarla(ptr, ptr, i32)\n", out);  /* V2-F4.2a: ρ */
    /* D-069 Kategori 2: sabit stack dizi sınır-ihlali panic (OOB → temiz durma) */
    fputs("declare void @kdl_panik(ptr)\n", out);
    fputs("@.str.dizi_sinir_panik = private constant "
          "[26 x i8] c\"dizi sinir ihlali (stack)\\00\"\n", out);
    /* [D-502] Sifira bolme paniği — dizi sinir ihlali ile AYNI mekanizma
     * (kdl_panik noreturn). "Cokmezlik" degismezi: `a / 0` SIGFPE ile sureci
     * OLDURMEK yerine TEMIZ DURUR. Olculdu (D-501): korumasiz `sdiv` alti
     * seklin altisinda da exit 136 / SIGFPE veriyordu, tani YOK. */
    /* [D-513] Kaydirma miktari panigi — sifira bolme ile AYNI mekanizma.
     * Olculdu: miktar >= bit genisliginde LLVM POISON ve sonuc OPTIMIZASYON
     * SEVIYESINE BAGLI (-O0 exit=0, -O2 exit=1 — ayni program, ayni IR). */
    /* [D-546] Vektor lane indeksi panigi — kaydirma (D-513) ve dizi siniri
     * (D-069) ile AYNI mekanizma. Olculdu: `vektor_eleman(v, 99)` --check'ten
     * TEMIZ geciyor ve `extractelement` aralik disi indekste POISON uretiyor
     * -> sonuc OPTIMIZASYON SEVIYESINE BAGLI (-O0 exit=224, -O2 exit=1;
     * AYNI PROGRAM, AYNI IR). Yeni tani kodu YOK, tip degisikligi YOK. */
    fputs("@.str.vektor_panik = private constant "
          "[29 x i8] c\"vektor lane indeksi gecersiz\\00\"\n", out);
    fputs("@.str.kaydirma_panik = private constant "
          "[26 x i8] c\"kaydirma miktari gecersiz\\00\"\n", out);
    fputs("@.str.sifir_bolme_panik = private constant "
          "[13 x i8] c\"sifira bolme\\00\"\n", out);

    /* Adim 1: CLI args + OTP */
    fputs("declare i32 @kdl_arg_sayi()\n", out);
    fputs("declare ptr @kdl_arg_al(i32)\n", out);
    fputs("declare i32 @kdl_otp_anahtar_uret(ptr, i32)\n", out);
    fputs("declare i32 @kdl_otp_xor_uygula(ptr, ptr, ptr)\n", out);

    /* src-bugfix: KDL I/O genisletme (yazdir_tam, yaz_tam vs.) */
    fputs("declare void @kdl_yazdir_tam(i32)\n", out);
    fputs("declare void @kdl_yazdir_tam64(i64)\n", out);
    fputs("declare void @kdl_yazdir_satir()\n", out);
    fputs("declare void @kdl_yaz_tam(i32)\n", out);
    fputs("declare void @kdl_yaz_bayt(i32)\n", out);
    fputs("declare ptr @kdl_ondalik_bicimle(ptr)\n", out);
    fputs("declare void @kdl_yaz_tam64(i64)\n", out);
    /* Track B: yazdir_metin -> kdl_yazdir_metin (bare-metal/host ortak) */
    fputs("declare void @kdl_yazdir_metin(ptr)\n", out);
    fputs("declare void @kdl_yazdir_hata(ptr)\n", out);   /* [D-450] */
    fputs("declare void @kdl_yazdir_isaretsiz_tam(i32)\n", out);
    fputs("declare void @kdl_yazdir_isaretsiz_tam64(i64)\n", out);
    fputs("declare void @kdl_yazdir_onaltilik(i64)\n", out);
    fputs("declare void @kdl_yaz_onaltilik(i64)\n", out);
    fputs("declare void @kdl_yazdir_karakter(i32)\n", out);
    fputs("declare void @kdl_yaz_karakter(i32)\n", out);
    fputs("declare i32 @kdl_oku_karakter()\n", out);

    /* Capability Spec V1 — yetki<R> runtime intrinsics (kdl_yetki_*) */
    /* D-268 OUT-PTR ABI: olustur/delege dönüşü AÇIK out-pointer (düz `ptr` ilk arg,
     * aarch64 x0). sret DEĞİL — çünkü %kdl_yetki 16B (≤ AAPCS64/SysV eşiği) ve clang
     * bare-metal'de register-return ediyor; eski sret çağrısı o provider'la uyuşmuyordu
     * (yetki değeri kullanılmadığı için maskeliydi). Out-ptr, saf-.kem sağlayıcının
     * (`çıplak fn(out: *KdlYetki,...)`) emit ettiği imzayla BİREBİR eşleşir (Yasa-4). */
    fputs("declare void @kdl_yetki_olustur(ptr, i16, i16)\n", out);
    fputs("declare void @kdl_yetki_delege(ptr, ptr, i16)\n", out);
    fputs("declare void @kdl_yetki_geri_al(ptr)\n", out);
    fputs("declare i32 @kdl_yetki_kontrol(ptr, i16)\n", out);
    fputs("declare i32 @kdl_yetki_kontrol_tipi(ptr, i16, i16)\n", out);
    fputs("declare i64 @kdl_yetki_id(ptr)\n", out);
    fputs("declare i16 @kdl_yetki_tipi(ptr)\n", out);
    fputs("declare i16 @kdl_yetki_izin(ptr)\n", out);
    fputs("declare i8 @kdl_yetki_iptal_mi(ptr)\n\n", out);

    /* MMIO Foundation — 32-bit register erisimi (kdl_mmio_*).
     * Host: mock tampon; bare-metal (-DKEMGU_BARE_METAL): volatile load/store. */
    fputs("declare i16 @kdl_mmio_oku16(i64)\n", out);
    fputs("declare void @kdl_mmio_yaz16(i64, i16)\n", out);
    fputs("declare i32 @kdl_mmio_oku32(i64)\n", out);
    fputs("declare void @kdl_mmio_yaz32(i64, i32)\n", out);
    fputs("declare i64 @kdl_mmio_oku64(i64)\n", out);
    fputs("declare void @kdl_mmio_yaz64(i64, i64)\n\n", out);

    if (!program || program->tip != DUGUM_PROGRAM) {
        fputs("; (program AST'si yok)\n", out);
        return 0;
    }

    Arena *a = arena_olustur(0);
    if (!a) return 0;

    LlvmGen g;
    memset(&g, 0, sizeof(g));
    g.out = out;
    g.arena = a;

    /* Pre-pass: kullan dosyalarini yukle (program->uyeler listesini AST
     * uzerinde mutate ederek genislet) */
    {
        /* Fixed-point kullan genisletme (transitif import destegi, C2.6):
         * worklist'i orijinal uyelerle baslat; DUGUM_KULLAN gordukce dosyayi
         * yukle ve uyelerini worklist'in SONUNA ekle — boylece import edilen
         * dosyanin kendi kullan'lari da islenir (A<-B<-C). Non-kullan uyeler
         * cikti listesine gider. yuklenmis_dosyalar dedup'u cycle/diamond ve
         * cift yuklemeyi engeller (terminasyon garantisi). Cikti sirasi
         * degisebilir ama LLVM cagrilari ada gore cozer + imzalar ayri
         * pre-pass'te kaydedilir, bu yuzden onemsiz. */
        Dugum **is_l = NULL; int is_sayi = 0; int is_kap = 0;        /* worklist */
        Dugum **yeni_uyeler = NULL; int yeni_sayi = 0; int kap = 0;  /* cikti */

        #define IS_EKLE(u) do { \
            if (is_sayi == is_kap) { \
                is_kap = is_kap == 0 ? 16 : is_kap * 2; \
                Dugum **r = (Dugum **)realloc(is_l, sizeof(Dugum *) * (size_t)is_kap); \
                if (!r) break; \
                is_l = r; \
            } \
            is_l[is_sayi++] = (u); \
        } while (0)
        #define EKLE_UYE(u) do { \
            if (yeni_sayi == kap) { \
                kap = kap == 0 ? 16 : kap * 2; \
                Dugum **r = (Dugum **)realloc(yeni_uyeler, sizeof(Dugum *) * (size_t)kap); \
                if (!r) break; \
                yeni_uyeler = r; \
            } \
            yeni_uyeler[yeni_sayi++] = (u); \
        } while (0)

        for (int i = 0; i < program->veri.program.sayi; i++) {
            IS_EKLE(program->veri.program.uyeler[i]);
        }

        for (int wi = 0; wi < is_sayi; wi++) {
            Dugum *uye = is_l[wi];
            /* [D-590] Tum `kullan`lar yeni bicimdir: loader (ana.c) modulu
             * sentetik DUGUM_MODUL olarak ekledi; burada duzlestirme YOK. */
            if (uye->tip == DUGUM_KULLAN) continue;
            EKLE_UYE(uye);
        }
        #undef IS_EKLE
        #undef EKLE_UYE
        free(is_l);
        /* program->veri.program AST'sini mutate et */
        Dugum *mut_p = (Dugum *)program;
        if (yeni_uyeler) {
            Dugum **arena_arr = (Dugum **)arena_ayir(a,
                sizeof(Dugum *) * (size_t)yeni_sayi);
            if (arena_arr) {
                memcpy(arena_arr, yeni_uyeler, sizeof(Dugum *) * (size_t)yeni_sayi);
                mut_p->veri.program.uyeler = arena_arr;
                mut_p->veri.program.sayi = yeni_sayi;
            }
            free(yeni_uyeler);
        }
    }

    /* [D-488] Cagrilan-ozeti tablosunu KULLAN GENISLETMESINDEN SONRA kur:
     * ice aktarilan islevler de tabloda olmali. Escape analizi asagida ISLEV
     * BASINA kosar ve `f(xs)` cagrisinda f'in ozetini sorar; tablo yoksa tum
     * sorgular DENY doner (= eski konservatif davranis). */
    escape_fn_tablo_kur(a, program);

    /* Pre-pass: yapilari kayit et */
    for (int i = 0; i < program->veri.program.sayi; i++) {
        const Dugum *uye = program->veri.program.uyeler[i];
        if (uye->tip == DUGUM_YAPI) yapi_kayit(&g, uye);
        else if (uye->tip == DUGUM_CESIT) cesit_kayit(&g, uye);  /* C2.7 */
        else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                 uye->veri.disa.tanim->tip == DUGUM_YAPI) {
            yapi_kayit(&g, uye->veri.disa.tanim);
        }
        else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                 uye->veri.disa.tanim->tip == DUGUM_CESIT) {
            cesit_kayit(&g, uye->veri.disa.tanim);
        }
        /* A: modul icindeki yapi/cesit tanimlari (gap fix) */
        else if (uye->tip == DUGUM_MODUL) {
            modul_tipleri_kayit(&g, uye);
        }
        else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                 uye->veri.disa.tanim->tip == DUGUM_MODUL) {
            modul_tipleri_kayit(&g, uye->veri.disa.tanim);
        }
    }

    /* Pre-pass: islev imzalarini kayit et (cagri donus tipi icin) */
    for (int i = 0; i < program->veri.program.sayi; i++) {
        const Dugum *uye = program->veri.program.uyeler[i];
        /* [D-725] uygula metotlari "<Tip>.<metod>" adiyla ONCEDEN kaydedilir
         * (cagri yeri `uygula` blogundan once gelse de donus tipini gorur).
         * `kendin` parametre tipi burada atanir (eskiden emisyon dongusunde). */
        if (uye->tip == DUGUM_UYGULA && uye->veri.uygula.tip_param_sayi > 0 &&
            uye->veri.uygula.islev_sayi > 0) {
            /* [D-900] G42: metotlar uygula'nın tip parametreleriyle GENERIC İŞLEV yapılır → tek başına yayılmazlar;
             * çağrı yerinde alıcının somut argümanlarıyla `<Tip>.<metod>$<..>` özelleştirilir (generic işlev
             * monomorfizasyon yolu). Metodun kendi tip parametresi varsa (V1 kapsam dışı) gürültülü red. */
            for (int j = 0; j < uye->veri.uygula.islev_sayi; j++) {
                Dugum *m = uye->veri.uygula.islevler[j];
                if (!m || m->tip != DUGUM_ISLEV) continue;
                if (m->veri.islev.tip_param_sayi > 0) {
                    hata(&g, "generic uygula<T> icinde kendi tip parametresi olan metot desteklenmiyor (V1; G42)");
                    continue;
                }
                m->veri.islev.tip_paramlar = uye->veri.uygula.tip_paramlar;
                m->veri.islev.tip_param_sayi = uye->veri.uygula.tip_param_sayi;
            }
        }
        if (uye->tip == DUGUM_UYGULA) {
            int tuz = 0;
            const char *tad = metod_tip_adi(uye->veri.uygula.tip, &tuz);
            for (int j = 0; j < uye->veri.uygula.islev_sayi; j++) {
                Dugum *m = uye->veri.uygula.islevler[j];
                if (!m || m->tip != DUGUM_ISLEV || !m->veri.islev.govde) continue;
                for (int k = 0; k < m->veri.islev.param_sayi; k++) {
                    Dugum *pp = m->veri.islev.parametreler[k];
                    kendin_tip_ata(g.arena, pp, uye->veri.uygula.tip);
                }
                if (tad) {
                    int nuz = 0;
                    char *nad = metod_ad_kur(&g, tad, tuz, m->veri.islev.ad,
                                             m->veri.islev.ad_uzunluk, &nuz);
                    if (nad) { m->veri.islev.ad = nad; m->veri.islev.ad_uzunluk = nuz; }
                }
                if (!islev_bul(&g, m->veri.islev.ad, m->veri.islev.ad_uzunluk))
                    islev_kayit(&g, m);
            }
        }
        if (uye->tip == DUGUM_ISLEV) islev_kayit(&g, uye);
        else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                 uye->veri.disa.tanim->tip == DUGUM_ISLEV) {
            islev_kayit(&g, uye->veri.disa.tanim);
        }
        /* D-001: modul uyeleri mangled adla (@modul.ad) kayit edilir */
        else if (uye->tip == DUGUM_MODUL) {
            modul_uyeleri_kayit(&g, uye,
                uye->veri.modul.ad, uye->veri.modul.ad_uzunluk);
        }
        else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                 uye->veri.disa.tanim->tip == DUGUM_MODUL) {
            const Dugum *m = uye->veri.disa.tanim;
            modul_uyeleri_kayit(&g, m,
                m->veri.modul.ad, m->veri.modul.ad_uzunluk);
        }
    }

    /* Pre-pass: ust duzey sabitleri kayit et (referans yerlerinde inline).
     * `kullan` pre-pass'i sabitleri program uyelerine zaten eklemis olur;
     * boylece hem ayni dosya hem cross-file sabit codegen'de cozulur. */
    for (int i = 0; i < program->veri.program.sayi; i++) {
        const Dugum *uye = program->veri.program.uyeler[i];
        if (uye->tip == DUGUM_SABIT) sabit_kayit(&g, uye);
        else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                 uye->veri.disa.tanim->tip == DUGUM_SABIT) {
            sabit_kayit(&g, uye->veri.disa.tanim);
        }
        else if (uye->tip == DUGUM_DEGISKEN && uye->veri.degisken.kuresel_mi) {
            kuresel_kayit(&g, uye);   /* D-252 küresel değişken */
        }
    }

    /* Pre-pass: metinleri topla */
    ast_taransa_metinleri(&g, program);

    /* Emit module-basi: yapi tip tanimlari + string globalleri */
    yapi_tip_tanimlari_emit(&g);
    /* D-307: per-instantiation generic tipler — ön-geçişte (ast_taransa_metinleri)
     * keşfedilenler burada emit (fonksiyonlardan ÖNCE → alloca sized). Fonksiyon/
     * lambda gövdelerinde keşfedilen geç örnekler sondaki çağrıda (dedup'lı). */
    mono_tip_tanimlari_emit(&g);
    str_globalleri_emit(&g);
    /* D-252: küresel değişken module-globalleri (@ad = internal global <ir> <init>). */
    for (SabitKayit *ku = g.kureseller; ku; ku = ku->sonraki) {
        const char *ir = ku->tip ? ast_tip_to_ir(&g, ku->tip) : "i32";
        if (!ir) ir = "i32";
        ad_yaz(g.out, "@", 1);
        yerel_ad_yaz(g.out, ku->ad, ku->ad_uz);
        fprintf(g.out, " = internal global %s ", ir);
        kuresel_init_yaz(g.out, ku->deger, ir);
        fputc('\n', g.out);
    }

    /* [D-539] FONKSİYON GÖVDELERİNİ TAMPONA YAZ. Geç keşfedilen mono yapı
     * tipleri (`%Kutu$i64`) codegen SIRASINDA doğar ve eskiden fonksiyonlardan
     * SONRA yazılıyordu. Oradaki yorum "LLVM adlı-tipleri modül-genelinde
     * çözer, forward-ref güvenli" diyordu — ÖLÇÜLDÜ, `alloca` İÇİN YANLIŞ:
     *   define i64 @al$i64(...) { %0 = alloca %Kutu$i64 ... }   <- satır 186
     *   %Kutu$i64 = type { i64 }                                <- satır 211
     *   -> error: Cannot allocate unsized type
     * `alloca` tipin BOYUTUNU ayrıştırma anında ister; İMZA konumu istemez —
     * bu yüzden `define` satırı geçiyor, kusur yalnız gövdede görünüyordu.
     * Çözüm: gövdeler tampona; sonda ÖNCE tipler çıktıya, SONRA tampon.
     * Saf bayt kopyasıdır — register numaralandırma fonksiyon-yereldir. */
    FILE *gercek_modul_out = g.out;
    FILE *fn_tmp = tmpfile();
    if (fn_tmp) g.out = fn_tmp;

    /* Islevleri emit et (generic olanlar atlanir; instantiation'lar sonra) */
    for (int i = 0; i < program->veri.program.sayi; i++) {
        const Dugum *uye = program->veri.program.uyeler[i];
        if (uye->tip == DUGUM_ISLEV) {
            islev_uret(&g, uye);
        } else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                   uye->veri.disa.tanim->tip == DUGUM_ISLEV) {
            islev_uret(&g, uye->veri.disa.tanim);
        } else if (uye->tip == DUGUM_MODUL) {
            /* D-001: modul uyeleri @modul.ad olarak emit edilir */
            modul_uyeleri_emit(&g, uye,
                uye->veri.modul.ad, uye->veri.modul.ad_uzunluk);
        } else if (uye->tip == DUGUM_DISA && uye->veri.disa.tanim &&
                   uye->veri.disa.tanim->tip == DUGUM_MODUL) {
            const Dugum *m = uye->veri.disa.tanim;
            modul_uyeleri_emit(&g, m,
                m->veri.modul.ad, m->veri.modul.ad_uzunluk);
        } else if (uye->tip == DUGUM_UYGULA) {
            /* uygula gövdesindeki methodlari emit et — kendin parametresi
             * uygula.tip ile degistirilir */
            for (int j = 0; j < uye->veri.uygula.islev_sayi; j++) {
                Dugum *m = uye->veri.uygula.islevler[j];
                if (!m || m->tip != DUGUM_ISLEV || !m->veri.islev.govde) {
                    continue;
                }
                /* kendin parametre var mi? Tipini hedef tipe ayarla */
                for (int k = 0; k < m->veri.islev.param_sayi; k++) {
                    Dugum *p = m->veri.islev.parametreler[k];
                    kendin_tip_ata(g.arena, p, uye->veri.uygula.tip);
                }
                /* IslevKayit'ta kayitli mi? Yoksa kayit et */
                if (!islev_bul(&g, m->veri.islev.ad,
                               m->veri.islev.ad_uzunluk)) {
                    islev_kayit(&g, m);
                }
                islev_uret(&g, m);
            }
        }
    }

    /* Bekleyen generic specialization'lari emit et (fixed-point) */
    int max_iter = 32;
    while (g.bekleyenler && max_iter-- > 0) {
        BekleyenSpec *bs = g.bekleyenler;
        g.bekleyenler = bs->sonraki;
        specialize_emit(&g, bs->ast, bs->tip_args, bs->tip_args_metin,
                        bs->tip_arg_sayi, bs->mangled);
    }

    /* D-071 (Sınıf B lambda V2): bekleyen lifted lambda'ları emit et (deferred —
     * çevre fn gövdeleri bittikten sonra; iç-içe lambda kuyruğu büyütebilir). */
    int lambda_iter = 256;
    while (g.bekleyen_lambdalar && lambda_iter-- > 0) {
        BekleyenLambda *bl = g.bekleyen_lambdalar;
        g.bekleyen_lambdalar = bl->sonraki;
        lambda_emit(&g, bl);
    }

    /* D-307: per-instantiation generic yapı/çeşit tipleri (fonksiyonlarda
     * keşfedilir → burada emit; LLVM adlı-tipleri modül-genelinde çözer,
     * forward-ref güvenli). Lambdalardan SONRA — lambda gövdeleri de generic
     * örneklendirme keşfedebilir. */
    /* [D-539] Tipler GERÇEK çıktıya yazılmalı (tampona DEĞİL) — yoksa
     * yine fonksiyonlardan sonra kalırlar ve dedup yüzünden ikinci kez
     * yayılmazlar. */
    if (fn_tmp) g.out = gercek_modul_out;
    mono_tip_tanimlari_emit(&g);

    /* [D-539] Tipler yazıldı; şimdi tamponlanmış fonksiyon gövdelerini aktar. */
    if (fn_tmp) {
        char d539_tampon[4096];
        size_t d539_n;
        fflush(fn_tmp);
        fseek(fn_tmp, 0, SEEK_SET);
        while ((d539_n = fread(d539_tampon, 1, sizeof(d539_tampon), fn_tmp)) > 0) {
            fwrite(d539_tampon, 1, d539_n, gercek_modul_out);
        }
        fclose(fn_tmp);
    }

    if (g_tahliye_uret) tahliye_yuruyuculeri_emit(&g, gercek_modul_out);   /* [D-829] */

    int hatalar = g.hata_sayisi;
    arena_serbest(a);
    return hatalar;
}
