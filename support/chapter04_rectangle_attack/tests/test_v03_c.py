"""V-03-C smoke tests: independent cipher, bit order, and source parsing."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(SCRIPTS))
import v03_c_trail_consistency as c1
import v03_c_middle_probability as c2
import v03_c_conditional_distribution as c3
import v03_c_fourpath_verify as c4
from v03_model import _module, _params


class V03CChecks(unittest.TestCase):
    def test_original_middle_activity_exact(self):
        records=c1.legacy_records(c1.SOURCE.read_text(encoding="utf-8"))
        for k,v in c1.EXPECTED.items():
            self.assertEqual(records[k],v)

    def test_round_group_matches_cipher_source(self):
        for t in range(64):
            left=[(t*17+j*j+3*j)&15 for j in range(8)]
            rk=[(t+j*7)&15 for j in range(8)]
            expected=_module["round_function"](left,rk,_params)
            actual=c2.fg(left[:4],rk[:4])+c2.fg(left[4:],rk[4:])
            self.assertEqual(expected,actual)

    def test_concrete_round_and_inverse(self):
        for t in range(64):
            x=[(t*11+3*j*j+5*j)&15 for j in range(16)]
            key=[(t*3+j*9)&15 for j in range(8)]
            self.assertEqual(c2.invround(c2.roundf(x,key),key),x)
            self.assertEqual(c2.roundf(c2.invround(x,key),key),x)

    def test_symbolic_sbox_nibble(self):
        import z3
        for t in range(16):
            value=z3.simplify(c4.sbox(z3.BitVecVal(t,4)))
            self.assertEqual(value.as_long(),c2.S[t])

    def test_n11_direct_spot_with_known_formula(self):
        self.assertEqual(c2.four_term(0,0,0),16)
        self.assertEqual(c2.wilson(5,10)[0] < 0.5, True)

    def test_core_boundary_parameters(self):
        self.assertEqual(len(c3.ALPHA_CORE),16)
        self.assertEqual(len(c2.DELTA_ENTRY),16)
        self.assertEqual(len(c2.NABLA_EXIT),16)
        self.assertEqual(c3.ALPHA_CORE[-3],2)
        self.assertEqual(c2.DELTA_ENTRY[0],2)
        self.assertEqual(c2.NABLA_EXIT[-1],4)


if __name__=="__main__":
    unittest.main()
