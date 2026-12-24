import hashlib
import importlib.util
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from tests._root_contract import repository_root_for_test_file

ROOT = repository_root_for_test_file(__file__)
spec = importlib.util.spec_from_file_location("review_release_contract", ROOT / "tools/validate_release_contract.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


@pytest.mark.parametrize("defect", ["version", "missing", "duplicate", "unsupported-pin"])
def test_sbom_semantics_reject_even_when_outer_digests_are_recomputed(tmp_path, monkeypatch, defect):
    for name in ["requirements-verify.txt", "SBOM.spdx.json", "release_snapshot_manifest.json"]:
        shutil.copy2(ROOT / name, tmp_path / name)
    (tmp_path / "release").mkdir()
    shutil.copy2(ROOT / "release/release_report.json", tmp_path / "release/release_report.json")
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    validator.check_sbom_dependencies()
    path = tmp_path / "SBOM.spdx.json"
    sbom = json.loads(path.read_text())
    item = next(p for p in sbom["packages"] if p["name"] == "pytest")
    if defect == "version":
        item["versionInfo"] = "0.0.0"
    elif defect == "missing":
        sbom["packages"].remove(item)
    elif defect == "duplicate":
        sbom["packages"].append(dict(item))
    else:
        (tmp_path / "requirements-verify.txt").write_text("pytest>=9\n")
    path.write_text(json.dumps(sbom))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    report_path = tmp_path / "release/release_report.json"
    report = json.loads(report_path.read_text())
    report["artifacts"]["sbom"]["sha256"] = digest
    report_path.write_text(json.dumps(report))
    snapshot_path = tmp_path / "release_snapshot_manifest.json"
    snapshot = json.loads(snapshot_path.read_text())
    for row in snapshot["artifacts"]:
        if row["path"] in {"SBOM.spdx.json", "requirements-verify.txt", "release/release_report.json"}:
            row["sha256"] = hashlib.sha256((tmp_path / row["path"]).read_bytes()).hexdigest()
    joined = "\n".join(f"{r['path']}:{r['sha256']}" for r in sorted(snapshot["artifacts"], key=lambda r: r["path"]))
    snapshot["bundleDigest"] = hashlib.sha256(joined.encode()).hexdigest()
    snapshot_path.write_text(json.dumps(snapshot))
    with pytest.raises(ValueError):
        validator.check_sbom_dependencies()


def test_actual_manifest_helper_rejects_wrong_structure_and_version(tmp_path, monkeypatch):
    for name in ["VERSION", "standard_manifest.json", "standard_manifest.schema.json", "tooling_lock.schema.json"]:
        shutil.copy2(ROOT / name, tmp_path / name)
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    validator.check_manifest_artifacts()
    path = tmp_path / "standard_manifest.json"
    original = json.loads(path.read_text())
    for payload in [{"standardVersion": "0.0.0", "unrelatedNote": "1.5.0-beta.1"}, {**original, "standardVersion": "0.0.0"}]:
        path.write_text(json.dumps(payload))
        with pytest.raises((ValueError, ValidationError)):
            validator.check_manifest_artifacts()
    path.write_text(json.dumps(original))
    (tmp_path / "tooling_lock.json").write_text("{}")
    with pytest.raises(ValidationError):
        validator.check_manifest_artifacts()


def test_all_edition_author_fragments_exist_and_missing_fragment_rejects(tmp_path, monkeypatch):
    validator.check_author_links()
    (tmp_path / "modules").mkdir()
    for name in ["modules/requirements.md", "modules/edition-1.5.md", "standard_requirements.json"]:
        shutil.copy2(ROOT / name, tmp_path / name)
    path = tmp_path / "modules/edition-1.5.md"
    path.write_text(path.read_text().replace('<a id="shared-contracts"></a>', ''))
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="unresolved normative author"):
        validator.check_author_links()


def test_diff_helper_parses_supported_calls_and_propagates_git_errors(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy2(ROOT / "scripts/diff_standard", scripts / "diff_standard")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "SPECIFICATION.md").write_text("old\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "SPECIFICATION.md"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=Synthetic", "-c", "user.email=synthetic@example.invalid", "commit", "-qm", "fixture"], check=True)
    for args in [["HEAD"], ["HEAD", "HEAD"], ["HEAD", "--stat"], ["HEAD", "HEAD", "--stat"]]:
        run = subprocess.run(["bash", str(scripts / "diff_standard"), *args], capture_output=True, text=True)
        assert run.returncode == 0, run.stderr
    for args in [["HEAD", "nonexistent-ref"], ["--bad"], ["HEAD", "HEAD", "extra"]]:
        run = subprocess.run(["bash", str(scripts / "diff_standard"), *args], capture_output=True, text=True)
        assert run.returncode != 0


