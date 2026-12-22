import configparser
import gettext
import json
import logging
import os
from pathlib import Path
from typing import Callable, List

from sportorg import config

logger = logging.getLogger(__name__)


def _get_conf_locale_old() -> str:
    """Get locale from old configuration file."""
    conf = configparser.ConfigParser()
    try:
        conf.read(config.CONFIG_INI)
    except Exception as e:
        logger.exception(e)
        # remove incorrect config
        os.remove(config.CONFIG_INI)
    return conf.get("locale", "current", fallback=config.DEFAULT_LOCALE)


def _get_conf_locale() -> str:
    file = Path(config.SETTINGS_JSON)
    if not file.exists():
        return _get_conf_locale_old()

    settings_data = json.loads(file.read_text(encoding="utf-8"))
    return settings_data.get("locale", config.DEFAULT_LOCALE)


locale_current = _get_conf_locale()


def get_languages() -> List[str]:
    return sorted(os.listdir(path=config.LOCALE_DIR))


def generate_mo() -> None:
    """Compile every language: a build has to ship all of them, not only the
    one the build machine happens to run with."""
    import polib

    name = config.NAME.lower()
    for language in get_languages():
        path = config.locale_dir(language, "LC_MESSAGES", name)
        try:
            po = polib.pofile(path + ".po")
            po.save_as_mofile(path + ".mo")
        except Exception as e:
            logger.error(str(e))


if __name__ == "__main__":
    # FIXME move to another file
    logger.info("Generate mo files")
    generate_mo()


def locale() -> Callable[[str], str]:
    cat = gettext.Catalog(
        config.NAME.lower(),
        config.LOCALE_DIR,
        languages=[locale_current],
        fallback=True,
    )

    def get_text(message: str) -> str:
        return cat.gettext(message)

    return get_text


translate = locale()
