import json,sys
for l in open(sys.argv[1]):
    try: d=json.loads(l)
    except Exception: continue
    t=d.get('type')
    if t=='assistant':
        for c in d['message']['content']:
            if c.get('type')=='text': print('TEXT',c['text'][:500].replace('\n',' | '))
            if c.get('type')=='tool_use': print('TOOL',c['name'])
    elif t=='system' and 'hook' in str(d.get('subtype')): print('HOOK',json.dumps(d)[:600])
    elif t=='user': print('USER',json.dumps(d['message']['content'])[:500])
    elif t=='result': print('RESULT',str(d.get('result'))[:500])
