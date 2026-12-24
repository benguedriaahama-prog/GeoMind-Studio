import unittest
from district import district,parse
class DistrictTest(unittest.TestCase):
    def test_mix(self):
        self.assertEqual(parse('3 парка, 2 школы и 4 дома, 6 дорог'),{'Парк':3,'Школа':2,'Дом':4,'Дорога':6})
    def test_invalid(self):
        for s in ['привет','0 школ','51 дом','-1 парк','1.5 дома','2 дома и 49 школ','2 xyz']:
            with self.assertRaises(ValueError,msg=s):
                district(s,59,30,42)
    def test_seed(self):
        def run(seed):return district('3 школы, 5 домов',59,30,seed)
        self.assertEqual(run(1),run(1))
        self.assertNotEqual(run(1),run(2))
    def test_types(self):
        fc=district('1 парк, 1 школа, 1 дом, 1 дорога',59,30,42)
        self.assertEqual([f['geometry']['type'] for f in fc['features']],['Polygon','Point','Polygon','LineString'])
