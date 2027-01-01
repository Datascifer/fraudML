import pathlib, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
from preprocess import decode_transfer,TOKENS,TRANSFER,ZERO,num,event_key,canonical_address
class TestEvidence(unittest.TestCase):
    def fixture(self,amount):
        tok=next(k for k,v in TOKENS.items() if v[0]=="DAI")
        address="0x"+"0"*24+"ab"*20
        return {"address":tok,"topics":[TRANSFER,"0x"+"0"*64,address],
                "data":"0x"+format(amount,"064x"),"transaction_hash":"hash","log_index":1,
                "block_number":10,"block_hash":"block","block_timestamp":None}
    def test_exact_uint256(self):
        for x in (0,1,2**53+1,10**18+1,2**256-1):
            d=decode_transfer(self.fixture(x))
            self.assertEqual(int(d["raw_amount"]),x)
            self.assertEqual(d["event_type"],"mint")
            self.assertEqual(d["from_address"],ZERO)
            self.assertEqual(d["decimals"],18)
    def test_bad_abi_data(self):
        r=self.fixture(1);r["data"]="0x123"
        with self.assertRaises(ValueError):decode_transfer(r)
    def test_nontransfer(self):
        r=self.fixture(1);r["topics"]=["0x123"]
        self.assertIsNone(decode_transfer(r))
    def test_bad_topics(self):
        r=self.fixture(1);r["topics"].append("0x123")
        with self.assertRaises(ValueError):decode_transfer(r)
    def test_null_separate_from_zero(self):
        self.assertIsNone(num(""));self.assertIsNone(num(None));self.assertEqual(num("0"),0)
    def test_canonical_address(self):
        address="0x"+"Ab"*20
        self.assertEqual(canonical_address(address),address.lower())
        self.assertEqual(canonical_address("0x"+"0"*24+"Ab"*20),address.lower())
        with self.assertRaises(ValueError):canonical_address("0x"+"1"*24+"ab"*20)
    def test_key(self):
        self.assertEqual(event_key({"transaction_hash":"x","log_index":2}),("x",2))
if __name__=="__main__":unittest.main()
