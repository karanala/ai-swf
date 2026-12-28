import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agents.core.virtual_context import plan_payload, validate_response, InputOverflow, OutputTruncated
from agents.core.records import plan, segments
from agents.workers.decomposition_agent import DecompositionAgent

class VirtualContext(unittest.TestCase):
    def test_large_unicode_source(self):
        text='The system shall preserve 🚗 data.\n'*20000
        d=plan(text,'fixture')
        self.assertEqual(''.join(segments(text,d)),text)
        self.assertGreater(len(d['batches']),100)
    def test_budget(self):
        p=dict(system='policy',prompt='source',options=dict(num_ctx=4096,num_predict=1024))
        b=plan_payload(p,dict(context_length=8192))
        self.assertEqual(b['context'],8192)
        validate_response(dict(done_reason='stop',prompt_eval_count=100,eval_count=20),b)
        with self.assertRaises(OutputTruncated): validate_response(dict(done_reason='length'),b)
        p['format']='x'*9000
        with self.assertRaises(InputOverflow): plan_payload(p,dict(context_length=8192))
    def test_no_lossy_summary(self):
        sources=[dict(id='A',text='x'*20000)]
        self.assertEqual(DecompositionAgent().fit(sources,{},lambda _: self.fail('summarized')), (sources,[]))

    def test_paged_resume(self):
        from agents.core.virtual_context import paged_draft, pages
        text='🚗 shall retain data.\n'*1000
        sources=[dict(id='A',text=text)]
        self.assertEqual(''.join(p['text'] for p in pages(sources)),text)
        state={}; calls=[]
        def infer(req):
            calls.append(req)
            if len(req['sources'][0]['text'])>500:
                raise OutputTruncated('fixture')
            return dict(text='The system shall retain data.',model='fixture')
        payload=dict(sources=sources,kind='requirements',instruction='draft')
        result=paged_draft(payload,state,infer,lambda:None)
        self.assertEqual(result['virtualContextReview']['status'],'HUMAN_RECONCILIATION_REQUIRED')
        count=len(calls)
        self.assertEqual(result,paged_draft(payload,state,infer,lambda:None))
        self.assertEqual(len(calls),count)

if __name__=='__main__': unittest.main()
