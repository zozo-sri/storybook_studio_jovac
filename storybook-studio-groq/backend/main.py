"""FastAPI application: validates profiles, generates books and exposes a REST API."""
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from . import ai_config
from .models import StoryRequest
from .catalog import THEMES, MORALS, INTERESTS, COLORS, STYLES
from .story import age_profile, local_story, ai_story
from .illustration import local_image, ai_image
from .pdf_export import make_pdf
from . import storage

ROOT=Path(__file__).resolve().parent.parent
app=FastAPI(title='Storybook Studio',version='3.0.0',description='Local, single-user personalized picture book creator')

@app.get('/api/options')
def options():
    return {'themes':list(THEMES),'morals':list(MORALS),'interests':INTERESTS,'colors':COLORS,'styles':STYLES,'ai_available':ai_config.configured(),'provider':ai_config.provider(),'languages':['English','Spanish']}

@app.get('/api/health')
def health(): return {'status':'ok'}

@app.post('/api/ai/test')
def test_ai():
    """Make a small real GPT call (may incur a small API charge), not a key-presence check."""
    try:
        with ai_config.client() as client:
            r = client.chat.completions.create(model=ai_config.model(), messages=[{'role':'user','content':'Reply with the word READY.'}], max_completion_tokens=512)
            if not r.choices or not r.choices[0].message.content:
                raise ValueError('Empty response')
            return {'ok':True,'provider':ai_config.provider(),'model':r.model,'response_id':r.id,'total_tokens':getattr(r.usage,'total_tokens',None)}
    except Exception as exc:
        return {'ok':False,**ai_config.diagnostic(exc)}

@app.post('/api/books',status_code=201)
def create_book(p:StoryRequest):
    if p.mode != 'ai' and p.language != 'English':
        raise HTTPException(400,'Offline and Auto fallback support English only. Select AI required for Spanish.')
    if p.mode != 'offline' and not p.consent:
        raise HTTPException(400,'An adult must consent before sending a fictional nickname and preferences to the AI provider.')
    client = None
    source = 'offline'
    fallback_reason = None
    image_warning = None
    story = None
    try:
        if p.mode != 'offline':
            try:
                client = ai_config.client()
                story = ai_story(p,client,ai_config.model())
                ai_config.moderate_story(client,story)
                # Check printable layout before spending money on illustrations.
                from io import BytesIO
                from PIL import Image
                placeholder=BytesIO(); Image.new('RGB',(8,8),'white').save(placeholder,'PNG')
                make_pdf({'name':p.name,'age':p.age,'theme':p.theme,'language':p.language,**story},lambda _:placeholder.getvalue())
                source = ai_config.provider()
            except Exception as exc:
                fallback_reason = ai_config.diagnostic(exc)
                print('Story API:', fallback_reason['code'])
                if p.mode == 'ai':
                    raise HTTPException(502, fallback_reason['message']) from None
                story = None
        if story is None:
            story = local_story(p)
        cover_scene=f'Opening scene of a {p.theme.lower()} story, the fictional child beginning a wonderful journey.'
        scenes=[(-1,cover_scene)]+[(page['beat'],page['scene']) for page in story['pages']]
        images=[]; image_sources=[]
        if source == 'groq' and p.ai_images:
            image_warning={'code':'not_supported','message':'Groq text mode uses Python illustrations; no OpenAI image requests were made.'}
        for beat,scene in scenes:
            # Optional image calls never determine whether GPT text is retained.
            if source == 'openai' and p.ai_images and not image_warning:
                try:
                    images.append(ai_image(p,scene,client,ai_config.setting('OPENAI_IMAGE_MODEL','gpt-image-1')))
                    image_sources.append('openai')
                    continue
                except Exception as exc:
                    image_warning=ai_config.diagnostic(exc)
                    print('Image API:',image_warning['code'])
            images.append(local_image(p,beat,scene)); image_sources.append('offline')
        book={'id':uuid.uuid4().hex,'created':datetime.now(timezone.utc).isoformat(),'name':p.name,'age':p.age,'theme':p.theme,'interests':p.interests,'color':p.color,'style':p.style,'language':p.language,'mode':'ai' if source!='offline' else 'offline','requested_mode':p.mode,'story_source':source,'image_sources':image_sources,'fallback_reason':fallback_reason,'image_warning':image_warning,'value':p.moral,'reading_level':age_profile(p.age)[0],**story}
        make_pdf(book,lambda i:images[i]); storage.save(book,images)
        return book
    finally:
        if client is not None:
            try: client.close()
            except Exception: pass

@app.get('/api/books')
def books(): return storage.list_books()

def require_book(book_id):
    b=storage.get(book_id)
    if b is None: raise HTTPException(404,'Book not found.')
    return b

@app.get('/api/books/{book_id}')
def book(book_id:str): return require_book(book_id)

@app.get('/api/books/{book_id}/images/{page}')
def image(book_id:str,page:int):
    content=storage.get_image(book_id,page)
    if content is None: raise HTTPException(404,'Illustration not found.')
    return Response(content,media_type='image/png',headers={'Cache-Control':'no-store'})

@app.get('/api/books/{book_id}/pdf')
def pdf(book_id:str):
    b=require_book(book_id)
    content=make_pdf(b,lambda i:storage.get_image(book_id,i))
    return Response(content,media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="storybook-{book_id[:8]}.pdf"','Cache-Control':'no-store'})

@app.delete('/api/books/{book_id}',status_code=204)
def remove(book_id:str):
    if not storage.delete(book_id): raise HTTPException(404,'Book not found.')
    return Response(status_code=204)

# In production, serve the built React frontend from the same Python server.
DIST=ROOT/'frontend'/'dist'
if (DIST/'index.html').exists():
    app.mount('/',StaticFiles(directory=DIST,html=True),name='frontend')
else:
    @app.get('/')
    def root(): return {'message':'Backend is running. Start the React development server at http://localhost:5173, or build frontend with npm run build and restart Python.','docs':'/docs'}
