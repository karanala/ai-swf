"""Construct the approved requirement binding and check the returned patch."""
from ..core.base_agent import DraftAgent, check

class CodingAgent(DraftAgent):
    name='coding'

    def context(self,approved,k,document,prior):
        sw=approved[str(self.config['requirement_stage'])]
        req=sw['register'][k] if document else sw
        rid=req['id'] if document else sw['id'].split('@')[0]
        return dict(coding=dict(requirement_id=rid,requirement=req['text'],revision=sw['id'],number=k+1),
                    previous=prior['text'] if prior and prior.get('language') in ('cpp17','cpp20','cpp23','c11','typescript') else '')

    def generate(self,payload,data,infer):
        proposal=infer(payload)
        patch=proposal.get('patch') or {}
        check(proposal.get('language') in ('cpp17','cpp20','cpp23','c11','typescript') and
              proposal.get('requirement_id')==payload['coding']['requirement_id'] and
              patch.get('unified_diff') and isinstance(patch.get('deviation_proposals'),list),
              'Missing C++ patch.')
        return proposal
