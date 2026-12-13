# С душою от сердца. Стихотворения разных лет

Сайт и архив творчества Татьяны Давыдовой: стихи, проза, песни на её стихи и декламации.

## Что где лежит

- `content/poems/` — 926 произведений со [Стихи.ру](https://stihi.ru/avtor/tatadavydova), по одному текстовому файлу на каждое (название, дата, раздел, ссылка на оригинал, текст).
- `content/books.json` — разделы автора и порядок произведений в них.
- `content/songs/` — 96 записей с [Избы-Читальни](https://www.chitalnya.ru/users/tatadavydova/): песни, декламации, видео, с текстами.
- `media/books/` — две изданные книги в EPUB, FB2 и PDF с обложками; `content/ebooks/` — их тексты для чтения на сайте (собираются из EPUB командой `python3 tools/import_ebooks.py`).
- `media/audio/` — 93 аудиозаписи в mp3 (128 кбит/с).
- `assets/` — оформление сайта.
- `tools/` — программы для сбора архива и сборки сайта; `tests/` — проверки (`python3 -m unittest discover tests`).
- `design/` — три первых эскиза оформления.

## Как собрать сайт

```
python3 tools/build.py
python3 -m http.server 8000 -d _site
```

Сайт откроется по адресу http://localhost:8000. Нужен только Python 3, дополнительных библиотек нет.

## Как обновить архив

```
python3 tools/scrape_stihi.py
python3 tools/scrape_chitalnya.py --audio
python3 tools/scrape_youtube.py
```

Программы скачивают только то, чего ещё нет в архиве. Чтобы добавить стихотворение вручную, достаточно положить файл в `content/poems/` и дописать его номер в нужный раздел в `content/books.json`.

## Публикация

При каждом изменении в ветке `main` сайт собирается и публикуется на GitHub Pages (`.github/workflows/pages.yml`). В настройках репозитория (Settings → Pages) в поле Source должно быть выбрано «GitHub Actions».

© Татьяна Сергеевна Давыдова. Все права на произведения принадлежат автору.
