"""İki pencerenin kabuk oturumlarını gerçek GOP ekranında sınar."""

from pathlib import Path
import sys

from dalga33_pencere_kahin import kos


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), terminal=True)
