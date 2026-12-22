import os
import pytest
import subprocess


def run_tox(plugin):
    """Run the tox suite of the newly created plugin."""
    try:
        subprocess.check_call([
            'tox',
            '--workdir', plugin,
            '-c', os.path.join(plugin, 'tox.ini'),
            '-e', 'py',
        ])
    except subprocess.CalledProcessError as e:
        pytest.fail(str(e))


def test_run_cookiecutter_and_plugin_tests(cookies):
    """Create a new plugin via cookiecutter and run its tests."""
    result = cookies.bake(extra_context={'plugin_name': 'foo-bar'})

    assert result.exit_code == 0
    assert result.exception is None
    assert result.project_path.name == 'pytest-foo-bar'
    assert result.project_path.is_dir()
    assert result.project_path.joinpath('src', 'pytest_foo_bar', '__init__.py').is_file()
    assert result.project_path.joinpath('src', 'pytest_foo_bar', 'plugin.py').is_file()
    assert result.project_path.joinpath('tests', 'test_foo_bar.py').is_file()

    run_tox(str(result.project_path))


LICENSE_LINKS = {
    'MIT': 'https://opensource.org/licenses/MIT',
    'BSD-3': 'https://opensource.org/licenses/BSD-3-Clause',
    'GNU GPL v3.0+': 'https://www.gnu.org/licenses/gpl-3.0.txt',
    'Apache Software License 2.0': (
        'https://www.apache.org/licenses/LICENSE-2.0'
    ),
    'Mozilla Public License 2.0': (
        'https://www.mozilla.org/media/MPL/2.0/index.txt'
    ),
}


@pytest.mark.parametrize('license_name, license_url', LICENSE_LINKS.items())
def test_readme_license_links(cookies, license_name, license_url):
    """Ensure README.rst only includes the link for the selected license."""
    result = cookies.bake(extra_context={'license': license_name})

    assert result.exit_code == 0
    assert result.exception is None

    readme_path = result.project_path.joinpath('README.rst')
    readme = readme_path.read_text(encoding='utf-8')
    readme_lines = readme.splitlines()

    expected_text = (
        f'Distributed under the terms of the `{license_name}`_ license'
    )
    assert expected_text in readme
    assert f'.. _`{license_name}`: {license_url}' in readme_lines

    for other_name, other_url in LICENSE_LINKS.items():
        if other_name != license_name:
            assert other_url not in readme
