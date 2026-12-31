"""Yerel test sunucusunu yalnız doğrulanmış port çakışmasında yeniden başlat."""
from contextlib import contextmanager
import os
import socket
import subprocess
import time


@contextmanager
def dinle(ayar, gunluk):
    son = time.monotonic() + 10
    while True:
        # OpenSSH dinleme soketini kendi açar. Aradaki yarışı yalnız
        # kapanmış sunucunun aynı porta ilişkin bind tanısıyla ayır.
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        with gunluk.open('wb') as f:
            p = subprocess.Popen(['/usr/sbin/sshd', '-D', '-e', '-p', str(port), '-f', ayar],
                                 stderr=f, env=dict(os.environ, LC_ALL='C'))
            try:
                hazir = f'Server listening on 127.0.0.1 port {port}.'.encode()
                while p.poll() is None:
                    if time.monotonic() >= son:
                        raise TimeoutError(gunluk.read_text(encoding='utf-8'))
                    if hazir in gunluk.read_bytes():
                        yield port
                        return
                    time.sleep(.02)
                kayit = gunluk.read_text(encoding='utf-8')
                hata = f'Bind to port {port} on 127.0.0.1 failed: Address already in use'
                if hata not in kayit or time.monotonic() >= son:
                    raise RuntimeError(kayit)
            finally:
                if p.poll() is None:
                    p.terminate()
                p.wait(timeout=10)
