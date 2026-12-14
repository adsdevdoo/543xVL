import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from shapely import box, unary_union, GeometryCollection
from engineering.cam_connectivity import Connectivity,compare,copper_geometry
from gerbonara import GerberFile
from engineering.routing import net_metrics

class CopperTests(unittest.TestCase):
    def test_clear_gerber_moat_separates_inner_flash(self):
        raw='G04 synthetic clear moat*\n%FSLAX46Y46*%\n%MOMM*%\n%ADD10C,2*%\n%ADD11C,1*%\n%ADD12C,0.2*%\nD10*\nX0Y0D03*\n%LPC*%\nD11*\nX0Y0D03*\n%LPD*%\nD12*\nX0Y0D03*\nM02*\n'
        g=Connectivity({1:copper_geometry(GerberFile.from_string(raw))},[])
        r=compare(g,[('outside','A',.8,0,[1],0),('inside','B',0,0,[1],0)])
        self.assertFalse(r['shorts']);self.assertFalse(r['missing_endpoints'])
    def test_cut_and_bridge(self):
        endpoints=[('a','A',0,0,[1],0),('b','A',4,0,[1],0),('c','B',2,2,[1],0)]
        horizontal=box(-.1,-.1,4.1,.1);other=box(1.9,1.9,2.1,2.1)
        def check(g):return compare(Connectivity({1:g},[]),endpoints)
        self.assertFalse(check(unary_union([horizontal,other]))['shorts'])
        self.assertTrue(check(unary_union([horizontal,other,box(1.95,0,2.05,2)]))['shorts'])
        self.assertTrue(check(unary_union([horizontal.difference(box(1,-1,2,1)),other]))['opens'])
    def test_plated_hole_and_separate_layers(self):
        layers={1:box(-1,-1,1,1),2:box(-1,-1,1,1)}
        endpoints=[('a','A',0,0,[1],0),('b','A',0,0,[2],0)]
        self.assertTrue(compare(Connectivity(layers,[]),endpoints)['opens'])
        self.assertFalse(compare(Connectivity(layers,[(0,0,.3)]),endpoints)['opens'])
        self.assertTrue(Connectivity({1:layers[1],2:GeometryCollection()},[(0,0,.3)]).missing_barrels)
    def test_declared_net_tie(self):
        g=Connectivity({1:box(-1,-1,1,1)},[])
        r=[('a','GND',0,0,[1],0),('b','GNDA',.5,0,[1],0)]
        self.assertTrue(compare(g,r)['shorts'])
        self.assertFalse(compare(g,r,[['GND','GNDA']])['shorts'])
    def test_routing_tee(self):
        tracks=[{'start':[0,0],'end':[4,0],'side':'F','width':.2},{'start':[2,0],'end':[2,3],'side':'F','width':.2}]
        result=net_metrics(tracks,[])
        self.assertEqual(result['network_track_mm'],7)
        self.assertEqual(result['centreline_branch_junctions'],1)
