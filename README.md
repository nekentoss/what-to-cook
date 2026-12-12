# Что приготовить?

Отметьте продукты, которые есть дома. Приложение подберёт рецепты и покажет, чего не хватает для каждого блюда. Можно добавить свой продукт или рецепт, изменить инструкцию и состав.

Страница на JavaScript обращается к FastAPI. Рецепты хранятся в SQLite. Процент совпадения считает [отдельная функция](app/matching.py). Исходный код, сгенерированный Codex, сохранён в ветке [mvp](https://github.com/nekentoss/what-to-cook/tree/mvp). Изменения в `main` проходят через Pull Request.

## Запуск

```bash
docker compose up --build -d
docker compose exec web python -m app.seed
```

Откройте [приложение](http://127.0.0.1:8000) или [документацию API](http://127.0.0.1:8000/docs). В демобазе 15 продуктов и 6 рецептов. Выберите молоко и нажмите «Подобрать рецепты». У омлета появится 25%. Добавьте яйцо и повторите подбор: получится 50%. Если отметить также соль и растительное масло, появится «Все ингредиенты есть».

Команда `docker compose down` останавливает сервер. Данные остаются в томе. Повторное заполнение добавляет только отсутствующие названия. При правке файлов в `app/` сервер в контейнере перезагружается.

## Локальный запуск и тесты

Из корня проекта с Python 3.9 и Node.js 22:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
npm ci
pre-commit install
python -m app.seed
python -m uvicorn app.main:app --reload
```

Путь к базе по умолчанию — `data/recipes.db`. Его можно задать через `DATABASE_PATH`. Проверки запускаются из активного окружения:

```bash
pre-commit run --all-files
python -m pytest tests/test_matching.py --cov=app.matching --cov-fail-under=60
python -m pytest --cov=app --cov-report=term-missing
npm run test:ui
```

Для последней команды нужен Google Chrome. Сценарии используют свою временную базу.

При каждом push и Pull Request [GitHub Actions](.github/workflows/quality.yml) проверяет Python через Ruff, JavaScript через Biome и запускает тесты. Порог покрытия подбора — 60%. Отчёт `coverage.xml` хранится в артефакте `coverage`. Обязательная проверка `Quality Gate` блокирует слияние при ошибке. [Успешный прогон](docs/ci.txt) · [Пример падения линтера в PR № 4](https://github.com/nekentoss/what-to-cook/actions/runs/45006356940)

## Материалы

- [Техническое задание на одной странице](docs/spec.pdf) · [Текст ТЗ](SPEC.md) · [Использование ИИ](AI_USAGE.md)
- [Ревью MVP](REVIEW.md) и [бэклог с приоритетами](TODO.md)
- [Анализ кода](ANALYSIS.md) и [результаты рефакторинга](REFACTORING.md)
- [Четыре слайда к защите](docs/defense.pdf) · [PowerPoint с заметками к выступлению](docs/defense.pptx)
