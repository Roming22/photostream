from http import HTTPStatus
from json import loads

from flask.testing import FlaskClient
from pytest import MonkeyPatch

from website.pages._page import IMAGE_DIR, SERVER_DIR, topic_directory

TOPIC = "zzhidden"


def test_hidden_topic_is_unlisted(client: FlaskClient) -> None:
    hidden = SERVER_DIR / IMAGE_DIR / f".{TOPIC}"
    photo = hidden / "photo.jpg"
    hidden.mkdir()
    photo.write_bytes(b"x")
    try:
        images = client.get(f"/{TOPIC}/images")
        assert images.status_code == HTTPStatus.OK
        assert loads(images.data)["images"] == [
            {
                "filename": "photo.jpg",
                "url": f"/static/img/topic/.{TOPIC}/photo.jpg",
            }
        ]

        page = client.get(f"/{TOPIC}")
        assert page.status_code == HTTPStatus.OK
        assert f'topic = "{TOPIC}"' in page.data.decode()

        home = client.get("/")
        body = home.data.decode()
        assert home.status_code == HTTPStatus.OK
        assert f"/{TOPIC}" not in body
        assert f".{TOPIC}" not in body

        deleted = client.delete(f"/{TOPIC}/file/photo.jpg")
        assert deleted.status_code == HTTPStatus.OK
        assert loads(deleted.data)["filepath"] == photo.as_posix()
    finally:
        photo.unlink(missing_ok=True)
        hidden.rmdir()


def test_topic_directory(tmp_path, monkeypatch: MonkeyPatch) -> None:
    root = tmp_path / IMAGE_DIR
    plain = root / "secret"
    hidden = root / ".secret"
    plain.mkdir(parents=True)
    hidden.mkdir()
    monkeypatch.setattr("website.pages._page.SERVER_DIR", tmp_path)

    assert topic_directory("secret") == plain
    assert topic_directory(".secret") == hidden
    assert topic_directory("missing") == root / "missing"
