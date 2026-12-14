"""Offline dependency and classroom reuse audit. Python 3.10+, stdlib only."""
from collections import defaultdict
import json, sys

def audit(items, contexts, reviews=None):
    """Return one finding per item. Passing structural checks never authorizes reuse."""
    reviews = reviews or {}
    index = {}
    groups = defaultdict(list)
    for item in items:
        uid = item['id']
        if not uid or uid in index:
            raise ValueError('Missing or duplicate id')
        index[uid] = item
        groups[item['root']].append(item)
    if reviews.keys() - index.keys():
        raise ValueError('Unknown review id')
    for root, group in groups.items():
        pages = sorted({i['page'] for i in group})
        assets = sorted({i['image'] for i in group if i.get('image')})
        shared = sorted({k for i in group for k in i.get('contexts', [])})
        bad = set()
        for i in group:
            if not i.get('image') or i.get('image_ok') is not True:
                bad.add('image')
            if not i.get('has_text'):
                bad.add('text')
            if root not in index or index[root]['root'] != root or index[root].get('parent'):
                bad.add('root')
            n = i
            seen = set()
            while n['id'] != root:
                if n['id'] in seen:
                    bad.add('cycle')
                    break
                seen.add(n['id'])
                n = index.get(n.get('parent'))
                if not n or n['root'] != root:
                    bad.add('parent')
                    break
        if any(contexts.get(x) is not True for x in shared):
            bad.add('context')
        for i in group:
            risks = []
            if i.get('fallback'):
                risks.append('fallback')
            if len(pages)>1:
                risks.append('multi_page')
            if shared:
                risks.append('shared')
            if i.get('shared_image'):
                risks.append('shared_image')
            if not i.get('has_answer'):
                risks.append('answer_unverified')
            if not i.get('has_tag'):
                risks.append('tag_unverified')
            r = reviews.get(i['id'], {})
            decision = r.get('decision','pending')
            if r and (decision not in list('ABCDE') or not r.get('evidence') or not r.get('needs')):
                raise ValueError('Incomplete review')
            if decision=='A' and not r.get('prompt','').strip():
                raise ValueError('Missing standalone prompt')
            if bad:
                decision='E'
            yield dict(id=i['id'],root=root,pages=pages,images=assets,contexts=shared,
                       errors=sorted(bad),risks=risks,decision=decision,
                       text_ready=decision=='A' and r.get('answer_checked') is True,
                       image_ready=decision=='B' and r.get('clean_single_image') is True and r.get('answer_checked') is True)

if __name__=='__main__':
    with open(sys.argv[1],encoding='utf8') as f:
        data=json.load(f)
    print(json.dumps(list(audit(**data)),ensure_ascii=False,indent=2))
