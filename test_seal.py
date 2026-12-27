import subprocess
import sys
import unittest

import seal

TEXT = "first line\nsecond line, caf\u00e9\nthird line\n"


class Seal(unittest.TestCase):
    def verdict(self, text):
        return seal.check(text)[0]

    def test_whole(self):
        self.assertEqual(self.verdict(seal.wrap(TEXT)), "COMPLETE")

    def test_text_without_a_last_newline(self):
        self.assertEqual(self.verdict(seal.wrap("one line")), "COMPLETE")

    def test_every_cut_is_seen(self):
        sealed = seal.wrap(TEXT)
        first = sealed.index("\n") + 1
        for end in range(first, len(sealed) - 1):
            self.assertEqual(self.verdict(sealed[:end]), "CUT OFF", end)

    def test_every_lost_character_is_seen(self):
        sealed = seal.wrap(TEXT)
        start = sealed.index("first line")
        for at in range(start, sealed.index("END-TEXT", start)):
            self.assertIn(self.verdict(sealed[:at] + sealed[at + 1:]), ("CHANGED", "CUT OFF"), at)

    def test_twice(self):
        self.assertEqual(self.verdict(seal.wrap(TEXT) * 2), "TWICE")

    def test_no_seal(self):
        self.assertEqual(self.verdict(TEXT), "NO SEAL")

    def test_line_endings_are_no_change(self):
        self.assertEqual(self.verdict(seal.wrap(TEXT).replace("\n", "\r\n")), "COMPLETE")

    def test_an_end_line_of_another_text_does_not_count(self):
        sealed = seal.wrap(TEXT)
        self.assertEqual(self.verdict(sealed[:sealed.rindex("END-TEXT")] + "END-TEXT 00000000\n"), "CUT OFF")

    def test_diff(self):
        self.assertEqual(seal.diff(TEXT, TEXT)[0], "SAME")
        self.assertEqual(seal.diff(TEXT, TEXT[:12])[0], "CUT OFF")
        self.assertIn("line 2", seal.diff(TEXT, TEXT.replace("second", "sekond"))[1])

    def test_exit_codes(self):
        run = lambda *a, given="": subprocess.run([sys.executable, "seal.py", *a], input=given.encode(), capture_output=True).returncode
        self.assertEqual(run("check", "-", given=seal.wrap(TEXT)), 0)
        self.assertEqual(run("check", "-", given=seal.wrap(TEXT)[:150]), 1)


if __name__ == "__main__":
    unittest.main()
