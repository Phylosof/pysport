import re
from pathlib import Path

import polib
import pytest

from sportorg import config, settings
from sportorg.common.template import get_text_from_file
from sportorg.models.memory import races
from sportorg.modules.backup.file import File
from sportorg.modules.printing.model import (
    DEFAULT_SPLIT_TEMPLATE,
    resolve_split_template,
)

TEMPLATES = Path(config.package_data_path("templates"))
REPORTS = sorted(
    p.name for p in (TEMPLATES / "reports").iterdir() if p.suffix != ".docx"
)
RUSSIAN_ONLY_LETTERS = re.compile("[ыэъё]", re.IGNORECASE)


def load_po(locale: str) -> polib.POFile:
    return polib.pofile(
        config.locale_dir(locale, "LC_MESSAGES", config.NAME.lower() + ".po")
    )


def test_ukrainian_is_the_default_locale():
    assert config.DEFAULT_LOCALE == "uk_UA"
    assert settings.Settings().locale == "uk_UA"


def test_every_message_is_translated_to_ukrainian():
    ukrainian = {entry.msgid: entry.msgstr for entry in load_po("uk_UA")}

    missing = [e.msgid for e in load_po("ru_RU") if not ukrainian.get(e.msgid)]

    assert missing == []


def test_ukrainian_translation_keeps_placeholders():
    broken = [
        e.msgid for e in load_po("uk_UA") if e.msgid.count("{}") != e.msgstr.count("{}")
    ]

    assert broken == []


def test_ukrainian_texts_have_no_russian_letters():
    texts = {e.msgid: e.msgstr for e in load_po("uk_UA")}
    for path in TEMPLATES.rglob("*.html"):
        texts[str(path)] = path.read_text(encoding="utf-8")

    assert [k for k, v in texts.items() if RUSSIAN_ONLY_LETTERS.search(v)] == []


@pytest.mark.parametrize("name", REPORTS)
def test_report_template_renders(name):
    File("tests/data/test.json").open()
    races_dict = [r.to_dict() for r in races()]

    assert get_text_from_file(
        "reports/" + name,
        race=races_dict[0],
        races=races_dict,
        rent_cards=[],
        current_race=0,
        selected={"persons": []},
        settings={},
    )


@pytest.mark.parametrize(
    "stored, expected",
    [
        ("", DEFAULT_SPLIT_TEMPLATE),
        ("/split/no_such_template.html", DEFAULT_SPLIT_TEMPLATE),
        (DEFAULT_SPLIT_TEMPLATE, DEFAULT_SPLIT_TEMPLATE),
        ("Стандартний шаблон масштаб=75", "Стандартний шаблон масштаб=75"),
    ],
)
def test_split_template_falls_back_when_the_file_is_gone(stored, expected):
    assert resolve_split_template(stored) == expected
