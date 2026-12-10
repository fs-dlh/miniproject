"""Tests: each test gets its own empty database in a temporary folder (tmp_path)."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "test.db"))


def test_home_page_answers(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Items" in res.text


def test_api_starts_empty(client):
    assert client.get("/api/items").json() == []


def test_api_adds_an_item(client):
    res = client.post("/api/items", json={"title": "First item"})
    assert res.status_code == 201
    assert [i["title"] for i in client.get("/api/items").json()] == ["First item"]


def test_api_refuses_an_empty_title(client):
    assert client.post("/api/items", json={"title": "   "}).status_code == 400


def test_form_adds_an_item_shown_on_the_page(client):
    client.post("/items", data={"title": "From the form"})
    assert "From the form" in client.get("/").text
