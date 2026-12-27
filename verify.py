"""Verify a fresh Meko sandbox. Creates one new datapack and leaves it for inspection."""
import json, os, statistics, subprocess, time, uuid
from pathlib import Path

def main():
    os.environ['IQ_PACK']='incident-iq-'+uuid.uuid4().hex[:10]
    import app
    if app.LOCAL:
        raise SystemExit('Live verification requires Meko')
    subprocess.run(['meko-cli','create_datapack',app.PACK], check=True)
    rows=[]
    for i in range(36):
        r=app.handle(i,i<6)
        for _ in range(5):
            if i<6 or r['source']:
                break
            time.sleep(1)
            r=app.handle(i)
        rows.append(r)
        print(json.dumps(r),flush=True)
    Path('live.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    assert all(r['approved'] and not r['source'] for r in rows[:6])
    assert all(r['source'] and r['source']['id']==401+i%6 for i,r in enumerate(rows[6:]))
    for group in [rows[:6],rows[6:]]:
        print('n',len(group),'mean ms',statistics.mean(r['ms'] for r in group),
              'mean tokens',statistics.mean(r['tokens'] for r in group))
    print('PASS: six approvals and thirty correct matches')
if __name__=='__main__':
    main()
