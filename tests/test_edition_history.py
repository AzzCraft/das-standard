"""Current author revisions cannot rewrite or silently replace their history."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
H = 'appendices/appendix-h-ui-design-review-checklist.md'
spec = importlib.util.spec_from_file_location('history_validator', ROOT / 'tools/validate_modules.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

# Reviewed Q03, DEC05, mixed-project and UI applicability corrections. These literal before/after pairs are independent
# of both current catalogs and generated diffs; every other semantic field stays
# frozen to the immutable Beta1 candidate, including IDs, ownership and scope.
def ai_review_condition(*capabilities):
    return {'op': 'all', 'args': [
        {'op': 'any', 'args': [{'op': 'fact', 'key': 'surface.ui'}, {'op': 'fact', 'key': 'surface.hfvi'}]},
        {'op': 'all', 'args': [{'op': 'fact', 'key': key}
                              for key in ('activity.ui_design_review', 'activity.ai_ui_flow', *capabilities)]}]}


def citation_record_condition(*capabilities):
    return {'op': 'all', 'args': [
        {'op': 'any', 'args': [{'op': 'fact', 'key': 'surface.ui'}, {'op': 'fact', 'key': 'surface.hfvi'}]},
        *({'op': 'fact', 'key': key} for key in ('activity.ui_spec_doc', 'activity.ui_screen', *capabilities))]}


def citation_review_condition(*capabilities):
    return {'op': 'all', 'args': [
        {'op': 'any', 'args': [{'op': 'fact', 'key': 'surface.ui'}, {'op': 'fact', 'key': 'surface.hfvi'}]},
        {'op': 'all', 'args': [{'op': 'fact', 'key': k}
                              for k in ('activity.ui_design_review', 'activity.ui_citation_rendering', *capabilities)]}]}


BETA2_REVIEWED_SEMANTIC_REVISIONS = {
    ('das.governance.verification-release.verify.declare-one-cadence', 'activation'): (
        {'op': 'fact', 'key': 'activity.governed_gate_or_report'},
        {'op': 'fact', 'key': 'activity.governed_gate_entry'}),
    ('das.interaction.standard-ui.review.citation-linkable-preview', 'activation'): (
        citation_review_condition(), citation_review_condition('activity.citation_interaction_ui')),
    **{
        ('das.interaction.standard-ui.ui.citation-' + criterion, 'activation'): (
            {'op': 'fact', 'key': 'activity.ui_citation_rendering'},
            {'op': 'all', 'args': [{'op': 'fact', 'key': 'activity.ui_citation_rendering'},
                                   {'op': 'fact', 'key': 'activity.citation_interaction_ui'}]})
        for criterion in ('specified-interactions', 'accessible')
    },
    **{
        ('das.interaction.standard-ui.ui.citation-screen-record-' + criterion, 'activation'): (
            citation_record_condition('activity.citation_interaction_ui'),
            citation_record_condition('activity.ui_citation_rendering', 'activity.citation_interaction_ui')
            if criterion in ('interaction', 'accessible-references') else citation_record_condition('activity.ui_citation_rendering'))
        for criterion in ('contract', 'rendering', 'marker-or-offset-rules', 'integrity-behavior',
                          'interaction', 'fallback', 'accessible-references')
    },
    **{
        ('das.interaction.standard-ui.review.' + criterion, 'activation'):
            (ai_review_condition(), ai_review_condition(fact))
        for criterion, fact in (
            ('ai-loading-thinking', 'pipeline.compute_bound'),
            ('ai-streaming-state', 'activity.ui_stream_screen'),
            ('ai-repairing-state', 'ui.automatic_repair'),
            ('ai-confirmation-state', 'ui.confirmation_required'),
            ('ai-cancel-retry', 'ui.meaningful_failure_recovery'))
    },
    **{
        ('das.core.profile.headless-' + surface, 'activation'): (
            {'op': 'fact', 'key': 'profile.headless'},
            {'op': 'any', 'args': [
                {'op': 'fact', 'key': 'profile.headless'},
                {'op': 'fact', 'key': 'surface.headless'}]},
        )
        for surface in ('operator-surface', 'cli-api-surfaces', 'job-runtime-surfaces', 'packet-export-surfaces')
    },
    ('das.architecture-modularity.domain.unjustified-boundary-merge-or-formalize', 'activation'): (
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.repo_or_sdmm_boundary'},
            {'op': 'fact', 'key': 'boundary.no_context_rationale'}]},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.repo_or_sdmm_boundary'},
            {'op': 'fact', 'key': 'boundary.no_responsibility_rationale'}]},
    ),
    ('das.governance.verification-release.tooling.report-artifact-count-refs', 'strength'): ('SHOULD', 'MUST'),
    ('das.governance.verification-release.tooling.report-executed', 'strength'): ('SHOULD', 'MUST'),
    ('das.governance.verification-release.tooling.report-expected', 'strength'): ('SHOULD', 'MUST'),
    ('das.governance.verification-release.verify.provide-full-gate', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-doc-id', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-governing-standard', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-interaction-profile', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-owner', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-parent-master-doc', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-scope', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-status', 'strength'): ('SHOULD', 'MUST'),
    ('das.interaction.hfvi.hfvi.vis-header-updated', 'strength'): ('SHOULD', 'MUST'),
    ('das.ai-runtime-evaluation.data.no-private-only-success', 'activation'): (
        {'op': 'fact', 'key': 'activity.eval_success_criteria'},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.eval_success_criteria'},
            {'op': 'fact', 'key': 'evaluation.ordinary_shared'}]},
    ),
    ('das.ai-runtime-evaluation.data.shared-scoring-artifact', 'activation'): (
        {'op': 'fact', 'key': 'activity.shared_scoring_logic'},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.shared_scoring_logic'},
            {'op': 'fact', 'key': 'evaluation.ordinary_shared'}]},
    ),
    ('das.architecture-modularity.bdd.tier2-cost-controls', 'activation'): (
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.bdd_scenario'},
            {'op': 'fact', 'key': 'scenario.tier_2'}]},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.bdd_scenario'},
            {'op': 'fact', 'key': 'scenario.live_service_check'}]},
    ),
    ('das.architecture-modularity.bdd.tier2-isolated', 'activation'): (
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.bdd_scenario'},
            {'op': 'fact', 'key': 'scenario.tier_2'}]},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.bdd_scenario'},
            {'op': 'fact', 'key': 'scenario.live_service_check'}]},
    ),
    ('das.contracts-compatibility.multirepo.no-hidden-success-definition', 'activation'): (
        {'op': 'fact', 'key': 'activity.cross_repo_scoring_contract'},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.cross_repo_scoring_contract'},
            {'op': 'fact', 'key': 'evaluation.ordinary_shared'}]},
    ),
    ('das.contracts-compatibility.multirepo.scoring-locally-runnable', 'activation'): (
        {'op': 'fact', 'key': 'activity.cross_repo_scoring_contract'},
        {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.cross_repo_scoring_contract'},
            {'op': 'fact', 'key': 'evaluation.ordinary_shared'}]},
    ),
    ('das.interaction.standard-ui.ui.ambiguous-behavior-enough-exported-images', 'activation'): (
        {'op': 'all', 'args': [
            {'op': 'any', 'args': [
                {'op': 'fact', 'key': 'surface.ui'},
                {'op': 'fact', 'key': 'surface.hfvi'}]},
            {'op': 'fact', 'key': 'activity.ui_spec_doc'},
            {'op': 'fact', 'key': 'ui.behavior_ambiguous_in_words'}]},
        {'op': 'all', 'args': [
            {'op': 'any', 'args': [
                {'op': 'fact', 'key': 'surface.ui'},
                {'op': 'fact', 'key': 'surface.hfvi'}]},
            {'op': 'fact', 'key': 'activity.ui_spec_doc'},
            {'op': 'fact', 'key': 'ui.behavior_ambiguous_in_words'},
            {'op': 'fact', 'key': 'design.interactive_prototype_baseline'}]},
    ),
    ('das.interaction.standard-ui.ui.ambiguous-behavior-prototype-link', 'activation'): (
        {'op': 'all', 'args': [
            {'op': 'any', 'args': [
                {'op': 'fact', 'key': 'surface.ui'},
                {'op': 'fact', 'key': 'surface.hfvi'}]},
            {'op': 'fact', 'key': 'activity.ui_spec_doc'},
            {'op': 'fact', 'key': 'ui.behavior_ambiguous_in_words'}]},
        {'op': 'all', 'args': [
            {'op': 'any', 'args': [
                {'op': 'fact', 'key': 'surface.ui'},
                {'op': 'fact', 'key': 'surface.hfvi'}]},
            {'op': 'fact', 'key': 'activity.ui_spec_doc'},
            {'op': 'fact', 'key': 'ui.behavior_ambiguous_in_words'},
            {'op': 'fact', 'key': 'design.interactive_prototype_baseline'}]},
    ),
}


@pytest.fixture
def bundle(tmp_path):
    return Path(shutil.copytree(ROOT, tmp_path / 'standard'))


def inputs(root):
    return validator.load(root / 'standard_modules.json'), validator.load(root / 'migration/legacy_normative_baseline.json')


@pytest.fixture(scope='module')
def requirement_excerpts():
    return validator.render_views(*inputs(ROOT))['modules/requirements.md']


DOC_READY = 'A branch copy of this Master Doc **MUST NOT** be marked `active` unless: '
EXECUTION_PLAN = '§11 AI Execution Plan contains: '
VALIDATE_OUTPUT = '**MUST:** Model outputs are validated against schemas before: '


@pytest.mark.parametrize('identity, expected', [
    ('das.ai-runtime-evaluation.data.gating-eval-local-pinned',
     'MUST be runnable with pinned versions in its authorized environment'),
    ('das.governance.verification-release.platform.hard-exhaustion-fast-terminal-diagnostic',
     'MUST reject new business work under an exhausted budget or initiate the applicable bounded safety stop'),
    ('das.architecture-modularity.ddd.no-shared-domain-logic',
     'Sharing domain logic across contexts SHOULD be avoided; share via contracts and adapters instead.'),
    ('das.contracts-compatibility.multirepo.producer-no-tightening-without-window',
     '**SHOULD:** Producers do not break consumers by tightening validation without a migration window.'),
    ('das.governance.documentation.doc.headless-pointer-governing-link',
     'MUST point to the governing Headless Surface Note'),
    ('das.governance.documentation.doc.package-na-profile-explicit',
     'MUST say so explicitly outside the project-level interaction-profile enum'),
    ('das.governance.verification-release.verify.distinguish-collection-enforcement',
     'MUST distinguish “metadata collection” from “enforcement”'),
    ('das.governance.verification-release.verify.report-explicit-not-run',
     'MUST be represented explicitly as `not_run` or `error`'),
    ('das.governance.documentation.template.activation-acceptance-checklist',
     DOC_READY + EXECUTION_PLAN + 'acceptance checklist.'),
    ('das.governance.documentation.template.activation-actual-hfvi-populated-vis',
     DOC_READY + 'If `{{INTERACTION_PROFILE}} = hfvi_canvas_webgl_game`, Appendix K (VIS) exists and is populated for each HFVI surface.'),
    ('das.governance.documentation.template.activation-blockers-resolved-or-adr-deferred',
     DOC_READY + 'All **Blocker? = Y** items in **§10.2 Open Questions** are resolved or explicitly deferred via ADR.'),
    ('das.governance.documentation.template.activation-complete-boundary-contract-index',
     DOC_READY + '§5 Contracts contains a complete **Contract Inventory Index** for all cross-boundary flows.'),
    ('das.governance.documentation.template.activation-exact-verify-commands',
     DOC_READY + EXECUTION_PLAN + 'exact `verify` commands'),
    ('das.governance.documentation.template.activation-filled-required-prose-table-fields',
     DOC_READY + 'All `{{REQUIRED_PLACEHOLDER}}` fields are filled.'),
    ('das.governance.documentation.template.activation-initial-wbs-scopes',
     DOC_READY + EXECUTION_PLAN + 'initial WBS (`T-###` tasks) with explicit scopes'),
    ('das.governance.documentation.template.activation-l2-current-context-pack',
     DOC_READY + 'If `{{CONFORMANCE_PROFILE}} = L2`, the Context Pack (`[[CONTEXT_PACK_PATH]]`) exists and is updated for this revision (scope, invariants, contracts summary, `verify`, and current tasks).'),
    ('das.architecture-modularity.repo.model-schema-validation-before-side-effects',
     VALIDATE_OUTPUT + 'triggering side effects'),
    ('das.architecture-modularity.repo.model-schema-validation-before-system-of-record',
     VALIDATE_OUTPUT + 'persisting to the system of record'),
    ('das.architecture-modularity.repo.model-schema-validation-before-visible-nondraft-output',
     VALIDATE_OUTPUT + 'showing user‑visible results (unless explicitly marked “draft/unverified”).'),
    ('das.architecture-modularity.repo.avoid-prose-only-schema',
     '**SHOULD:** Avoid “schema in prose only.”'),
    ('das.contracts-compatibility.multirepo.helper-no-duplicate-cyclic-dependencies',
     '**MUST:** Avoid runtime dependencies that risk duplication or dependency cycles.'),
    ('das.governance.verification-release.collaboration.cross-org-proprietary-copy-agreement',
     '**SHOULD:** Avoid copying proprietary content across organizations without an explicit agreement.'),
    ('das.security-agent.operational.no-unsafe-deserialization-evaluation',
     '**MUST:** Avoid unsafe deserialization and unsafe dynamic evaluation.'),
    ('das.ai-runtime-evaluation.data.all-dataset-provenance-license',
     'Every dataset MUST document source/provenance and license/terms'),
    ('das.ai-runtime-evaluation.data.no-private-only-success',
     'MUST NOT exist only as private scripts'),
])
def test_excerpt_preserves_instruction_once(requirement_excerpts, identity, expected):
    section = requirement_excerpts.split(f'## {identity}\n', 1)[1].split('\n## ', 1)[0]
    assert section.count(expected) == 1


@pytest.mark.parametrize('identity, expected', [
    ('das.architecture-modularity.ddd.event-fixture-time',
     ('Domain event emission SHOULD be tested with fixtures (what event, when, with which payload).',)),
    ('das.governance.verification-release.verify.no-collection-as-enforcement',
     ('unless it is explicitly classified as `blocking` or `source_of_truth`',)),
    ('das.governance.verification-release.verify.no-seeded-copy-canonical-claim',
     ('unless they are explicitly governed mirrors with snapshot provenance',)),
    ('das.interaction.standard-ui.ui.feature-no-deep-imports',
     ('`features/*` MUST NOT deep-import from other `features/*`.',)),
    ('das.architecture-modularity.domain.unjustified-boundary-merge-or-formalize',
     ('merged into an appropriate existing boundary', 'justified by its actual responsibility')),
    ('das.architecture-modularity.repo.user-model-quality-at-least-one-lawful-gate',
     ('schema compliance rate checks', 'offline eval set', 'latency budget checks', 'regression detection')),
    ('das.governance.documentation.doc.drift-one-outcome',
     ('Doc is wrong / outdated', 'Code is wrong', 'Intent changed')),
    ('das.governance.verification-release.platform.safe-rollout-strategy',
     ('rolling deploys', 'blue/green or canary')),
    ('das.governance.verification-release.verify.two-standard-modes',
     ('Fast mode (review-loop gate)', 'Full mode (coverage gate)')),
    ('das.governance.verification-release.integration.slow-check-small-pr-larger-merge',
     ('while keeping at least one deterministic gate on merges.',)),
    ('das.governance.documentation.template.boundary-contract-schema',
     ('1) schema, 2) semantics, 3) fixtures, 4) executable checks.',)),
    ('das.architecture-modularity.domain.proportional-ddd',
     ('Ubiquitous language glossary', 'Context mapping for integrations')),
    ('das.architecture-modularity.repo.undeployed-producer-merge-tolerant-disabled-consumer',
     ('default‑off), and there is a defined rollout plan.',)),
    ('das.architecture-modularity.repo.undeployed-producer-merge-defined-rollout-plan',
     ('default‑off), and there is a defined rollout plan.',)),
    ('das.governance.documentation.s14.state-current-action-boundary',
     ('父 Change 状态', '必须拒绝或另行处理')),
    ('das.security-agent.s20.completion-ordered-current-control-to-projection',
     ('当前控制面 → 批准 Task', '记录实际 Integration Receipt', '→ 生成非权威状态投影')),
    ('das.security-agent.s13.control.no-automatic-replay', ('不得倒填成功、自动重放或假定',)),
    ('das.security-agent.s13.control.capability-no-log-artifact', ('不得当作普通 artifactRef 公开、转交或写入日志',)),
    ('das.security-agent.s13.storage.recovery-no-erase-failure', ('不得通过重建不同字节、删除失败或清空动作',)),
    ('das.core.s2.successful-false-no-other-rule-inference',
     ('成功求值得到 `false`', '禁止的折叠', '自动推断其他规则也不适用')),
    ('das.security-agent.z01.expired-denial', ('强制结果', '授权过期的主体没有受保护操作权限')),
])
def test_excerpt_preserves_source_conditions_and_choices(requirement_excerpts, identity, expected):
    section = requirement_excerpts.split(f'## {identity}\n', 1)[1].split('\n## ', 1)[0]
    for phrase in expected:
        assert section.count(phrase) == 1


@pytest.mark.parametrize('criterion, force', [
    ('gating-eval-local-pinned', 'MUST be'),
    ('hard-exhaustion-fast-terminal-diagnostic', 'MUST'),
    ('no-private-only-success', 'MUST NOT'),
])
def test_excerpt_force_belongs_to_the_referenced_clause(criterion, force):
    leaves = validator.load(ROOT / 'standard_requirements.json')['requirements']
    leaf, = [row for row in leaves if row['criterion'] == criterion]
    assert validator.source_fragment(ROOT, leaf['strengthRef']) == force


def test_excerpts_retain_every_referenced_body(requirement_excerpts):
    catalog = validator.load(ROOT / 'standard_requirements.json')
    sections = dict(part.split('\n', 1) for part in requirement_excerpts.split('\n## ')[1:])
    for leaf in catalog['requirements'] + catalog['editionRequirements']:
        section = sections[leaf['id']]
        if 'controlId' in leaf:
            excerpt = section.split('Criterion: ', 1)[1].split('\n\n', 1)[0]
        else:
            excerpt = section.split('Context and exceptions: ', 1)[1].split('\n\n', 1)[1].split('\n\n[Normative source]', 1)[0]
        for ref in leaf['bodyRefs']:
            body = validator.source_fragment(ROOT, ref).strip().removeprefix('- ')
            assert body in excerpt, leaf['id']
        assert not excerpt.endswith((' unless', ' other', ' when', ' from', ' and', ' or')), leaf['id']


def test_excerpts_have_no_repeated_modal(requirement_excerpts):
    assert not re.search(r'^(MUST NOT|MUST|SHOULD NOT|SHOULD|MAY) \1\b', requirement_excerpts, re.MULTILINE)


def test_current_clarification_and_historical_candidate_keep_distinct_meanings():
    catalog, baseline = inputs(ROOT)
    source = next(item for item in baseline['sources'] if item['path'] == H)
    historical = validator.legacy_source(ROOT, source)
    current = (ROOT / H).read_text()
    old_row = next(line for line in historical.splitlines() if line.startswith('| Accessibility |'))
    new_row = next(line for line in current.splitlines() if line.startswith('| Accessibility |'))
    assert '| P0 | Yes |' in old_row
    assert '| P0 | Partial |' in new_row
    validator.validate(catalog, baseline)
    rendered = validator.render_views(catalog, baseline)
    assert new_row in rendered['modules/requirements.md']
    schema = validator.load(ROOT / 'standard_requirements.schema.json')
    assert schema['$id'] == 'https://das-standard.dev/schemas/standard-requirements/4.0.0'
    assert schema['properties']['schemaVersion']['const'] == '4.0.0'
    for criterion, expected in (
        ('hard-budget-no-effects', 'MUST block new work and new business side effects under that budget'),
        ('hard-budget-terminal', 'A terminal job outcome MUST be supported by confirmed execution state'),
        ('hard-budget-safe-outcome', 'Where confirmed terminal execution'),
        ('retry-cancel-terminal-state', 'MUST consider retry policy'),
    ):
        heading = f'## das.architecture-modularity.backend.{criterion}\n'
        section = rendered['modules/requirements.md'].split(heading, 1)[1].split('\n## ', 1)[0]
        assert section.count(expected) == 1
    assert 'DAS Standard 1.4.0 的 `scripts/verify`' in rendered['SPECIFICATION.zh-CN.md']
    assert 'In DAS Standard 1.4.0, `scripts/verify`' in rendered['SPECIFICATION.md']
    assert 'github.com/AzzCraft/das-standard/blob/v1.4.0/scripts/verify' in rendered['SPECIFICATION.md']
    for source in baseline['sources']:
        assert hashlib.sha256(validator.legacy_source(ROOT, source).encode()).hexdigest() == source['sha256']
    with zipfile.ZipFile(ROOT / 'tests/compat/v1.5.0-beta.1/standard-content.zip') as archive:
        assert archive.read('VERSION') == b'1.5.0-beta.1\n'
        assert json.loads(archive.read('standard_manifest.json'))['standardVersion'] == '1.5.0-beta.1'
        old = json.loads(archive.read('standard_requirements.json'))
    new = validator.load(ROOT / 'standard_requirements.json')
    semantic_fields = ('id', 'ownerModule', 'parentClause', 'legacyUnitId', 'strength',
                       'applicability', 'criterion', 'activation')
    assert [leaf['id'] for leaf in old['requirements']] == [leaf['id'] for leaf in new['requirements']]
    assert len(BETA2_REVIEWED_SEMANTIC_REVISIONS) == 41
    assert sum(field == 'strength' for _, field in BETA2_REVIEWED_SEMANTIC_REVISIONS) == 12
    assert sum(field == 'activation' for _, field in BETA2_REVIEWED_SEMANTIC_REVISIONS) == 29
    checked_revisions = set()
    for historical_leaf, current_leaf in zip(old['requirements'], new['requirements'], strict=True):
        for field in semantic_fields:
            identity = (historical_leaf['id'], field)
            if identity in BETA2_REVIEWED_SEMANTIC_REVISIONS:
                before, after = BETA2_REVIEWED_SEMANTIC_REVISIONS[identity]
                assert before != after, identity
                assert historical_leaf.get(field) == before, identity
                assert current_leaf.get(field) == after, identity
                checked_revisions.add(identity)
            else:
                assert historical_leaf.get(field) == current_leaf.get(field), identity
    assert checked_revisions == set(BETA2_REVIEWED_SEMANTIC_REVISIONS)


@pytest.mark.parametrize('fault', ['legacy-bytes', 'beta1-archive', 'extra-current-change'])
def test_direct_leaf_validation_rejects_history_or_unreviewed_author_changes(bundle, fault):
    if fault == 'legacy-bytes':
        path = bundle / 'migration/legacy/v1.4.0' / H
        path.write_text(path.read_text().replace('MUST', 'MAY', 1))
    elif fault == 'beta1-archive':
        path = bundle / 'tests/compat/v1.5.0-beta.1/standard-content.zip'
        path.write_bytes(path.read_bytes() + b'changed historical archive')
    else:
        path = bundle / H
        path.write_text(path.read_text().replace('MUST', 'MAY', 1))
    with pytest.raises(ValueError):
        validator.validate_requirements(*inputs(bundle), bundle)


def test_governed_status_examples_use_the_manifest_vocabulary():
    status = json.loads((ROOT / "standard_manifest.json").read_text())
    governance = (ROOT / "DAS_GOVERNANCE_COLLABORATION.md").read_text()
    prompt = (ROOT / "templates/prompts/reverse_engineer_a_master_doc.md").read_text()
    assert "Status: deprecated" in governance and "Status: Deprecated" not in governance
    assert "Status: draft" in prompt and 'Use "Draft"' not in prompt
    assert prompt.index("Document Control header") < prompt.rindex("Conformance Summary")
    assert {'draft', 'deprecated'} <= set(status['enums']['docStatuses'])


def test_snapshot_summary_keeps_publication_and_mirror_scopes_separate():
    appendix = (ROOT / "appendices/appendix-l-tooling-standard.md").read_text()
    summary = appendix.split("### Release snapshots\n", 1)[1].split("## L.3", 1)[0]
    assert "Canonical standard releases MUST be consumable as immutable snapshots" in summary
    assert "Governed mirrors SHOULD" in summary and "MUST reference" in summary
    assert "Canonical standard releases and governed mirrors SHOULD" not in summary


@pytest.mark.parametrize("letter, label", [
    ("c", "| `Pipeline Result` |"),
    ("g", "`result` (algorithm outcome)"),
])
def test_pipeline_attempt_states_match_the_specification(letter, label):
    spec = (ROOT / "SPECIFICATION.md").read_text().split("#### 4.4.5 ", 1)[1]
    states = re.search(r'"status": "([^"]+)"', spec).group(1).split("|")
    assert states == ["ok", "degraded", "error", "cancelled"]
    appendix = next((ROOT / "appendices").glob(f"appendix-{letter}-*.md")).read_text()
    row = next(line for line in appendix.splitlines() if label in line)
    values = re.search(r"status ∈ \{([^}]+)\}", row).group(1)
    assert re.split(r"\s*[,|]\s*", values) == states


def test_queue_migration_preserves_unknown_field_policy(requirement_excerpts):
    guide = (ROOT / "DAS_DEPLOYMENT_ADDENDUM.md").read_text()
    section = guide.split("### 7.3 Queue/event migrations", 1)[1].split("---", 1)[0]
    identity = "das.governance.verification-release.deployment.message-consumer-unknown-fields"
    excerpt = requirement_excerpts.split(f"## {identity}\n", 1)[1].split("\n## ", 1)[0]
    for text in (section, excerpt):
        assert "legacy contracts" in text and "§4.2.1" in text
        assert "open events" in text and "unknown non-critical fields" in text
        assert "reject unknown fields on closed objects" in text and "§13.6" in text
        assert "validate known fields" in text


def test_contract_rollout_preserves_reader_direction_and_field_policy():
    guide = (ROOT / "guides/domain-behavior-and-reuse.md").read_text()
    assert "先部署并验证服务端" in guide and "先让所有相关客户端" in guide
    assert "stable" in guide and "共享环境" in guide
    for letter in ('c', 'e', 'g'):
        appendix = next((ROOT / 'appendices').glob(f'appendix-{letter}-*.md')).read_text()
        assert "§13.6" in appendix and "§13.7" in appendix


def test_beta2_optional_claims_reference_their_guidance():
    guide = (ROOT / 'guides/domain-behavior-and-reuse.md').read_text()
    history = (ROOT / 'migration/author-history.md').read_text()
    master = next((ROOT / 'appendices').glob('appendix-c-*.md')).read_text()
    module = next((ROOT / 'appendices').glob('appendix-m-*.md')).read_text()
    for number in range(6, 12):
        decision = f'DEC{number:02d}'
        assert f'| {decision} |' in history
        heading = next(line for line in guide.splitlines() if line.startswith(f'## {number + 11}. '))
        assert decision in heading
    assert 'guide §17' in module
    assert all(ref in master for ref in ('guide §18', 'guide §19', 'guide §20', 'guide §§21–22'))


def test_casing_guidance_preserves_native_fields():
    spec = (ROOT / 'SPECIFICATION.md').read_text()
    master = next((ROOT / 'appendices').glob('appendix-c-*.md')).read_text()
    for section in (spec.split('#### C1 -')[1].split('#### C2 -')[0],
                    master.split('##### 5.1 ')[1].split('Casing examples')[0]):
        assert 'DAS-owned' in section and 'camelCase' in section
        assert '§13.7' in section and 'native' in section and 'user' in section


def test_templates_prompt_for_conditional_requirements():
    def appendix(letter):
        return next((ROOT / 'appendices').glob(f'appendix-{letter}-*.md')).read_text()

    readiness = appendix('c').split('##### 0.2 ')[1].split('##### 0.3 ')[0]
    assert 'headless' in readiness and 'Headless Surface Note' in readiness
    assert 'docs/headless_surface_note.md' in readiness and 'equivalent' in readiness
    module = appendix('m').split('## Appendix M Module Doc Template')[1].split('### Public entrypoints')[0]
    assert 'Interaction profile' in module and 'worker' in module and 'service' in module
    assert 'headless' in module and 'not applicable' in module
    screen = appendix('d').split('#### 4. Per-screen specification')[1].split('**Entry points**')[0]
    assert 'HFVI' in screen and 'VIS Scene IDs' in screen and 'Appendix K' in screen


def test_cancellation_does_not_create_or_complete_a_missing_result():
    appendix = next((ROOT / 'appendices').glob('appendix-g-*.md')).read_text()
    mapping = appendix.split('**Terminal status mapping (recommended)**')[1].split('**Error and diagnostics')[0]
    assert 'before any attempt started' in mapping and 'incomplete evidence' in mapping
    assert 'even if the last run result is absent' not in mapping


def test_registry_count_does_not_define_action_requirements():
    spec = (ROOT / 'SPECIFICATION.md').read_text()
    registry = spec.split('### 10.3.1 ')[1].split('### 10.3.2 ')[0]
    report = spec.split('### 10.3.2 ')[1].split('### 10.4 ')[0]
    assert '`expectedArtifactCount` is a forecast' in registry and 'approved plan (§13.12)' in registry
    assert '`expected=false`' in report and 'optional log cannot substitute' in report


def test_master_and_interface_templates_cover_actual_surfaces():
    master = next((ROOT / 'appendices').glob('appendix-c-*.md')).read_text()
    ui = next((ROOT / 'appendices').glob('appendix-d-*.md')).read_text()
    job = master.split('##### 5.4 ')[1].split('##### 5.5 ')[0]
    for field in ('§4.4.6', 'profileId', 'configId', 'configHash', 'sideEffectsMode', 'runs[].manifestRef'):
        assert field in job
    inventory = master.split('##### 1.8 ')[1].split('**Embedding images')[0]
    assert 'docs/ui_spec' not in inventory  # Only the project can supply a concrete UI file path here.
    annex = master.split('#### Annex D')[1]
    for part in (inventory, annex):
        assert 'DASOps' in part and '--ui-spec' in part and 'standalone' in part and 'link' in part.lower()
    workflows = ui.split('##### 1.3 ')[1].split('#### 2. ')[0]
    for part in (inventory, workflows):
        assert 'CLI-only' in part and 'uses a screen MUST map' in part and 'Screen ID' in part
    for part in (master.split('##### 0.4 ')[1].split('##### 0.5 ')[0],
                 master.split('##### 11.3 ')[1].split('---')[0]):
        assert '§9.1' in part and 'waiver with an owner and expiry' in part and 'pure refactor' in part
        assert 'no doc change required' not in part


def test_cross_repo_changes_protect_existing_readers():
    spec = (ROOT / 'SPECIFICATION.md').read_text()
    baseline = spec.split('### 3.3 ')[1].split('### 3.4 ')[0]
    assert 'atomic cutover for an internal, non-persisted interface' in baseline
    assert 'Cached records and queued messages' in baseline
    sequence = spec.split('### 11.2 ')[1].split('## 12. ')[0]
    assert sequence.index('fixtures') < sequence.index('every affected reader') < sequence.index('Enable writers')
    checklist = spec.split('### B.4 ')[1].split('---')[0]
    assert 'server readiness for new requests and client readiness for new responses' in checklist
    appendix = next((ROOT / 'appendices').glob('appendix-e-*.md')).read_text()
    direction = appendix.split('##### 9.4 ')[1].split('##### 9.5 ')[0]
    assert direction.index('existing clients accept') < direction.index('enable the server to emit')
    assert direction.index('deploy server support') < direction.index('enable clients to send')


def test_acceptance_preserves_exceptions_and_failure_modes():
    edition = (ROOT / 'modules/edition-1.5.md').read_text()
    assert '封闭对象未声明后者时必须拒绝' in edition
    cases = {line.split('|')[1].strip(): line for line in
             (ROOT / 'modules/acceptance-1.5.md').read_text().splitlines() if line.startswith('| A')}
    assert all(term in cases['A01.2'] for term in ('仓库外纯分析', '不改共享状态', '事前批准免集成'))
    assert all(term in cases['A04.3'] for term in ('事实未知时保留 unknown', '记录求值失败', '合法 false'))
    assert '拒绝跨阶段使用' in cases['A16.3'] and '重新裁定或按受保护的等价规则确认' in cases['A16.3']


def test_screen_maps_and_ai_modes_follow_the_actual_interaction():
    ui = next((ROOT / 'appendices').glob('appendix-d-*.md')).read_text()
    spec = (ROOT / 'SPECIFICATION.md').read_text()
    maps = ui.split('#### 3. ')[1].split('##### W1')[0]
    assert 'workflows that use screens' in maps and '§1.3' in maps
    assert 'per canonical workflow' not in maps and 'required for W1..Wn' not in maps
    for part in (spec.split('### 9.3 ')[1].split('### 9.4 ')[0], ui.split('#### 2. ')[1].split('#### 3. ')[0]):
        assert 'synchronous AI' in part and 'static' in part and 'Notes' in part
    assert ui.count('`{{AI_INTERACTION_MODE}}`') == 2 and 'Synchronous AI summary' in ui
    assert 'use `streaming`' in ui.lower() and '`async_job`' in ui
    states, controls = ui.split('**Controls and interactions (required)**')
    assert 'optimistic' not in states.lower()
    assert 'optimistic' in controls and 'roll back' in controls
    assert 'stop generation' in controls and 'remote operation' in controls


def test_master_contract_inventory_and_task_impact_match_the_standard():
    master = next((ROOT / 'appendices').glob('appendix-c-*.md')).read_text()
    assert 'SDMM principles: §5' in master
    inventory = master.split('##### 5.2 ')[1].split('##### 5.3 ')[0]
    table = [row.split('|') for row in inventory.splitlines() if row.startswith('|')][:3]
    column = table[0].index(' Compatibility window ')
    assert len(table[0]) == len(table[1]) == len(table[2]) and 'WINDOW' in table[2][column]
    spec = (ROOT / 'SPECIFICATION.md').read_text()
    for part in (spec.split('### 11.1 ')[1].split('### 11.2 ')[0],
                 spec.split('### B.3 ')[1].split('### B.4 ')[0]):
        assert 'none/additive/behavioral/breaking' in part and 'B.2' in part


def test_service_profile_exception_keeps_backend_documentation():
    spec = (ROOT / 'SPECIFICATION.md').read_text()
    module = next((ROOT / 'appendices').glob('appendix-m-*.md')).read_text()
    for part in (spec.split('### 9.4 ')[1].split('### 9.5 ')[0], module.split('**Module kind:**')[1]):
        assert 'headless' in part and 'participates in' in part and 'product UI' in part
        assert 'operator/API/job/runtime surfaces' in part
    catalog = json.loads((ROOT / 'standard_requirements.json').read_text())
    rows = {row['criterion']: row for row in catalog['requirements']}
    for key in ('worker-service-headless', 'worker-service-surfaces'):
        assert rows[key]['activation'] == {'op': 'all', 'args': [
            {'op': 'fact', 'key': 'activity.worker_or_service_doc'},
            {'op': 'fact', 'key': 'module.no_primary_end_user_ui'}]}
    ref = rows['worker-service-headless']['bodyRefs'][0]
    assert 'unless' in validator.source_fragment(ROOT, ref)


def test_failure_policy_distinguishes_missing_run_from_missing_output():
    policy = (ROOT / 'SPECIFICATION.md').read_text().split('### 10.4 ')[1].split('### 10.5 ')[0]
    assert '`not_run` or `error`' in policy and '`fail` or `error`' in policy
    assert 'failureOnNoResults' in policy and '§13.12' in policy


def test_job_examples_keep_retry_policy_out_of_the_wire_format():
    spec = (ROOT / 'SPECIFICATION.md').read_text().split('#### 4.4.6 ')[1].split('#### 4.4.7 ')[0]
    guide = next((ROOT / 'appendices').glob('appendix-g-*.md')).read_text()
    for example in (spec, guide.split('##### E2. Job envelope')[1]):
        job = json.loads(example.split('```')[1].removeprefix('json'))
        assert 'attempt' not in job and job['runs'][0]['attempt'] == 1
        assert 'sideEffectsMode' in job and job['runs'][0]['manifestRef']['runId']
    assert 'retry limits and backoff' in spec
    minimum = guide.split('**B8 ')[1].split('**B9 ')[0]
    master = next((ROOT / 'appendices').glob('appendix-c-*.md')).read_text()
    for text in (minimum, master.split('##### 5.4 ')[1].split('##### 5.5 ')[0]):
        assert 'runs[].attempt' in text and 'configuration' in text
    for text in (guide, (ROOT / 'modules/requirements.md').read_text()):
        assert 'attempt.count' not in text and 'attempt.max' not in text
    for key in ('profileId', 'configId', 'configHash', 'sideEffectsMode', 'runs[].manifestRef'):
        assert key in minimum


def test_negative_ui_case_reaches_the_target_state_even_when_error_trigger_is_advisory():
    rows = validator.load(ROOT / 'standard_requirements.json')['editionRequirements']
    conditions = {r['criterion']: r for r in rows if r['controlId'] == 'S16'}
    state = conditions['real-origin-route-object-state-and-collection-precondition']
    trigger = conditions['error-disappearance-first-trigger-and-negative-case-reachability']
    assert state['strength'] == 'MUST' and trigger['strength'] == 'SHOULD'
    assert any('指定坏样例须仍到达受测业务状态' in validator.source_fragment(ROOT, ref)
               for ref in state['bodyRefs'])
    assert '应证明对应错误确实被触发' in validator.requirement_excerpt(ROOT, trigger)
    assert '指定坏样例' not in validator.requirement_excerpt(ROOT, trigger)


def test_checklists_retain_the_applicable_minimums():
    context = (ROOT / 'DAS_STANDARD_CONTEXT_PACK.md').read_text()
    assert 'internal, non-persisted interface' in context and 'queued messages' in context
    deployment = (ROOT / 'DAS_DEPLOYMENT_ADDENDUM.md').read_text()
    rows = [row.split('|') for row in deployment.split('## Dependency Registry\n')[-1].splitlines()
            if row.startswith('|')][:4]
    assert ' Cost model ' in rows[0] and ' Escalation path ' in rows[0]
    assert len(rows) == 4 and all(len(row) == len(rows[0]) for row in rows)
    assert 'behavioral' in deployment.split('### 14.5 ')[1].split('```')[1]
    checklist = (ROOT / H).read_text()
    assert 'stable test selectors (for example, `data-testid`)' in checklist
    gates = next((ROOT / 'appendices').glob('appendix-e-*.md')).read_text().split('##### 15.2 ')[1]
    assert '§10.2' in gates and 'Tier 0 and Tier 1' in gates
