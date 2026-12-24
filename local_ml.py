"""Small trained multilingual multinomial Naive Bayes intent classifier.
The model selects a synthetic geometry template from text; it is not an LLM.
"""
from collections import Counter
import json,math,re
from pathlib import Path
from dataclasses import dataclass

DATA=Path(__file__).parent/'data'
def features(text):
    words=re.findall(r'[^\W\d_]+',text.lower(),flags=re.UNICODE)
    out=[]
    for w in words:
        out.append('w:'+w)
        bounded='^'+w+'$'
        out.extend('c:'+bounded[i:i+3] for i in range(len(bounded)-2))
    return out

@dataclass(frozen=True)
class Prediction:
    label:str
    model_score:float
    known_features:int

class IntentClassifier:
    def __init__(self,training=None):
        data=training if training is not None else json.loads((DATA/'training_intents.json').read_text(encoding='utf-8'))
        self.class_counts={c:Counter(f for t in texts for f in features(t)) for c,texts in data.items()}
        self.vocab=set().union(*(set(c) for c in self.class_counts.values()))
        self.examples={k:len(v) for k,v in data.items()}
        self.total_examples=sum(self.examples.values())
        self.totals={k:sum(v.values()) for k,v in self.class_counts.items()}
    def predict(self,prompt):
        if not isinstance(prompt,str) or not 5<=len(prompt.strip())<=2000:raise ValueError('Описание должно содержать 5–2000 символов')
        q=Counter(f for f in features(prompt) if f in self.vocab)
        # Reject empty/unrecognizable inputs rather than guessing a category.
        if len(q)<3:raise ValueError('Недостаточно известных признаков. Уточните описание объектов.')
        scores={}
        for label,counts in self.class_counts.items():
            logprior=math.log(self.examples[label]/self.total_examples)
            denominator=self.totals[label]+len(self.vocab)
            scores[label]=logprior+sum(n*math.log((counts[f]+1)/denominator) for f,n in q.items())
        best=max(scores,key=scores.get);m=max(scores.values())
        score=math.exp(scores[best]-m)/sum(math.exp(v-m) for v in scores.values())
        return Prediction(best,score,len(q))

CLASSIFIER=IntentClassifier()

def generate_local_ai(prompt,count,lat,lon,seed):
    from geomodel import generate_offline,validate_feature_collection
    pred=CLASSIFIER.predict(prompt)
    model=generate_offline(pred.label,count,lat,lon,seed)
    for f in model['features']:
        f['properties'].update({'source':'synthetic-local-ml','verified':False})
    model['model_info']={'method':'multinomial-naive-bayes + deterministic synthetic geometry','intent':pred.label,'model_score':round(pred.model_score,6),'known_features':pred.known_features}
    return validate_feature_collection(model)

if __name__=='__main__':
    samples=json.loads((DATA/'holdout_intents.json').read_text(encoding='utf-8'));rows=[]
    for expected,prompt in samples:
        p=CLASSIFIER.predict(prompt);rows.append({'expected':expected,'predicted':p.label,'prompt':prompt,'score':p.model_score,'correct':expected==p.label})
    output={'training_examples':CLASSIFIER.total_examples,'holdout_examples':len(rows),'correct':sum(r['correct'] for r in rows),'accuracy':sum(r['correct'] for r in rows)/len(rows),'results':rows,'qualification':'Handcrafted held-out phrases; not a representative real-world accuracy estimate.'}
    (Path(__file__).parent/'examples'/'local_ml_evaluation.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in output.items() if k!='results'},ensure_ascii=False))
