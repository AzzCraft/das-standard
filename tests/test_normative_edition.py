"""A content edition must preserve old obligations and bind its new author/view."""
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

from jsonschema import Draft202012Validator
import pytest

ROOT = Path(__file__).resolve().parents[1]


def module_at(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validator = module_at('edition_validator', 'tools/validate_modules.py')
indexes = module_at('edition_indexes', 'tools/generate_spec_indexes.py')


def inputs(root):
    return validator.load(root / 'standard_modules.json'), validator.load(root / 'migration/legacy_normative_baseline.json')


@pytest.fixture
def bundle(tmp_path):
    root = tmp_path / 'standard'
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.pytest_cache'))
    return root


def test_all_original_bytes_are_recovered_without_resampling_baseline():
    catalog, baseline = inputs(ROOT)
    validator.validate(catalog, baseline)
    assert catalog['standardVersion'] == (ROOT / 'VERSION').read_text().strip()
    for source in baseline['sources']:
        original = validator.legacy_source(ROOT, source)
        assert hashlib.sha256(original.encode()).hexdigest() == source['sha256']
    assert len(baseline['units']) == 479
    assert hashlib.sha256((ROOT / 'tests/compat/v1.4.0/standard_manifest.json').read_bytes()).hexdigest() == '64c16351258c9f34624197062e054f0e1441c29ac41959d3f5fbd5e7a72cf2a2'
    assert validator.render_views(catalog, baseline) == validator.render_views(catalog, baseline)
    for relative, text in validator.render_views(catalog, baseline).items():
        assert (ROOT / relative).read_text() == text


def test_current_templates_and_addenda_bind_the_current_edition():
    version = (ROOT / 'VERSION').read_text().strip()
    templates = (ROOT / 'appendices/appendix-m-doc-family-governance-and-module-doc-templates.md').read_text()
    assert templates.count('**Governing standard:** Docs as Software (DAS) Standard v' + version) == 8
    for relative in ('DAS_DEPLOYMENT_ADDENDUM.md', 'DAS_GOVERNANCE_COLLABORATION.md'):
        text = (ROOT / relative).read_text()
        assert 'subordinate to the Docs as Software (DAS) Standard v' + version + '.' in text
        assert 'Governing standard:' in text
    prompt = (ROOT / 'templates/prompts/generate_master_doc_from_PRD.md').read_text()
    assert '**Standard:** Docs as Software (DAS) Standard v' + version + '.' in prompt


@pytest.mark.parametrize('fault', ['stale-template', 'wrong-governing-version', 'stale-prompt', 'weaken-addendum'])
def test_edition_binding_cannot_waive_norms_or_restore_stale_templates(bundle, fault):
    version = (bundle / 'VERSION').read_text().strip()
    path = bundle / {'stale-template': 'appendices/appendix-m-doc-family-governance-and-module-doc-templates.md',
                     'wrong-governing-version': 'DAS_DEPLOYMENT_ADDENDUM.md',
                     'stale-prompt': 'templates/prompts/generate_master_doc_from_PRD.md',
                     'weaken-addendum': 'DAS_GOVERNANCE_COLLABORATION.md'}[fault]
    text = path.read_text()
    if fault == 'weaken-addendum': changed = text.replace('There MUST be a single', 'There MAY be a single', 1)
    else: changed = text.replace('v' + version, 'v9.0.0' if fault == 'wrong-governing-version' else 'v1.4.0', 1)
    assert changed != text
    path.write_text(changed)
    with pytest.raises(ValueError): validator.validate(*inputs(bundle), bundle)


@pytest.mark.parametrize('fault', ['old_must', 'old_bullet', 'old_context', 'missing_boundary', 'duplicate_boundary',
                                  'new_owner', 'missing_section', 'missing_case', 'renamed_case', 'missing_export',
                                  'claim_qualification'])
def test_edition_cannot_hide_loss_or_change_of_obligations(bundle, fault):
    catalog, baseline = inputs(bundle)
    manifest_path = bundle / 'standard_manifest.json'
    manifest = validator.load(manifest_path)
    if fault in {'old_must', 'old_bullet', 'missing_boundary', 'duplicate_boundary'}:
        path = bundle / 'SPECIFICATION.md'; text = path.read_text()
        if fault == 'old_must': text = text.replace('MUST', 'MAY', 1)
        elif fault == 'old_bullet': text = text.replace('which repo(s)', 'optional repository', 1)
        elif fault == 'missing_boundary': text = text.replace(validator.EDITION_MARKER, '', 1)
        else: text += validator.EDITION_MARKER
        path.write_text(text)
    elif fault == 'old_context':
        path = bundle / 'DAS_STANDARD_CONTEXT_PACK.md'; path.write_text(path.read_text().replace('**MUST:**', '**MAY:**', 1))
    elif fault == 'new_owner':
        core = next(m for m in catalog['modules'] if m['id'] == 'das.core')
        security = next(m for m in catalog['modules'] if m['id'] == 'das.security-agent')
        core['clauseIds'].remove('cl-13.2'); security['clauseIds'].append('cl-13.2')
    elif fault == 'missing_section':
        path = bundle / 'modules/edition-1.5.md'; path.write_text(path.read_text().replace('### 13.11 ', '#### Removed section ', 1))
    elif fault in {'missing_case', 'renamed_case'}:
        path = bundle / 'modules/acceptance-1.5.md'; text = path.read_text()
        text = text.replace('| A01.1 |', '| A99.1 |' if fault == 'renamed_case' else '| omitted |', 1)
        path.write_text(text)
    elif fault == 'missing_export': manifest['requiredArtifacts'].remove('modules/edition-1.5.md')
    else: manifest['extensions']['qualificationEligible'] = True
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError): validator.validate(catalog, baseline, bundle)


