"""Сравнение запроса по молоку на временном каталоге из 1 000 рецептов."""

from hashlib import sha256
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient
from sqlalchemy import event

from app.main import create_app
from app.models import Product, Recipe


def measure(directory):
    application = create_app(directory / "catalog.db")
    with TestClient(application) as client:
        with application.state.session_factory.begin() as session:
            milk = Product(name="Молоко", normalized_name="молоко")
            salt = Product(name="Соль", normalized_name="соль")
            session.add_all([milk, salt])
            session.flush()
            milk_id = milk.id
            for index in range(1000):
                ingredients = [salt]
                if index == 0:
                    ingredients = [milk]
                elif index == 1:
                    ingredients = [milk, salt]
                session.add(
                    Recipe(name=f"Рецепт {index}", instructions="Смешать", ingredients=ingredients)
                )

        def request():
            response = client.post("/api/matches", json={"product_ids": [milk_id]})
            response.raise_for_status()
            return response

        loaded = []

        def record(recipe, context):
            loaded.append(recipe.id)

        event.listen(Recipe, "load", record)
        try:
            sample = request()
        finally:
            event.remove(Recipe, "load", record)
        assert [r["percentage"] for r in sample.json()] == [100.0, 50.0]

        for _ in range(3):
            request()
        times = []
        for _ in range(15):
            start = perf_counter()
            response = request()
            times.append(1000 * (perf_counter() - start))
            assert response.content == sample.content

    print(f"Рецептов прочитано: {len(loaded)}")
    print(f"Медиана: {median(times):.2f} мс")
    print(f"SHA-256 ответа: {sha256(sample.content).hexdigest()}")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        measure(Path(folder))
