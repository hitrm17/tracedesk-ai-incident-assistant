import json
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from engine import GUIDES, search
from replay import capture
from app import app

client=TestClient(app)
example='IntegrityError: FOREIGN KEY constraint failed'

class TestSearch(unittest.TestCase):
    def test_fixture_coverage(self):
        self.assertEqual(set(capture()),{g['id'] for g in GUIDES})

    def test_evidence(self):
        r=client.post('/search',json={'query':example}).json()
        self.assertEqual(r['citation'],'SQL02 / inspect')
        self.assertEqual(r['answer'],r['hits'][0]['inspect'])

    def test_abstain(self):
        self.assertNotIn('answer',search('holiday calendar'))
        self.assertNotIn('answer',search('1234'))

    def test_scope(self):
        r=search('unexpected extra keys on csv export','CSV')
        self.assertEqual([g['id'] for g in r['hits']],['PY07'])

    def test_validation(self):
        self.assertEqual(client.post('/search',json={'query':' '}).status_code,422)
        self.assertEqual(client.post('/search',json={'query':'x'*2001}).status_code,422)
        self.assertEqual(client.post('/search',json={'query':'what','area':'invalid'}).status_code,422)

    @patch.dict('os.environ',{'TRACEDESK_MODEL':'test'})
    @patch('httpx.Client.post')
    def test_selector(self,post):
        for key in ('verify','unlisted','action'):
            post.return_value.json.return_value={'response':json.dumps({'step':key})}
            answer=search(example,use_model=True)
            expected=key if key!='unlisted' else 'inspect'
            self.assertEqual(answer['answer'],answer['hits'][0][expected])

    def test_api(self):
        self.assertEqual(len(client.get('/guides').json()),15)
        self.assertEqual(client.get('/').status_code,200)
        self.assertEqual(client.get('/health').status_code,200)
        self.assertIn('holdout',client.get('/benchmark').json())

    def test_close_scores_do_not_force_a_choice(self):
        result = search('IntegrityError: UNIQUE constraint failed: sales.id')
        self.assertEqual(result['status'], 'Needs clarification')
        self.assertGreaterEqual(len(result['hits']), 2)
        self.assertNotIn('answer', result)

    def test_holdout(self):
        from evaluate import run
        dev, hold = run(), run(True)
        seen = {r['query'] for r in dev['details']}
        self.assertFalse(any(r['query'] in seen for r in hold['details']))
        metrics = hold['metrics']
        self.assertGreaterEqual(metrics['combined']['hybrid_top1'], 14)
        self.assertEqual(metrics['unknown']['n'], metrics['unknown']['withheld'])

    def test_unsupported_request(self):
        self.assertEqual(client.post('/search', content='raw data').status_code, 415)
        self.assertEqual(client.post('/search', json={'query': 'x' * 65000}).status_code, 413)

    @patch('engine.select_step')
    def test_no_external_selection_for_unknown(self, selector):
        search('holiday calendar', use_model=True)
        selector.assert_not_called()
