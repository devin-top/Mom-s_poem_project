import pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build


class Reading(unittest.TestCase):
    def test_mode_is_set_before_styles_and_toggle_is_on_every_page(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build, 'OUT', pathlib.Path(tmp)), patch.object(build, 'PAGES', []):
            build.page('stihi/index.html', 'Стихи', '')
            doc = (pathlib.Path(tmp) / 'stihi/index.html').read_text(encoding='utf-8')
        self.assertLess(doc.index('root.dataset.mode ='), doc.index('../assets/style.css'))
        self.assertIn('<button type="button" data-toggle="mode" hidden></button></p>', doc)

    def test_only_prose_lines_skip_the_hanging_indent(self):
        self.assertIn('<div class="verse">', build.verse('Строка\nСтрока'))
        self.assertIn('<div class="verse flow">', build.verse('Абзац прозы. ' * 8))

    def test_styles_keep_print_and_evening_rules(self):
        css = (build.ROOT / 'assets/style.css').read_text(encoding='utf-8')
        self.assertIn('@media print{\nbody{background:#fff;color:#000', css)
        self.assertIn(':root[data-mode="dark"]{', css)
        self.assertIn('.flow .l{padding-left:0;text-indent:0}', css)


if __name__ == '__main__':
    unittest.main()
