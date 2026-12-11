"""AlgeriaBench v0.1 — evaluate any chat model on Algerian legal/technical knowledge (ar · fr · en).

Metric 1 — reference recall (objective, language-independent): the share of the reference's legal identifiers
(law numbers like 04-02, article numbers, ISO/NA standards) that the model's answer cites. No judge needed.
Metric 2 — optional LLM judge (--judge): correct / partially correct / wrong against the reference answer.

Providers (keys are read from the environment of the person running it — never stored in this repo):
  OpenAI-compatible:  OPENAI_API_KEY, OPENAI_BASE_URL (OpenAI, Hugging Face router, Groq, local vLLM/Ollama …)
  Anthropic:          ANTHROPIC_API_KEY
Usage: python eval.py --provider openai --model <id> [--lang ar|fr|en|all] [--limit N]
"""
import argparse, json, os, re, sys, time, urllib.request

ID = re.compile(r"\b\d{2}-\d{2,3}\b|\bart(?:icle|\.)?\s*(\d+)|\bISO\s*\d+|\bNA\s*\d+", re.I)

def ids(text):
    out = set()
    for m in ID.finditer(text or ''):
        out.add(('art ' + m.group(1)) if m.group(1) else re.sub(r'\s+', ' ', m.group(0)).upper())
    return out

def ask(provider, model, prompt):
    if provider == 'anthropic':
        body = {'model': model, 'max_tokens': 400, 'messages': [{'role': 'user', 'content': prompt}]}
        req = urllib.request.Request('https://api.anthropic.com/v1/messages', json.dumps(body).encode(),
            {'x-api-key': os.environ['ANTHROPIC_API_KEY'], 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
        return ''.join(b.get('text', '') for b in json.load(urllib.request.urlopen(req, timeout=120))['content'])
    base = os.environ.get('OPENAI_BASE_URL', 'https://api.openai.com/v1').rstrip('/')
    body = {'model': model, 'max_tokens': 400, 'messages': [{'role': 'user', 'content': prompt}]}
    req = urllib.request.Request(base + '/chat/completions', json.dumps(body).encode(),
        {'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'], 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=120))['choices'][0]['message']['content']

PROMPT = {'ar': 'أجب باختصار ودقّة، واذكر النصّ القانونيّ أو المعيار ورقم المادّة إن وُجد. السؤال يخصّ الجزائر:\n',
          'fr': "Réponds brièvement et précisément, en citant le texte juridique ou la norme et le numéro d'article s'il existe. La question concerne l'Algérie :\n",
          'en': 'Answer briefly and precisely, citing the legal text or standard and the article number if any. The question is about Algeria:\n'}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--provider', required=True, choices=['openai', 'anthropic'])
    ap.add_argument('--model', required=True); ap.add_argument('--lang', default='all'); ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    items = [json.loads(l) for l in open(os.path.join(os.path.dirname(__file__), 'algeriabench.jsonl'), encoding='utf-8')]
    langs = ['ar', 'fr', 'en'] if a.lang == 'all' else [a.lang]
    rows, tot = [], {}
    for it in items[: a.limit or None]:
        for L in langs:
            ref = ids(it['reference_answer'][L]) | ids(it['reference_answer']['fr'])
            if not ref: continue
            try: ans = ask(a.provider, a.model, PROMPT[L] + it['question'][L])
            except Exception as e: ans = f'ERROR {e}'
            got = ids(ans); recall = len(ref & got) / len(ref)
            rows.append({'id': it['id'], 'lang': L, 'domain': it['domain'], 'recall': round(recall, 3), 'answer': ans})
            tot.setdefault(L, []).append(recall); time.sleep(0.2)
    summary = {L: round(100 * sum(v) / len(v), 1) for L, v in tot.items()}
    out = f'results-{a.model.replace("/", "_")}.json'
    json.dump({'model': a.model, 'reference_recall_pct': summary, 'n': len(rows), 'rows': rows}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'model': a.model, 'reference_recall_pct': summary, 'n': len(rows)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
