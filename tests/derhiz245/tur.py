"""En çok komut çalıştıran üç yolda aynı girdilerle ikinci ve üçüncü deney."""
import re


def tur(ir, govde):
    # parse_islev_genel yeni oluşturduğu düğümün artan numarasını sona ekler.
    # Arşiv de bu listeyi aynı sırayla kullanır.
    def ara(eski):
        k, = set(re.findall(r"getelementptr %Ayr, .* i32 (\d+)", eski))
        bas = f"""  %p = getelementptr %Ayr, ptr %a0, i32 0, i32 {k}
  %d = load ptr, ptr %p
  %n = call i32 @kdl.boy(ptr %d)
"""
        bas += "  br label %basla\n"
        return bas + """basla:
  br label %ara
ara:
  %l = phi i32 [ 0, %basla ], [ %alt, %ilerle ]
  %r = phi i32 [ %n, %basla ], [ %sinir, %ilerle ]
  %devam = icmp ult i32 %l, %r
  br i1 %devam, label %oku, label %yok
oku:
  %top = add i32 %l, %r
  %orta = lshr i32 %top, 1
  %v = call i32 @kdl.al.i32(ptr %d, i32 %orta)
  %es = icmp eq i32 %v, %a1
  br i1 %es, label %var, label %ilerle
ilerle:
  %sag = icmp slt i32 %v, %a1
  %o = add i32 %orta, 1
  %alt = select i1 %sag, i32 %o, i32 %l
  %sinir = select i1 %sag, i32 %r, i32 %orta
  br label %ara
var:
  ret i32 1
yok:
  ret i32 0
"""

    ir = govde(ir, "ciplak_mi", ara)
    # İşaretsiz sınama negatif indisi de dışarıda tutar.
    ir = govde(ir, "kb", lambda _: """  %n = call i32 @kdl.boy(ptr %a0)
  %ic = icmp ult i32 %a1, %n
  br i1 %ic, label %oku, label %dis
dis:
  ret i32 0
oku:
  %v = call i32 @kdl.al.i8(ptr %a0, i32 %a1)
  %b = and i32 %v, 255
  ret i32 %b
""")
    # Uzunluk, işaret genişletme, taşmada sarma ve sağa aritmetik kaydırma aynı.
    return govde(ir, "fh_ozet", lambda _: """  %n = call i32 @kdl_metin_uzunluk(ptr %a0)
  br label %dongu
dongu:
  %h = phi i64 [ 0, %entry ], [ %yeni, %govde ]
  %i = phi i32 [ 0, %entry ], [ %j, %govde ]
  %devam = icmp slt i32 %i, %n
  br i1 %devam, label %govde, label %son
govde:
  %p = getelementptr i8, ptr %a0, i32 %i
  %b = load i8, ptr %p
  %x = sext i8 %b to i64
  %m = mul i64 %h, 131
  %yeni = add i64 %m, %x
  %j = add i32 %i, 1
  br label %dongu
son:
  %k = ashr i64 %h, 16
  %v = xor i64 %h, %k
  %r = and i64 %v, 9223372036854775807
  ret i64 %r
""")
