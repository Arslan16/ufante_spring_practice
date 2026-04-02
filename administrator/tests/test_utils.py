from fastapi import Response as FastAPIResponse
from httpx import Response as HTTPXResponse
from utils import transfer_cookie


def test_transfer_cookie_fastapi_response():
    # старый httpx.Response с кукой
    old_response = HTTPXResponse(
        status_code=200,
        headers={"set-cookie": "sessionid=abc123; Path=/; HttpOnly; Secure; SameSite=Lax"}
    )

    # новый FastAPI Response
    new_response = FastAPIResponse(content="Hello")

    # копируем cookie
    transfer_cookie(old_response, new_response)

    # проверяем, что в заголовках есть Set-Cookie
    set_cookie_header = new_response.headers.get("set-cookie")
    assert set_cookie_header is not None
    assert "sessionid=abc123" in set_cookie_header
    assert "Path=/" in set_cookie_header
    assert "HttpOnly" in set_cookie_header
    assert "Secure" in set_cookie_header
    assert "SameSite=Lax" in set_cookie_header
