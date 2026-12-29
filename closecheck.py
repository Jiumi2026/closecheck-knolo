"""A fictional, deterministic month-close preflight. Not accounting advice."""
from collections import Counter
from datetime import date
MAX = 2**53-1
RULES = ('ENTITY', 'BALANCE', 'CUTOFF', 'DUPLICATE')

def canonical_day(s):
    if type(s) is not str:
        raise ValueError("date must be ISO YYYY-MM-DD")
    d=date.fromisoformat(s)
    if s != d.isoformat(): raise ValueError("date must be canonical")
    return d

def review(journals, entity, currency, start, end, verified_rules):
    """No admission without every verified rule; only returns review decisions."""
    if set(verified_rules)!=set(RULES): raise ValueError("missing required verified rules")
    start,end=canonical_day(start),canonical_day(end)
    if start>end: raise ValueError("inverted period")
    if not isinstance(journals,list): raise ValueError("journals must be a list")
    ids=set(); result=[]
    for j in journals:
        if not isinstance(j,dict): raise ValueError("invalid journal")
        jid,ref=j.get('id'),j.get('ref')
        if not isinstance(jid,str) or not jid or jid in ids: raise ValueError("duplicate/invalid journal ID")
        if not isinstance(ref,str) or not ref.strip(): raise ValueError("missing external reference")
        ids.add(jid)
        lines=j.get('lines')
        if not isinstance(lines,list) or len(lines)<2: raise ValueError("journal needs at least two lines")
        reasons=[]
        if any(not isinstance(l,dict) for l in lines): raise ValueError("invalid line")
        if any(type(l.get('amount')) is not int or abs(l['amount'])>MAX for l in lines): raise ValueError("unsafe minor units")
        if any(l.get('entity')!=entity or l.get('currency')!=currency for l in lines): reasons.append('ENTITY')
        if sum(l['amount'] for l in lines)!=0: reasons.append('BALANCE')
        day=canonical_day(j.get('date'))
        if not start<=day<=end: reasons.append('CUTOFF')
        result.append({'id':jid,'ref':ref,'reasons':reasons,'net':sum(l['amount'] for l in lines)})
    counts=Counter(r['ref'] for r in result if not r['reasons'])
    for r in result:
        if not r['reasons'] and counts[r['ref']]>1: r['reasons'].append('DUPLICATE')
        r['status']='HOLD' if r['reasons'] else 'ADMIT'
    return result
