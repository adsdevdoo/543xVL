import tempfile, unittest
from pathlib import Path
from pack_flash import pack

class FlashBanks(unittest.TestCase):
    def test_order_and_validation(self):
        def bank(value):
            b=bytearray([value]*32768);b[:3]=bytes.fromhex('55 AA 40');b[-1]=0;b[-1]=(-sum(b))%256;return bytes(b)
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/'a.bin';b=Path(tmp)/'b.bin';a.write_bytes(bank(0x11));b.write_bytes(bank(0x22))
            self.assertEqual(pack(a),a.read_bytes()*2)
            self.assertEqual(pack(a,b),a.read_bytes()+b.read_bytes())
            for bad in [b'\0'*32768,bank(1)[:-1],bank(2)*2,bytes.fromhex('55 AA 40')+b'\0'*32765]:
                b.write_bytes(bad)
                with self.assertRaises(ValueError):pack(a,b)

if __name__=='__main__':unittest.main()
