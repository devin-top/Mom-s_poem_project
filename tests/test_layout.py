import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
from build import cards, load


class Layout(unittest.TestCase):
    def test_sections_use_the_requested_order_and_uniform_card_class(self):
        _, sections = load()
        self.assertEqual([b['id'] for b in sections],
                         ['4', '6', '2', '8', '14', '15', '10', '5', '1', '12', '18', '11', '9',
                          '7', '16', '3', '27', '17', '22', '21', '20', '29', '0', '26', '25', '23'])
        self.assertEqual(cards(sections, '../').count('class="sec"'), len(sections))
