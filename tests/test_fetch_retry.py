"""Retry behaviour of the shared EU API fetcher (offline)."""
import io
import unittest
from contextlib import redirect_stderr

from rd_bridge.fetch_residues import get_json


class GetJsonRetryTest(unittest.TestCase):
    def test_waits_grow_exponentially_and_recover(self):
        calls, waits = [], []

        def flaky(url):
            calls.append(url)
            if len(calls) < 4:
                raise TimeoutError("The read operation timed out")
            return {"value": []}

        with redirect_stderr(io.StringIO()):
            result = get_json("https://example.test", fetch=flaky, sleep=waits.append)
        self.assertEqual(result, {"value": []})
        self.assertEqual(waits, [10, 20, 40])

    def test_default_waits_span_minutes_then_raise(self):
        waits = []

        def down(url):
            raise TimeoutError("The read operation timed out")

        with redirect_stderr(io.StringIO()), self.assertRaises(TimeoutError):
            get_json("https://example.test", fetch=down, sleep=waits.append)
        self.assertEqual(waits, [10, 20, 40, 80, 160])
        self.assertGreaterEqual(sum(waits), 300)


if __name__ == "__main__":
    unittest.main()