@pytest.mark.parametrize("version,valid", [
    ("01.5.0", False), ("1.5.0-beta..1", False), ("1.5.0-01", False),
    ("１.５.０", False), ("1.5.0-", False), ("1.5.0+", False),
    ("0.0.0", True), ("1.5.0", True), ("1.5.0-beta.1", True),
    ("1.5.0+build.001", True), ("1.5.0-beta.1+build.001", True),
])
def test_manifest_version_uses_strict_release_semver(tmp_path, monkeypatch, version, valid):
    for name in ["standard_manifest.json", "standard_manifest.schema.json"]:
        shutil.copy2(ROOT / name, tmp_path / name)
    (tmp_path / "VERSION").write_text(version + "\n")
    manifest = json.loads((tmp_path / "standard_manifest.json").read_text())
    manifest["standardVersion"] = version
    (tmp_path / "standard_manifest.json").write_text(json.dumps(manifest))
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    if valid:
        validator.check_manifest_artifacts()
    else:
        with pytest.raises(ValueError, match="invalid VERSION"):
            validator.check_manifest_artifacts()
    # Keep acceptance aligned with the actual release workflow's Bash grammar.
    workflow = (ROOT / ".github/workflows/release.yml").read_text()
    grammar = workflow.split("semver='")[1].split("'", 1)[0]
    check = subprocess.run(["bash", "-c", '[[ "$1" =~ ^v${2}$ ]]', "semver-case", "v" + version, grammar])
    assert (check.returncode == 0) is valid


def _io_helper():
    spec = importlib.util.spec_from_file_location('test_standard_io', ROOT / 'tools/standard_io.py')
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


@pytest.mark.parametrize('raw', ['{"x":NaN}', '{"x":Infinity}', '{"x":-Infinity}',
                                  '{"a":1,"a":2}', '{"a":1,"\\u0061":2}',
                                  '{"x":1e309}', '{"x":-1e309}', '{"x":1e-999}', '{"x":1.00000000000000001}', '{"x":9007199254740993.0}'])
def test_strict_json_rejects_ambiguous_or_non_json_inputs(raw):
    with pytest.raises(ValueError):
        _io_helper().loads(raw)


def test_strict_json_preserves_legal_extensions():
    assert _io_helper().loads('{"x":[null,true,1.25,"NaN","Infinity"]}') == {'x':[None,True,1.25,'NaN','Infinity']}


@pytest.mark.parametrize('linked', ['symlink','hardlink','parent'])
def test_generated_output_preserves_external_aliases(tmp_path, linked):
    import os
    helper = _io_helper()
    outside = tmp_path / 'external'; outside.mkdir()
    sentinel = outside / 'value'; sentinel.write_bytes(b'external')
    root = tmp_path / 'root'; root.mkdir()
    target = root / 'output'
    if linked == 'symlink': target.symlink_to(sentinel)
    elif linked == 'hardlink': os.link(sentinel,target)
    else:
        (root / 'parent').symlink_to(outside, target_is_directory=True)
        target = root / 'parent/value'
    with pytest.raises(ValueError): helper.write_text(target,'changed')
    assert sentinel.read_bytes() == b'external'


def test_generated_output_replace_failure_preserves_old_bytes(tmp_path, monkeypatch):
    helper = _io_helper()
    target = tmp_path / 'output'; target.write_bytes(b'old')
    def refuse(*args): raise OSError('injected replace failure')
    monkeypatch.setattr(helper.os,'replace',refuse)
    with pytest.raises(OSError): helper.write_text(target,'new')
    assert target.read_bytes() == b'old'
    assert list(tmp_path.iterdir()) == [target]


@pytest.mark.parametrize('tool,output', [
    ('generate_content_snapshot.py','release_snapshot_manifest.json'),
    ('generate_spec_indexes.py','clause_index.json'),
    ('validate_modules.py','modules/README.md'),
])
@pytest.mark.parametrize('kind', ['symlink','hardlink','ordinary'])
def test_real_generators_refuse_output_aliases(tmp_path,tool,output,kind):
    import os
    import shutil
    import subprocess
    import sys
    bundle = tmp_path / 'standard'; bundle.mkdir()
    for rel in json.loads((ROOT/'standard_manifest.json').read_text())['requiredArtifacts']:
        target=bundle/rel; target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/rel,target)
    target=bundle/output
    before=target.read_bytes()
    outside=tmp_path/'sentinel';outside.write_bytes(b'external')
    if kind!='ordinary':
        target.unlink()
        if kind=='symlink':target.symlink_to(outside)
        else:os.link(outside,target)
    chapter_before=(bundle/'chapter_index.json').read_bytes()
    result=subprocess.run([sys.executable,'-B',str(bundle/'tools'/tool)],capture_output=True,text=True)
    if kind=='ordinary':
        assert result.returncode==0,result.stdout+result.stderr
        assert target.read_bytes()==before
    else:
        assert result.returncode!=0
        assert any(word in result.stdout+result.stderr for word in ("symlink", "hardlink", "hard link", "linked", "non-private regular")), result.stdout+result.stderr
        assert (bundle/'chapter_index.json').read_bytes()==chapter_before
    assert outside.read_bytes()==b'external'


