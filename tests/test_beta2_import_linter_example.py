"""Run the published architecture example with the tool it names."""
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('invalid_edge', [None, 'reverse-layer', 'sibling'])
def test_documented_import_linter_example_enforces_real_imports(tmp_path, invalid_edge):
    text = (ROOT / 'SPECIFICATION.md').read_text()
    section = text.split('### A.1 Python:', 1)[1].split('### A.2 ', 1)[0]
    config = section.split('```', 2)[1].removeprefix('ini\n').lstrip('\n')
    (tmp_path / '.importlinter').write_text(config)
    package = tmp_path / 'algo'
    package.mkdir()
    (package / '__init__.py').write_text('')
    for module in ('integration', 'evals', 'pipelines', 'adapters', 'prompts', 'tools', 'core', 'contracts'):
        (package / (module + '.py')).write_text('')
    (package / 'integration.py').write_text('import algo.evals\n')
    (package / 'evals.py').write_text('import algo.pipelines\n')
    (package / 'pipelines.py').write_text('import algo.adapters\nimport algo.prompts\nimport algo.tools\nimport algo.core\n')
    (package / 'core.py').write_text('import algo.contracts\n')
    if invalid_edge == 'reverse-layer':
        (package / 'core.py').write_text('import algo.pipelines\n')
    elif invalid_edge == 'sibling':
        (package / 'adapters.py').write_text('import algo.prompts\n')
    result = subprocess.run(
        [sys.executable, '-B', '-c', 'from importlinter.cli import lint_imports_command; lint_imports_command()', '--no-cache'],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
    )
    output = result.stdout + result.stderr
    if invalid_edge is None:
        assert result.returncode == 0, output
        assert '7 kept, 0 broken' in output
    else:
        assert result.returncode != 0, output
        assert 'BROKEN' in output, output
        assert 'algo.core' in output if invalid_edge == 'reverse-layer' else 'algo.adapters' in output
