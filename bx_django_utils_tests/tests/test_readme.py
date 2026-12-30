import subprocess
import unittest
from unittest import TestCase

from bx_py_utils.auto_doc import assert_readme_block
from cli_base.cli_tools.test_utils.rich_test_utils import strip_ansi_codes
import django

from bx_django_utils_tests.constants import PACKAGE_ROOT
from bx_django_utils_tests.test_app.management.commands.update_readme import (
    README_FILENAME,
    auto_doc_in_readme,
)


class Readme(TestCase):
    @unittest.skipUnless(
        condition=django.VERSION >= (6, 0),
        reason='Use Django 6.0+ DocStrings',
    )
    def test_auto_doc_in_readme(self):
        auto_doc_in_readme()

    def test_make_help_in_readme(self):
        root_path = PACKAGE_ROOT
        output = subprocess.check_output(['make', '-s', 'help'], cwd=root_path, text=True)
        help_text = strip_ansi_codes(output).rstrip()
        text_block = (
            '```bash\n'
            '~$ git clone https://github.com/boxine/bx_django_utils.git\n'
            '~$ cd bx_django_utils\n'
            '~/bx_django_utils$ make\n'
            f'{help_text}\n'
            '```'
        )
        assert_readme_block(
            readme_path=root_path / README_FILENAME,
            text_block=text_block,
            start_marker_line='[comment]: <> (✂✂✂ make help start ✂✂✂)',
            end_marker_line='[comment]: <> (✂✂✂ make help end ✂✂✂)',
        )
