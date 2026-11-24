"""D-02 alternate cutpoint solver local equivalence and inverse-round regression."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path
import z3

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import v03_d_join_from_middle as cut
from v03_d_search_paths import get_anchor, paths
from v03_c_middle_probability import invround,roundf


class CutpointModel(unittest.TestCase):
    def test_symbolic_inverse_round_vs_concrete(self):
        keys,_=get_anchor()
        for t in range(16):
            pt=[(t*13+3*j*j+j)%16 for j in range(16)]
            key=keys[t%4][(t+11)%22]
            out=roundf(pt,key)
            self.assertEqual(invround(out,key),pt)
            recovered=cut.sym_inverse([z3.BitVecVal(v,4) for v in out],key)
            self.assertEqual([z3.simplify(x).as_long() for x in recovered],pt)

    def test_frozen_join_boundaries(self):
        upper,lower=paths()
        self.assertEqual(upper[0],"0000000000000200")
        self.assertEqual(upper[8],"2000000000000000")
        self.assertEqual(lower[0],"0000000000000004")
        self.assertEqual(lower[8],"00A0000000000000")

    def test_cutpoint_upper_is_affine_under_fixed_diff(self):
        a=[z3.BitVecVal(v,4) for v in range(16)]
        b=cut.xor_with(a,[2]+[0]*15)
        self.assertEqual([z3.simplify(x).as_long() for x in b],[2]+list(range(1,16)))

if __name__=="__main__":
    unittest.main()
