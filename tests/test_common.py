import sys, unittest, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from common import age,date
class TestCommon(unittest.TestCase):
    def test_date(self): self.assertEqual(date("2020-01-01T00:00:00Z").year,2020)
    def test_age(self): self.assertGreater(age("2020-01-01T00:00:00Z"),0)
if __name__=="__main__": unittest.main()