def test_numbered_subclauses_and_independent_anchor_gold():
    chapters=json.loads((ROOT/'chapter_index.json').read_text())['chapters']
    clauses=json.loads((ROOT/'clause_index.json').read_text())['clauses']
    by_id={entry['id']:entry for entry in chapters+clauses}
    required=[f'cl-{prefix}.{n}' for prefix,count in [('4.2',2),('4.4',10),('4.5',2),('6.7',5),('6.8',7),('13.20',3),('13.21',4)] for n in range(1,count+1)]
    assert len(required)==33
    assert set(required)<=set(by_id)
    assert len(clauses)==120 and len({x['id'] for x in clauses})==120
    assert by_id['cl-7.3']['file']=='SPECIFICATION.md#73-determinism--replay-tiers-required'
    assert by_id['ch-4']['file']=='SPECIFICATION.md#4-canonical-contracts-and-naming-cross-boundary--persisted'
    assert by_id['cl-4.4.1']['chapter']=='ch-4'
    gold={
      'ch-4':'4-canonical-contracts-and-naming-cross-boundary--persisted',
      'ch-8':'8-backend--orchestrator-engineering-ai-product-engineering-principles',
      'ch-9':'9-project-documentation-requirements-master-doc--doc-families--ui-spec',
      'ch-12':'12-ddd--bdd-integration-domain--behavior-as-first-class-artifacts',
      'cl-3.3':'33-recommended-multi-repo-baseline-topology-b--hybrid',
      'cl-4.5':'45-design-system-contracts-tokens--components',
      'cl-7.3':'73-determinism--replay-tiers-required',
      'cl-7.9':'79-refactoring--migration-patterns',
      'cl-9.4':'94-package--library--worker--infra-module-docs-model',
      'cl-9.8':'98-multi-party--multi-company-documentation-governance-humans--tools',
    }
    for identity,fragment in gold.items():
        assert by_id[identity]['file']=='SPECIFICATION.md#'+fragment



def test_canonical_catalog_and_role_enums_use_current_manifest(monkeypatch):
    manifest=json.loads((ROOT/'standard_manifest.json').read_text())
    original=validator.load
    def wrong_catalog(name):
        value=original(name)
        if name=='template_catalog.json':value['standardVersion']='1.4.0'
        return value
    monkeypatch.setattr(validator,'load',wrong_catalog)
    with pytest.raises(ValueError,match='catalog version'):
        validator.check_templates(manifest)
    roles=set(manifest['enums']['repoRoles'])
    assert set(original('verify_registry.schema.json')['properties']['repoRole']['enum'])==roles
    assert set(original('suite_lock.schema.json')['$defs']['moduleLock']['properties']['role']['enum'])==roles


def test_report_registry_dates_and_closure_required_semantics(tmp_path, monkeypatch):
    import copy
    from jsonschema import Draft202012Validator, FormatChecker
    for data_name, schema_name in [('verify_registry.json','verify_registry.schema.json'), ('verify_report.example.json','verify_report.schema.json'), ('local_extension_manifest.example.json','local_extension_manifest.schema.json'), ('suite_version_closure.example.json','suite_version_closure.schema.json')]:
        data = json.loads((ROOT / data_name).read_text())
        schema = json.loads((ROOT / schema_name).read_text())
        check = Draft202012Validator(schema, format_checker=FormatChecker())
        check.validate(data)
        bad = []
        if data_name == 'verify_registry.json':
            for key in ['owners', 'scope']:
                item = copy.deepcopy(data); del item['gates'][0][key]; bad.append(item)
        elif data_name == 'verify_report.example.json':
            item = copy.deepcopy(data); del item['toolchain']; bad.append(item)
            for value in ['not-a-timestamp', '2026-02-30T00:00:00Z', None, 7]:
                item = copy.deepcopy(data); item['startedAt'] = value; bad.append(item)
            item = copy.deepcopy(data);item['overallOutcome']='pass'
            for gate in item['gates']: gate.update(expected=True, executed=False, outcome='not_run')
            bad.append(item)
            item = copy.deepcopy(data);item['overallOutcome']='pass';item['gates'][0].update(expected=True, failureOnNoResults=True,artifactCount=0);bad.append(item)
        elif data_name == 'local_extension_manifest.example.json':
            item=copy.deepcopy(data);item['extensions'][0]['reviewDate']='not-a-date';bad.append(item)
        else:
            for value in ['missing',True,'false',None]:
                item=copy.deepcopy(data)
                if value=='missing': del item['refs']['standard']['floating']
                else:item['refs']['standard']['floating']=value
                bad.append(item)
        for item in bad:
            with pytest.raises(ValidationError):check.validate(item)
        # Exercise the same helper used by content schemas, not just schema construction.
        shutil.copy2(ROOT/schema_name,tmp_path/schema_name)
        path=tmp_path/data_name;path.write_text(json.dumps(bad[0]))
        monkeypatch.setattr(validator,'ROOT',tmp_path)
        with pytest.raises(ValidationError):validator.validate(data_name,schema_name)


