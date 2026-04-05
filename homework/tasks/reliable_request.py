import abc

import httpx


class ResultsObserver(abc.ABC):
    @abc.abstractmethod
    def observe(self, data: bytes) -> None:
        """Регистрирует успешно полученные данные."""
        ...


async def do_reliable_request(url: str, observer: ResultsObserver) -> None:
    """
    Одна из главных проблем распределённых систем - это ненадёжность связи.

    Ваша задача заключается в том, чтобы таким образом исправить этот код, чтобы он
    умел переживать возвраты ошибок и таймауты со стороны сервера, гарантируя
    успешный запрос (в реальной жизни такая гарантия невозможна, но мы чуть упростим себе задачу).

    Все успешно полученные результаты должны регистрироваться с помощью обсёрвера.
    """

    async with httpx.AsyncClient(timeout=None) as client:
        while True:
            try:
                response = await client.get(url)
                response.raise_for_status()
            except httpx.RequestError:
                continue
            except httpx.HTTPStatusError as error:
                if error.response.status_code >= 500:
                    continue
                raise

            observer.observe(response.content)
            return
