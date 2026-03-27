from httpx import Response
from http.cookies import SimpleCookie


def transfer_cookie(old_response: Response, new_response: Response):
    """
    Полностью копирует cookie одного запроса и присваивает новому запросу

    Args:
        old_response (httpx.Response): Старый запрос у которого есть необходимые cookie
        new_response (httpx.Response): Новый запрос, которому необходимы cookie старого запроса

    Returns:
        new_response (httpx.Response): Новый запрос с cookie старого запроса
    """
    set_cookie_headers = old_response.headers.get_list("set-cookie")
    for cookie_header in set_cookie_headers:
        cookie = SimpleCookie()
        cookie.load(cookie_header)
        for key, morsel in cookie.items():
            new_response.set_cookie(
                key=key,
                value=morsel.value,
                expires=morsel.get("expires"),
                max_age=morsel.get("max-age"),
                domain=morsel.get("domain"),
                path=morsel.get("path"),
                secure=morsel.get("secure", False),
                httponly=morsel.get("httponly", False),
                samesite=morsel.get("samesite"),
            )

    return new_response
