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
        for path in ['release/version.json','.github/workflows/release-checks.yml','unexpected.lock']:
            r=classify([path]);self.assertTrue(r['dos'] and r['cad'])
