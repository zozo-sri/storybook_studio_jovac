(function(require,exports){
"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
const react_1 = __importStar(require("react"));
const client_1 = require("react-dom/client");
require("./styles.css");
const THEMES = [['Adventure', '⛰', 'Find a new world'], ['Fantasy', '✦', 'Make magic happen'], ['Space', '◉', 'Explore the stars'], ['Animals', '♧', 'Meet wild friends'], ['Friendship', '♡', 'Share a little joy'], ['Mystery', '⌕', 'Follow the clues']];
const DEFAULT = { name: '', age: 7, theme: 'Adventure', moral: 'Kindness', interests: ['Drawing'], color: 'Purple', style: 'Paper cut', pages: 6, mode: 'auto', language: 'English', consent: false, ai_images: false };
const fallback = { morals: ['Kindness', 'Courage', 'Honesty', 'Teamwork', 'Curiosity', 'Patience'], interests: ['Drawing', 'Music', 'Animals', 'Reading', 'Science', 'Sports', 'Nature', 'Dancing', 'Building', 'Puzzles'], colors: { Purple: '#8e70c9', Blue: '#427fc3', Green: '#389775', Pink: '#d66d99', Orange: '#e28c47' }, styles: ['Paper cut', 'Watercolor', 'Cartoon'], ai_available: false, provider: 'groq' };
const imageUrl = (b, i) => `/api/books/${b.id}/images/${i}`;
async function api(path, options = {}) {
    const r = await fetch('/api' + path, options);
    if (!r.ok) {
        let msg = 'Something went wrong. Check that the Python server is running.';
        try {
            const j = await r.json();
            msg = Array.isArray(j.detail) ? j.detail.map(x => `${x.loc.at(-1)}: ${x.msg}`).join('; ') : (j.detail || msg);
        }
        catch { }
        throw new Error(msg);
    }
    return r.status === 204 ? null : r.json();
}
function sourceLabel(b) { return b.story_source === 'groq' ? 'Groq API story' : b.story_source === 'openai' ? 'OpenAI API story' : b.story_source === 'offline' ? (b.requested_mode === 'auto' ? 'Offline fallback' : 'Offline demo') : b.mode === 'ai' ? 'Legacy AI book (unverified)' : 'Offline demo'; }
function App() {
    const [form, setForm] = (0, react_1.useState)(DEFAULT), [options, setOptions] = (0, react_1.useState)(fallback), [tab, setTab] = (0, react_1.useState)('create'), [books, setBooks] = (0, react_1.useState)([]), [book, setBook] = (0, react_1.useState)(null), [page, setPage] = (0, react_1.useState)(0), [busy, setBusy] = (0, react_1.useState)(false), [error, setError] = (0, react_1.useState)(''), [connected, setConnected] = (0, react_1.useState)(false), [speaking, setSpeaking] = (0, react_1.useState)(false);
    const [testResult, setTestResult] = (0, react_1.useState)(null), [testing, setTesting] = (0, react_1.useState)(false);
    async function testAI() { setTesting(true); setTestResult(null); try {
        setTestResult(await api('/ai/test', { method: 'POST' }));
        setOptions(await api('/options'));
    }
    catch (e) {
        setTestResult({ ok: false, message: e.message });
    }
    finally {
        setTesting(false);
    } }
    const patch = (key, value) => setForm(old => ({ ...old, [key]: value }));
    (0, react_1.useEffect)(() => { async function init() { try {
        const [o, b] = await Promise.all([api('/options'), api('/books')]);
        setOptions(o);
        setBooks(b);
        setConnected(true);
    }
    catch (e) {
        setError(e.message);
    } } init(); }, []);
    (0, react_1.useEffect)(() => { window.speechSynthesis?.cancel(); setSpeaking(false); return () => window.speechSynthesis?.cancel(); }, [page, tab, book?.id]);
    const open = (b) => { setBook(b); setPage(0); setTab('reader'); setError(''); window.scrollTo(0, 0); };
    const switchTab = (t) => { setTab(t); setError(''); window.scrollTo(0, 0); };
    const toggleInterest = (i) => setForm(old => ({ ...old, interests: old.interests.includes(i) ? old.interests.filter(x => x !== i) : old.interests.length < 3 ? [...old.interests, i] : old.interests }));
    async function generate(e) { e.preventDefault(); if (!form.interests.length) {
        setError('Choose at least one interest.');
        return;
    } setBusy(true); setError(''); try {
        const b = await api('/books', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form) });
        setBooks(old => [b, ...old]);
        open(b);
    }
    catch (e) {
        setError(e.message);
    }
    finally {
        setBusy(false);
    } }
    async function remove(b) { if (!window.confirm(`Delete “${b.title}” and its illustrations from this device?`))
        return; try {
        await api(`/books/${b.id}`, { method: 'DELETE' });
        setBooks(old => old.filter(x => x.id !== b.id));
        if (book?.id === b.id) {
            setBook(null);
            setTab('library');
        }
    }
    catch (e) {
        setError(e.message);
    } }
    const total = book ? book.pages.length + 2 : 0;
    const current = book && page > 0 && page < total - 1 ? book.pages[page - 1] : null;
    const changePage = (n) => setPage(Math.max(0, Math.min(total - 1, n)));
    function speak() { if (!window.speechSynthesis || !book)
        return; if (speaking) {
        window.speechSynthesis.cancel();
        setSpeaking(false);
        return;
    } const text = page === 0 ? book.title : page === total - 1 ? book.moral : `${current.heading}. ${current.text}`; const utterance = new SpeechSynthesisUtterance(text); utterance.lang = book.language === 'Spanish' ? 'es-ES' : 'en-IN'; utterance.rate = .86; utterance.onend = utterance.onerror = () => setSpeaking(false); window.speechSynthesis.speak(utterance); setSpeaking(true); }
    const reading = form.age <= 5 ? 'Early reader' : form.age <= 8 ? 'Growing reader' : 'Confident reader';
    return react_1.default.createElement(react_1.default.Fragment, null,
        react_1.default.createElement("header", { className: "topbar" },
            react_1.default.createElement("div", { className: "nav" },
                react_1.default.createElement("button", { className: "brand", onClick: () => switchTab('create') },
                    react_1.default.createElement("span", { className: "logo" }, "\u2726"),
                    react_1.default.createElement("span", null,
                        "storybook",
                        react_1.default.createElement("span", { className: "brand-accent" }, "studio."))),
                react_1.default.createElement("nav", { "aria-label": "Main navigation" },
                    react_1.default.createElement("button", { className: tab === 'create' ? 'active' : '', onClick: () => switchTab('create') }, "Create a book"),
                    react_1.default.createElement("button", { className: tab === 'library' ? 'active' : '', onClick: () => switchTab('library') },
                        "My library ",
                        react_1.default.createElement("span", { className: "count" }, books.length)),
                    book && react_1.default.createElement("button", { className: tab === 'reader' ? 'active' : '', onClick: () => switchTab('reader') }, "Reader")),
                react_1.default.createElement("span", { className: "connection" },
                    react_1.default.createElement("i", { className: connected ? 'online' : '' }),
                    connected ? 'Local workspace' : 'Server offline'))),
        react_1.default.createElement("main", null,
            error && react_1.default.createElement("div", { role: "alert", className: "error" },
                error,
                react_1.default.createElement("button", { type: "button", "aria-label": "Dismiss error", onClick: () => setError('') }, "\u00D7")),
            tab === 'create' && react_1.default.createElement(react_1.default.Fragment, null,
                react_1.default.createElement("section", { className: "hero" },
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("div", { className: "eyebrow" }, "\u2726 \u00A0 LITTLE READERS, BIG ADVENTURES"),
                        react_1.default.createElement("h1", null,
                            "Every child is",
                            react_1.default.createElement("br", null),
                            "the ",
                            react_1.default.createElement("em", null, "hero.")),
                        react_1.default.createElement("p", null, "Turn a little imagination into a one-of-a-kind illustrated storybook, made just for your favorite little reader."),
                        react_1.default.createElement("div", { className: "hero-tags" },
                            react_1.default.createElement("span", null, "\u2713 Personalized stories"),
                            react_1.default.createElement("span", null, "\u2713 Illustrated pages"),
                            react_1.default.createElement("span", null, "\u2713 Printable PDF"))),
                    react_1.default.createElement("div", { className: "hero-art" },
                        react_1.default.createElement("div", { className: "orbit orbit-one" }),
                        react_1.default.createElement("div", { className: "orbit orbit-two" }),
                        react_1.default.createElement("span", { className: "floatstar a" }, "\u2726"),
                        react_1.default.createElement("span", { className: "floatstar b" }, "\u2727"),
                        react_1.default.createElement("span", { className: "floatstar c" }, "\u2726"),
                        react_1.default.createElement("div", { className: "mock-book" },
                            react_1.default.createElement("div", { className: "book-spine" }),
                            react_1.default.createElement("span", null, "THE LITTLE BOOK OF"),
                            react_1.default.createElement("strong", null,
                                "Big",
                                react_1.default.createElement("br", null),
                                "Wonders"),
                            react_1.default.createElement("img", { src: "/hero.png", alt: "A small illustrated adventurer in a magical valley" }),
                            react_1.default.createElement("small", null, "AN ADVENTURE MADE FOR YOU")))),
                react_1.default.createElement("div", { className: "create-heading" },
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("div", { className: "eyebrow" }, "YOUR STORY STARTS HERE"),
                        react_1.default.createElement("h2", null, "Make their next adventure.")),
                    react_1.default.createElement("span", { className: "subtle" }, "3 simple steps \u00B7 no design skills needed")),
                react_1.default.createElement("form", { onSubmit: generate, className: "workspace" },
                    react_1.default.createElement("div", { className: "form-stack" },
                        react_1.default.createElement("fieldset", { disabled: busy, className: "panel" },
                            react_1.default.createElement("legend", null,
                                react_1.default.createElement("span", { className: "step" }, "01"),
                                " Meet the hero"),
                            react_1.default.createElement("p", { className: "help" }, "A fictional first name or nickname is all we need."),
                            react_1.default.createElement("div", { className: "fields" },
                                react_1.default.createElement("label", null,
                                    "Hero's nickname",
                                    react_1.default.createElement("input", { required: true, value: form.name, maxLength: 30, pattern: "[A-Za-z '\\\\-]+", placeholder: "e.g. Aarav", onChange: e => patch('name', e.target.value) })),
                                react_1.default.createElement("label", null,
                                    "Age",
                                    react_1.default.createElement("select", { value: form.age, onChange: e => patch('age', Number(e.target.value)) }, Array.from({ length: 10 }, (_, i) => i + 3).map(a => react_1.default.createElement("option", { key: a, value: a },
                                        a,
                                        " years"))))),
                            react_1.default.createElement("div", { className: "reading" },
                                "\u2726 \u00A0 ",
                                reading,
                                " ",
                                react_1.default.createElement("span", null, "\u00B7 Story language adapts to the age.")),
                            react_1.default.createElement("label", { className: "blocklabel" },
                                "Favorite interests ",
                                react_1.default.createElement("small", null, "(choose up to 3)")),
                            react_1.default.createElement("div", { className: "chips" }, options.interests.map(i => react_1.default.createElement("button", { key: i, type: "button", "aria-pressed": form.interests.includes(i), className: 'chip ' + (form.interests.includes(i) ? 'selected' : ''), onClick: () => toggleInterest(i), disabled: !form.interests.includes(i) && form.interests.length === 3 }, i)))),
                        react_1.default.createElement("fieldset", { disabled: busy, className: "panel" },
                            react_1.default.createElement("legend", null,
                                react_1.default.createElement("span", { className: "step" }, "02"),
                                " Choose a world"),
                            react_1.default.createElement("p", { className: "help" }, "Where will the adventure take them?"),
                            react_1.default.createElement("div", { className: "themes" }, THEMES.map(([name, symbol, desc], i) => react_1.default.createElement("button", { type: "button", key: name, "aria-pressed": form.theme === name, onClick: () => patch('theme', name), className: 'theme theme' + i + (form.theme === name ? ' chosen' : '') },
                                react_1.default.createElement("span", { className: "theme-icon" }, symbol),
                                react_1.default.createElement("strong", null, name),
                                react_1.default.createElement("small", null, desc),
                                form.theme === name && react_1.default.createElement("span", { className: "tick" }, "\u2713")))),
                            react_1.default.createElement("label", { className: "blocklabel" },
                                "A lesson to learn",
                                react_1.default.createElement("select", { value: form.moral, onChange: e => patch('moral', e.target.value) }, options.morals.map(m => react_1.default.createElement("option", { key: m }, m))))),
                        react_1.default.createElement("fieldset", { disabled: busy, className: "panel" },
                            react_1.default.createElement("legend", null,
                                react_1.default.createElement("span", { className: "step" }, "03"),
                                " Make it theirs"),
                            react_1.default.createElement("div", { className: "fields" },
                                react_1.default.createElement("label", null,
                                    "Illustration style",
                                    react_1.default.createElement("select", { value: form.style, onChange: e => patch('style', e.target.value) }, options.styles.map(x => react_1.default.createElement("option", { key: x }, x)))),
                                react_1.default.createElement("label", null,
                                    "Story length",
                                    react_1.default.createElement("select", { value: form.pages, onChange: e => patch('pages', Number(e.target.value)) }, [4, 6, 8].map(n => react_1.default.createElement("option", { key: n, value: n },
                                        n,
                                        " story pages"))))),
                            react_1.default.createElement("label", { className: "blocklabel" }, "Hero's outfit color"),
                            react_1.default.createElement("div", { className: "swatches" },
                                Object.entries(options.colors).map(([name, color]) => react_1.default.createElement("button", { type: "button", key: name, "aria-label": name, "aria-pressed": form.color === name, className: 'swatch ' + (form.color === name ? 'chosen' : ''), style: { '--swatch': color }, onClick: () => patch('color', name) }, form.color === name ? '✓' : '')),
                                react_1.default.createElement("span", null, form.color)),
                            react_1.default.createElement("div", { className: "fields" },
                                react_1.default.createElement("label", null,
                                    "Generation mode",
                                    react_1.default.createElement("select", { value: form.mode, onChange: e => { const mode = e.target.value; setForm(old => ({ ...old, mode, language: mode !== 'ai' ? 'English' : old.language, consent: false })); } },
                                        react_1.default.createElement("option", { value: "auto" }, "Auto (AI + offline fallback)"),
                                        react_1.default.createElement("option", { value: "offline" }, "Offline demo (free)"),
                                        react_1.default.createElement("option", { value: "ai" }, "AI required (no text fallback)"))),
                                react_1.default.createElement("label", null,
                                    "Language",
                                    react_1.default.createElement("select", { value: form.language, onChange: e => patch('language', e.target.value) },
                                        react_1.default.createElement("option", null, "English"),
                                        react_1.default.createElement("option", { disabled: form.mode !== 'ai' }, "Spanish")))),
                            form.mode !== 'offline' ? react_1.default.createElement("label", { className: "consent" },
                                react_1.default.createElement("input", { type: "checkbox", required: true, checked: form.consent, onChange: e => patch('consent', e.target.checked) }),
                                " I am an adult and agree to send a fictional nickname and selected preferences to the AI provider. I will review the result before sharing it with a child. API charges may apply.") : react_1.default.createElement("p", { className: "mode-note" }, "Offline mode uses curated story logic and Python-drawn artwork, not a generative AI model. Your books stay on this device."),
                            form.mode !== 'offline' && options.provider === 'openai' && react_1.default.createElement("label", { className: "consent" },
                                react_1.default.createElement("input", { type: "checkbox", checked: form.ai_images, onChange: e => patch('ai_images', e.target.checked) }),
                                " Also generate AI illustrations (optional, extra charges). If unavailable, Python artwork is used."),
                            react_1.default.createElement("div", { className: "ai-diagnostics" },
                                react_1.default.createElement("strong", null,
                                    options.provider === 'groq' ? 'Groq' : 'OpenAI',
                                    " connection"),
                                react_1.default.createElement("p", null, options.ai_available ? 'A key is configured; test it to confirm actual API access.' : 'No key detected. Run python configure_ai.py in the project folder. Auto mode still works offline.'),
                                react_1.default.createElement("button", { type: "button", className: "secondary", disabled: testing || busy, onClick: testAI }, testing ? 'Testing AI…' : 'Test AI API'),
                                react_1.default.createElement("small", null, " Makes a small real API request; charges may apply."),
                                testResult && react_1.default.createElement("div", { role: "status", className: testResult.ok ? 'ai-ok' : 'ai-warning' }, testResult.ok ? react_1.default.createElement(react_1.default.Fragment, null,
                                    react_1.default.createElement("strong", null, "AI API connected \u2713"),
                                    react_1.default.createElement("div", null,
                                        "Provider: ",
                                        testResult.provider),
                                    react_1.default.createElement("div", null,
                                        "Model: ",
                                        testResult.model),
                                    react_1.default.createElement("div", null,
                                        "Response ID: ",
                                        testResult.response_id),
                                    react_1.default.createElement("div", null,
                                        "Tokens: ",
                                        testResult.total_tokens ?? 'Not reported')) : react_1.default.createElement(react_1.default.Fragment, null,
                                    react_1.default.createElement("strong", null, "AI unavailable"),
                                    react_1.default.createElement("div", null, testResult.message)))))),
                    react_1.default.createElement("aside", { className: "summary panel" },
                        react_1.default.createElement("div", { className: "eyebrow" }, "A SNEAK PEEK"),
                        react_1.default.createElement("div", { className: "preview" },
                            react_1.default.createElement("img", { src: "/hero.png", alt: "Example illustration; actual artwork will be generated from your selections" }),
                            react_1.default.createElement("div", { className: "preview-label" }, "A STORY FOR"),
                            react_1.default.createElement("strong", null, form.name.trim() || 'Your little hero'),
                            react_1.default.createElement("span", null,
                                form.theme,
                                " \u00B7 ",
                                form.moral)),
                        react_1.default.createElement("h3", null, "Your little masterpiece"),
                        react_1.default.createElement("dl", null,
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("dt", null, "Hero"),
                                react_1.default.createElement("dd", null, form.name.trim() || 'Not named yet')),
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("dt", null, "Reading level"),
                                react_1.default.createElement("dd", null, reading)),
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("dt", null, "World"),
                                react_1.default.createElement("dd", null, form.theme)),
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("dt", null, "Length"),
                                react_1.default.createElement("dd", null,
                                    form.pages,
                                    " story pages + cover & ending")),
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("dt", null, "Art style"),
                                react_1.default.createElement("dd", null, form.style))),
                        react_1.default.createElement("button", { className: "primary full", type: "submit", disabled: busy || !connected }, busy ? 'Creating your story…' : '✦  Create my storybook'),
                        busy && react_1.default.createElement("div", { role: "status", className: "loading" },
                            react_1.default.createElement("div", null),
                            react_1.default.createElement("p", null, form.mode !== 'offline' ? 'Trying the AI provider, then creating illustrations. Auto mode uses offline text if the API is unavailable.' : 'Writing and drawing your storybook…')),
                        react_1.default.createElement("small", { className: "privacy" }, "Use a fictional name. Review every story before reading it to a child.")))),
            tab === 'library' && react_1.default.createElement("section", { className: "library" },
                react_1.default.createElement("div", { className: "eyebrow" }, "YOUR COLLECTION"),
                react_1.default.createElement("div", { className: "section-title" },
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("h1", null,
                            "My library",
                            react_1.default.createElement("span", null, ".")),
                        react_1.default.createElement("p", null, "Little adventures, ready to read again and again.")),
                    react_1.default.createElement("button", { className: "primary", onClick: () => switchTab('create') }, "+ Create a book")),
                books.length === 0 ? react_1.default.createElement("div", { className: "empty panel" },
                    react_1.default.createElement("span", null, "\u2726"),
                    react_1.default.createElement("h2", null, "No stories yet"),
                    react_1.default.createElement("p", null, "Your first adventure is just a few choices away."),
                    react_1.default.createElement("button", { className: "primary", onClick: () => switchTab('create') }, "Create your first book")) : react_1.default.createElement("div", { className: "book-grid" }, books.map(b => react_1.default.createElement("article", { className: "library-card", key: b.id },
                    react_1.default.createElement("button", { className: "cover-button", onClick: () => open(b) },
                        react_1.default.createElement("img", { src: imageUrl(b, 0), alt: `Cover illustration for ${b.title}` }),
                        react_1.default.createElement("span", null, b.theme)),
                    react_1.default.createElement("div", { className: "library-info" },
                        react_1.default.createElement("small", null,
                            sourceLabel(b),
                            " \u00B7 ",
                            b.pages.length,
                            " story pages"),
                        react_1.default.createElement("h3", null, b.title),
                        react_1.default.createElement("p", null,
                            "For ",
                            b.name,
                            " \u00B7 Age ",
                            b.age),
                        react_1.default.createElement("div", { className: "library-actions" },
                            react_1.default.createElement("button", { className: "primary", onClick: () => open(b) }, "Read book"),
                            react_1.default.createElement("a", { className: "secondary", href: `/api/books/${b.id}/pdf` }, "PDF \u2193"),
                            react_1.default.createElement("button", { className: "delete", "aria-label": `Delete ${b.title}`, onClick: () => remove(b) }, "Delete"))))))),
            tab === 'reader' && book && react_1.default.createElement("section", { className: "reader" },
                react_1.default.createElement("div", { className: "reader-top" },
                    react_1.default.createElement("button", { className: "text-button", onClick: () => switchTab('library') }, "\u2190 My library"),
                    react_1.default.createElement("div", { className: "reader-tools" },
                        react_1.default.createElement("button", { className: "secondary", onClick: speak, disabled: !('speechSynthesis' in window) }, speaking ? '■ Stop' : '♫ Read aloud'),
                        react_1.default.createElement("a", { className: "primary", href: `/api/books/${book.id}/pdf` }, "\u2193 Download PDF"))),
                react_1.default.createElement("div", { className: "reader-title" },
                    react_1.default.createElement("div", { className: "eyebrow" },
                        sourceLabel(book).toUpperCase(),
                        " \u00B7 ",
                        book.reading_level.toUpperCase(),
                        " \u00B7 ",
                        book.language.toUpperCase()),
                    react_1.default.createElement("h2", null, book.title),
                    react_1.default.createElement("p", null,
                        "For ",
                        book.name,
                        " \u00B7 A lesson in ",
                        book.value.toLowerCase())),
                react_1.default.createElement("div", { className: "ai-diagnostics provenance" },
                    react_1.default.createElement("strong", null,
                        "Story source: ",
                        sourceLabel(book)),
                    book.gpt && ['openai', 'groq'].includes(book.story_source) && react_1.default.createElement(react_1.default.Fragment, null,
                        react_1.default.createElement("div", null,
                            "AI model: ",
                            book.gpt.model,
                            " \u00B7 Tokens: ",
                            book.gpt.total_tokens ?? 'Not reported'),
                        react_1.default.createElement("div", null,
                            "API response ID: ",
                            book.gpt.response_id)),
                    book.image_sources && react_1.default.createElement("div", null,
                        "Illustrations: ",
                        book.image_sources.filter(x => x === 'openai').length,
                        " AI / ",
                        book.image_sources.filter(x => x === 'offline').length,
                        " Python"),
                    book.fallback_reason && react_1.default.createElement("div", { className: "ai-warning" },
                        "Offline fallback: ",
                        book.fallback_reason.message),
                    book.image_warning && react_1.default.createElement("div", { className: "ai-warning" },
                        "Image fallback: ",
                        book.image_warning.message)),
                react_1.default.createElement("div", { className: "open-book", key: `${book.id}-${page}` }, page === 0 ? react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "art-page" },
                        react_1.default.createElement("img", { src: imageUrl(book, 0), alt: "Illustrated book cover" })),
                    react_1.default.createElement("div", { className: "text-page cover-page" },
                        react_1.default.createElement("span", { className: "eyebrow" }, "A STORYBOOK MADE FOR YOU"),
                        react_1.default.createElement("h1", null, book.title),
                        react_1.default.createElement("p", null,
                            "Especially for ",
                            book.name),
                        react_1.default.createElement("span", { className: "ornament" }, "\u2726"),
                        react_1.default.createElement("button", { className: "primary", onClick: () => changePage(1) }, "Begin reading \u2192"))) : page === total - 1 ? react_1.default.createElement("div", { className: "end-page" },
                    react_1.default.createElement("span", { className: "ornament" }, "\u2726"),
                    react_1.default.createElement("div", { className: "eyebrow" }, "THE END"),
                    react_1.default.createElement("h2", null, book.language === 'Spanish' ? 'Una lección para recordar' : 'A little lesson to remember'),
                    react_1.default.createElement("p", null, book.moral),
                    react_1.default.createElement("button", { className: "secondary", onClick: () => changePage(0) }, "Read again")) : react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "art-page" },
                        react_1.default.createElement("img", { src: imageUrl(book, page), alt: current.scene })),
                    react_1.default.createElement("div", { className: "text-page" },
                        react_1.default.createElement("span", { className: "eyebrow" },
                            "CHAPTER ",
                            String(page).padStart(2, '0')),
                        react_1.default.createElement("h2", null, current.heading),
                        react_1.default.createElement("p", { className: 'story-text age-' + (book.age <= 5 ? 'early' : book.age <= 8 ? 'growing' : 'confident') }, current.text),
                        react_1.default.createElement("span", { className: "page-number" }, page)))),
                react_1.default.createElement("div", { className: "pagination" },
                    react_1.default.createElement("button", { className: "secondary", disabled: page === 0, onClick: () => changePage(page - 1) }, "\u2190 Previous"),
                    react_1.default.createElement("div", { className: "page-progress" },
                        react_1.default.createElement("span", null, page === 0 ? 'Cover' : page === total - 1 ? 'Ending' : `Page ${page} of ${book.pages.length}`),
                        react_1.default.createElement("div", null, Array.from({ length: total }, (_, i) => react_1.default.createElement("button", { key: i, className: i === page ? 'dot current' : 'dot', "aria-label": i === 0 ? 'Cover' : i === total - 1 ? 'Ending' : `Page ${i}`, "aria-current": i === page ? 'page' : undefined, onClick: () => changePage(i) })))),
                    react_1.default.createElement("button", { className: "secondary", disabled: page === total - 1, onClick: () => changePage(page + 1) }, "Next \u2192")),
                react_1.default.createElement("p", { className: "reader-note" }, "For parents and teachers: review the story and illustrations before sharing. Read-aloud uses your browser's available voices."))),
        react_1.default.createElement("footer", null,
            react_1.default.createElement("span", null, "\u2726 \u00A0 storybookstudio."),
            react_1.default.createElement("span", null, "Made for little imaginations \u00B7 Python + React")));
}
(0, client_1.createRoot)(document.getElementById('root')).render(react_1.default.createElement(App, null));

})(window.__storybookRequire,{});
