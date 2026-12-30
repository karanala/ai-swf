"""V-cycle state, approval gates and checkpoint ownership."""
import copy
import hashlib
import re
from .base_agent import check, DiagramError, Repair, diagnostic
from .records import js,now,segment,itemkey,joined,norm,register,plan,segments,metadata
from . import hold_research, missing_inputs
from .registry import WORKERS, STAGES, dispatch
from .document_intelligence import semantic_plan
from .structured_source import structured_plan, digest as structured_digest
from .virtual_context import paged_draft, InputOverflow, OutputTruncated

ORDER=list(STAGES)
ROLES=dict(requirements='Requirements author',design='Architect',code='C++ coding agent',tests='Test designer')

class Workflow:
    def __init__(self,saved,request,render,save,paused=lambda:False):
        self.s=saved
        self.f=f=saved['pipeline']
        self.request,self.render,self.save,self.paused=request,render,save,paused
        self.ap=f['approved']
        self.history=f['history']
        self.uid=saved['project']['id']
        if saved.get('format')=='sets-1':
            records={a['id']:a for a in self.history}
            for j,ref in list(self.ap.items()):
                if not isinstance(ref,str):
                    continue
                a=dict(records[ref])
                a['text']=joined(a['register'],int(j))
                self.ap[j]=a
                a['stamp']=self.stamp(int(j),a['text'])
        elif f.get('doc') and self.ap.get('0') and 'register' not in self.ap['0']:
            f['legacySet']=True
        self.skip=''
        self.guidance=''

    def snapshot(self):
        s=self.s
        f=self.f
        value=dict(s,pipeline=dict(f,busy=False))
        if f.get('doc') and not f.get('legacySet'):
            value.update(format='sets-1',changes={},req=[
                dict({k:v for k,v in r.items() if k!='body'},
                     history=[{k:v for k,v in e.items() if k!='body'} for e in r['history']]) for r in s['req']])
            value['pipeline'].update(approved={j:a['id'] for j,a in self.ap.items()},
                history=[{k:v for k,v in a.items() if k!='text'} if 'register' in a else a for a in self.history])
        else:
            value.pop('format',None)
        return value

    def log(self,msg,actor='Pilot engineer'):
        self.s['event'].insert(0,[actor,msg,'file',''])

    def stamp(self,i,text=None):
        revision=len(self.s['req'][i]['history']) if i<=2 else 1
        st=STAGES[i]
        if text is None:
            text=self.s['changes'].get(str(i),'')
        return js([self.s.get('phase','A'),st['id']+'@'+str(revision),st['name'],text,st['inputs'],False])

    def order(self):
        return ORDER if self.f.get('validation') else ORDER[:-1]

    def parents(self,i):
        return [self.ap[str(j)]['id'] for j,_,_ in STAGES[i]['inputs']]

    def next(self):
        f=self.f
        if not f.get('root'):
            return -1
        check(any(a['id']==f['root'] and a.get('text')==f['item'] for a in self.history),'Source changed.')
        if f.get('structuredSource'):
            d=f.get('doc',{})
            check(d.get('structuredDigest')==structured_digest(js(f['structuredSource'])) and
                  any(a.get('structuredDigest')==d['structuredDigest'] for a in self.history if a['id']==f['root']) and
                  d.get('ends')==f['structuredSource']['ends'] and
                  f['structuredSource']['textSha256']==structured_digest(f['item']),
                  'Structured source evidence changed. Reopen the original revision.')
        records={a['id']:a for a in self.history}
        for i in self.order():
            a=self.ap.get(str(i))
            if a is None:
                return i
            check(a['root']==f['root'] and a['parents']==self.parents(i))
            original=records.get(a['id'])
            check(original and original.get('why','').strip() and original.get('cmd') in ('approve','start'))
            if f.get('doc'):
                rows=a['register']
                check(a['cmd']=='approve' and rows==original['register'] and joined(rows,i)==a['text'])
                if i==0:
                    check(rows and rows==register(f['doc']),'Stakeholder trace changed.')
                else:
                    self.validate_rows(i,rows,True)
            else:
                check(original['text']==a['text']==self.s['changes'][str(i)] and a['stamp']==self.stamp(i))
        return None

    def basis(self,i):
        return js([self.f['root'],i,[self.ap[str(j)]['id'] for j in ORDER[:ORDER.index(i)]],
                   STAGES[i]['inputs'],self.stamp(i)])

    def sources(self,i,k=None):
        f=self.f
        doc=f.get('doc')
        root=f['root']
        result=[]
        if k is None and (not doc or i==0):
            result.append(dict(id=root,type='Source revision' if doc else self.s['project']['type'] or 'Approved item',
                               text='See approved source trace '+root if doc else f['item']))
        for j,_,relation in STAGES[i]['inputs']:
            parent=self.ap[str(j)]
            if k is not None:
                row=parent['register'][k]
                result.append(dict(id=parent['id']+'/'+row['id'],type=STAGES[j]['name'],relation=relation,text=row['text']))
            elif doc:
                result.append(dict(id=parent['id'],relation=relation))
            elif not(j==0 and self.s['project']['type']=='Stakeholder requirement' and parent['id']==root):
                result.append(dict(id=parent['id'],type=STAGES[j]['type'],relation=relation,text=parent['text']))
        return result

    def links(self,i,k):
        return WORKERS['traceability'].invoke(dict(sources=self.sources(i,k)))['links']

    def validate_rows(self,i,rows,complete=False):
        entries=self.ap['0']['register']
        check(len(rows)==len(entries) if complete else len(rows)<=len(entries))
        for k,r in enumerate(rows):
            stake=entries[k]['id']
            check(r['id']==itemkey(i,stake) and r['from']==stake and r['text'].strip() and r['links']==self.links(i,k),
                  'Stale branch links. Review this stage.')

    def approve_record(self,i,a):
        self.history.append(a)
        self.s['changes'][str(i)]=a['text']
        if i<=2:
            m=self.s['req'][i]
            entry=dict(title=STAGES[i]['name'],body=a['text'],category=m['category'],priority=m['priority'],
                       status='In review',source=', '.join(x['id'] for x in a['sources']),rationale=a['why'])
            m['history'].append(entry)
            m.update(entry)
        self.ap[str(i)]=dict(a,stamp=self.stamp(i))

    def decide(self,i,cmd,why):
        f=self.f
        check(i in self.order() and why)
        d=f.get('doc')
        extra={}
        if d and i==0:
            check(d['done']==len(d['batches']) and len(d['rows'])==len(d['ends']) and d['root']==f['root'],
                  'Finish all chunks before approval.')
            rows=register(d)
            check(rows or cmd=='reject','No stakeholder requirements.')
            extra.update(register=rows,digest=d.get('digest',''),ends=d['ends'])
            if d.get('scopeExclusions'):
                extra['scopeExclusions']=copy.deepcopy(d['scopeExclusions'])
            if d.get('requirementSemantics'):
                extra['requirementSemantics']=copy.deepcopy(d['requirementSemantics'])
            p=dict(text=joined(rows,0),model=d.get('model','deterministic heading classification'),sources=self.sources(i))
        else:
            p=f.get('pending')
            check(p and p['i']==i,'No pending proposal for this stage.')
            if d:
                b=f['batch']
                check(b['i']==i and p['ctx']==b['basis']==self.basis(i) and p['text']==joined(b['rows'],i))
                self.validate_rows(i,b['rows'],True)
                extra.update(register=b['rows'],guidance=b.get('guidance',''))
            else:
                check(p['ctx']==js([self.stamp(i),self.sources(i)]))
        if cmd=='approve' and (p.get('virtualContextReview') or any(r.get('virtualContextReview') for r in extra.get('register',[]))):
            check('reconciled' in why.lower(), 'Review all paged proposals and record reconciliation in approval rationale.')
        check(p['sources']==self.sources(i))
        rid=STAGES[i]['id']+'@G'+str(len(self.history)+1)
        a=dict(cmd=cmd,id=rid,actor='Pilot engineer',at=now(),why=why,root=f['root'],parents=self.parents(i),
               sources=p['sources'],model=p['model'],text=p['text'],**extra,**metadata(p))
        if d and i!=0:
            del f['batch']
        f['pending']=None
        if cmd=='reject':
            self.history.append(a)
            if d and i==0:
                f['doc']=dict(structured_plan(f['item'],f['structuredSource'],f['root']) if f.get('structuredSource')
                              else plan(f['item'],f['root']),origin=d.get('origin'))
            elif d:
                f['attempts']+=1
            f['error']='Rejected · '+why
            self.log('Rejected '+rid+' · '+why)
            return False
        self.approve_record(i,a)
        f.update(attempts=0,error='')
        self.log('Approved '+rid+' for generation · '+why)
        if self.s['project'].get('factoryProfile') and i==0:
            return False
        return self.next() is not None

    def start(self,args,why):
        f=self.f
        structured=f.get('structuredSource')
        item=args['item'] if structured else args['item'].strip()
        check(item and why)
        if structured:
            check(item==f['item'], 'Structured source is read-only. Import a new document to change it.')
        project=self.s['project']
        root='ITEM@'+str(len(self.history)+1)
        f.update(root=root,item=item,validation=bool(args.get('validation')),attempts=0,error='',pending=None)
        entry=dict(id=root,text=item,validation=f['validation'],cmd='start',why=why,actor='Pilot engineer',at=now())
        if structured:
            entry['origin']=project.get('origin','Docling JSON')
            entry['structuredDigest']=structured_digest(js(structured))
            entry['inputSha256']=structured['inputSha256']
            f['doc']=dict(structured_plan(item,structured,root),origin=entry['origin'])
        elif project.get('factoryProfile') or args.get('allNeeds') or len(item.encode('utf-16-le'))>900 or re.search(r'\n|[.!?;]\s+\S|\b(and|also)\b',item,re.I):
            entry['origin']=project.get('origin','Reviewed text')
            f['doc']=dict(semantic_plan(item,root),origin=entry['origin'])
        elif project['type']=='Stakeholder requirement':
            root='NEED-01@G'+str(len(self.history)+1)
            f['root']=root
            entry.update(id=root,root=root,parents=[],sources=[])
            self.s['changes']['0']=item
            self.s['req'][0]['history'].append(dict(body=item))
            self.ap['0']=dict(entry,stamp=self.stamp(0))
        self.history.append(entry)
        self.log('Approved source · '+root)

    def select_coding_policy(self, policy):
        from .policy_engine import available_policies

        check(policy in {row['name'] for row in available_policies()},'Select an installed coding policy.')
        self.s['project'].update(codingPolicy=policy, codingPolicyIndex=True)

    def revise_source(self, args, why):
        f = self.f
        item = args['item'].strip()
        check(item and why and len(why) <= 800, 'Enter revised source and a change rationale.')
        current = f.get('fullSource') or f['item']
        check(item != current, 'The specification is unchanged.')
        check(not f.get('impact'), 'Finish the open artifact change review first.')
        previous = {}
        for stage, record in self.ap.items():
            previous[stage] = dict(id=record['id'], count=len(record.get('register') or [record]))
        # The previous Git revision retains all approvals, partial drafts and citations.
        change = dict(previousRoot=f.get('root'), previousGit=args.get('expected'),
                      previous=previous, reason=why)
        validation = f.get('validation', False)
        self.ap.clear()
        self.s['changes'].clear()
        for req in self.s['req']:
            req.update(history=[], requests=[])
            for key in ('body', 'status', 'source', 'rationale'):
                req.pop(key, None)
        for key in ('doc', 'batch', 'legacySet', 'diagramAudit', 'fullSource',
                    'resumeFormat', 'resumeHint', 'continueAfterApproval', 'structuredSource'):
            f.pop(key, None)
        self.start(dict(item=item, validation=validation, allNeeds=True), why)
        change['root'] = f['root']
        f['sourceChange'] = change
        self.history[-1]['sourceChange'] = change
        if args.get('policy'):
            self.select_coding_policy(args['policy'])
            self.log('Coding policy selected with source revision · '+args['policy'])
        self.log('Source revised · Revalidate previously approved stages')
        return True

    def prepare(self,args):
        cmd=args['cmd']
        if cmd=='setCodingPolicy':
            from .policy_engine import available_policies, policy_for
            policy=args.get('policy')
            check(policy in {row['name'] for row in available_policies()},'Select an installed coding policy.')
            f=self.f
            check(not f.get('impact') and '6' not in self.ap,'Revalidate approved code before changing its coding policy.')
            old=policy_for(self.s['project'])
            if not old or old.path.stem!=policy:
                b=f.get('batch') or {}
                p=f.get('pending') or {}
                if b.get('i')==6 or p.get('i')==6 or ('2' in self.ap and self.next()==6):
                    f.pop('batch',None)
                    f['pending']=None
                    f['error']=''
                    f['attempts']=0
                self.log('Coding policy selected · '+policy+' · Earlier drafts remain in Git history.')
            self.select_coding_policy(policy)
            f['resume']=False
            return False
        if self.s['project'].get('factoryProfile'):
            from .project_profile import profile
            check(self.s['project']['factoryProfile']==profile(),'Agent configuration changed. Review before continuing.')
            check(cmd=='reviseSource' or '0' not in self.ap,'Use the web review workflow.')
        f=self.f
        why=args.get('why','').strip()
        if cmd in ('proposeHoldGuidance','researchHold','approveHoldGuidance','rejectHoldGuidance'):
            context=self.hold_guidance_context()
            records=f.setdefault('guidanceHistory',[])
            matching=[r for r in records if r['key']==context['key']]
            latest=matching[-1] if matching else None
            if cmd=='researchHold':
                check(not latest or latest.get('research') is not True or latest['status']=='failed',
                      'Review the current research proposal first.')
                check(sum(r.get('research') is True for r in matching)<4,'Four research attempts reached. Review manually.')
                f['draftHoldGuidance']=hold_research.evidence(args.get('evidence'))
                return True
            if cmd=='proposeHoldGuidance':
                check(not latest or latest['status']=='failed','Review the existing guidance first.')
                check(len(matching)<4,'Four guidance attempts reached. Review manually.')
                f['draftHoldGuidance']=True
                return True
            check(latest and latest['status']=='proposed' and why,'Review the current guidance and provide rationale.')
            latest.update(status='approved' if cmd=='approveHoldGuidance' else 'rejected', rationale=why)
            self.log('Ollama guidance '+latest['status']+' · '+latest['unit'])
            return False
        f.pop('draftHoldGuidance',None)
        if cmd=='proposeMissingInputs':
            b=f.get('batch') or {}
            check(not f.get('impact') and not f.get('pending') and b.get('i')==6
                  and self.next()==6 and f.get('error','').startswith('HOLD: Coding agent returned empty source.')
                  and len(b['rows'])<len(self.ap['0']['register'])
                  and all(str(i) in self.ap for i in (2,4,5)),
                  'This action requires an empty-source coding hold.')
            check(b.get('missingInputTries',0)<4,'Four proposal attempts reached. Review the inputs manually.')
            b['missingInputTries']=b.get('missingInputTries',0)+1
            b.pop('missingInputError',None)
            f['draftMissingInputs']=True
            return True
        f.pop('draftMissingInputs',None)
        if cmd=='reviseSource':
            return self.revise_source(args,why)
        self.guidance=args.get('guidance','').strip()
        if cmd in ('generate','docResume') and f.get('error') and not f.get('impact'):
            latest=self.current_hold_guidance()
            check(not latest or latest['status']!='proposed','Approve or reject the current Ollama guidance first.')
            if latest and latest['status']=='approved':
                self.guidance=latest['guidance']
                f['approvedGuidanceUnit']=latest['unit']
            else:
                f.pop('approvedGuidanceUnit',None)
        self.skip=args.get('skip','')
        check(self.skip in ('','one','rest','diagrams') and len(self.guidance)<=800)
        if f.get('impact') and cmd not in ('amend','propose','applyChanges','dropChanges','keepChange','acceptChange','resume'):
            raise ValueError('Resolve impact review first.')
        if cmd=='resume' and f.get('impact'):
            return True
        if cmd=='restart':
            self.ap.clear()
            for key in ('doc','batch','legacySet','diagramAudit','impact','resumeFormat','resumeHint'):
                f.pop(key,None)
            self.s['changes']={}
            for m in self.s['req']:
                m['history']=[]
            f.update(root=None,attempts=0,pending=None,error='',resume=False)
            return False
        if cmd=='upgradeSet':
            check(f.get('legacySet'))
            for j in ORDER[1:]:
                self.ap.pop(str(j),None)
                self.s['changes'].pop(str(j),None)
            if f.get('pending'):
                self.history.append(dict(cmd='archived',actor='Pilot engineer',at=now(),text=f['pending']['text'],
                    id='ARCHIVE@'+str(len(self.history)+1),why='Legacy proposal retained before rebuilding.'))
            f.pop('legacySet')
            f.pop('batch',None)
            f.update(attempts=0,pending=None,error='')
            return True
        check(not f.get('legacySet'),'Review legacy set first.')
        i=self.next()
        if cmd in ('edit','amend','propose','applyChanges','dropChanges','keepChange','acceptChange'):
            return self.impact_command(cmd,args)
        check(not f.get('impact'),'Resolve impact review first.')
        if cmd=='start':
            check(i==-1)
            self.start(args,why)
            return True
        if cmd in ('approve','reject'):
            return self.decide(i,cmd,why)
        if cmd=='resolve':
            latest=self.current_hold_guidance() if f.get('error') else None
            f['attempts']=0
            if not latest or latest['status']!='approved':
                f['error']=''
            self.log('Reopened generation after hold')
            return False
        if cmd in ('reopenSet','discardSet'):
            b=f['batch']
            latest=self.current_hold_guidance() if cmd=='reopenSet' and f.get('error') else None
            if cmd=='reopenSet':
                b['tries']=0
            else:
                check(b['tries']<4,'Review hold before discard.')
                del f['batch']
                f['pending']=None
            if not latest or latest['status']!='approved':
                f['error']=''
            self.log(cmd)
            return False
        check(i in self.order() and not f.get('pending') and f['attempts']<4,'Human review required.')
        check(cmd in ('generate','docResume','resume','docSave'))
        d=f.get('doc')
        if d and i==0:
            if cmd=='docSave':
                part=args['part']
                check(d['done']==len(d['batches']) and 0<=part<len(d['rows']))
                values=[t.strip() for t in args['values'].splitlines() if t.strip()]
                check(all(len(t)<=2600 for t in values))
                d['edits'][str(part)]=list(dict.fromkeys(values))
                self.log('Corrected draft links · '+segment(part))
                return False
            check(d['done']<len(d['batches']))
            if d['tries']>=4:
                check(cmd=='docResume' and args.get('comment','').strip(),'Review comments required.')
                d['tries']=0
                self.log('Reopened document extraction after hold')
            if cmd=='docResume':
                d['comment']=args.get('comment','').strip() or self.guidance
                check(len(d['comment'])<=800)
                if f.get('error')=='Invalid requirement. Review this batch.':
                    d['feedback']='Check every draft for a standalone shall, plain text and length from 1 to 2600 characters.'
            d['pause']=False
        elif f.get('batch'):
            b=f['batch']
            check(b['tries']<4 and b['basis']==self.basis(i) and b['i']==i,'Review the held or stale stage.')
            self.validate_rows(i,b['rows'])
            b['pause']=False
        if cmd=='resume':
            self.skip=f.get('resumeFormat','')
            self.guidance=f.get('resumeHint','')
        else:
            self.log('Requested '+STAGES[i]['name'])
        return True

    def checkpoint(self,resume=True):
        self.f.update(resume=resume,busy=False)
        self.save(self)

    def run(self):
        f=self.f
        guidance_request=f.pop('draftHoldGuidance',False)
        if guidance_request:
            if not self.paused():
                self.propose_hold_guidance(guidance_request if isinstance(guidance_request,list) else None)
            self.checkpoint(False)
            return
        if f.pop('draftMissingInputs',False):
            try:
                if not self.paused():
                    self.propose_missing_inputs()
            except ValueError as exc:
                f['batch']['missingInputError']=str(exc)[:420]
            finally:
                self.checkpoint(False)
            return
        f['error']=''
        f.pop('continueAfterApproval',None)
        try:
            if f.get('impact'):
                self.propose()
            else:
                i=self.next()
                check(i in self.order() and not f.get('pending') and f['attempts']<4)
                if not f.get('doc'):
                    self.single(i)
                elif i==0:
                    self.extract()
                else:
                    self.batch(i)
        except ValueError as e:
            f['error']=diagnostic(e)
            if (getattr(self.request,'supports_project_policy',False)
                    and not f['error'].startswith(('Local Ollama unavailable','Another model is active.',
                                           'Private model is still unloading.')) and not f.get('impact')
                    and f.get('root') and not self.paused() and self.next() in self.order()
                    and (self.next()!=0 or f['error'].upper().startswith('HOLD'))):
                context=self.hold_guidance_context()
                if not any(r['key']==context['key'] for r in f.get('guidanceHistory',[])):
                    self.checkpoint(False)
                    self.propose_hold_guidance()
        finally:
            transient=f.get('error','').startswith(('Local Ollama unavailable','Another model is active.','Private model is still unloading.'))
            self.checkpoint(transient and not self.paused())

    def extract(self):
        source={key:self.f[key] for key in ('doc','root','item')}
        WORKERS['requirements'].extract(source,self.request,self.checkpoint,self.paused,self.log)

    def ask(self,payload):
        if getattr(self.request, 'supports_project_policy', False):
            p=self.request(payload, project_id=self.uid)
        else:
            p=self.request(payload)
        if p.get('text','').upper().startswith('HOLD'):
            raise ValueError(diagnostic(p['text']))
        check(p.get('model') and p.get('text','').strip(),
              'Local response held. Review this artifact.')
        if 'coding' in payload:
            check(p.get('language') in ('cpp17','cpp20','cpp23','c11','typescript') and p.get('requirement_id')==payload['coding']['requirement_id']
                  and p.get('patch',{}).get('unified_diff') and isinstance(p['patch'].get('deviation_proposals'),list),
                  'Missing language-specific code patch.')
        return p

    def fit(self,sources,target):
        return WORKERS['decomposition'].fit_legacy(sources,target,self.ask)

    def coding(self,k):
        return WORKERS['coding'].context(self.ap,k,bool(self.f.get('doc')),self.unit(6,k))

    def draft(self,i,payload,state,text_only=False):
        try:
            if len(js(payload['sources']).encode())>WORKERS['decomposition'].config['source_budget']:
                raise InputOverflow('Source interface budget exceeded.')
            return dispatch(i,payload,state,text_only,self.guidance,self.ask,self.render,self.checkpoint)
        except (InputOverflow, OutputTruncated):
            if payload['kind'] not in ('requirements','tests'):
                raise
            return paged_draft(payload,state,self.ask,self.checkpoint,self.paused)

    def single(self,i):
        f=self.f
        st=STAGES[i]
        sources=self.sources(i)
        ctx=js([self.stamp(i),sources])
        f.update(attempts=f['attempts']+1,resumeFormat=self.skip,resumeHint=self.guidance)
        self.checkpoint()
        target=dict(id=st['id'],type=st['type'],title=st['name'],text='')
        instruction='Generate a new '+st['name']+' for the approved item. Use only approved sources. Respect the selected abstraction level. '+self.guidance
        payload=dict(kind=st['kind'],workspace=True,mode='generate',target=target,sources=sources,
                     instruction=instruction,variant=f['attempts']-1)
        if i==6:
            payload.update(self.coding(0))
        p=self.draft(i,payload,f,self.skip=='one')
        f['pending']=dict(i=i,ctx=ctx,text=p['text'],model=p['model'],sources=sources,**metadata(p))
        self.log('Proposed '+target['id'],ROLES[st['kind']])

    def batch(self,i):
        f=self.f
        st=STAGES[i]
        entries=self.ap['0']['register']
        basis=self.basis(i)
        b=f.setdefault('batch',dict(i=i,basis=basis,rows=[],tries=0))
        check(b['basis']==basis and b['i']==i)
        self.validate_rows(i,b['rows'])
        if self.skip:
            b['textOnly']=self.skip=='rest'
        if self.guidance:
            b['guidance']=self.guidance
        f['resumeFormat']=self.skip
        while len(b['rows'])<len(entries):
            if self.paused():
                b['pause']=True
                return
            check(b['tries']<4,'Four attempts reached. Engineer review required.')
            k=len(b['rows'])
            stake=entries[k]['id']
            target=dict(id=itemkey(i,stake),type=st['name'],title=st['name'],text='')
            b['tries']+=1
            self.checkpoint()
            sources,notes=self.fit(self.sources(i,k),target)
            instruction=st['hint']+' Produce only this artifact for '+stake+'. Use approved inputs. Never claim execution. '+b.get('guidance','')
            payload=dict(kind=st['kind'],workspace=True,mode='generate',target=target,sources=sources,
                         instruction=instruction,variant=b['tries']-1)
            if i==6:
                payload.update(self.coding(k))
            p=self.draft(i,payload,b,self.skip=='one' or b.get('textOnly'))
            b['rows'].append({'id':target['id'],'from':stake,'text':p['text'],'model':p['model'],
                              'guidance':b.get('guidance',''),'notes':notes,'links':self.links(i,k),**metadata(p)})
            if f.get('approvedGuidanceUnit')==target['id']:
                f.pop('approvedGuidanceUnit',None)
                b.pop('guidance',None)
                f['resumeHint']=self.guidance=''
            b['tries']=0
            b.pop('missingInputTries',None)
            b.pop('missingInputError',None)
            f['resumeFormat']=self.skip=''
        self.validate_rows(i,b['rows'],True)
        f['pending']=dict(i=i,ctx=basis,text=joined(b['rows'],i),model=b['rows'][0]['model'],sources=self.sources(i))
        self.log(st['name']+' · '+str(len(entries))+' drafts awaiting human review',ROLES[st['kind']])

    def unit(self,i,k):
        f=self.f
        if i==0 and f.get('doc') and '0' not in self.ap:
            return register(f['doc'])[k]
        b=f.get('batch') or {}
        if b.get('i')==i:
            return b['rows'][k] if len(b['rows'])>k else None
        p=f.get('pending') or {}
        a=self.ap.get(str(i)) or (p if p.get('i')==i else None)
        if a and 'register' in a:
            return a['register'][k]
        return a

    def impact_rows(self,i,k):
        units={j:self.unit(j,k) for j in self.order()}
        ids={}
        for j,a in self.ap.items():
            ids[a['id']+('/'+units[int(j)]['id'] if 'register' in a else '')]=int(j)
        labels={j:itemkey(j,units[0]['id']) if self.f.get('doc') else STAGES[j]['id'] for j in units}
        return WORKERS['impact'].invoke(dict(stage=i,units=units,ids=ids,labels=labels))['rows']

    def impact_command(self,cmd,args):
        f=self.f
        c=f.get('impact')
        if cmd in ('edit','amend'):
            i,k=args['i'],args['k']
            check((cmd=='amend')==bool(c) and i in self.order() and k>=0)
            r=self.unit(i,k)
            text=args['text'].strip()
            reason=args['reason'].strip()
            check(r and r['text']==args['before'] and text and reason and text!=r['text'].strip())
            p=dict(text=text,model='Pilot engineer')
            if i==6:
                request=dict(workspace=True,kind='code',mode='validateCode',sources=self.sources(i,k if f.get('doc') else None),
                             source=text,deviations=r.get('patch',{}).get('deviation_proposals',[]),**self.coding(k))
                request['previous']=r['text']
                p=self.ask(request)
            if STAGES[i]['kind']=='design':
                if text.lower().startswith('@startuml'):
                    self.render(text)
                else:
                    check(not re.search('@(start|end)uml',text,re.I),'Correct PlantUML boundaries.')
                    p['designFormat']='text'
            if not c or i==c['i']:
                rows=self.impact_rows(i,k)
                t=next(t for t in rows if t['i']==i)
                c=f['impact']=dict(i=i,k=k,reason=reason,id=t['id'],rows=rows)
            else:
                check(c['k']==k)
                for t in c['rows']:
                    t.pop('choice',None)
                    t.pop('note',None)
                t=next(t for t in c['rows'] if t['i']==i)
                t['editReason']=reason
            t.update(proposal=p,error='')
            self.log('Proposed '+t['id']+' · '+reason)
            return True
        check(c,'No change review.')
        if cmd=='propose':
            check(not c.get('missingInputs'),'Review the proposed interfaces before continuing.')
            c['pause']=False
            return True
        if cmd=='dropChanges':
            self.log('Discarded changes for '+c['id'])
            del f['impact']
        elif cmd=='applyChanges':
            self.apply(c)
            if c.get('missingInputs'):
                f['batch'].update(pause=True,tries=0)
                f['batch'].pop('missingInputTries',None)
                f['error']=''
                return False
            stage = self.next()
            batch = f.get('batch')
            if stage in self.order() and not f.get('pending') and not f.get('error') and f['attempts'] < 4:
                if batch and batch.get('tries', 0) >= 4:
                    return False
                if batch:
                    batch['pause'] = False
                return True
            return False
        else:
            note=args['note'].strip()
            t=next(t for t in c['rows'] if t['i']==args['i'])
            accept=cmd=='acceptChange'
            check(note and (t.get('proposal') if accept else t['i']!=c['i']),'Provide a decision and rationale.')
            t.update(choice='accept' if accept else 'keep',note=note)
        return False

    def hold_guidance_context(self):
        f=self.f
        i=self.next()
        check(i in self.order() and f.get('error') and not f.get('impact') and not f.get('pending'),
              'A current generation hold is required.')
        b=f.get('batch') or {}
        k=len(b.get('rows',[]))
        if f.get('doc') and i>0 and '0' in self.ap:
            stake=self.ap['0']['register'][k]['id']
            unit=itemkey(i,stake)
            sources=self.sources(i,k)
        elif f.get('doc') and i==0 and f['doc']['done']<len(f['doc']['batches']):
            d=f['doc']
            start,end=d['batches'][d['done']]
            unit='Chunk '+str(d['done']+1)
            parts=segments(f['item'],d)
            sources=[dict(id=f['root']+'/'+segment(j),text=parts[j]) for j in range(start,end)]
        else:
            unit=STAGES[i]['id']
            sources=self.sources(i)
        key=hashlib.sha256(js([self.basis(i),unit,f['error']]).encode()).hexdigest()
        return dict(key=key,unit=unit,stage=i,hold=f['error'],sources=sources)

    def current_hold_guidance(self):
        if not self.f.get('guidanceHistory'):
            return None
        context=self.hold_guidance_context()
        return next((row for row in reversed(self.f['guidanceHistory']) if row['key']==context['key']),None)

    def propose_hold_guidance(self, evidence=None):
        context=self.hold_guidance_context()
        f=self.f
        sources=context.pop('sources')
        record=dict(context, references=[x['id'] for x in sources], status='failed')
        if evidence:
            record.update(research=True,publicEvidence=evidence)
        try:
            mode='researchHold' if evidence else 'holdGuidance'
            instruction=hold_research.INSTRUCTION if evidence else missing_inputs.GUIDANCE_INSTRUCTION
            reply=self.ask(dict(kind='requirements',mode=mode,workspace=True,
                                sources=sources+(evidence or []),target=dict(id=context['unit'],text=context['hold']),
                                instruction=instruction))
            result=(hold_research.decode(reply['text'],{x['id'] for x in sources},{x['id'] for x in evidence})
                    if evidence else missing_inputs.decode_guidance(reply['text']))
            record.update(result,status='proposed',model=reply['model'])
        except ValueError as exc:
            record['error']=diagnostic(exc)
        f.setdefault('guidanceHistory',[]).append(record)

    def propose_missing_inputs(self):
        f=self.f
        k=len(f['batch']['rows'])
        sources=[]
        for i in (2,4,5):
            record=self.ap[str(i)]
            row=record['register'][k]
            sources.append(dict(id=record['id']+'/'+row['id'],text=row['text']))
        reply=self.ask(dict(kind='design',mode='missingInputs',workspace=True,sources=sources,
                            target=dict(id=itemkey(6,self.ap['0']['register'][k]['id'])),
                            instruction=missing_inputs.INSTRUCTION))
        edits=missing_inputs.decode(reply['text'])
        rows=self.impact_rows(4,k)
        references=[source['id'] for source in sources]
        for row in rows:
            if row['i'] in (4,5):
                key='icd' if row['i']==4 else 'lld'
                row['proposal']=dict(text=edits[key].strip(),model=reply['model'],designFormat='text',
                                     inputReferences=references,openQuestions=edits['questions'])
            else:
                row['manual']=True
        f['impact']=dict(i=4,k=k,id=next(row['id'] for row in rows if row['i']==4),rows=rows,
                         reason='Ollama proposed inputs for '+itemkey(6,self.ap['0']['register'][k]['id']),
                         missingInputs=True,pause=True)
        self.log(f['impact']['reason'],reply['model'])

    def propose(self):
        f=self.f
        c=f['impact']
        k=c['k']
        origin=next(t for t in c['rows'] if t['i']==c['i'])
        for t in c['rows']:
            if self.paused():
                c['pause']=True
                break
            if t['manual'] or t.get('choice') or t.get('proposal') or t['tries']>=4:
                continue
            t['tries']+=1
            t.pop('error',None)
            self.checkpoint()
            i=t['i']
            st=STAGES[i]
            unit=self.unit(i,k)
            check(unit['text']==t['before'])
            target=dict(id=t['id'],type=st['name'],title=st['name'],text=t['before'])
            if i==0 and f.get('doc'):
                parts=segments(f['item'],f['doc'])
                raw=[dict(id=segment(j),text=parts[j]) for j in unit['refs']]
            else:
                raw=self.sources(i,k if f.get('doc') else None)
            raw.append(dict(id=origin['id'],text=origin['proposal']['text'],type='Proposed edit'))
            try:
                sources,notes=self.fit(raw,target)
                payload=dict(kind=st['kind'],mode='generate',workspace=True,sources=sources,target=target,
                    instruction=WORKERS['impact'].instruction(st['hint'],t['direction'],c['reason']),
                    variant=t['tries']-1)
                if i==6:
                    payload.update(self.coding(k))
                t['proposal']=self.draft(i,payload,t,unit.get('designFormat')=='text')
                if notes:
                    t['proposal']['notes']=notes
            except ValueError as e:
                t['error']=str(e)[:400]
            self.checkpoint()

    def apply(self,c):
        f=self.f
        k=c['k']
        expected=self.impact_rows(c['i'],k)
        rows={t['i']:t for t in c['rows']}
        check(set(rows)=={t['i'] for t in expected})
        for r in expected:
            t=rows[r['i']]
            check(t.get('note','').strip() and t['before']==r['before'] and
                  (t.get('choice')=='keep' and t['i']!=c['i'] or t.get('choice')=='accept' and t.get('proposal')),
                  'Review every current artifact first.')
        def change(r,t):
            if not t or t['choice']=='keep':
                return
            p=t['proposal']
            for key in ('diagramAudit','designFormat','notes'):
                r.pop(key,None)
            r.update(text=p['text'],model=p['model'],notes=p.get('notes',[]),**metadata(p))
        if f.get('doc') and 0 in rows and rows[0]['choice']=='accept':
            d=f['doc']
            planned=register(d)
            old=planned[k]
            new=rows[0]['proposal']['text']
            for j in old['refs']:
                prior=d['edits'].get(str(j),d['rows'][j])
                d['edits'][str(j)]=[new if norm(x)==norm(old['text']) else x for x in prior]
            old['text']=new
            check(planned==register(d),'Duplicate stakeholder requirement.')
        revised=set()
        for i in self.order():
            old=self.ap.get(str(i))
            t=rows.get(i)
            if not old or not (t and t['choice']=='accept' or any(j in revised for j,_,_ in STAGES[i]['inputs'])):
                continue
            check(t,'Missing consistency review.')
            a=copy.deepcopy(old)
            a.pop('stamp',None)
            if 'register' in a:
                if i==0:
                    a['register']=register(f['doc'])
                else:
                    change(a['register'][k],t)
                    for n,r in enumerate(a['register']):
                        r['links']=self.links(i,n)
                a['text']=joined(a['register'],i)
            else:
                change(a,t)
            a.update(id=STAGES[i]['id']+'@G'+str(len(self.history)+1),supersedes=old['id'],at=now(),
                     why=' · '.join([c['reason'],t.get('editReason',''),t['id'],t['choice'],t['note']]),
                     actor='Pilot engineer',parents=self.parents(i),sources=self.sources(i))
            self.approve_record(i,a)
            revised.add(i)
        b,p=f.get('batch'),f.get('pending')
        if b:
            i=b['i']
            if k<len(b['rows']):
                change(b['rows'][k],rows.get(i))
            for n,r in enumerate(b['rows']):
                r['links']=self.links(i,n)
            b['basis']=self.basis(i)
            if p:
                p.update(ctx=b['basis'],text=joined(b['rows'],i),sources=self.sources(i))
        elif p:
            i=p['i']
            change(p,rows.get(i))
            p.update(sources=self.sources(i),ctx=js([self.stamp(i),self.sources(i)]))
        self.next()
        for t in c['rows']:
            self.log(t['id']+' · '+t['choice']+' · '+t['note'])
        del f['impact']
