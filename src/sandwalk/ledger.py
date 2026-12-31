import hashlib,json
from pathlib import Path

class Ledger:
    def __init__(self,path=None): self.path=Path(path) if path else None; self.events=[]
    def append(self,event_type,payload):
        body={'sequence':len(self.events)+1,'type':event_type,'payload':payload,'previous_hash':self.events[-1]['hash'] if self.events else '0'*64}
        digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest(); row={**body,'hash':digest}; self.events.append(row)
        if self.path:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            with self.path.open('a',encoding='utf8') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
        return row
    def verify(self):
        previous='0'*64
        for i,row in enumerate(self.events,1):
            body={k:row[k] for k in ('sequence','type','payload','previous_hash')}
            digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            if row.get('sequence')!=i or row.get('previous_hash')!=previous or row.get('hash')!=digest:return False,f'Chain break at event {i}'
            previous=digest
        return True,f'{len(self.events)} events verified'