def test_content_inventory_closes_reading_links_and_required_inputs(tmp_path):
    manifest=json.loads((ROOT/'standard_manifest.json').read_text())
    for name in manifest['requiredArtifacts']:
        if name.endswith('.md'):
            target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
    validator.standard_io.validate_content_inventory(tmp_path,manifest)
    for omitted in ['VERSION','citation.cff','GOVERNANCE.md','.github/workflows/release.yml']:
        changed=dict(manifest,requiredArtifacts=[p for p in manifest['requiredArtifacts'] if p != omitted])
        with pytest.raises(ValueError,match='omitted|omits'):
            validator.standard_io.validate_content_inventory(tmp_path,changed)


def test_verify_build_identity_belongs_to_content_root(tmp_path):
    import os, sys, venv
    import jsonschema, pytest, rfc3339_validator
    environment = tmp_path / 'env'
    venv.EnvBuilder(with_pip=False).create(environment)
    site_packages=next((environment/'lib').glob('python*/site-packages'))
    # Explicitly reuse the installed test dependencies; this tests Git identity,
    # not the separately pinned release dependency environment.
    roots=sorted({str(Path(module.__file__).resolve().parent.parent) for module in (jsonschema,pytest)})
    roots.append(str(Path(rfc3339_validator.__file__).resolve().parent))
    (site_packages/'review-dependencies.pth').write_text('\n'.join(roots)+'\n')
    env={**os.environ,'PYTHON':str(environment/'bin/python'), 'GIT_CEILING_DIRECTORIES':str(tmp_path)}
    def copy(root):
        for rel in json.loads((ROOT/'standard_manifest.json').read_text())['requiredArtifacts']:
            path=root/rel;path.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,path)
    def git(root,*args):
        return subprocess.check_output(['git','-C',str(root),*args],env=env,stderr=subprocess.STDOUT,text=True).strip()
    independent=tmp_path/'independent';copy(independent)
    def verify(root,expected):
        proc=subprocess.run(['bash','scripts/verify','--gate','schemas'],cwd=root,env=env,text=True,capture_output=True)
        assert proc.returncode==0,proc.stdout+proc.stderr
        assert f'verify: buildRef={expected}\n' in proc.stdout,proc.stdout
    content='content:v'+(ROOT/'VERSION').read_text().strip()
    verify(independent,content)
    parent=tmp_path/'outer';parent.mkdir();git(parent,'init','-q');git(parent,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','--allow-empty','-qm','outer')
    nested=parent/'content';copy(nested);verify(nested,content)
    git(independent,'init','-q');git(independent,'add','.');git(independent,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','content')
    identity='git:'+git(independent,'rev-parse','HEAD');verify(independent,identity)
    worktree=tmp_path/'worktree';git(independent,'worktree','add','--detach',str(worktree),'HEAD');verify(worktree,identity)


def test_new_edition_pin_types_and_component_version_consistency():
    from copy import deepcopy
    from jsonschema import Draft202012Validator
    for name, target in [('tooling_lock', 'sourceOfTruth'), ('suite_version_closure', 'refs')]:
        schema = validator.load(name + '.schema.json')
        value = validator.load(name + '.example.json')
        Draft202012Validator(schema).validate(value)
        for kind, pin in [('commit', 'HEAD'), ('digest', 'sha256:bad'), ('version', '4.x')]:
            bad = deepcopy(value)
            ref = bad[target] if name == 'tooling_lock' else bad[target]['factory']
            ref.update(kind={'commit':'git','digest':'container_image','version':'package'}[kind], pinType=kind, pinValue=pin)
            with pytest.raises(ValidationError): Draft202012Validator(schema).validate(bad)
    value = validator.load('suite_version_closure.example.json')
    validator.check_package_versions(value)
    value['factoryVersion'] = '9.9.9'
    with pytest.raises(ValueError, match='factory'): validator.check_package_versions(value)
    value['factoryVersion'] = '1.2.0-beta.1'
    value['refs']['factory']['pinValue'] = '1.2.0b1'
    validator.check_package_versions(value)


def test_mirror_pins_share_current_strictness_without_changing_legacy():
    from copy import deepcopy
    from jsonschema import Draft202012Validator
    check = Draft202012Validator(validator.load('tooling_lock.schema.json')).validate
    base = validator.load('tooling_lock.example.json')
    for kind, pin, bad, good in [('git', 'commit', 'HEAD', 'a'*40),
                                ('container_image', 'digest', 'sha256:bad', 'sha256:'+'b'*64),
                                ('package', 'version', '4.x', '2026.04.06'),
                                ('git', 'tag', 'latest', 'v1.2.0-beta.1'),
                                ('file', 'path', None, './snapshot.json')]:
        ref = dict(kind=kind, uri='https://example.invalid/pkg', pinType=pin, pinValue=good, floating=False)
        value = deepcopy(base)
        mirror = dict(kind='standard_local_copy', path='standard', sourceOfTruth='official',
                      mirrorPurpose='test', localModificationsAllowed=False, snapshotRef=ref)
        value['mirrors'] = [deepcopy(mirror), deepcopy(mirror)]
        check(value)
        if bad is not None:
            value['mirrors'][1]['snapshotRef']['pinValue'] = bad
            with pytest.raises(ValidationError): check(value)
            value['standardManifestVersion'] = '1.4.0'
            check(value)
    check(base)


def test_generator_template_version_is_checked_by_formal_closure_entry(tmp_path, monkeypatch):
    from copy import deepcopy
    value = validator.load('suite_version_closure.example.json')
    schema = validator.load('suite_version_closure.schema.json')
    (tmp_path/'suite_version_closure.schema.json').write_text(json.dumps(schema))
    value['refs']['generatorTemplate'] = dict(kind='package', uri='https://example.invalid/template',
        pinType='version', pinValue=value['generatorTemplateVersion'], floating=False)
    monkeypatch.setattr(validator, 'ROOT', tmp_path)
    for defect in [False, True, 'absent', 'file']:
        case = deepcopy(value)
        if defect is True: case['refs']['generatorTemplate']['pinValue'] = '9.9.9'
        elif defect == 'absent': del case['generatorTemplateVersion']
        elif defect == 'file': case['refs']['generatorTemplate'].update(kind='file', pinType='path', pinValue='template.json')
        (tmp_path/'closure.json').write_text(json.dumps(case))
        if defect is True:
            with pytest.raises(ValueError, match='generatorTemplate'): validator.validate('closure.json','suite_version_closure.schema.json')
        else: validator.validate('closure.json','suite_version_closure.schema.json')

def test_registered_gate_rejects_middle_argument(monkeypatch):
    real_load = validator.load
    registry = real_load('verify_registry.json')
    registry['gates'][0]['command'] = './scripts/verify --unexpected --gate bundle-files'
    monkeypatch.setattr(validator, 'load', lambda name: registry if name == 'verify_registry.json' else real_load(name))
    with pytest.raises(ValueError, match='exactly select'): validator.check_snapshot_registry(real_load('standard_manifest.json'))


def test_registered_default_rejects_unsupported_grammar(monkeypatch):
    real_load = validator.load
    registry = real_load('verify_registry.json')
    prefix = registry['defaultVerifyCommand']
    registry['defaultVerifyCommand'] = prefix + ' --unsupported'
    for gate in registry['gates']:
        gate['command'] = gate['command'].replace(prefix, registry['defaultVerifyCommand'], 1)
    monkeypatch.setattr(validator, 'load', lambda name: registry if name == 'verify_registry.json' else real_load(name))
    with pytest.raises(ValueError, match='default command'):
        validator.check_snapshot_registry(real_load('standard_manifest.json'))


def test_direct_helpers_ignore_pythonpath(tmp_path):
    import os
    import sys
    fake = tmp_path / 'jsonschema.py'
    fake.write_text("raise RuntimeError('unapproved dependency loaded')\n")
    for tool in ['validate_release_contract.py', 'validate_modules.py', 'generate_content_snapshot.py', 'generate_spec_indexes.py']:
        run = subprocess.run([os.environ.get('PYTHON', sys.executable), str(ROOT/'tools'/tool), '--help'], env=dict(os.environ, PYTHONPATH=str(tmp_path)), text=True, capture_output=True)
        assert run.returncode == 0, run.stderr
        assert 'unapproved dependency loaded' not in run.stderr
    marker = tmp_path/'startup-ran'
    (tmp_path/'sitecustomize.py').write_text('from pathlib import Path\nPath('+repr(str(marker))+').write_text("startup")\n')
    interpreter = os.environ.get('PYTHON', sys.executable)
    env = dict(os.environ, PYTHONPATH=str(tmp_path), PYTHON=interpreter)
    subprocess.run([interpreter, '-c', 'pass'], env=env, check=True)
    assert marker.exists()  # Prove this environment can inject startup code.
    marker.unlink()
    actual = subprocess.run(['bash',str(ROOT/'scripts/validate_manifest_artifacts')],env=env,text=True,capture_output=True)
    assert actual.returncode == 0, actual.stderr
    assert not marker.exists()


def test_historical_adapter_contract_checks_types_without_current_requirements(monkeypatch):
    from copy import deepcopy
    real_load = validator.load
    current = real_load('standard_manifest.json')
    old = real_load('tests/compat/v1.1.0/standard_manifest.json')
    validator.check_compat(current)
    for field, value in [('requiredArtifacts', 'SPECIFICATION.md'), ('normativeArtifactRefs', []), ('normativeArtifactRefs', {'specification': 7}), ('schemaVersion', 1), ('fixtureKind', 'current-manifest'), ('historicalSource', []), ('historicalSource', {'repository': 7})]:
        malformed = deepcopy(old); malformed[field] = value
        monkeypatch.setattr(validator,'load',lambda name: malformed if name == 'tests/compat/v1.1.0/standard_manifest.json' else real_load(name))
        with pytest.raises(ValidationError): validator.check_compat(current)


def test_historical_full_manifest_uses_formal_schema(monkeypatch):
    from copy import deepcopy
    real_load = validator.load
    current = real_load('standard_manifest.json')
    old = real_load('tests/compat/v1.4.0/standard_manifest.json')
    validator.check_compat(current)
    for field, value in [('docTypes', 'wrong'), ('tooling', []), ('requiredDocMetadata', []), ('standardId', 42)]:
        malformed = deepcopy(old)
        malformed[field] = value
        monkeypatch.setattr(validator, 'load', lambda name: malformed if name == 'tests/compat/v1.4.0/standard_manifest.json' else real_load(name))
        with pytest.raises(ValidationError):
            validator.check_compat(current)


@pytest.mark.parametrize("outcome", ["skipped", "not_run"])
def test_report_pass_needs_a_real_expected_result(outcome):
    report = validator.load("verify_report.example.json")
    check = Draft202012Validator(validator.load("verify_report.schema.json")).validate
    gate = report["gates"][0]
    observation = dict(gate, gateId="observe", enforcementClass="report_only", outcome=outcome,
                       executed=outcome != "not_run", artifactCount=0)
    report.update(overallOutcome="pass", gates=[observation])
    with pytest.raises(ValidationError):
        check(report)
    report["gates"].append(dict(gate, expected=False))
    with pytest.raises(ValidationError):
        check(report)
    report["gates"][1] = gate
    check(report)


@pytest.mark.parametrize("enforcement", ["blocking", "source_of_truth"])
@pytest.mark.parametrize("expected", [True, False])
def test_report_missing_required_artifacts_needs_explicit_failure(enforcement, expected):
    report = validator.load("verify_report.example.json")
    check = Draft202012Validator(validator.load("verify_report.schema.json")).validate
    gate = report["gates"][0]
    report.update(overallOutcome="fail", gates=[gate])
    gate.update(expected=expected, enforcementClass=enforcement, failureOnNoResults=True, artifactCount=0)
    for outcome in ("pass", "skipped", "not_run"):
        gate["outcome"] = outcome
        with pytest.raises(ValidationError):
            check(report)
    for outcome in ("fail", "error"):
        gate["outcome"] = outcome
        check(report)
        with pytest.raises(ValidationError):
            check(dict(report, overallOutcome="pass"))
    gate.update(executed=False, outcome="not_run")
    check(report)
    gate.update(executed=True, outcome="pass", artifactCount=1)
    check(report)
    check(dict(report, overallOutcome="pass"))


def test_report_uses_registered_artifact_policy_when_omitted():
    registry = validator.load("verify_registry.example.json")
    report = validator.load("verify_report.example.json")
    report["overallOutcome"] = "pass"
    docs, contracts = report["gates"]
    del docs["failureOnNoResults"]
    del contracts["failureOnNoResults"]
    contracts.update(executed=True, expected=False, outcome="pass")
    with pytest.raises(ValidationError):
        validator.check_report_registry(report, registry)
    contracts["failureOnNoResults"] = False
    with pytest.raises(ValueError, match="failureOnNoResults"):
        validator.check_report_registry(report, registry)
    del contracts["failureOnNoResults"]
    contracts["artifactCount"] = 1
    validator.check_report_registry(report, registry)
    assert "failureOnNoResults" not in docs and "failureOnNoResults" not in contracts


def test_registry_requires_usable_identifiers_commands_and_artifact_declarations():
    registry = validator.load("verify_registry.json")
    check = Draft202012Validator(validator.load("verify_registry.schema.json")).validate
    check(registry)
    for field in ("gateId", "command"):
        for value in ("", " \t "):
            with pytest.raises(ValidationError):
                check(dict(registry, gates=[dict(registry["gates"][0], **{field: value})]))
    for gate in registry["gates"]:
        for path in gate["producesArtifacts"]:
            assert (ROOT / path).is_file()
        for artifacts in (None, [], [" "]):
            sample = dict(gate)
            if artifacts is None:
                del sample["producesArtifacts"]
            else:
                sample["producesArtifacts"] = artifacts
            with pytest.raises(ValidationError):
                check(dict(registry, gates=[sample]))
    registry["gates"][1]["gateId"] = registry["gates"][0]["gateId"]
    with pytest.raises(ValueError, match="duplicate gateId"):
        validator.check_registry_commands(registry)


def test_four_repo_contract_boundaries():
    from copy import deepcopy
    report=validator.load('verify_report.example.json')
    check=Draft202012Validator(validator.load('verify_report.schema.json')).validate
    check(report)
    for overall in ['pass','fail']:
        bad=deepcopy(report);bad['overallOutcome']=overall
        bad['gates'][0]['failureOnNoResults']=True
        with pytest.raises(ValidationError):check(bad)
    suite=validator.load('suite_lock.example.json')
    check=Draft202012Validator(validator.load('suite_lock.schema.json')).validate
    check(suite)
    entry=next(iter(suite['modules'].values()))['lockedRef']
    entry.update(kind='git',pinType='commit',pinValue='HEAD')
    with pytest.raises(ValidationError):check(suite)
    suite['standardManifestVersion']='1.4.0';check(suite)
    extension=validator.load('local_extension_manifest.example.json')
    check=Draft202012Validator(validator.load('local_extension_manifest.schema.json')).validate
    check(extension)
    for field in ['name','namespace']:
        for bad in ['', 'x-', 'org.', 'DAS-CORE-001']:
            case=deepcopy(extension);case['extensions'][0][field]=bad
            with pytest.raises(ValidationError):check(case)
    registry=validator.load('verify_registry.json')
    registry['defaultVerifyCommand']='./scripts/verify --full'
    for gate in registry['gates']:gate['command']='./scripts/verify --full --gate '+gate['command'].split()[-1]
    validator.check_registry_commands(registry)


def test_public_schema_and_full_default_registry_gates(tmp_path):
    import shutil
    import subprocess
    import os
    import sys
    import hashlib
    source=validator.ROOT
    for rel in validator.load('standard_manifest.json')['requiredArtifacts']:
        dest=tmp_path/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/rel,dest)
    registry_path=tmp_path/'verify_registry.json';registry=json.loads(registry_path.read_text())
    registry['defaultVerifyCommand']='./scripts/verify --full'
    for gate in registry['gates']:gate['command']='./scripts/verify --full --gate '+gate['command'].split()[-1]
    registry_path.write_text(json.dumps(registry))
    snapshot_path=tmp_path/'release_snapshot_manifest.json';snapshot=json.loads(snapshot_path.read_text())
    for row in snapshot['artifacts']:row['sha256']=hashlib.sha256((tmp_path/row['path']).read_bytes()).hexdigest()
    snapshot['bundleDigest']=hashlib.sha256('\n'.join(f"{row['path']}:{row['sha256']}" for row in sorted(snapshot['artifacts'],key=lambda r:r['path'])).encode()).hexdigest()
    snapshot_path.write_text(json.dumps(snapshot,indent=2)+'\n')
    env=dict(os.environ,PYTHON=sys.executable,PYTHONDONTWRITEBYTECODE='1')
    result=subprocess.run(['bash','scripts/verify','--gate','release-snapshot'],cwd=tmp_path,env=env,text=True,capture_output=True)
    assert result.returncode==0,result.stdout+result.stderr
    example=tmp_path/'suite_version_closure.example.json';value=json.loads(example.read_text());value['factoryVersion']='9.9.9';example.write_text(json.dumps(value))
    result=subprocess.run(['bash','scripts/verify','--gate','schemas'],cwd=tmp_path,env=env,text=True,capture_output=True)
    assert result.returncode!=0 and 'factory' in result.stderr,result.stdout+result.stderr


@pytest.mark.parametrize("key", ["suiteToolingLock", "repoToolingLock"])
def test_tooling_lock_commit_pin(key):
    check = Draft202012Validator(validator.load("suite_version_closure.schema.json")).validate
    closure = validator.load("suite_version_closure.example.json")
    closure["standardManifestVersion"] = "1.5.0-beta.2"
    ref = closure["lockRefs"][key] = dict(closure["lockRefs"]["suiteToolingLock"])
    check(closure)
    ref.update(kind="git", uri="https://example.org/tools.git", pinType="commit", pinValue="a" * 40)
    check(closure)
    for invalid in ("a" * 40 + "\n", "HEAD"):
        ref["pinValue"] = invalid
        with pytest.raises(ValidationError):
            check(closure)
    closure["standardManifestVersion"] = "1.4.0"
    check(closure)


@pytest.mark.parametrize("outcome", ["fail", "error"])
def test_executed_blocking_failure_prevents_overall_pass(outcome):
    registry = validator.load("verify_registry.example.json")
    report = validator.load("verify_report.example.json")
    report["overallOutcome"] = "pass"
    gate = report["gates"][1]
    gate.update(expected=False, executed=True, artifactCount=1, outcome=outcome)
    with pytest.raises(ValidationError):
        validator.check_report_registry(report, registry)
    validator.check_report_registry(dict(report, overallOutcome="fail"), registry)
    gate["enforcementClass"] = registry["gates"][1]["enforcementClass"] = "report_only"
    validator.check_report_registry(report, registry)
    gate["enforcementClass"] = registry["gates"][1]["enforcementClass"] = "blocking"
    gate.update(executed=False, outcome="not_run", artifactCount=0)
    validator.check_report_registry(report, registry)


@pytest.mark.parametrize("executed,allowed", [(False, {"not_run", "error"}), (True, {"fail", "error"})])
def test_blocking_gate_without_required_output_preserves_execution_state(executed, allowed):
    registry = validator.load("verify_registry.example.json")
    report = validator.load("verify_report.example.json")
    gate = report["gates"][1]
    gate.update(expected=True, executed=executed, artifactCount=0)
    for outcome in ("pass", "fail", "error", "not_run", "skipped"):
        gate["outcome"] = outcome
        if outcome in allowed:
            validator.check_report_registry(report, registry)
        else:
            with pytest.raises(ValidationError):
                validator.check_report_registry(report, registry)


@pytest.mark.parametrize("executed, outcome", [(False, "pass"), (False, "fail"), (True, "not_run")])
def test_gate_outcomes_require_consistent_execution(executed, outcome):
    registry = validator.load("verify_registry.example.json")
    report = validator.load("verify_report.example.json")
    for data in (report, registry):
        data["standardManifestVersion"] = "1.5.0-beta.2"
        data["gates"] = data["gates"][:1]
    report["overallOutcome"] = "pass" if outcome == "pass" else "fail"
    gate = report["gates"][0]
    gate.update(expected=False, executed=executed, outcome=outcome, artifactCount=0)
    with pytest.raises(ValidationError):
        validator.check_report_registry(report, registry)
    gate.update(expected=outcome == "not_run", executed=not executed)
    validator.check_report_registry(report, registry)


@pytest.mark.parametrize("field", ["buildRef", "repoSha", "name", "version"])
@pytest.mark.parametrize("empty", ["", " \t "])
def test_passing_report_identifies_build_and_tools(field, empty):
    registry = validator.load("verify_registry.example.json")
    report = validator.load("verify_report.example.json")
    for data in (report, registry):
        data["standardManifestVersion"] = "1.5.0-beta.2"
        data["gates"] = data["gates"][:1]
    report["overallOutcome"] = "pass"
    validator.check_report_registry(report, registry)
    target = report if field in ("buildRef", "repoSha") else report["toolchain"][-1]
    target[field] = empty
    with pytest.raises(ValidationError):
        validator.check_report_registry(report, registry)


@pytest.mark.parametrize("kind, pin, value", [
    ("git", "tag", "latest"), ("package", "version", "latest"),
    ("container_image", "digest", "not-a-digest")])
def test_repository_lock_requires_fixed_pins(kind, pin, value):
    closure = validator.load("suite_version_closure.example.json")
    check = Draft202012Validator(validator.load("suite_version_closure.schema.json")).validate
    closure["lockRefs"]["repoToolingLock"] = dict(
        closure["lockRefs"]["suiteToolingLock"], kind=kind, pinType=pin, pinValue=value)
    with pytest.raises(ValidationError):
        check(closure)


@pytest.mark.parametrize("name", ["suite_lock", "tooling_lock", "suite_version_closure"])
def test_standalone_locks_reject_trailing_newline(name):
    lock = validator.load(name + ".example.json")
    if name == "suite_lock":
        ref = lock["modules"]["das-standard"]["lockedRef"]
    elif name == "tooling_lock":
        ref = lock["verifyRuntime"]
    else:
        ref = lock["lockRefs"]["suiteToolingLock"]
    check = Draft202012Validator(validator.load(name + ".schema.json")).validate
    # Some regex engines match $ immediately before a final newline.
    for kind, pin, value in [("git", "commit", "a" * 40), ("git", "tag", "v1.2.0-beta.1"),
                             ("package", "version", "1.2.0b1"), ("container_image", "digest", "sha256:" + "b" * 64)]:
        lock["standardManifestVersion"] = "1.5.0-beta.2"
        ref.update(kind=kind, pinType=pin, pinValue=value)
        check(lock)
        ref["pinValue"] += "\n"
        with pytest.raises(ValidationError):
            check(lock)
        lock["standardManifestVersion"] = "1.4.0"
        check(lock)
