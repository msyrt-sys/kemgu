"""Özgün eşiklere dokunmadan yalnız yeni erişim adlarını da say. Kapı değildir."""
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

from lig import oku, sinirla, yaz


def dene(d,ad):
    kopya=d/ad
    shutil.copytree(Path('tests')/ad,kopya)
    p=kopya/'kapi.py'
    s=oku(p)
    for tur in ('al','yaz'):
        if ad=='hiz175':
            once=f'"@kdl.{tur}h."'
            sonra=once+f', "@kdl.{tur}k."'
        else:
            once=tur+'h?'
            sonra=tur+'[hk]?'
        if s.count(once)!=1:
            raise ValueError(once)
        s=s.replace(once,sonra)
    yaz(p,s)
    islem=sp.run([sys.executable,'-B',p],capture_output=True,encoding='utf-8',timeout=90)
    print(islem.stdout,end='')
    print(islem.stderr,end='',file=sys.stderr)
    return islem.returncode


if __name__=='__main__':
    sinirla()
    with tempfile.TemporaryDirectory(dir='build') as td:
        sys.exit(max(dene(Path(td),ad) for ad in ('hiz175','hiz180')))
