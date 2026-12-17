"""PCI seri çıkışını tek başına, COM ile birlikte ve uyumsuz sınıfla sına."""
from pathlib import Path
import sys

from dalga46_sol import dene

if __name__ == '__main__':
    kok = Path(sys.argv[1]).resolve()
    dene(kok, 'cift', True, 2)
    dene(kok, 'sol', False, 2)
    dene(kok, 'uyumsuz', True, 0)
