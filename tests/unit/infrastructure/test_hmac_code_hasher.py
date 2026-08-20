import unittest

from src.infrastructure.security.hmac_code_hasher import (
    HmacCodeHasher,
)


SECRET = "a" * 32
ANOTHER_SECRET = "b" * 32


class TestHmacCodeHasher(unittest.TestCase):
    def test_hash_is_deterministic_sha256_hex_string(self) -> None:
        hasher = HmacCodeHasher(SECRET)

        first_hash = hasher.hash_code("ABCD-1234")
        second_hash = hasher.hash_code("ABCD-1234")

        self.assertEqual(first_hash, second_hash)
        self.assertEqual(len(first_hash), 64)

        int(first_hash, 16)

    def test_different_codes_have_different_hashes(self) -> None:
        hasher = HmacCodeHasher(SECRET)

        first_hash = hasher.hash_code("ABCD-1234")
        second_hash = hasher.hash_code("WXYZ-5678")

        self.assertNotEqual(first_hash, second_hash)

    def test_different_secrets_have_different_hashes(self) -> None:
        first_hasher = HmacCodeHasher(SECRET)
        second_hasher = HmacCodeHasher(ANOTHER_SECRET)

        first_hash = first_hasher.hash_code("ABCD-1234")
        second_hash = second_hasher.hash_code("ABCD-1234")

        self.assertNotEqual(first_hash, second_hash)

    def test_verify_accepts_matching_code(self) -> None:
        hasher = HmacCodeHasher(SECRET)
        code_hash = hasher.hash_code("ABCD-1234")

        self.assertTrue(
            hasher.verify(
                "ABCD-1234",
                code_hash,
            )
        )

    def test_verify_rejects_wrong_code(self) -> None:
        hasher = HmacCodeHasher(SECRET)
        code_hash = hasher.hash_code("ABCD-1234")

        self.assertFalse(
            hasher.verify(
                "WRONG-CODE",
                code_hash,
            )
        )

    def test_invalid_secret_is_rejected(self) -> None:
        invalid_values = (
            "",
            "short-secret",
            b"short-secret",
            None,
            123,
        )

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    HmacCodeHasher(value)

    def test_invalid_raw_code_is_rejected(self) -> None:
        hasher = HmacCodeHasher(SECRET)

        invalid_values = ("", None, 123)

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    hasher.hash_code(value)


if __name__ == "__main__":
    unittest.main()