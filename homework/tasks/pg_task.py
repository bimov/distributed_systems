from dataclasses import dataclass

import asyncpg


@dataclass
class ItemEntry:
    item_id: int
    user_id: int
    title: str
    description: str


class ItemStorage:
    def __init__(self):
        """Инициализирует хранилище объявлений."""
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        """Подключает пул соединений к PostgreSQL."""
        self._pool = await asyncpg.create_pool()

    async def disconnect(self) -> None:
        """Закрывает пул соединений."""
        await self._pool.close()

    async def create_tables_structure(self) -> None:
        """
        Создайте таблицу items со следующими колонками:
         item_id (int) - обязательное поле, значения должны быть уникальными
         user_id (int) - обязательное поле
         title (str) - обязательное поле
         description (str) - обязательное поле
        """
        await self._pool.execute(
            """
            CREATE TABLE items (
                item_id INT PRIMARY KEY,
                user_id INT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL
            );
            """
        )

    async def save_items(self, items: list[ItemEntry]) -> None:
        """
        Напишите код для вставки записей в таблицу items одним запросом, цикл
        использовать нельзя.
        """
        await self._pool.executemany(
            """
            INSERT INTO items (item_id, user_id, title, description)
            VALUES ($1, $2, $3, $4);
            """,
            [
                (item.item_id, item.user_id, item.title, item.description)
                for item in items
            ],
        )

    async def find_similar_items(
        self, user_id: int, title: str, description: str
    ) -> list[ItemEntry]:
        """
        Напишите код для поиска записей, имеющих указанные user_id, title и description.
        """
        rows = await self._pool.fetch(
            """
            SELECT item_id, user_id, title, description
            FROM items
            WHERE user_id = $1 AND title = $2 AND description = $3;
            """,
            user_id,
            title,
            description,
        )
        return [ItemEntry(**dict(row)) for row in rows]
