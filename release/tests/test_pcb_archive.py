from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'assembly'))
from pcb_archive import ROOT,NAME,LAYERS,payloads,inspect,verify
from generate import generate


class UniversalPCBTests(unittest.TestCase):
    def test_both_packages_order_same_checked_pcb(self):
        self.assertEqual(generate({'u7':'dw'})['gerber'],NAME)
        self.assertEqual(generate({'u7':'ns'})['gerber'],NAME)
        verify()
        files=inspect(ROOT/'gerber'/NAME)
        self.assertTrue(set(LAYERS)<=set(files))
        self.assertFalse(any(n.endswith(('.gtp','.gbp')) for n in files))

    def test_different_copper_and_extra_paste_are_rejected(self):
        dw=ROOT/'gerber/543xVL-007-U7-DW.zip';ns=ROOT/'gerber/543xVL-007-U7-NS.zip'
        with tempfile.TemporaryDirectory() as directory:
            bad=Path(directory)/'different-copper.zip'
            with ZipFile(ns) as source,ZipFile(bad,'w') as target:
                for n in source.namelist():
                    data=source.read(n)
                    if n=='GD5434-F_Cu.gtl':
                        data=data.replace(b'D03*',b'D01*',1)
                        self.assertNotEqual(data,source.read(n))
                    target.writestr(n,data)
            with self.assertRaisesRegex(ValueError,'geometry differs'):
                payloads(dw,bad)
            pasted=Path(directory)/'unexpected-paste.zip'
            with ZipFile(ROOT/'gerber'/NAME) as source,ZipFile(pasted,'w') as target:
                for n in source.namelist():target.writestr(n,source.read(n))
                target.writestr('GD5434-F_Paste.gtp',b'not a PCB layer')
            with self.assertRaisesRegex(ValueError,'without paste'):
                inspect(pasted)


if __name__=='__main__':unittest.main()
