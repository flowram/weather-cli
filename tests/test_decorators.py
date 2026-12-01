import unittest

from weathercli.decorators import count_calls, log_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def add(a, b):
            return a + b

        add(1, 2)
        add(3, 4)
        self.assertEqual(add.call_count, 2)

    def test_wraps_preserves_name(self):
        @count_calls
        def sample():
            """doc"""

        self.assertEqual(sample.__name__, "sample")
        self.assertEqual(sample.__doc__, "doc")

    def test_retry_succeeds_after_failures(self):
        attempts = []

        @retry(times=3)
        def flaky():
            attempts.append(1)
            if len(attempts) < 3:
                raise ValueError("fail")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(len(attempts), 3)

    def test_retry_raises_last_error(self):
        @retry(times=2)
        def broken():
            raise TypeError("always")

        with self.assertRaises(TypeError):
            broken()


if __name__ == "__main__":
    unittest.main()
