"""Counted Russian phrases -> local intent model -> synthetic district."""
import re
import random
from local_ml import IntentClassifier
from geomodel import validate_request, validate_feature_collection

TRAIN = {
    'Парк': ['парки', 'парк', 'городских парков', 'зелёные скверы', 'парка'],
    'Школа': ['школа', 'школы', 'школ', 'школу', 'учебные заведения'],
    'Дом': ['дом', 'дома', 'домов', 'жилых зданий', 'жилые здания'],
    'Дорога': ['дорога', 'дороги', 'дорог', 'улицы', 'улиц']
}
MODEL = IntentClassifier(TRAIN)

def parse(text):
    if not isinstance(text,str) or len(text)>500 or re.search(r'[-−]\s*\d|\d[.,]\d',text):
        raise ValueError('Используйте целые положительные числа.')
    parts = re.split(r'(\d+)',text.lower())
    if len(parts)<3:
        raise ValueError('Пример: 3 парка, 2 школы и 4 дома.')
    plan = {}
    for amount,phrase in zip(parts[1::2],parts[2::2]):
        phrase = re.split(r'[,;.]|\s+в\s+|\s+и\b',phrase.strip())[0]
        if not int(amount) or not phrase:
            raise ValueError('Укажите число от 1 до 50 и тип объекта.')
        label = MODEL.predict('слой '+phrase).label
        plan[label] = plan.get(label,0)+int(amount)
    return plan

def district(text,lat,lon,seed):
    plan = parse(text)
    validate_request(sum(plan.values()),lat,lon)
    rng = random.Random(seed)
    cells = rng.sample(range(64),64)
    features = []
    def point(a,b):
        return [round(lon+a,7),round(lat+b,7)]
    for label,count in plan.items():
        for i in range(count):
            if label=='Дорога':
                t=(i//2+1)/((count+1-i%2)//2+1)
                coords=([point(-.04,.04*t-.02),point(.04,.04*t-.02)] if i%2==0
                        else [point(.08*t-.04,-.02),point(.08*t-.04,.02)])
                kind='LineString'
            else:
                j=cells.pop()
                x,y=(j%8-3.5)*.01,(j//8-3.5)*.005
                if label=='Школа':
                    kind,coords='Point',point(x,y)
                else:
                    w=.0038 if label=='Парк' else .002
                    h=w*.45
                    kind='Polygon'
                    coords=[[point(x+a,y+b) for a,b in
                             [(-w,-h),(w,-h),(w,h),(-w,h),(-w,-h)]]]
            features.append(dict(type='Feature',id=len(features)+1,
                geometry=dict(type=kind,coordinates=coords),
                properties=dict(name=f'{label} {i+1}',layer=label,
                                source='synthetic-district',verified=False)))
    return validate_feature_collection(dict(type='FeatureCollection',features=features,
        model_info=dict(intent=', '.join(f'{k} × {v}' for k,v in plan.items()),seed=seed)))
