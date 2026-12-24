import unittest,json
from pathlib import Path
from local_ml import CLASSIFIER,generate_local_ai

class LocalMLTests(unittest.TestCase):
    def test_training_classes(self):
        self.assertEqual(len(CLASSIFIER.examples),4)
        self.assertEqual(CLASSIFIER.total_examples,64)
    def test_holdout(self):
        data=json.loads((Path(__file__).resolve().parents[1]/'data'/'holdout_intents.json').read_text(encoding='utf-8'))
        rate=sum(CLASSIFIER.predict(text).label==label for label,text in data)/len(data)
        self.assertGreaterEqual(rate,.75)
    def test_text_to_geojson(self):
        cases=[('Создай границы городских парков','Polygon'),('Начертить дорожные маршруты','LineString'),('Покажи автобусные остановки','Point')]
        for prompt,kind in cases:
            obj=generate_local_ai(prompt,6,59.94,30.31,42)
            self.assertEqual(len(obj['features']),6)
            self.assertEqual(obj['features'][0]['geometry']['type'],kind)
            self.assertEqual(obj['features'][0]['properties']['source'],'synthetic-local-ml')
            self.assertFalse(obj['features'][0]['properties']['verified'])
    def test_unknown_text(self):
        with self.assertRaises(ValueError):CLASSIFIER.predict('好好好好好')
    def test_reproducibility(self):
        a=generate_local_ai('Создай зеленые зоны',4,59.94,30.31,7)
        b=generate_local_ai('Создай зеленые зоны',4,59.94,30.31,7)
        self.assertEqual(a,b)
if __name__=='__main__':unittest.main()
