"""A write grant alone must not read habits or routines: writes answer {id, version} without :read."""

from __future__ import annotations

import uuid

import pytest
from conftest import create_record


def writer(platform, ws, *actions: str):
    actor = uuid.uuid4()
    platform.grants[actor] = set(actions)
    return actor, ws


@pytest.mark.parametrize(
    ("plural", "kind"), [("habits", "habit"), ("routines", "routine")]
)
def test_an_empty_patch_does_not_read_the_record(
    client, token, owner, platform, plural, kind
):
    record = create_record(client, token(*owner), plural, description="private note")
    as_writer = token(*writer(platform, owner[1], f"habits.{kind}:write"))
    answer = client.patch(f"/v1/{plural}/{record['id']}", json={}, headers=as_writer)
    assert answer.status_code == 200, answer.text
    assert answer.json() == {"id": record["id"], "version": record["version"]}
    assert "private note" not in answer.text


def test_create_without_read_answers_a_receipt(client, token, owner, platform):
    as_writer = token(*writer(platform, owner[1], "habits.habit:write"))
    made = client.post(
        "/v1/habits", json={"name": "Read", "slug": "read-wo"}, headers=as_writer
    )
    assert made.status_code == 201, made.text
    assert set(made.json()) == {"id", "version"}


def test_a_log_put_without_read_does_not_return_the_existing_log(
    client, token, owner, platform
):
    record = create_record(client, token(*owner))
    path = f"/v1/habits/{record['id']}/logs/2026-10-10"
    first = client.put(
        path, json={"count": 3, "notes": "secret log"}, headers=token(*owner)
    )
    assert first.status_code == 200, first.text
    as_writer = token(*writer(platform, owner[1], "habits.habit:write"))
    again = client.put(path, json={}, headers=as_writer)
    assert again.status_code == 200, again.text
    assert again.json()["log"] == {
        "id": first.json()["log"]["id"],
        "version": first.json()["log"]["version"],
    }
    assert "secret log" not in again.text


def test_the_owner_still_gets_the_whole_record(client, token, owner):
    record = create_record(client, token(*owner))
    answer = client.patch(
        f"/v1/habits/{record['id']}", json={"name": "Walk"}, headers=token(*owner)
    )
    assert answer.json()["name"] == "Walk"
