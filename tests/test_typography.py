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

    def test_straight_quotes_become_guillemets(self):
        self.assertEqual(build.typo('"Поговори со мной..." Муз. ("шутка")\n"Нищий духом»'), '«Поговори со мной...» Муз. («шутка»)\n«Нищий духом»')

    def test_trailing_year_is_separate_line(self):
        for text in ['Строка\nВторая\n2014', 'Строка\nВторая\n\n2012, 2025.']:
            self.assertIn('<div class="st yr"><span class="l">20', build.verse(text))
        for text in ['2014', 'Строка\nВ 2014 году', 'Строка\n\n1914–1918']:
            self.assertNotIn('yr', build.verse(text))

    def test_year_already_shown_below_is_dropped(self):
        self.assertNotIn('2014', build.verse('Строка\nВторая\n2014.', shown_year='2014'))
        for text in ['Строка\nВторая\n1996', 'Строка\nВторая\n2014, 2024']:
            self.assertIn('st yr', build.verse(text, shown_year='2014'))

    def test_hyphens_ranges_and_rules_stay(self):
        for s in ['Зимушка-зима', 'кто-то :-)', '1914–1918', '- - - - -', '--------', 'уже\u00a0– тире']:
            self.assertEqual(build.typo(s), s)


if __name__ == '__main__':
    unittest.main()
