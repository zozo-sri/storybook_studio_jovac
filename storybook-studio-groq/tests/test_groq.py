import json
import httpx
import pytest
from fastapi.testclient import TestClient
from backend import ai_config, storage, main
from io import BytesIO
from PIL import Image

@pytest.fixture
def groq_app(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'DB',tmp_path/'test.sqlite')
    monkeypatch.setattr(ai_config,'ENV',tmp_path/'.env')
    monkeypatch.setenv('AI_PROVIDER','groq')
    monkeypatch.setenv('GROQ_API_KEY','gsk_test_fake')
    out=BytesIO(); Image.new('RGB',(32,32),'purple').save(out,'PNG')
    monkeypatch.setattr(main,'local_image',lambda *a:out.getvalue())
    calls=[]; state={'status':200,'violation':0,'moderation_status':200}
    def handle(request):
        assert str(request.url)=='https://api.groq.com/openai/v1/chat/completions'
        assert request.headers['Authorization']=='Bearer gsk_test_fake'
        data=json.loads(request.content); calls.append(data)
        assert data['reasoning_effort']=='low'
        moderate=data['model']=='openai/gpt-oss-safeguard-20b'
        status=state['moderation_status'] if moderate else state['status']
        if status!=200: return httpx.Response(status,json={'error':{'code':'rate_limit_exceeded'}})
        if moderate: content=json.dumps({'violation':state['violation']})
        elif 'response_format' in data:
            content=json.dumps({'title':'Mira and the Moon Lantern','moral':'Kindness helps everyone.','pages':[{'heading':f'Chapter {i+1}','text':f'Mira helps a friend in chapter {i+1}.','scene':'A moonlit garden'} for i in range(4)]})
        else: content='READY'
        return httpx.Response(200,json={'model':data['model'],'id':'chatcmpl-groq-test','usage':{'prompt_tokens':10,'completion_tokens':20,'total_tokens':30},'choices':[{'message':{'content':content}}]})
    real=httpx.Client
    # Only replace the client instantiated by the Groq adapter, not TestClient.
    monkeypatch.setattr(ai_config,'GroqHTTPClient',lambda key: make_client(key,real,handle))
    with TestClient(main.app) as c: yield c,calls,state

Original=ai_config.GroqHTTPClient

def make_client(key,real,handle):
    obj=Original.__new__(Original)
    from types import SimpleNamespace
    obj.http=real(base_url='https://api.groq.com/openai/v1/',headers={'Authorization':'Bearer '+key},transport=httpx.MockTransport(handle))
    obj.chat=SimpleNamespace(completions=SimpleNamespace(create=obj.create))
    return obj

def generate(c,mode='auto',**extra):
    return c.post('/api/books',json={'name':'Mira','age':7,'pages':4,'mode':mode,'consent':True,**extra})

def test_groq_connection_and_generation(groq_app):
    c,calls,state=groq_app
    assert c.get('/api/options').json()['provider']=='groq'
    result=c.post('/api/ai/test').json(); assert result['ok'] and result['provider']=='groq' and result['total_tokens']==30
    b=generate(c,'ai',ai_images=True).json()
    assert b['story_source']=='groq' and b['gpt']['response_id']=='chatcmpl-groq-test'
    assert b['image_warning']['code']=='not_supported' and all(x=='offline' for x in b['image_sources'])
    assert len(calls)==3 and calls[-1]['model']=='openai/gpt-oss-safeguard-20b'
    assert c.get('/api/books/'+b['id']+'/pdf').content.startswith(b'%PDF')

@pytest.mark.parametrize('status,code',[(429,'rate_limit'),(401,'authentication'),(503,'provider_error')])
def test_groq_fallback(groq_app,status,code):
    c,calls,state=groq_app; state['status']=status
    b=generate(c).json(); assert b['story_source']=='offline' and b['fallback_reason']['code']==code
    assert generate(c,'ai').status_code==502
    assert c.post('/api/ai/test').json()['code']==code

def test_groq_offline(groq_app):
    c,calls,state=groq_app
    assert generate(c,'offline').json()['story_source']=='offline' and not calls

@pytest.mark.parametrize('violation',[1,True,'0',None])
def test_groq_content_check(groq_app,violation):
    c,calls,state=groq_app; state['violation']=violation
    b=generate(c).json(); assert b['story_source']=='offline' and b['fallback_reason']['code']=='content_check'
    assert generate(c,'ai').status_code==502

def test_groq_moderation_unavailable(groq_app):
    c,calls,state=groq_app; state['moderation_status']=429
    b=generate(c).json(); assert b['story_source']=='offline' and b['fallback_reason']['code']=='rate_limit'

def test_groq_key_missing(groq_app,monkeypatch):
    c,calls,state=groq_app; monkeypatch.delenv('GROQ_API_KEY')
    assert not c.get('/api/options').json()['ai_available']
    assert c.post('/api/ai/test').json()['code']=='not_configured'
    assert generate(c).json()['story_source']=='offline' and not calls
