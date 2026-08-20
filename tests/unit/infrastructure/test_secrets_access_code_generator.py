import unittest

from src.infrastructure.security.secrets_access_code_generator import (
    ACCESS_CODE_ALPHABET,
    SecretsAccessCodeGenerator,
)


class TestSecretsAccessCodeGenerator(unittest.TestCase):
    def test_generate_default_code_format(self) -> None:
        generator = SecretsAccessCodeGenerator()

        code = generator.generate()
        parts = code.split("-")

        self.assertEqual(len(parts), 2)
        self.assertTrue(
            all(len(part) == 4 for part in parts)
        )

        for character in code.replace("-", ""):
            self.assertIn(
                character,
                ACCESS_CODE_ALPHABET,
            )

    def test_generate_custom_code_format(self) -> None:
        generator = SecretsAccessCodeGenerator(
            part_length=3,
            parts_count=3,
        )

        code = generator.generate()
        parts = code.split("-")

        self.assertEqual(len(parts), 3)
        self.assertTrue(
            all(len(part) == 3 for part in parts)
        )

    def test_generated_codes_are_not_constant(self) -> None:
        generator = SecretsAccessCodeGenerator()

        generated_codes = {
            generator.generate()
            for _ in range(20)
        }

        self.assertGreater(
            len(generated_codes),
            1,
        )

    def test_invalid_part_length_is_rejected(self) -> None:
        invalid_values = (0, -1, True, "4")

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    SecretsAccessCodeGenerator(
                        part_length=value,
                    )

    def test_invalid_parts_count_is_rejected(self) -> None:
        invalid_values = (0, -1, True, "2")

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    SecretsAccessCodeGenerator(
                        parts_count=value,
                    )


if __name__ == "__main__":
    unittest.main()