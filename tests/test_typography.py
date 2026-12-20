import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build


class Typography(unittest.TestCase):
    def test_spaced_hyphen_and_en_dash_become_dash(self):
        self.assertEqual(build.typo('Писать с душою - ценный труд'), 'Писать с душою\u00a0– ценный труд')
        self.assertEqual(build.typo('друзей –  в худшем'), 'друзей\u00a0– в худшем')
        self.assertEqual(build.typo('просветлели  –\nдалее'), 'просветлели\u00a0–\nдалее')
        self.assertEqual(build.typo('уже — тире, слово—слово'), 'уже\u00a0– тире, слово–слово')
        self.assertEqual(build.typo('- Привет\nлета,–\nОткроются'), '– Привет\nлета,–\nОткроются')

    def test_hyphens_ranges_and_rules_stay(self):
        for s in ['Зимушка-зима', 'кто-то :-)', '1914–1918', '- - - - -', '--------', 'уже\u00a0– тире']:
            self.assertEqual(build.typo(s), s)


if __name__ == '__main__':
    unittest.main()
