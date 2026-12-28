# SPDX-License-Identifier: MIT
"""Focused acceptance tests. Baseline is expected to fail, candidate should pass."""
import unittest
from probes import *
from early_lantern import case
import retail

class Hollowmere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=retail.setup()
    def test_01_entry_and_nave(self):
        L=playtest.script(str(OUT))
        stop=L.index('echo IV start')
        cart=OUT/'source.sav'
        run('checkpoint',L[:stop]+act(10,'SELECT')+tp(10.5,5.5,270)+['run 80']+st('at_nave'),save=str(cart))
        seqs=[]
        for o in (32,288):
            slot=cart.read_bytes()[o:o+220]
            self.assertEqual(savecheck.checksum(slot[:218]),int.from_bytes(slot[218:220],'little'))
            seqs.append((slot[4],slot[7],slot[21]))
        with self.subTest(phase='slot rotation'):
            self.assertEqual(seqs,[(3,3,6),(3,3,7)])
        events=hm.boot()[:4]+['run 650']+st('cold')+fields('pos','32@g_player','32@g_player+4','8@g_cr')
        d=run('resume_nave',events,rom=paths.RELEASE_ROM,save=str(cart))
        with self.subTest(phase='nave'):
            self.assertEqual(d['cold'][:3],[3,3,211])
            self.assertEqual(d['pos'],[688128,360448,hm.CR_PRAY])
        cart.unlink()
        run('entry',L[:stop]+st('at_entry'),save=str(cart))
        d=run('resume_entry',events,rom=paths.RELEASE_ROM,save=str(cart))
        with self.subTest(phase='stairhead'):
            self.assertEqual(d['cold'][:3],[3,3,205])
            self.assertEqual(d['pos'],[58880,353792,hm.CR_PRAY])
    def test_02_retail_early_press(self):
        turns=retail.aim(self.s)
        for t in (360,364,367):
            with self.subTest(vblanks=t):
                d,headers=retail.replay(self.s,t,turns)
                self.assertEqual(d['far'][3], 2)
                self.assertTrue(4.1 < d['far'][1] / 65536 < 4.9)
                self.assertLess(d['far'][0], 1.4 * 65536)
                # The first probe can catch the frozen handoff. Check both
                # poses explicitly, then insist on the same live stairhead
                # immediately after A and eight seconds later in every case.
                if t == 360 and d['before'][6] == hm.GS_EXIT:
                    self.assertEqual(d['before'][:3],d['far'][:3])
                    self.assertEqual(d['before'][3],3)
                    self.assertEqual(d['before'][6:9],[hm.GS_EXIT,hm.CR_OFF,1])
                else:
                    self.assertEqual(d['before'][:4],[58880,353792,49152,3])
                    self.assertEqual(d['before'][6:9],[hm.GS_PLAY,hm.CR_PRAY,0])
                for phase in ('pressed','after'):
                    self.assertEqual(d[phase][:4],[58880,353792,49152,3])
                    self.assertEqual(d[phase][6:9],[hm.GS_PLAY,hm.CR_PRAY,0])
                self.assertEqual(headers,['33574c48','33574c48'])
    def test_03_spawn_window(self):
        # A new asset layout can move the handoff by a refresh. Press A
        # on every refresh across it, including both sides of the transition.
        states = []
        for t in range(272,283):
            with self.subTest(vblanks=t):
                d=run(f'early_{t}',case(t))
                self.assertEqual(d['before'][0],3)
                state=d['before'][-1]
                states.append(state)
                self.assertIn(state,(hm.CR_OFF,hm.CR_PRAY))
                if state == hm.CR_PRAY:
                    self.assertEqual(d['before'][1:5],[58880,353792,688128,98304])
                self.assertEqual(d['pressed'][-1],hm.GS_PLAY)
                self.assertEqual(d['after'],[hm.GS_PLAY,0])
        self.assertEqual(states[0],hm.CR_OFF)
        self.assertEqual(states[-1],hm.CR_PRAY)
        self.assertEqual(states,sorted(states))
    def test_04_catch_requires_open_path(self):
        for x,y,expected in [(8.5,4.75,hm.GS_PLAY),(7.5,4.75,hm.GS_PLAY),(8.5,4.25,hm.GS_DEAD)]:
            with self.subTest(x=x,y=y):
                d=run(f'catch_{x}_{y}',at(0)+tp(x,y,90)+spawn(.5,hm.CR_CHASE,0)+['run 10']+st('after'))
                self.assertEqual(d['after'][6],expected)
    def test_05_rear_is_rear(self):
        for angle in (0,1024):
            with self.subTest(angle=angle):
                L=at(0)+tp(2.5,4.5,0)+spawn(6,hm.CR_PATROL,0)+['run 4','poke8 {g_cr} 2','poke32 {g_cr+4} 557056','poke32 {g_cr+8} 294912',f'poke16 {{g_cr+12}} {angle}',f'poke16 {{g_cr+80}} {angle}','poke16 {g_cr+48} 0','poke16 {g_cr+34} 100','run 5']
                d=run(f'vision_{angle}',L+fields('perception','16@g_cr+48','8@g_cr'))
                self.assertEqual(d['perception'],[0,hm.CR_PATROL])
if __name__=='__main__':
    unittest.main(verbosity=2)
