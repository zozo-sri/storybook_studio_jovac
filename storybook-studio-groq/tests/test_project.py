from io import BytesIO
from fastapi.testclient import TestClient
from PIL import Image
from backend import storage
from backend.main import app
from backend.models import StoryRequest
from backend.story import local_story
from backend.catalog import THEMES
import pytest

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('AI_PROVIDER','openai')
    monkeypatch.setattr(storage,'DB',tmp_path/'test.sqlite')
    with TestClient(app) as c: yield c

def test_lifecycle(client):
    assert client.get('/api/health').json()=={'status':'ok'}
    r=client.post('/api/books',json={'name':'Aarav','age':7,'theme':'Space','moral':'Courage','interests':['Science'],'pages':4})
    assert r.status_code==201,r.text
    b=r.json(); bid=b['id']; assert len(b['pages'])==4 and 'Aarav' in b['title']
    assert 'science' in ' '.join(p['text'] for p in b['pages']).lower()
    assert client.get('/api/books').json()[0]['id']==bid
    assert client.get('/api/books/'+bid).json()==b
    for i in range(5):
        r=client.get(f'/api/books/{bid}/images/{i}'); assert r.status_code==200; Image.open(BytesIO(r.content)).verify()
    assert client.get(f'/api/books/{bid}/images/999').status_code==404
    pdf=client.get(f'/api/books/{bid}/pdf'); assert pdf.status_code==200 and pdf.content.startswith(b'%PDF')
    assert client.delete(f'/api/books/{bid}').status_code==204
    assert client.get(f'/api/books/{bid}').status_code==404
    assert client.get(f'/api/books/{bid}/images/0').status_code==404
    assert client.get('/api/books').json()==[]

@pytest.mark.parametrize('bad',[{'name':'<script>'},{'age':2},{'pages':5},{'theme':'invalid'},{'interests':[]},{'interests':['Drawing','Drawing']}])
def test_invalid(client,bad):
    assert client.post('/api/books',json={'name':'Mira','age':6,**bad}).status_code==422

def test_modes(client,monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    assert client.post('/api/books',json={'name':'Mira','age':6,'mode':'ai','consent':True}).status_code==502
    assert client.post('/api/books',json={'name':'Mira','age':6,'mode':'ai'}).status_code==400
    assert client.post('/api/books',json={'name':'Mira','age':6,'language':'Spanish'}).status_code==400

@pytest.mark.parametrize('theme',list(THEMES))
@pytest.mark.parametrize('pages',[4,6,8])
def test_age_and_story(theme,pages):
    stories=[local_story(StoryRequest(name='Mira',age=a,theme=theme,pages=pages)) for a in [4,7,11]]
    assert all(len(s['pages'])==pages for s in stories)
    lengths=[sum(len(p['text']) for p in s['pages']) for s in stories]
    assert lengths[0]<lengths[1]<lengths[2]
