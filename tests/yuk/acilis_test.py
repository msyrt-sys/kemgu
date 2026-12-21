"""Açılış ölçümünü izin verilen CPU kümesiyle sınırla."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests/qemu"))
import acilis_suresi as acilis


class Yerlesim(unittest.TestCase):
    def test_kapasite(self):
        with tempfile.TemporaryDirectory(dir="build") as td:
            kok = Path(td)
            for i, k in enumerate((718, 997, 1017, 1024)):
                yol = kok / f"cpu{i}"
                yol.mkdir()
                (yol / "cpu_capacity").write_text(str(k), encoding="ascii")
            self.assertEqual(acilis.olcum_cpulari({0, 1, 2}, kok), {1, 2})
            self.assertEqual(acilis.olcum_cpulari({0, 1, 4}, kok), {0, 1, 4})
            self.assertEqual(acilis.olcum_cpulari({0}, kok), {0})

    def test_geri_al(self):
        with (patch.object(acilis.os, "sched_getaffinity", create=True, return_value={0, 1}),
              patch.object(acilis.os, "sched_setaffinity", create=True) as ata,
              patch.object(acilis, "olcum_cpulari", return_value={1})):
            with self.assertRaisesRegex(RuntimeError, "ölçüm"):
                with acilis.olcum_yerlesimi():
                    raise RuntimeError("ölçüm")
            self.assertEqual(ata.call_args_list, [call(0, {1}), call(0, {0, 1})])
