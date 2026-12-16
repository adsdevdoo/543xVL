import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from release.classify_changes import classify
class DependencyTests(unittest.TestCase):
    def test_docs(self):
        r=classify(['README.md','web/template.html']);self.assertFalse(r['dos']);self.assertFalse(r['cad'])
    def test_rom(self):
        r=classify(['rom/src/alpine-1.10b/BIOS.ASM']);self.assertTrue(r['dos']);self.assertFalse(r['cad'])
    def test_cad(self):
        r=classify(['kicad/GD5434.kicad_pcb']);self.assertTrue(r['cad']);self.assertFalse(r['dos'])
    def test_full(self):
        for path in ['.github/workflows/release-checks.yml','unexpected.lock']:
            r=classify([path]);self.assertTrue(r['dos'] and r['cad'])
    def test_packaging_does_not_rebuild_unchanged_hardware_or_dos(self):
        r=classify(['release/version.json','release/pcb_archive.py','release/bundle.py','release/classify_changes.py'])
        self.assertFalse(r['dos']);self.assertFalse(r['cad']);self.assertTrue(r['documents'])
    def test_packaging_does_not_hide_changed_inputs(self):
        r=classify(['release/version.json','rom/build_rom.py','gerber/543xVL-007-FABRICATION.txt'])
        self.assertTrue(r['dos']);self.assertTrue(r['cad'])
    def test_manual_full_check(self):
        r=classify(['readme.md'],force=True);self.assertTrue(r['dos'] and r['cad'])
