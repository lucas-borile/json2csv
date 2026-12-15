from pathlib import Path

import pytest

from json2csv_gui.converter import load_rows, render_csv


def test_records_from_wrapper(tmp_path: Path) -> None:
    source = tmp_path / "people.json"
    source.write_text(
        '{"people":[{"name":"João","address":{"city":"São Paulo"},'
        '"address.city":"literal","tags":["a,b"]},{"active":true}]}',
        encoding="utf-8-sig",
    )
    rows = load_rows(source, records_key="people")
    assert render_csv(rows, delimiter=";") == (
        'name;address.city;address\\.city;tags;active\r\n'
        'João;São Paulo;literal;"[""a,b""]";\r\n'
        ';;;;true\r\n'
    )
    assert len(render_csv(rows, limit=1).splitlines()) == 2


def test_single_object_with_two_columns(tmp_path: Path) -> None:
    source = tmp_path / "single.json"
    source.write_text('{"a":1,"b":null}', encoding="utf-8")
    assert render_csv(load_rows(source)) == "a,b\r\n1,\r\n"


@pytest.mark.parametrize("payload", ["[]", "[1]", "null", "[{}]", "{"])
def test_invalid_input(tmp_path: Path, payload: str) -> None:
    source = tmp_path / "bad.json"
    source.write_text(payload, encoding="utf-8")
    with pytest.raises(ValueError):
        load_rows(source)


@pytest.mark.parametrize("delimiter", ["", "::", "\n", '"'])
def test_invalid_delimiter(delimiter: str) -> None:
    with pytest.raises(ValueError):
        render_csv([{"a": 1}], delimiter=delimiter)
