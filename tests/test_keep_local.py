"""Запуск: python3 -m unittest discover tests"""
import contextlib, io, json, pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build
from poems import poem_ids, read_poems
from scrape_stihi import keep_local, keep_titles, move_sections


def book(bid, *poems):
    return dict(id=bid, title='Раздел ' + bid, poems=list(poems))


class KeepLocal(unittest.TestCase):
    def test_unchanged_remote_keeps_local_place(self):
        index = [book('1', 'A', 'B')]
        keep_local(index, [book('1', 'A', 'L', 'B')], {'A', 'B', 'L'})
        self.assertEqual(index[0]['poems'], ['A', 'L', 'B'])

    def test_first_last_and_consecutive(self):
        index = [book('1', 'A', 'B')]
        keep_local(index, [book('1', 'L0', 'A', 'L1', 'L2', 'B', 'L3')], {'A', 'B', 'L0', 'L1', 'L2', 'L3'})
        self.assertEqual(index[0]['poems'], ['L0', 'A', 'L1', 'L2', 'B', 'L3'])

    def test_new_remote_poems_and_lost_neighbour(self):
        index = [book('1', 'N', 'B', 'C')]
        keep_local(index, [book('1', 'A', 'L', 'B', 'C')], {'L', 'B', 'C', 'N'})
        self.assertEqual(index[0]['poems'], ['N', 'L', 'B', 'C'])

    def test_missing_file_dropped_and_single_section(self):
        index = [book('1', 'A'), book('2', 'B')]
        keep_local(index, [book('1', 'A', 'L', 'ghost'), book('2', 'B', 'L'), book('9', 'L', 'M')], {'A', 'B', 'L', 'M'})
        self.assertEqual([b['poems'] for b in index], [['A', 'L'], ['B'], ['M']])

    def test_id_comes_from_metadata_not_filename(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / 'My poem.md').write_text('---\nid: "manual-1"\ntitle: "Т"\n---\nстрока\n', encoding='utf-8')
            poems = read_poems(pathlib.Path(d))
        self.assertEqual(list(poems), ['manual-1'])
        index = [book('1', 'A')]
        keep_local(index, [book('1', 'A', 'manual-1')], set(poems))
        self.assertEqual(index[0]['poems'], ['A', 'manual-1'])

    def test_draft_without_header_does_not_stop_update(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / 'draft.md').write_text('просто строчки\n', encoding='utf-8')
            (d / 'broken.md').write_text('---\nid: manual-2\n---\nтекст\n', encoding='utf-8')
            (d / 'ok.md').write_text('---\nid: "manual-1"\n---\nтекст\n', encoding='utf-8')
            have, bad = poem_ids(d)
        self.assertEqual([f.name for f in bad], ['broken.md', 'draft.md'])
        index = [book('1', 'A')]
        keep_local(index, [book('1', 'A', 'manual-1', 'broken', 'gone')], have | {'A'})
        self.assertEqual(index[0]['poems'], ['A', 'manual-1', 'broken'])


    def test_build_skips_malformed_poems_but_not_a_bad_catalog(self):
        with tempfile.TemporaryDirectory() as d, patch.object(build, 'SRC', pathlib.Path(d)):
            folder = build.SRC / 'poems'
            folder.mkdir()
            template = '---\nid: "{id}"\ntitle: "Стихи"\ndate: "{date}"\ntime: ""\nrubric: ""\n---\nТекст\n'
            (folder / 'ok.md').write_text(template.format(id='ok', date='2026-12-01'), encoding='utf-8')
            (folder / 'broken.md').write_text('Черновик', encoding='utf-8')
            (folder / 'bad-date.md').write_text(template.format(id='bad-date', date='2026-13-01'), encoding='utf-8')
            (folder / 'missing.md').write_text('---\nid: "missing"\n---\nТекст\n', encoding='utf-8')
            catalog = build.SRC / 'books.json'
            catalog.write_text('[{"id":"2","title":"Зима","poems":["ok","broken","bad-date","missing"]}]', encoding='utf-8')
            warnings = io.StringIO()
            with contextlib.redirect_stderr(warnings):
                poems, sections = build.load()
            self.assertEqual(list(poems), ['ok'])
            self.assertEqual([p['id'] for p in sections[0]['poems']], ['ok'])
            for reason in ('broken.md: not enough values', 'bad-date.md: month must be', "missing.md: 'title'"):
                self.assertIn(reason, warnings.getvalue())
            catalog.write_text('{', encoding='utf-8')
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(json.JSONDecodeError):
                build.load()


if __name__ == '__main__':
    unittest.main()


class KeepTitles(unittest.TestCase):
    def test_existing_section_keeps_site_title_and_new_section_gets_remote_title(self):
        old = [dict(id='1', title='Название из редактора', epigraph='Две\nстроки', poems=['A'])]
        index = [dict(id='1', title='Название на Стихи.ру', poems=['A']), dict(id='2', title='Новый сборник', poems=['B'])]
        keep_titles(index, old)
        self.assertEqual([b['title'] for b in index], ['Название из редактора', 'Новый сборник'])
        self.assertEqual([b.get('epigraph') for b in index], ['Две\nстроки', None])


class MoveSections(unittest.TestCase):
    def poem(self, folder, name, head):
        (folder / name).write_text(f'---\n{head}\n---\nСтрока\n', encoding='utf-8')

    def test_remote_move_updates_poem_file_and_site_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp)
            folder = src / 'poems'
            folder.mkdir()
            self.poem(folder, 'A.md', 'id: "A"\ntitle: "А"\ndate: "2020-01-01"\nbook: "1"')
            self.poem(folder, 'B.md', "title: Б\ndate: 2020-01-02\nid: B\nbook: '1'")
            self.poem(folder, 'C.md', 'id: "C"\ntitle: "В"\ndate: "2020-01-03"')
            self.poem(folder, 'F.md', '  id: F\n  title: Е\n  date: 2020-01-05')
            self.poem(folder, 'E.md', 'id: "E"\ntitle: "Д"\ndate: "2020-01-04"\nbook: "2"')
            old = [book('1', 'A', 'B', 'C', 'E', 'F'), book('2')]
            index = [book('1', 'E'), book('2', 'A', 'B', 'C', 'F', 'N')]
            self.assertEqual(move_sections(index, old, folder), ['A', 'B', 'C', 'F'])
            (src / 'books.json').write_text(json.dumps(index), encoding='utf-8')
            with patch.object(build, 'SRC', src):
                _, books = build.load()
            placed = {b['id']: {p['id'] for p in b['poems']} for b in books}
            # Д осталось в разделе, выбранном в редакторе: на Стихи.ру его не переносили
            self.assertEqual(placed, {'2': {'A', 'B', 'C', 'E', 'F'}})
            self.assertEqual((folder / 'A.md').read_text(encoding='utf-8'),
                             '---\nid: "A"\ntitle: "А"\ndate: "2020-01-01"\nbook: "2"\n---\nСтрока\n')
