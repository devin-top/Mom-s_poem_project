import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
from build import cards, load, page_heading, poem_credit


class Layout(unittest.TestCase):
    def test_sections_use_the_requested_order_and_uniform_card_class(self):
        _, sections = load()
        self.assertEqual([b['id'] for b in sections],
                         ['4', '6', '2', '8', '14', '15', '10', '5', '1', '12', '18', '11', '9',
                          '7', '16', '3', '27', '17', '22', '21', '20', '29', '0', '26', '25', '23'])
        self.assertEqual(cards(sections, '../').count('class="sec"'), len(sections))

    def test_decorated_header_preserves_the_heading_and_escapes_content(self):
        self.assertEqual(page_heading('Птицы & цветы', '30 произведений', 'зима'),
                         '<header class="page-heading"><div><p class="k">зима</p>'
                         '<h1 class="h">Птицы &amp; цветы</h1><p class="sub">30 произведений</p></div></header>')
        self.assertNotIn('class="sub"', page_heading('Об авторе'))

    def test_poem_divider_is_decorative_and_precedes_publication_credit(self):
        credit = poem_credit('Из книги', 'https://stihi.ru/2026/10/16/6940')
        self.assertTrue(credit.startswith('<div class="poem-divider" aria-hidden="true"></div>'
                                          '<p class="meta">Из книги</p><div class="publication">'))
        self.assertIn('Свидетельство о публикации №126101606940', credit)
