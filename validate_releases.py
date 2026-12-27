#!/usr/bin/env python3
"""Offline, non-mutating release validation and coverage report."""
import argparse, collections, datetime, json, re, sys, unicodedata
from pathlib import Path
from urllib.parse import urlsplit
def norm(v):
    return ''.join(c for c in unicodedata.normalize('NFKD',v or '').casefold() if c.isalnum())
def audit(data, services):
    errors=[]; warnings=[]; counts=collections.Counter(); ids=set(); groups=collections.defaultdict(list)
    rows=data.get('titles')
    if not isinstance(rows,list): return {'errors':['titles must be a list']}
    for i,x in enumerate(rows):
        if not isinstance(x,dict): errors.append(f'row {i}: not an object'); continue
        ident=x.get('id',''); label=ident or f'row {i}'
        if not isinstance(ident,str) or not re.fullmatch(r'[A-Za-z0-9_-]+',ident): errors.append(f'{label}: invalid id')
        elif ident in ids: errors.append(f'{label}: duplicate id')
        ids.add(ident)
        for k in ('t','s','type','status','url','v'):
            if not isinstance(x.get(k),str) or not x[k].strip(): errors.append(f'{label}: missing {k}')
        if x.get('s') not in services: errors.append(f'{label}: unknown service')
        if x.get('type') not in ('Movie','Series','Documentary','Special'): errors.append(f'{label}: invalid type')
        if x.get('status') not in ('Confirmed','Reported','Estimated','Rumored'): errors.append(f'{label}: invalid status')
        d=x.get('d')
        if not isinstance(d,str) or len(d) not in (0,4,7,10): errors.append(f'{label}: invalid date')
        elif d:
            try:
                datetime.date.fromisoformat(d+{4:'-01-01',7:'-01',10:''}[len(d)])
                if x.get('dp')!={4:'year',7:'month',10:'exact'}[len(d)]: errors.append(f'{label}: date precision mismatch')
            except ValueError: errors.append(f'{label}: invalid calendar date')
        elif x.get('dp'): errors.append(f'{label}: unexpected precision for undated title')
        try:
            u=urlsplit(x.get('url',''))
            if u.scheme not in ('https','http') or not u.hostname: raise ValueError()
        except (ValueError,TypeError): errors.append(f'{label}: invalid source URL')
        try: datetime.date.fromisoformat(x.get('v',''))
        except (ValueError,TypeError): errors.append(f'{label}: invalid verification date')
        counts[x.get('s','unknown')]+=1
        groups[(norm(x.get('t')),norm(x.get('season')),norm(x.get('type')))].append(label)
        if x.get('kind') not in ('New','Returning'): errors.append(f'{label}: non-premiere record')
    for group in groups.values():
        if len(group)>1: errors.append('Duplicate premiere: '+', '.join(group))
    return {'total':len(rows),'errors':errors,'warnings':warnings,'platform_counts':dict(sorted(counts.items())),'empty_platforms':sorted(set(services)-set(counts)),'undated':sum(not x.get('d') for x in rows),'confirmed':sum(x.get('status')=='Confirmed' for x in rows),'missing_poster':sum(not x.get('poster') for x in rows),'note':'Missing posters refer to the inspected feed, not necessarily Render build output. Source URLs are structurally checked, not verified online.'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--feed',default='releases.json');p.add_argument('--html',default='index.html');a=p.parse_args()
    data=json.loads(Path(a.feed).read_text(encoding='utf-8'))
    html=Path(a.html).read_text(encoding='utf-8')
    services=json.loads(re.search(r'var SV=(\[[^\n]+\]);',html).group(1))
    result=audit(data,services)
    embedded=json.loads(re.search(r'var DB=(\{[^\n]+\});',html).group(1))
    if embedded != data: result['errors'].append('Embedded and external feed contents differ')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return bool(result['errors'])
if __name__=='__main__': sys.exit(main())