def test_generated_tail_has_only_one_author(bundle):
    path = bundle / 'SPECIFICATION.md'
    original = path.read_text()
    prefix, tail = original.split(validator.EDITION_MARKER)
    path.write_text(prefix + validator.EDITION_MARKER + tail.replace('Agent', 'unapproved actor', 1))
    result = subprocess.run([sys.executable, '-I', '-B', 'tools/validate_modules.py', '--check'],
                            cwd=bundle, capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert 'stale generated module view: SPECIFICATION.md' in result.stdout + result.stderr
    catalog, baseline = inputs(bundle)
    path.write_text(validator.render_views(catalog, baseline, bundle)['SPECIFICATION.md'])
    validator.validate(catalog, baseline, bundle)
    assert path.read_text() == original


@pytest.mark.parametrize('version', ['1.5.0-beta..1', '1.5.0-beta.01', '01.5.0-beta.1', '1.5.0-beta.1+'])
def test_authoritative_version_rejects_noncanonical_prereleases(bundle, monkeypatch, version):
    (bundle / 'VERSION').write_text(version + '\n'); monkeypatch.setattr(indexes, 'ROOT', bundle)
    with pytest.raises(ValueError, match='invalid authoritative'): indexes.payloads()


@pytest.mark.parametrize('version', ['1.4.0', '1.5.0-beta.1', '1.5.0-beta.10', '1.5.0-beta.1+build.2'])
def test_id_registry_schema_accepts_historical_and_new_versions(version):
    registry = deepcopy(validator.load(ROOT / 'ids/standard_ids.json')); registry['standardVersion'] = version
    Draft202012Validator(validator.load(ROOT / 'standard_ids.schema.json')).validate(registry)


def test_each_template_declares_normative_and_informative_portions():
    catalog = validator.load(ROOT / 'template_catalog.json')
    for template in catalog['templates']:
        assert 'Normative portions:' in template['notes']
        assert 'Informative portions:' in template['notes']


def test_bilingual_specification_preserves_clauses_and_references():
    import re

    en, zh = [(ROOT / name).read_text() for name in ('SPECIFICATION.md', 'SPECIFICATION.zh-CN.md')]
    assert not re.search(r'[\u3400-\u9fff]', en)
    assert '文码合一' in zh and '规范用语' in zh
    assert '[Chinese edition](SPECIFICATION.zh-CN.md)' in en
    assert '[英文版](SPECIFICATION.md)' in zh
    assert '#### 资料性参考文献' in zh and '#### Informative references' not in zh
    assert '若设置了 `failureOnNoResults = true`，则阻断门禁或 `source_of_truth` 门禁' in zh
    assert zh.count('configHash` 中的至少一项') == 3
    for text in (en, zh):
        headings = re.findall(r'^## (\d+)\. ', text, re.M)
        assert headings == [str(i) for i in range(1, 14)]
        clauses = re.findall(r'^#{3,4} (\d+\.\d+(?:\.\d+)*) ', text, re.M)
        assert len(clauses) == len(set(clauses)) == 120
        assert ['cl-' + number for number in clauses] == [c['id'] for c in indexes.payloads()[1]['clauses']]
        assert len(re.findall(r'^\| A\d\d\.\d+ \|', text, re.M)) == 136
        # References to local anchors, including the externalized source modules.
        for target, fragment in re.findall(r'\]\(([^#():]*)#([^)]+)\)', text):
            dest = (ROOT / target).read_text() if target else text
            assert dest.count(f'<a id="{fragment}"></a>') == 1, (target, fragment)

    registry = validator.load(ROOT / 'ids/standard_ids.json')['clauseIds']
    for c in indexes.payloads()[1]['clauses']:
        if c['id'] in registry:
            assert registry[c['id']] == c['file']

    def targets(line):
        return [path.replace('SPECIFICATION.zh-CN.md', 'SPECIFICATION.md').replace('-1.5.en.md', '-1.5.md')
                for path in re.findall(r'\]\(([^)]+)\)', line)]

    for number, (original, translation) in enumerate(zip(en.splitlines(), zh.splitlines(), strict=True), 1):
        assert targets(original) == targets(translation), number
        for pattern in (r'^#+ ', r'<a id="([^"]+)"', r'^\| ([A-Z]\d\d(?:\.\d+)?) \|',
                        r'(?<![A-Za-z0-9])(?:[FSZAOC]\d{2}|§\d+)(?:\.\d+)*'):
            assert re.findall(pattern, original) == re.findall(pattern, translation), number

    # Chapters 1–12 use the same explicit BCP 14 keywords in both editions.
    for pattern in (r'\b(?:MUST(?: NOT)?|SHOULD(?: NOT)?|MAY|REQUIRED|SHALL(?: NOT)?|RECOMMENDED|OPTIONAL)\b',
                    r'`([^`\n]+)`'):
        def terms(text):
            return [re.findall(pattern, line) for line in text.split(validator.EDITION_MARKER)[0].splitlines()[10:]]
        assert terms(en) == terms(zh)


def test_english_modules_keep_the_reviewed_strengths_and_case_conditions():
    import re

    for stem, digest in (
        ('edition', '238b169325576f381cea924d2f7a0744b26c897bd7a5b53c2b8fc33a0d75f7a2'),
        ('acceptance', 'af5683e622be235e08618798eeb0772eaa3d094d00e024b1d0f51e18095f8cdd'),
    ):
        zh, en = [(ROOT / f'modules/{stem}-1.5{suffix}.md').read_text() for suffix in ('', '.en')]
        # The two languages express permissions differently. Pin the reviewed
        # keyword sequence by line so an unnoticed change of force fails CI.
        levels = [re.findall(r'\b(?:MUST(?: NOT)?|SHOULD(?: NOT)?|MAY)\b', line)
                  for line in en.splitlines()]
        assert hashlib.sha256(json.dumps(levels).encode()).hexdigest() == digest
        for i, (src, dst) in enumerate(zip(zh.splitlines(), en.splitlines(), strict=True), 1):
            assert bool(src.strip()) == bool(dst.strip()), (stem, i)
            assert src.count('|') == dst.count('|'), (stem, i)
            if src.startswith('| A'):
                assert re.findall(r'[SOC]\d{2}', src.split('|')[-2]) == re.findall(r'[SOC]\d{2}', dst.split('|')[-2]), i

    edition = (ROOT / 'modules/edition-1.5.en.md').read_text()
    assert 'unidentified, lack authorization or have expired grants' in edition
    assert 'Reverify on contention, after a rebase or when the merge result changes.' in edition
    cases = {row.split('|')[1].strip(): row for row in
             (ROOT / 'modules/acceptance-1.5.en.md').read_text().splitlines() if row.startswith('| A')}
    assert 'all three conditions' in cases['A01.2'] and 'MUST NOT complete' in cases['A01.2']
    assert 'evaluation failure' in cases['A04.3'] and 'unknown or false' in cases['A04.3']
    assert 'exact integration candidate I and the plan are valid' in cases['A08.3']
    assert 'Reject use across stages' in cases['A16.3'] and 'decide again' in cases['A16.3']


def test_action_decision_reasons_are_bound_to_the_exact_v1_payload():
    contracts = ROOT / 'contracts/das_v1_5'
    for prefix in ('', 'analysis_', 'version_'):
        schema = validator.load(contracts / f'{prefix}action_decision.schema.json')
        assert schema['additionalProperties'] is False
        assert {'decisionId', 'verificationEvidenceDigest', 'allow'} <= set(schema['required'])
        assert schema['properties']['allow'] == {'type': 'boolean'}
        assert not {'reason', 'reasons', 'decisionDigest'}.intersection(schema['properties'])
    receipt = validator.load(contracts / 'integration_receipt.schema.json')
    assert {'verificationEvidenceDigest', 'decisionDigest'} <= set(receipt['required'])

    for suffix, criteria in (
        ('', ('允许和拒绝都须记录', '受信裁定方在载荷外', '编号和摘要都相符',
              '原因缺失', '来源不可信', '编号为 `D2`', '摘要不符', '报告证据不足')),
        ('.en', ('Both approval and denial', 'trusted issuer records the reason outside',
                 'both the ID and digest match', 'reason is missing', 'source is untrusted',
                 'ID is `D2`', 'digest differs', 'reports insufficient evidence')),
    ):
        module = (ROOT / f'modules/edition-1.5{suffix}.md').read_text()
        section = module.split('#### 13.20.2 ', 1)[1].split('#### 13.20.3 ', 1)[0]
        for term in (*criteria, '`decisionId`', '`decisionDigest`', '`verificationEvidenceDigest`', '`D1`'):
            assert term in section, term
