"""Kullanıcı uygulamalarının görünür ekranı, klavyesi ve disk kalıcılığı."""
from bekle import tik_bekle
import time
from dalga12_fat import Fat
from dalga12_kahin import fsck, wait_for
from psf_kahin import font_yukle, glif_ciz, karsilastir, screendump
from uefi_kabuk_kahin import keys

ARKA = 0x102040

def tus(c,ad,ctrl=False,shift=False):
    c.vurus(ad,"ctrl" if ctrl else None,"shift" if shift else None)

def yaz(c,s):
    for ch in s:
        ad,shift=keys(ch)
        tus(c,ad,shift=shift)

def piksel(c,satirlar,imlec=None):
    font=font_yukle()
    def denetle():
        w,h,px=screendump(c.q.f,c.w/'uygulama.ppm',c.q.response)
        yakalandi=time.monotonic_ns()
        bek=[ARKA]*(w*h)
        for y,x,s,on,arka in satirlar:
            for i,ch in enumerate(s):
                glif_ciz(bek,w,h,font,(x+i)*8,(y%(h//16))*16,ord(ch),on,arka)
        if imlec:
            y,x=imlec
            for yy in (y*16+14,y*16+15):
                for xx in range(x*8,x*8+8):
                    bek[yy*w+xx]^=0xffffff
        fark=karsilastir(px,bek,w)
        denetle.fark=fark
        return yakalandi if fark[0]==0 else None
    try: return wait_for(c.p,denetle,7)
    except AssertionError as e: raise AssertionError(("ekran farklı",denetle.fark,c.output()[-240:])) from e

def du_ekran(c,yol,lines,row,col,dirty=False,msg=""):
    durum=f"{yol}  {row+1}:{col+1}"+(" *" if dirty else "")+msg
    return piksel(c,[(i,0,s,0xffffff,ARKA) for i,s in enumerate(lines)]+[(-1,0,durum,0,0xffffff)],(row,col))

def tamam(c,exe,pid):
    s=f"[{exe}.elf pid={pid} cikis=0]\nKABUK_HAZIR\n"
    c.expected+=s.encode(); c.akis+=s
    wait_for(c.p,lambda:c.output()==c.expected,bildirim=c.ser)

def duzenle_kos(c,part,yalniz_icerik=False):
    cmd="calistir /diskler/usb0p2/bin/duzenle.elf /diskler/usb0p2/notlar/deneme.txt"
    yol=cmd.rsplit(" ",1)[1]
    c.run("bagla --yazilabilir usb0p2")
    c.input(cmd); c.akis+="> "+cmd+"\n"
    du_ekran(c,yol,[],0,0)
    c.bosta_gozle()
    yaz(c,"Ağaç"); tus(c,"backspace"); yaz(c,"ç\nİş")
    tus(c,"home"); tus(c,"backspace")
    if not yalniz_icerik: du_ekran(c,yol,["Ağaçİş"],0,4,True)
    tus(c,"ret"); tus(c,"end"); tus(c,"q",ctrl=True)
    if not yalniz_icerik: du_ekran(c,yol,["Ağaç","İş"],1,2,True,"  Kaydedilmedi. Çıkmak için Ctrl+Q")
    tus(c,"s",ctrl=True)
    if not yalniz_icerik: du_ekran(c,yol,["Ağaç","İş"],1,2,False,"  Kaydedildi")
    if yalniz_icerik:
        du_ekran(c,yol,["Ağaç","İş"],1,2,False,"  Kaydedildi")
    c.q.call("stop")
    try:
        fsck(c.w,part,"duzenle-kaydet")
        assert Fat(part.read()).get("/NOTLAR/deneme.txt")=="Ağaç\nİş".encode(), "kaydedilen UTF-8 içerik farklı"
    finally: c.q.call("cont")
    if not yalniz_icerik:
        satirlar=["Ağaç","İş"]
        tus(c,"v",ctrl=True)
        du_ekran(c,yol,satirlar,1,2,False,"  Yapıştırılamadı")
        tus(c,"up"); tus(c,"home"); tus(c,"insert",ctrl=True)
        du_ekran(c,yol,satirlar,0,0,False,"  Kopyalandı")
        diger="/diskler/usb0p2/notlar/pano.txt"
        tus(c,"o",ctrl=True); yaz(c,diger+"\n")
        du_ekran(c,diger,[],0,0)
        tus(c,"v",ctrl=True)
        du_ekran(c,diger,["Ağaç"],1,0,True,"  Yapıştırıldı")
        tus(c,"z",ctrl=True)
        du_ekran(c,diger,[],0,0)
        tus(c,"y",ctrl=True); tus(c,"s",ctrl=True)
        du_ekran(c,diger,["Ağaç"],1,0,False,"  Kaydedildi")
        tus(c,"t",ctrl=True)
        du_ekran(c,yol,satirlar,0,0)
        assert Fat(part.read()).get("/NOTLAR/pano.txt")=="Ağaç\n".encode()
        # Sayılar ve imleç ayrı sütunlara çizilir. Esc iki satırı da seçebilir.
        def numarali(row, mesaj=""):
            durum = f"{yol}  {row+1}:1" + mesaj
            sat = [(i, 0, f"{i+1:7} ", 10531008, ARKA) for i in range(2)]
            sat += [(i, 8, s, 0xffffff, ARKA) for i,s in enumerate(satirlar)]
            piksel(c,sat+[(-1,0,durum,0,0xffffff)],(row,8))
        tus(c,"l",ctrl=True); numarali(0)
        tus(c,"esc"); yaz(c,"n 2\n"); numarali(1)
        tus(c,"esc"); yaz(c,"99\n"); numarali(1,"  Satır bulunamadı")
        tus(c,"esc"); yaz(c,"1\n"); numarali(0)
        tus(c,"l",ctrl=True); du_ekran(c,yol,satirlar,0,0)
    tus(c,"q",ctrl=True); tamam(c,"duzenle",2)

def ge_ekran(c,yol,adlar,sec):
    rows=[(0,0,yol,0xffffff,ARKA)]
    for i,ad in enumerate(adlar):
        rows.append((i+1,0,ad,0 if i==sec else 0xffffff,0xffffff if i==sec else ARKA))
    piksel(c,rows)

def ge_girdiler(part,dizin):
    fat=Fat(part.read())
    records=fat.directory(fat.root) if dizin=="/" else fat.get(dizin)
    return ["../"]+[ad+("/" if d else f"  {n}") for ad,(_,n,d) in records.items() if ad not in (".","..")]

def ge_cift_tik(c,dy):
    # QEMU göreli hareketi ile iki ayrı düğme bas/bırak çevrimi.
    if dy:
        c.q.call("input-send-event",{"events":[{"type":"rel","data":{"axis":"y","value":dy}}]})
        tik_bekle(c.tik,surec=c.p)
    for down in (True,False,True,False):
        c.q.call("input-send-event",{"events":[{"type":"btn","data":{"button":"left","down":down}}]})
        tik_bekle(c.tik,surec=c.p)

def gezgin_kos(c,part):
    yol="/diskler/usb0p2"
    c.run("bagla --yazilabilir usb0p2")
    cmd="calistir "+yol+"/bin/dosyalar.elf "+yol
    c.input(cmd); c.akis+="> "+cmd+"\n"
    root=ge_girdiler(part,"/")
    ge_ekran(c,yol,root,0)
    n=next(i for i,ad in enumerate(root) if ad.lower()=="notlar/")
    adi=root[n][:-1]
    hedef=yol+"/"+adi
    ge_cift_tik(c,(n+1)*16+3)
    rows=ge_girdiler(part,"/NOTLAR")
    ge_ekran(c,hedef,rows,0)
    tus(c,"ret"); ge_ekran(c,yol,root,0)
    ge_cift_tik(c,0)
    ge_ekran(c,hedef,rows,0)
    k=next(i for i,ad in enumerate(rows) if ad.startswith("günlük.txt "))
    ge_cift_tik(c,(k-n)*16)
    dosya=hedef+"/günlük.txt"
    du_ekran(c,dosya,["Ağaç ve İş",""],0,0)
    c.bosta_gozle()
    tus(c,"end"); tus(c,"ret"); yaz(c,"İş")
    tus(c,"s",ctrl=True)
    du_ekran(c,dosya,["Ağaç ve İş","İş",""],1,2,False,"  Kaydedildi")
    tus(c,"q",ctrl=True)
    yeni=ge_girdiler(part,"/NOTLAR")
    ge_ekran(c,hedef,yeni,k)
    tus(c,"q"); tamam(c,"dosyalar",2)
    assert Fat(part.read()).get("/NOTLAR/günlük.txt")=="Ağaç ve İş\nİş\n".encode()
    fsck(c.w,part,"gezgin")

def salt_gezgin(c,nvme):
    yol="/diskler";cmd="calistir /diskler/usb0p2/bin/dosyalar.elf "+yol
    c.input(cmd);c.akis+="> "+cmd+"\n"
    ge_ekran(c,yol,["../","nvme0p1/","sata0p1/","usb0p1/","usb0p2/"],0)
    tus(c,"down");tus(c,"ret")
    rows=ge_girdiler(nvme,"/")
    ge_ekran(c,yol+"/nvme0p1",rows,0)
    i=next(i for i,s in enumerate(rows) if s.startswith("merhaba.txt "))
    ge_cift_tik(c,(i+1)*16+3)
    dosya=yol+"/nvme0p1/merhaba.txt"
    metin=Fat(nvme.read()).get("/merhaba.txt").decode()
    du_ekran(c,dosya,[metin],0,0,False,"  Salt okunur")
    yaz(c,"a");tus(c,"s",ctrl=True)
    du_ekran(c,dosya,["a"+metin],0,1,True,"  Salt okunur")
    tus(c,"q",ctrl=True)
    du_ekran(c,dosya,["a"+metin],0,1,True,"  Kaydedilmedi. Çıkmak için Ctrl+Q")
    tus(c,"q",ctrl=True)
    ge_ekran(c,yol+"/nvme0p1",rows,i)
    tus(c,"q");tamam(c,"dosyalar",2)
