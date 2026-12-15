import json
from types import SimpleNamespace as NS
import pytest
from fastapi.testclient import TestClient
from backend import ai_config, storage
from backend.main import app
from backend import main
from io import BytesIO
from PIL import Image

class APIError(Exception):
    def __init__(self,status,code=None):
        self.status_code=status; self.code=code

class FakeGPT:
    def __init__(self, failure=None, flagged=False):
        self.failure=failure; self.flagged=flagged
        self.chat=NS(completions=NS(create=self.generate))
        self.moderations=NS(create=lambda **kw:NS(results=[NS(flagged=self.flagged)]))
        self.images=NS(generate=lambda **kw: (_ for _ in ()).throw(APIError(429,'insufficient_quota')))
    def generate(self,**kw):
        if self.failure: raise self.failure
        if 'response_format' in kw:
            content=json.dumps({'title':'Mira and the Moon Lantern','moral':'Kindness makes the world shine.','pages':[{'heading':f'Chapter {i+1}','text':f'Mira finds a bright moon lantern and helps a friend in chapter {i+1}.','scene':'A moonlit garden'} for i in range(4)]})
        else: content='READY'
        return NS(model='gpt-4o-mini-test',id='chatcmpl-MOCK-123',usage=NS(prompt_tokens=10,completion_tokens=20,total_tokens=30),choices=[NS(message=NS(content=content))])
    def close(self): pass
    def __enter__(self): return self
    def __exit__(self,*args): self.close()

@pytest.fixture
def c(tmp_path,monkeypatch):
    monkeypatch.setenv('AI_PROVIDER','openai')
    monkeypatch.setattr(storage,'DB',tmp_path/'books.sqlite')
    monkeypatch.setattr(ai_config,'ENV',tmp_path/'.env')
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    # Small valid PNG keeps failure-path tests fast; original lifecycle tests exercise full artwork.
    out=BytesIO(); Image.new('RGB',(32,32),'purple').save(out,'PNG')
    monkeypatch.setattr(main,'local_image',lambda *args:out.getvalue())
    return TestClient(app)

def create(c,mode='auto',**kw):
    return c.post('/api/books',json={'name':'Mira','age':7,'pages':4,'mode':mode,'consent':True,**kw})

def test_no_key_auto(c):
    r=create(c); assert r.status_code==201,r.text
    b=r.json(); assert b['story_source']=='offline' and b['fallback_reason']['code']=='not_configured' and 'gpt' not in b
    assert c.get('/api/books/'+b['id']+'/pdf').content.startswith(b'%PDF')
    assert c.post('/api/ai/test').json()['code']=='not_configured'

@pytest.mark.parametrize('error,code',[(APIError(429,'insufficient_quota'),'quota'),(APIError(401),'authentication'),(APIError(403),'permission'),(APIError(404),'model_not_found'),(APIError(429),'rate_limit'),(APIError(503),'provider_error'),(TimeoutError(),'connection')])
def test_auto_failures(c,monkeypatch,error,code):
    monkeypatch.setattr(ai_config,'client',lambda:FakeGPT(error))
    r=create(c); assert r.status_code==201,r.text
    assert r.json()['story_source']=='offline' and r.json()['fallback_reason']['code']==code
    assert c.post('/api/ai/test').json()['code']==code

def test_real_adapter_mock_success(c,monkeypatch):
    monkeypatch.setattr(ai_config,'client',FakeGPT)
    result=c.post('/api/ai/test').json(); assert result['ok'] and result['response_id']=='chatcmpl-MOCK-123'
    r=create(c,'ai'); assert r.status_code==201,r.text
    b=r.json(); assert b['story_source']=='openai' and b['gpt']['total_tokens']==30 and b['title']=='Mira and the Moon Lantern'
    assert all(x=='offline' for x in b['image_sources']) and b['fallback_reason'] is None
    assert c.get('/api/books/'+b['id']).json()==b

def test_image_quota_keeps_gpt(c,monkeypatch):
    monkeypatch.setattr(ai_config,'client',FakeGPT)
    b=create(c,ai_images=True).json()
    assert b['story_source']=='openai' and b['image_warning']['code']=='quota' and all(x=='offline' for x in b['image_sources'])

def test_strict_does_not_fallback(c,monkeypatch):
    monkeypatch.setattr(ai_config,'client',lambda:FakeGPT(APIError(429,'insufficient_quota')))
    assert create(c,'ai').status_code==502 and c.get('/api/books').json()==[]

def test_moderation_auto_fallback(c,monkeypatch):
    monkeypatch.setattr(ai_config,'client',lambda:FakeGPT(flagged=True))
    b=create(c).json(); assert b['story_source']=='offline' and b['fallback_reason']['code']=='content_check' and 'gpt' not in b

def test_key_reload(c,monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY','old-key')
    ai_config.ENV.write_text('OPENAI_API_KEY=\"new-key\"\n')
    assert ai_config.setting('OPENAI_API_KEY')=='new-key'
    ai_config.ENV.write_text('OPENAI_API_KEY=\n'); assert not c.get('/api/options').json()['ai_available']

def test_offline_never_calls_api(c,monkeypatch):
    def forbidden(): raise AssertionError('offline contacted API')
    monkeypatch.setattr(ai_config,'client',forbidden)
    b=create(c,'offline').json(); assert b['story_source']=='offline' and b['fallback_reason'] is None
