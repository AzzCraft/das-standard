"""Game documents ship with Standard; adoption is a separate project fact."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = ('README.md', 'GAME_REQUIREMENTS.md', 'GAME_ACCEPTANCE.md', 'DAS_ADOPTION_AND_REFERENCES.md')


def test_preserved_requirements_and_complete_adoption_mapping():
    game = ROOT / 'supplements/game'
    original = ROOT / 'tests/compat/game-supplement/DAS_Game_Supplement.zip'
    assert hashlib.sha256(original.read_bytes()).hexdigest() == '76f8033130bf0d8ec4a8782640aca97438f30a461ffe5a72e048fe25f294b362'
    with zipfile.ZipFile(original) as archive:
        for name in ('GAME_REQUIREMENTS.md', 'GAME_ACCEPTANCE.md'):
            assert (game / name).read_bytes() == archive.read('DAS_Game_Supplement/' + name)
    gs = re.findall(r'^\*\*(GS-\d\d)', (game / 'GAME_REQUIREMENTS.md').read_text(), re.M)
    ga = re.findall(r'^\| (GA-\d\d) ', (game / 'GAME_ACCEPTANCE.md').read_text(), re.M)
    rows = re.findall(r'^\| (GS-\d\d) \| (.+)$', (game / 'DAS_ADOPTION_AND_REFERENCES.md').read_text(), re.M)
    assert gs == [f'GS-{n:02}' for n in range(1, 25)]
    assert ga == [f'GA-{n:02}' for n in range(1, 13)]
    assert [key for key, _ in rows] == gs
    assert set(re.findall(r'GA-\d\d', '\n'.join(row for _, row in rows))) == set(ga)


def test_real_content_archive_contains_bound_game_bytes(tmp_path):
    spec = importlib.util.spec_from_file_location('game_snapshot', ROOT / 'tools/generate_content_snapshot.py')
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    snapshot = generator.build()
    rendered = json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n'
    destination = tmp_path / 'content.zip'
    generator.archive(destination, rendered)
    artifacts = {row['path']: row for row in snapshot['artifacts']}
    with zipfile.ZipFile(destination) as archive:
        assert archive.read('VERSION') == b'1.5.0-beta.4\n'
        for name in FILES:
            path = 'supplements/game/' + name
            assert artifacts[path]['artifactClass'] == 'normative'
            assert archive.read(path) == (ROOT / path).read_bytes()
            assert hashlib.sha256(archive.read(path)).hexdigest() == artifacts[path]['sha256']
        assert archive.read('tests/compat/game-supplement/DAS_Game_Supplement.zip') == (ROOT / 'tests/compat/game-supplement/DAS_Game_Supplement.zip').read_bytes()
