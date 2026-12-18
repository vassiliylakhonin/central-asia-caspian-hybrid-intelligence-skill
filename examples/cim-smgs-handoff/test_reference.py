import unittest
from pathlib import Path
from inspect_annex import inspect

class ReferenceTests(unittest.TestCase):
    def test_annex_is_read_without_inference(self):
        source = Path(__file__).with_name('Annex9.xml')
        if not source.is_file():
            self.skipTest('Annex9.xml is not bundled; see README.md for the optional public reference')
        r = inspect(source.read_bytes())
        self.assertTrue(r["is_exact_public_annex9"])
        self.assertEqual(r["headers"]["document_id"],{"state":"present","value":"111111"})
        self.assertEqual(r["headers"]["consignee"],{"state":"present","value":"ConsigneeName0"})
        self.assertEqual(r["goods"][0]["gross_mass"],{"state":"blank"})
        self.assertEqual(r["goods"][0]["other_weight_not_used_as_gross_mass"]["state"],"present")
        self.assertEqual(r["goods"][0]["documented_stable_line_key"],"not_available")
        self.assertFalse(r["emits_comparator_input"])
    def test_ambiguous_id_not_accepted(self):
        data=b'<CIM-SMGSConsignmentNote><ConsignmentNumber>0001</ConsignmentNumber><ConsignmentNumber>0002</ConsignmentNumber></CIM-SMGSConsignmentNote>'
        self.assertEqual(inspect(data)["headers"]["document_id"],{"state":"ambiguous","matches":2})
    def test_different_profile_not_silently_accepted(self):
        with self.assertRaisesRegex(ValueError,"Unsupported root"):
            inspect(b'<CIM-SMGSConsignmentNote xmlns="urn:example:other-profile"/>')
    def test_untrusted_dtd_rejected(self):
        with self.assertRaisesRegex(ValueError,"DTD"):
            inspect(b'<!DOCTYPE CIM-SMGSConsignmentNote><CIM-SMGSConsignmentNote/>')

if __name__=="__main__": unittest.main()
