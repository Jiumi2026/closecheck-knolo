import unittest
from copy import deepcopy
from closecheck import review,RULES
def journal(i,ref=None,values=(100,-100),day='2026-11-30',entity='DEMO-A',currency='USD'):
    return {'id':i,'ref':ref or i,'date':day,'lines':[{'amount':v,'entity':entity,'currency':currency} for v in values]}
def run(js,proof=RULES): return review(js,'DEMO-A','USD','2026-11-01','2026-11-30',proof)
class Test(unittest.TestCase):
    def test_pass(self): self.assertEqual(run([journal('a')])[0]['status'],'ADMIT')
    def test_cutoff_start(self): self.assertEqual(run([journal('a',day='2026-11-01')])[0]['status'],'ADMIT')
    def test_cutoff_before(self): self.assertEqual(run([journal('a',day='2026-10-31')])[0]['reasons'],['CUTOFF'])
    def test_cutoff_after(self): self.assertEqual(run([journal('a',day='2026-12-01')])[0]['reasons'],['CUTOFF'])
    def test_entity(self): self.assertEqual(run([journal('a',entity='DEMO-B')])[0]['reasons'],['ENTITY'])
    def test_currency(self): self.assertEqual(run([journal('a',currency='EUR')])[0]['reasons'],['ENTITY'])
    def test_cross_offset(self): self.assertEqual([r['reasons'] for r in run([journal('a',values=(100,-99)), journal('b',values=(99,-100))])],[['BALANCE'],['BALANCE']])
    def test_duplicate(self): self.assertEqual([r['reasons'] for r in run([journal('a','same'),journal('b','same')])],[['DUPLICATE'],['DUPLICATE']])
    def test_ineligible_not_duplicate(self): self.assertEqual(run([journal('a','same'),journal('b','same',day='2026-12-01')])[0]['status'],'ADMIT')
    def test_multiple_reasons(self): self.assertEqual(run([journal('a',values=(100,-99),currency='EUR',day='2026-12-01')])[0]['reasons'],['ENTITY','BALANCE','CUTOFF'])
    def test_proof_missing(self): self.assertRaises(ValueError,run,[journal('a')],RULES[:-1])
    def test_bad_date(self): self.assertRaises(ValueError,run,[journal('a',day='2026-11-31')])
    def test_noncanonical_date(self): self.assertRaises(ValueError,run,[journal('a',day='20261130')])
    def test_float(self): self.assertRaises(ValueError,run,[journal('a',values=(100.0,-100))])
    def test_bool(self): self.assertRaises(ValueError,run,[journal('a',values=(True,-1))])
    def test_overflow(self): self.assertRaises(ValueError,run,[journal('a',values=(2**53,-2**53))])
    def test_repeat_id(self): self.assertRaises(ValueError,run,[journal('a'),journal('a')])
    def test_empty_lines(self):
        j=journal('a');j['lines']=[];self.assertRaises(ValueError,run,[j])
    def test_missing_ref(self):
        j=journal('a');j['ref']='  ';self.assertRaises(ValueError,run,[j])
    def test_invariant_permutation(self):
        js=[journal('a','same'),journal('b','same'),journal('c'),journal('d',day='2026-12-01')]
        self.assertEqual({x['id']: x['status'] for x in run(js)},{x['id']: x['status'] for x in run(list(reversed(js)))})
if __name__=='__main__': unittest.main()
