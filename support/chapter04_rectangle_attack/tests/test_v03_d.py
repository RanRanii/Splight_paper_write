"""Regression tests for frozen D-01/D-02 instance semantics and real cipher."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(SCRIPTS))
import z3
import v03_d_baseline as d1
import v03_d_search_paths as d2
from v03_c_fourpath_verify import symbolic_round
from v03_c_middle_probability import roundf
from v03_model import _module,_params


class FrozenInstance(unittest.TestCase):
    def test_outer_trail_endpoints_and_lengths(self):
        source,upper,lower=d1.get_paths()
        P={"upper":d1.exact_path_data(upper,2),"lower":d1.exact_path_data(lower,12)}
        self.assertEqual(P["upper"]["x_differences"][0],"0000000000000200")
        self.assertEqual(P["upper"]["x_differences"][-1],"2000000000000000")
        self.assertEqual(P["lower"]["x_differences"][0],"0000000000000004")
        self.assertEqual(P["lower"]["x_differences"][-1],"00A0000000000000")
        self.assertEqual(len(P["upper"]["x_differences"]),9)
        self.assertEqual(len(P["lower"]["x_differences"]),9)
        self.assertEqual(P["upper"]["round_offset"],2)
        self.assertEqual(P["lower"]["round_offset"],12)

    def test_legacy_state_vs_schedule_weights_not_merged(self):
        _,upper,lower=d1.get_paths()
        self.assertEqual(sum(-int(x) for x in d1.exact_path_data(upper,2)["round_state_weight"]),8)
        self.assertEqual(sum(-int(x) for x in d1.exact_path_data(upper,2)["round_key_schedule_weight"]),0)
        self.assertEqual(sum(-int(x) for x in d1.exact_path_data(lower,12)["round_state_weight"]),14)
        self.assertEqual(sum(-int(x) for x in d1.exact_path_data(lower,12)["round_key_schedule_weight"]),4)

    def test_anchor_real_schedule_matches_all_external_edges(self):
        source,upper,lower=d1.get_paths()
        P={"upper":d1.exact_path_data(upper,2),"lower":d1.exact_path_data(lower,12)}
        self.assertTrue(d1.validate_real_witness(P)["actual_external_schedule_matches_both_upper_and_lower_edges"])

    def test_new_middle_has_upper_zero(self):
        keysets,masters=d2.get_anchor()
        for i in (10,11):
            self.assertEqual(d2.hexs(d2.xors(keysets[0][i],keysets[1][i])),"00000000")
            self.assertEqual(d2.hexs(d2.xors(keysets[2][i],keysets[3][i])),"00000000")
        self.assertEqual(d2.hexs(d2.xors(keysets[0][10],keysets[2][10])),"00000000")
        self.assertEqual(d2.hexs(d2.xors(keysets[0][11],keysets[2][11])),"00002000")

    def test_symbolic_round_matches_concrete(self):
        keys,masters=d2.get_anchor()
        for t in range(8):
            input_state=[(t*7+j*3+(j*j))%16 for j in range(16)]
            rk=keys[t%4][(t+2)%22]
            symbolic=symbolic_round([z3.BitVecVal(v,4) for v in input_state],rk)
            concrete=roundf(input_state,rk)
            self.assertEqual([z3.simplify(x).as_long() for x in symbolic],concrete)

    def test_archived_c02_middle_has_eight_slices(self):
        rec=d2.verify_local_middle()
        self.assertEqual(len(rec),8)
        self.assertEqual({t["theta"] for t in rec},{"0","1","2","3","8","9","A","B"})
        self.assertTrue(all(x["replay"]=="PASS" for x in rec))

if __name__=="__main__":
    unittest.main()
