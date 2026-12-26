"""python3 tools/tests/test_readme_answer.py: offline. The first answer of the README, from fixed input."""
import os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from update_readme_static import ANSWER, BLOCK, render_answer  # noqa: E402


def found(**changes):
    rate = {"ok": True, "priceTrx": "1.385000", "quotedAt": "2026-12-26T21:53:34.211Z"}
    return {"energy": [64285, 130285], "energy_sun": 100, "bandwidth_sun": 1000,
            "rates": [rate, {**rate, "priceTrx": "2.771000"}], **changes}


class Answer(unittest.TestCase):
    def test_both_cases_with_burn_rent_and_time(self):
        text = render_answer(found())
        self.assertTrue(text.startswith("**6.43 TRX if the recipient holds USDT, 13.03 TRX if it holds none.**"))
        self.assertIn("| holds USDT | 64,285 | 6.4285 TRX | 65,000 | 1.39 TRX |", text)
        self.assertIn("| 130,285 | 13.0285 TRX | 131,000 | 2.77 TRX |", text)
        self.assertIn("up to 0.345 TRX", text)
        self.assertEqual(text.count("26 December 2026, 21:53 UTC"), 2)

    def test_the_burn_follows_the_network_price(self):
        self.assertIn("| 64,285 | 12.8570 TRX |", render_answer(found(energy_sun=200)))

    def test_wrong_input_leaves_the_readme_alone(self):
        for changes in ({"energy": [64285, 64285]}, {"energy": [8624, 8624]}, {"energy": [64285, 140000]},
                        {"rates": [{"ok": False}, {"ok": False}]}):
            with self.subTest(changes), self.assertRaises(SystemExit):
                render_answer(found(**changes))

    def test_the_readme_has_both_blocks(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as file:
            text = file.read()
        self.assertRegex(text, BLOCK)
        self.assertRegex(text, ANSWER)


if __name__ == "__main__":
    unittest.main()
