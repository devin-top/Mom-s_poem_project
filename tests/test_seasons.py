import pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build


class Seasons(unittest.TestCase):
    def test_generated_theme_bootstrap_precedes_styles_and_footer_has_all_choices(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(build, 'OUT', pathlib.Path(folder)):
            build.page('stihi/index.html', 'Стихотворения автора', '')
            page = (pathlib.Path(folder) / 'stihi/index.html').read_text(encoding='utf-8')
        self.assertLess(page.index('root.dataset.theme ='), page.index('../assets/style.css'))
        self.assertIn('<label for="theme">Оформление:</label>', page)
        self.assertIn('<select id="theme"><option value="auto">по времени года</option>'
                      '<option value="winter">зима</option><option value="spring">весна</option>'
                      '<option value="summer">лето</option><option value="autumn">осень</option></select>', page)

    def test_daily_pools_keep_archive_categories_and_copy_credit(self):
        poems, sections = build.load()
        recent = sorted(poems.values(), key=lambda p: (p['date'], p['time']), reverse=True)
        pools = build.daily_poems(recent, sections)
        section_ids = {b['id']: {p['id'] for p in b['poems']} for b in sections}
        for season, section in [('winter', '2'), ('spring', '8'), ('summer', '14'), ('autumn', '15')]:
            with self.subTest(season=season):
                self.assertTrue(pools[season])
                self.assertLessEqual({p['id'] for p in pools[season]}, section_ids[section])
                self.assertEqual(pools[season][0]['url'], build.PUBLIC_SITE + 'stihi/' + pools[season][0]['id'] + '/')
                self.assertEqual(pools[season][0]['source'], poems[pools[season][0]['id']]['source'])
        self.assertEqual(len(pools['recent']), 60)
        self.assertEqual(build.daily_poems(recent, [])['winter'], [])
        self.assertEqual(build.daily_poems(recent, [])['recent'], pools['recent'])
