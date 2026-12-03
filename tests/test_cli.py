import contextlib
import io
import unittest

from iiq_toolkit import __version__
from iiq_toolkit.cli import main


class CliTest(unittest.TestCase):
    def test_version_flag_prints_version(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as exit_:
            main(["--version"])
        self.assertEqual(exit_.exception.code, 0)
        self.assertEqual(out.getvalue().strip(), f"iiqt {__version__}")

    def test_no_arguments_exits_cleanly(self) -> None:
        out = io.StringIO()
        self.assertEqual(main([], out=out), 0)
        self.assertIn("catalog-lint", out.getvalue())


if __name__ == "__main__":
    unittest.main()
