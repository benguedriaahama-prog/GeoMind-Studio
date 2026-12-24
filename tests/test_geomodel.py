import unittest
from geomodel import generate_offline,validate_feature_collection,build_ai_prompt,model_summary,ValidationError

class GeoModelTests(unittest.TestCase):
    def test_seed_deterministic(self):
        a=generate_offline('transport',10,59.94,30.31,7)
        b=generate_offline('transport',10,59.94,30.31,7)
        self.assertEqual(a,b)
        self.assertEqual(len(a['features']),10)
    def test_templates_geometry(self):
        cases={'points':'Point','roads':'LineString','zones':'Polygon','transport':'Point'}
        for mode,expected in cases.items():
            obj=generate_offline(mode,4,36.8,10.18,42)
            validate_feature_collection(obj)
            self.assertEqual(obj['features'][0]['geometry']['type'],expected)
    def test_geometry_validation(self):
        invalid={'type':'FeatureCollection','features':[{'type':'Feature','properties':{},'geometry':{'type':'Point','coordinates':[181,1]}}]}
        with self.assertRaises(ValidationError):validate_feature_collection(invalid)
        invalid['features'][0]['geometry']={'type':'Polygon','coordinates':[[[0,0],[1,0],[1,1],[0,1]]]}
        with self.assertRaises(ValidationError):validate_feature_collection(invalid)
    def test_summary_bbox(self):
        m=model_summary(generate_offline('roads',5,59.94,30.31,17));self.assertEqual(m['feature_count'],5);self.assertEqual(m['types'],{'LineString':5})
        self.assertLess(m['bbox'][0],m['bbox'][2])
    def test_prompt_is_explicit_synthetic(self):
        self.assertIn('synthetic',build_ai_prompt('parks',4,59.94,30.31).lower())
    def test_permitted_count_and_center(self):
        for args in [('points',0,59,30,1),('points',2,90,30,1),('wrong',2,59,30,1)]:
            with self.assertRaises(ValidationError):generate_offline(*args)
    def test_ai_adapter_with_mock_provider(self):
        import json
        from io import BytesIO
        from unittest.mock import patch
        from geomodel import generate_ai
        fake=generate_offline('points',2,59.94,30.31,7)
        response={'choices':[{'message':{'content':json.dumps(fake)}}]}
        with patch.dict('os.environ',{'OPENROUTER_API_KEY':'unit-test-token','OPENROUTER_MODEL':'unit-test-model'}),patch('geomodel.urlopen',return_value=BytesIO(json.dumps(response).encode())):
            result=generate_ai('parks near center',2,59.94,30.31)
        self.assertEqual(len(result['features']),2)
        self.assertEqual(result['features'][0]['properties']['source'],'synthetic-ai')
        self.assertFalse(result['features'][0]['properties']['verified'])
    def test_ai_adapter_rejects_bad_extent(self):
        import json
        from io import BytesIO
        from unittest.mock import patch
        from geomodel import generate_ai
        fake=generate_offline('points',2,30,30,7)
        response={'choices':[{'message':{'content':json.dumps(fake)}}]}
        with patch.dict('os.environ',{'OPENROUTER_API_KEY':'unit-test-token','OPENROUTER_MODEL':'unit-test-model'}),patch('geomodel.urlopen',return_value=BytesIO(json.dumps(response).encode())):
            with self.assertRaises(ValidationError):generate_ai('parks near center',2,59.94,30.31)
if __name__=='__main__':unittest.main()
