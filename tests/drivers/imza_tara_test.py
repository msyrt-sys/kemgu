"""İmza taramasının olumlu ve olumsuz küçük örnekleri."""
from imza_tara import tara


def dene(govde, beklenen):
    kod = "işlev örnek<T>(a: &Dizi<T>,\n p: &P, b: &değişken P) {\n" + govde + "\n}"
    sonuc = list(tara(kod))
    assert sonuc == [(3, "örnek", *x) for x in beklenen], sonuc


dene("dizi_ekle(a, x);", [("a", "dizi_ekle")])
dene("dizi_yaz(p.x.y, 0, x);", [("p", "dizi_yaz")])
dene("değişken q = p; değişken t: Dizi<T> = q.x; dizi_kapasite_ayarla(t, 3);",
     [("p", "dizi_kapasite_ayarla")])
dene("eğer doğru { değişken q = a; dizi_yaz(q,0,x); } dizi_yaz(q,0,x);",
     [("a", "dizi_yaz")])
dene("değişken q = b.x; dizi_ekle(q,x); dizi_yaz(b.x,0,x); dizi_al(a,0);", [])
dene('yaz("dizi_ekle(a,x)"); /* dizi_ekle(a,x); */ // dizi_ekle(a,x);', [])
dene("değişken q = kopya(a); dizi_yaz(q,0,x);", [])
dene("değişken q = b.x; q = p.x; dizi_ekle(q,x);", [("p", "dizi_ekle")])
dene("değişken q = p.x; q = b.x; dizi_ekle(q,x);", [])
print("İmza örnekleri geçti")
