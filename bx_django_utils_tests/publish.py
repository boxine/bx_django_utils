"""
    Helper to publish this Project to PyPi
"""

from bx_py_utils.path import assert_is_file
from cli_base.cli_tools.subprocess_utils import verbose_check_call
from manageprojects.utilities.publish import publish_package

import bx_django_utils
from bx_django_utils_tests.constants import PACKAGE_ROOT


def publish():
    """
    Publish to PyPi
    Call this via:
        $ .venv/bin/publish
    """
    assert_is_file(PACKAGE_ROOT / 'pyproject.toml')

    verbose_check_call('make', 'test')  # don't publish if tests fail

    publish_package(
        module=bx_django_utils,
        package_path=PACKAGE_ROOT,
    )


if __name__ == '__main__':
    publish()
