"""Koşucu hazırlığı ve yürütmesi için bağlantı bağlamı."""
from contextlib import contextmanager


@contextmanager
def baglanti(esleme, _cikti):
    if esleme != "yerel":
        raise ValueError(f"koşucu taşıması hazır değil: {esleme}")
    print("KOSUCU=yerel: tüm kapılar yerelde", flush=True)
    yield None
