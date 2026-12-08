import copy
import itertools
import unittest
from check import compare
from fixtures import BASE

class TestInvariants(unittest.TestCase):
    def test_every_order(self):
        for left,right in itertools.product(itertools.permutations(BASE["lines"]),repeat=2):
            self.assertEqual(compare(dict(BASE,lines=list(left)),dict(BASE,lines=list(right))),[])
    def test_single_fault_is_visible_at_every_position(self):
        for order in itertools.permutations(BASE["lines"]):
            for pos in range(len(order)):
                for value in ("0","123","100000000000000000000000.000000000001"):
                    altered=copy.deepcopy(list(order))
                    altered[pos]["mass"]["value"]=value
                    self.assertEqual([f["label"] for f in compare(BASE,dict(BASE,lines=altered))],
                                     ["mass_changed:"+order[pos]["line_id"]])
    def test_permutation_does_not_hide_removed_line(self):
        for removed in BASE["lines"]:
            rest=[x for x in BASE["lines"] if x is not removed]
            for order in itertools.permutations(rest):
                self.assertEqual([f["label"] for f in compare(BASE,dict(BASE,lines=list(order)))],
                                 ["output.line_missing:"+removed["line_id"]])
    def test_unknown_pairing_never_clear(self):
        no_key=copy.deepcopy(BASE)
        del no_key["lines"][0]["line_id"]
        no_key["lines"][1]["mass"]["value"]="17"
        fs=compare(BASE,no_key)
        self.assertEqual([x["label"] for x in fs],["output.line_id_invalid:0"])

if __name__=="__main__": unittest.main()
