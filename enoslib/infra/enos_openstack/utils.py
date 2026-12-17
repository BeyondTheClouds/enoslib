import contextlib
import logging
import os
from pathlib import Path
from typing import Dict, Generator, Union

logger = logging.getLogger(__name__)


def parse_rc_file(rc_file: Union[Path, str]) -> Dict[str, str]:
    """Parse an OpenStack rc file into a dict of credentials.

    Unlike source_credentials_from_rc_file, this doesn't touch os.environ:
    the returned credentials are meant to be passed around explicitly.
    """
    credentials: Dict[str, str] = {}
    with open(rc_file) as file:
        for line in file.readlines():
            if "export" in line:
                key = line.split("=")[0].split(" ")[1]
                value = line.split("=")[1].strip().replace('"', "")
                credentials[key] = value
                if key in ["OS_AUTH_TYPE", "OS_AUTH_URL", "OS_REGION_NAME"]:
                    logger.debug("%s=%s", key, value)
    # The following avoids:
    # Unauthorized: Error authenticating with application credential:
    # Application credentials cannot request a scope: 'OS_PROJECT_NAME'.
    if credentials.get("OS_AUTH_TYPE") == "v3applicationcredential":
        credentials["OS_PROJECT_NAME"] = ""
    return credentials


@contextlib.contextmanager
def source_credentials_from_rc_file(
    rc_file: Union[Path, str],
) -> Generator[str, None, None]:
    initial_env = os.environ.copy()
    credentials = parse_rc_file(rc_file)
    try:
        os.environ.update(credentials)
        site = credentials["OS_REGION_NAME"].replace('"', "")
        yield site
    except Exception as err:
        raise Exception(err) from err
    finally:
        # change env back to its initial state
        os.environ.clear()
        os.environ.update(initial_env)
