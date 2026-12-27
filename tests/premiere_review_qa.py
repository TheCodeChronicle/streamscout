import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from premiere_review import review
class ReviewTests(unittest.TestCase):
    def test_missing_evidence(self):
        row={"id":"a","t":"Example","s":"Example service","d":"2027-01-01","status":"Confirmed","kind":"New"}
        self.assertEqual(review([row])["review_needed"],1)
    def test_structured_evidence(self):
        row={"id":"a","t":"Example","s":"Example service","d":"2027-01-01","status":"Confirmed","kind":"New","premiereEvidence":{"scope":"first-us-streaming","originalDate":"2027-01-01","originalService":"Example service","sourceUrl":"https://example.com/announcement","sourceName":"Example source","verifiedOn":"2026-01-01"}}
        self.assertEqual(review([row])["evidence_fields_valid"],1)
        row["premiereEvidence"]["originalService"]="Different service"
        self.assertEqual(review([row])["review_needed"],1)
if __name__=="__main__": unittest.main()
