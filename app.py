"""IncidentIQ: deterministic support agents sharing a Meko datapack."""
import json, re, subprocess, os, time, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

CASES = [
 ('Checkout','EU cards time out during 3DS','Issuer callback stalls','Compare callback latency by issuer','Route affected checkouts to the verified challenge fallback.'),
 ('Identity','SSO returns a redirect loop','Sign-in cycles back to login','Compare ACS URL with tenant metadata','Refresh the stale SAML callback configuration.'),
 ('Exports','CSV downloads stop at 10k rows','Large export is incomplete','Check synchronous export limits','Use the asynchronous bulk export job.'),
 ('Billing','VAT ID rejected on invoice','Tax identifier fails validation','Check country prefix and spacing','Normalize the VAT prefix before validation.'),
 ('Webhooks','Partner receives duplicate events','Two deliveries for one order','Compare event IDs across retries','Deduplicate deliveries by event ID.'),
 ('Search','New products absent from results','Catalog search misses recent items','Inspect indexing queue lag','Replay the missing catalog update in the indexer.')]
TICKETS=[dict(id=401+i,agent=['Mira','Theo','Ada'][i//6%3],service=c[0],
              issue=c[1+i//6%2],region=['Berlin','Dublin','Mumbai'][i//12])
         for i in range(36) for c in [CASES[i%6]]]
PACK=os.getenv('IQ_PACK','incident-iq')
LOCAL='--fixture' in sys.argv
cache=[]
def meko(command,text):
    args=['meko-cli',command,text,'--datapack',PACK,'--json']
    if command=='search':
        args+=['--limit','8']
    result=subprocess.run(args,capture_output=True,text=True,timeout=60)
    if result.returncode:
        print(result.stderr,file=sys.stderr)
        result.check_returncode()
    return json.loads(result.stdout)

def handle(i,approve=False):
    start=time.perf_counter()
    t=TICKETS[i]
    service,a,b,check,fix=CASES[i%6]
    query=f"IncidentIQ {service} {t['issue']} {a}"
    hits=cache if LOCAL else meko('search',query)
    memories = hits if LOCAL else [m['memory'] for m in (hits['results'].get('memory') or [])]
    matched_rank = None
    source=None
    for ticket in TICKETS:
        if ticket['service']!=service: continue
        marker=f"IQ1 approved #{ticket['id']} by {ticket['agent']} | {service} | {fix}"
        matched_rank = next((rank for rank, note in enumerate(memories, 1)
                             if note.startswith(marker + ' Symptoms: ')), None)
        if matched_rank:
            source=ticket
            break
    steps=['Search shared context','Check service and approved remedy']
    if source:
        steps+=['Reuse #'+str(source['id'])+' from '+source['agent']]
        context=query+' '+fix
    else:
        steps+=['Escalate to specialist',check,'Review proposed fix']
        context=' '.join([query,a,b,check,fix,'Specialist review required before sharing'])
        if approve:
            note=f"IQ1 approved #{t['id']} by {t['agent']} | {service} | {fix} Symptoms: {a}. {b}. Check: {check}."
            if LOCAL: cache.append(note)
            else: meko('add_memory',note)
            steps+=['Save approved memory']
    return dict(rank=matched_rank,candidates=len(memories),ticket=t,steps=steps,fix=fix,source=source,approved=approve and not source,
                mode='Local fixture' if LOCAL else 'Meko · '+PACK,
                tokens=len(re.findall(r'\w+|[^\w\s]',context)),
                ms=round((time.perf_counter()-start)*1000,3))

class Handler(BaseHTTPRequestHandler):
    def reply(self,body,kind='application/json',status=200):
        self.send_response(status)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.end_headers()
        self.wfile.write(body.encode())
    def do_GET(self):
        self.reply(Path(__file__).with_name('index.html').read_text(),'text/html')
    def do_POST(self):
        if self.headers.get('Origin')!='http://127.0.0.1:8765' or self.path!='/run':
            return self.send_error(403)
        try:
            req=json.loads(self.rfile.read(min(1024,int(self.headers['Content-Length']))))
            i=req['i']
            if type(i)!=int or not 0<=i<len(TICKETS): return self.send_error(400)
            self.reply(json.dumps(handle(i,req.get('approve') is True)))
        except (OSError,subprocess.SubprocessError,ValueError,KeyError,TypeError):
            self.reply('{"error":"Check meko-cli, datapack and server. No fallback used."}',status=503)

if __name__=='__main__':
    if '--bench' in sys.argv:
        for i in range(36):
            result=handle(i,i<6)
            print(json.dumps(result))
    else:
        print('Open http://127.0.0.1:8765',flush=True)
        HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
