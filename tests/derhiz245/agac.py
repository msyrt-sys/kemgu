"""Tek iş parçacıklı --llvm deneyinde değişmeyen AST'nin yapısal sorularını bir kez yanıtla."""
import re

# Bu alanlar tohumun Ayr yerleşimine aittir. İmzayı ve okunan alanları kurarken doğrula.
ALAN = {34, 35, 36, 39, 40, 41}
SORU = ("lit_agaci_mi", "tam_lit_agaci_mi", "kes_lit_agaci_mi")


def agac(ir, govde):
    # Kapsam/bağlama bilgisi okunmaz. Yeni evrede önceki tabloya dönülmez.
    # Yeni düğümler, farklı Ayr ve ilk ağaç yazımından sonraki sorgular eski yoldadır.
    bas = """  %tk245 = getelementptr %Ayr, ptr %a0, i32 0, i32 35
  %d245 = load ptr, ptr %tk245
  %n245 = call i32 @kdl.boy(ptr %d245)
  %bayt245 = zext i32 %n245 to i64
  %t245 = call ptr @kdl_bolge_ayir(ptr %rho, i64 %bayt245)
  call void @llvm.memset.p0.i64(ptr %t245, i8 0, i64 %bayt245, i1 false)
  store ptr %t245, ptr @tablo245
  store i32 %n245, ptr @boy245
  store ptr %a0, ptr @ayr245
"""
    for fn in ("program_uret", "kontrol_program"):
        ir = govde(ir, fn, lambda s: bas+s.replace("  ret ", "  store ptr null, ptr @ayr245\n  ret "))
    ir += """
@ayr245 = internal global ptr null
@tablo245 = internal global ptr null
@boy245 = internal global i32 0
declare void @llvm.memset.p0.i64(ptr, i8, i64, i1 immarg)
define internal void @gecersiz245(ptr %d) {
entry:
  %p = load ptr, ptr @ayr245
  %bos = icmp eq ptr %p, null
  br i1 %bos, label %son, label %bak
bak:
"""
    once = "false"
    for k in sorted(ALAN):
        ir += f"""  %a{k} = getelementptr %Ayr, ptr %p, i32 0, i32 {k}
  %d{k} = load ptr, ptr %a{k}
  %es{k} = icmp eq ptr %d, %d{k}
  %var{k} = or i1 {once}, %es{k}
"""
        once = f"%var{k}"
    ir += f"""  br i1 {once}, label %sil, label %son
sil:
  store ptr null, ptr @ayr245
  br label %son
son:
  ret void
}}
"""
    ir, n = re.subn(r"(^define internal void @kdl\.yazh?\.(?:i32|ptr)\(ptr %d, .*\ngiris:\n)",
                    r"\1  call void @gecersiz245(ptr %d)\n", ir, flags=re.M)
    if n != 3:
        raise ValueError("Dizi yazma yolları değişti")
    for i, ad in enumerate(SORU):
        imza = f"define i1 @{ad}(ptr %rho, ptr %a0, i32 %a1) {{"
        if ir.count(imza) != 1:
            raise ValueError(ad)
        icerik = ir.split(imza)[1].split("\n}")[0]
        alan = set(map(int, re.findall(r"getelementptr %Ayr, .* i32 (\d+)", icerik)))
        if alan != (ALAN - {40} if i else ALAN - {34, 36}):
            raise ValueError((ad, alan))
        ir = ir.replace(imza, imza.replace("@", "@gez245_"))
        # Her soru için iki bit. İlk ziyarette özyinelemeli alt sonuçlar da yazılır.
        kayit = 1 << (2*i)
        ir += f"""
{imza}
entry:
  %p = load ptr, ptr @ayr245
  %ayni = icmp eq ptr %p, %a0
  %n = load i32, ptr @boy245
  %ic = icmp ult i32 %a1, %n
  %uygun = and i1 %ic, %ayni
  br i1 %uygun, label %bak, label %eski
eski:
  %r = call i1 @gez245_{ad}(ptr %rho, ptr %a0, i32 %a1)
  ret i1 %r
bak:
  %t = load ptr, ptr @tablo245
  %yer = getelementptr i8, ptr %t, i32 %a1
  %v = load i8, ptr %yer
  %k = and i8 %v, {kayit}
  %yok = icmp eq i8 %k, 0
  br i1 %yok, label %gez, label %hazir
hazir:
  %b = and i8 %v, {2*kayit}
  %cevap = icmp ne i8 %b, 0
  ret i1 %cevap
gez:
  %x = call i1 @gez245_{ad}(ptr %rho, ptr %a0, i32 %a1)
  %bit = select i1 %x, i8 {3*kayit}, i8 {kayit}
  %y = or i8 %v, %bit
  store i8 %y, ptr %yer
  ret i1 %x
}}
"""
    return ir
