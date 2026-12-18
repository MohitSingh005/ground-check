import unittest
from pathlib import Path

from grounded import check


EXAMPLES = Path(__file__).parent / "examples"


def read(name):
    return (EXAMPLES / f"{name}.txt").read_text(encoding="utf-8")


class GroundingTests(unittest.TestCase):
    def test_examples(self):
        expected = {
            "supported": ["supported", "supported"],
            "unsupported": ["unsupported"],
            "mixed": ["supported", "partial", "unsupported"],
        }
        for name, verdicts in expected.items():
            with self.subTest(name=name):
                result = check(read("policy"), read(name))
                self.assertEqual([r["verdict"] for r in result], verdicts)

    def test_explicit_conflicts(self):
        result = check(read("policy"), "Customers can return items within 60 days of delivery.\n"
                       "Shipping fees are refundable.")
        self.assertEqual([r["verdict"] for r in result], ["contradicted", "contradicted"])

    def test_empty_reference(self):
        self.assertEqual(check("", "A refund is available.")[0]["verdict"], "unsupported")
        self.assertEqual(check(read("policy"), ""), [])


if __name__ == "__main__":
    unittest.main()
