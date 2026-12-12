"""Checks for the pilot's output validation and independent fixture oracles."""
import hashlib
import unittest

from pilot import SEED, STEPS, check_result, loop_oracle, make_fixture, report_oracle


class PilotTests(unittest.TestCase):
    def test_pilot_inputs_and_expected_outputs(self):
        self.assertEqual(loop_oracle(STEPS, SEED), 3201154045)
        data = make_fixture()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         'a6d332ca33f6c8f6f4a57b221fc4872626806d1d4016f5044459ba86e11f97e7')
        counts, cents = zip(*report_oracle(data))
        self.assertEqual((sum(counts), sum(cents)), (100000, -4196408))

    def test_every_sample_must_match(self):
        self.assertEqual(check_result('[30,[2,4]]\n[10,[2,4]]\n', [2, 4], 2), [30, 10])
        with self.assertRaisesRegex(ValueError, 'incorrect result'):
            check_result('[30,[0,4]]\n[10,[2,4]]\n', [2, 4], 2)
        with self.assertRaisesRegex(ValueError, 'expected 2 samples'):
            check_result('[30,[2,4]]\n', [2, 4], 2)
        with self.assertRaisesRegex(ValueError, 'invalid duration'):
            check_result('[0,[2,4]]\n', [2, 4], 1)
        self.assertEqual(check_result('[0,0]\n', 0, 1, verify_only=True), [0])

    def test_loop_covers_empty_and_unsigned_wraparound(self):
        self.assertEqual(loop_oracle(0, 7), 0)
        self.assertEqual(loop_oracle(1, 0), 0x9E3779B9)
        self.assertEqual(loop_oracle(1, 0xFFFFFFFF), 0x9E3779B8)

    def test_report_keeps_counts_and_signed_totals_in_category_order(self):
        fixture = b'63\t-000001\n01\t+000002\n63\t+000001\n'
        expected = [[0, 0] for _ in range(64)]
        expected[1] = [1, 2]
        expected[63] = [2, 0]
        self.assertEqual(report_oracle(fixture), expected)


if __name__ == '__main__':
    unittest.main()
