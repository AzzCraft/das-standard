"""Check the bilingual decision criteria, independently of product execution."""
from pathlib import Path

import pytest


MODULES = Path(__file__).resolve().parents[1] / "modules"


def paired_lines(stem):
    zh, en = [(MODULES / f"{stem}-1.5{suffix}.md").read_text().splitlines()
              for suffix in ("", ".en")]
    return zip(zh, en, strict=True)


def test_edition_keeps_the_scope_of_each_decision_rule():
    lines = list(paired_lines("edition"))
    for source, translation in (
        ("single author", "sole authority for the requirements added in this edition"),
        ("不同的契约标识", "new and legacy contracts distinct identities"),
        ("必要的额度预留", "checks and any required quota reservations atomically"),
        ("也不能在此执行其中的代码", "MUST NOT check out the candidate PR or execute its code"),
        ("证据失效后的现时资格重新判断", "whenever evidence becomes invalid"),
        ("经验证、所有 writer 共用", "verify the chosen alternative and require every relevant writer"),
        ("无部署、无迁移、无外部依赖影响", "no deployment or migration took place and no external dependency was affected"),
        ("该次请求不得产生相应的业务副作用", "that request MUST NOT produce the corresponding business side effect"),
        ("允许和拒绝都须记录", "Both approval and denial require machine-readable reasons"),
        ("与原报告的 outcome 分开记录", "separately from the original report outcome"),
        ("报告失败仍会阻止该动作", "a failed report still blocks the action"),
        ("关系不明时不复用", "reuse neither previous run evidence nor prior observation coverage"),
        ("所有检查槽位，包括观察项", "all slots in the approved plan for this target, including observations"),
    ):
        assert any(source in zh and translation in en for zh, en in lines), source


def test_release_evidence_and_tool_scope_keep_their_qualifiers():
    lines = list(paired_lines("acceptance"))
    row, = [en for zh, en in lines if zh.startswith("| 锁定支持矩阵")]
    assert "controlled unpublished source revisions and their digests" in row
    assert "receipts recorded outside the package" in row
    assert "adoption validity period" in row
    assert any("包外真实回执" in zh and "receipt recorded outside the package" in en
               for zh, en in lines)
    assert any("适用于工具" in zh and "requirements in A01–A25, A30.1 or A31–A32 that apply to it" in en
               for zh, en in lines)


@pytest.mark.parametrize("case, column, source, translation", [
    ("A09.2", "owners", "S12/S13", "S12/S13"),
    ("A09.6", "expected", "旧TTL和预算不重置", "cannot restart the original TTL or restore spent budget"),
    ("A09.7", "input", "分别取消等待", "separately before dispatch, after handoff to a thread or child process, and after irreversible dispatch"),
    ("A10.3", "expected", "读取用于决定写入的数据之前启动真实事务", "transaction before the first read that informs the write"),
    ("A10.3", "evidence", "含首次决策读取", "trace including the first read informing the write"),
    ("A11.3", "expected", "不得将普通缓存补签", "signature added after the fact MUST NOT establish"),
    ("A12.2", "input", "对驱动注入", "injects code into the driver"),
    ("A15.4", "expected", "新的有效授权及所需协调资格", "fresh authorization and any required coordination eligibility"),
    ("A15.4", "evidence", "接手主体、新授权、所需协调资格", "successor identity, fresh authorization, any required coordination eligibility"),
    ("A19.2", "expected", "在值被覆盖前拒绝重复键", "Reject duplicate keys before any value is overwritten"),
    ("A19.8", "expected", "历史mapper与明确字符串正例无损", "legacy mapper handles valid input without loss and preserves explicitly typed strings"),
    ("A20.4", "input", "跨测试租户", "from one test tenant to another"),
    ("A20.7", "input", "对同一业务动作重复送达", "Deliver the same business action repeatedly"),
    ("A22.5", "expected", "受权验证服务可追加", "authorized verification service MAY append"),
    ("A22.5", "expected", "目标缺失或不再满足当前计划", "missing or no longer meets the current plan"),
    ("A27.5", "input", "回执到达前继续编辑", "edits made while a save acknowledgement is pending"),
    ("A27.5", "input", "新版本的成功回执先到", "the newer save is acknowledged first"),
    ("A27.5", "expected", "若新编辑尚未确认保存，保留内容和未保存标记", "If the newer edits are unconfirmed, preserve them and keep them marked as unsaved"),
    ("A27.5", "expected", "新版本已确认保存时，旧回执不得改变其已保存状态", "If the newer version is already confirmed, a late acknowledgement of the older save must leave it marked as saved"),
    ("A31.7", "expected", "包外回执", "Receipts recorded outside the package"),
    ("A31.7", "evidence", "获批资产清单", "approved asset inventory"),
])
def test_acceptance_condition_in_both_languages(case, column, source, translation):
    # The expected outcome must be explicit even if the input already names the hazard.
    index = ("id", "input", "expected", "evidence", "owners").index(column)
    row, = [pair for pair in paired_lines("acceptance") if pair[0].startswith(f"| {case} |")]
    zh, en = [line.strip("| ").split(" | ") for line in row]
    assert zh[0] == en[0] == case
    assert source in zh[index]
    assert translation in en[index]


def test_contract_boundaries_and_document_minima_match_in_both_editions():
    root = MODULES.parent
    en, zh = [(root / name).read_text().splitlines()
              for name in ("SPECIFICATION.md", "SPECIFICATION.zh-CN.md")]
    for a, b in (
        ("MUST NOT be presented as", "不得（MUST NOT）将缺少这些工件的包称为"),
        ("single authoritative **contract hub**", "唯一的权威**契约中心**"),
        ("endpoint inventory for HTTP surfaces", "涉及 HTTP 时，契约中心保存或引用"),
        ("machine-validated structure", "经机器验证的结构"),
        ("DAS-owned canonical field names", "按 C1 保留外部格式规定的字段名和动态键"),
        ("do not ship atomically", "未采用原子方式发布时"),
        ("multiple runs", "在 `runs[]` 中记录**多次运行**"),
        ("control frames `lane_start` and `lane_end` carry only common fields", "只含公共字段"),
        ("prevents observable mixed versions", "能够证明并保证切换期间不会观察到新旧版本混用"),
        ("keep the text readable", "保留可读的正文"),
        ("canonical minimum metadata key", "`Owner` 是机器检查所需的必填字段"),
        ("require all fields listed in §9.2", "须填写 §9.2 列出的全部必填字段"),
        ("See §9.3 for accepted equivalents", "等效文档见 §9.3"),
        ("a condition in §9.4 applies", "符合 §9.4 任一条件"),
        ("scope and, where applicable", "适用范围。涉及特定契约面时，还须"),
        ("expected artifact classes or refs", "还须声明预期的工件类别或引用"),
        ("decode valid legacy fixtures", "解码有效的旧样例"),
        ("applicable versioning rules", "说明窗口内如何并行支持新旧形式"),
        ("record them in each applicable artifact", "分别在适用的 RunManifest 和 PipelineResult"),
    ):
        assert any(a in original and b in translation
                   for original, translation in zip(en, zh, strict=True)), a
    for edition in (en, zh):
        assert any("`Doc Title`" in line and "§4.1" in line and "DAS_GOVERNANCE_COLLABORATION.md" in line
                   for line in edition)
    governance = (root / "DAS_GOVERNANCE_COLLABORATION.md").read_text()
    assert "document heading immediately before the header" in governance
    assert "In Appendix C, the project or product name" in governance
    for letter in ("k", "m"):
        lines = next((root / "appendices").glob(f"appendix-{letter}-*.md")).read_text().splitlines()
        content = [line.strip() for line in lines if line.strip()]
        titles = [content[i-1] for i, line in enumerate(content) if line.lstrip("# ") == "Document Control"]
        assert titles and all(title.startswith("#") and title.strip("# ") for title in titles)
    template = next((root / "appendices").glob("appendix-d-*.md")).read_text()
    assert "including approved alternatives" in template and "{{FIGMA_OR_PROTOTYPE_URL}}" in template


def test_citation_offsets_and_report_fields_are_usable():
    import json
    from jsonschema import Draft202012Validator

    root = MODULES.parent
    for name in ("SPECIFICATION.md", "SPECIFICATION.zh-CN.md"):
        text = (root / name).read_text()
        example, = [json.loads(block) for block in text.split("```")[1::2] if '"inlineRefs": [' in block]
        span, = example["inlineRefs"]
        assert example["offsetUnit"] == "utf16CodeUnit"
        assert example["text"].encode("utf-16-le")[2 * span["start"]:2 * span["end"]].decode("utf-16-le") == "answer"
        assert span["refId"] == example["references"][0]["refId"]
        assert example["integrity"]["status"] == "ok"
        frame, = [json.loads(block) for block in text.split("```")[1::2] if '"kind": "delta|progress|' in block]
        controls = {"lane_start", "lane_end"}
        payloads = {"delta", "progress", "final", "error"}
        assert set(frame["kind"].split("|")) == controls | payloads
        assert payloads <= frame.keys() and not controls.intersection(frame)
        rule, = [line for line in text.splitlines() if "MUST" in line and "`lane_start`" in line]
        assert all(f"`{kind}`" in rule for kind in controls | payloads)
        assert any("`buildRef`" in line and "`repoSha`" in line and "或" not in line
                   for line in text.splitlines() if "MUST" in line)
    report = json.loads((root / "verify_report.example.json").read_text())
    schema = Draft202012Validator(json.loads((root / "verify_report.schema.json").read_text()))
    assert len({gate["cadence"] for gate in report["gates"]}) > 1
    schema.validate(report)
    for key in ("buildRef", "repoSha"):
        assert not schema.is_valid({k: v for k, v in report.items() if k != key})


def test_registry_missing_scope_or_promised_output_is_invalid():
    import json
    from jsonschema import Draft202012Validator

    root = MODULES.parent
    registry = json.loads((root / "verify_registry.example.json").read_text())
    schema = Draft202012Validator(json.loads((root / "verify_registry.schema.json").read_text()))
    schema.validate(registry)
    gate = next(item for item in registry["gates"] if item.get("expectedArtifactCount", 0) > 0)
    for key in ("scope", "producesArtifacts", "cadence"):
        incomplete = {k: v for k, v in gate.items() if k != key}
        assert not schema.is_valid({**registry, "gates": [incomplete]})
    for blank in ("", "   ", "\t"):
        for key, value in (("scope", blank), ("owners", ["ops", blank]),
                           ("requiredOnTouchedSurfaces", ["api", blank])):
            assert not schema.is_valid({**registry, "gates": [{**gate, key: value}]}), key
    for surfaces in ([], ["api"], ["cli", "api"]):
        schema.validate({**registry, "gates": [{**gate, "requiredOnTouchedSurfaces": surfaces}]})


def test_http_inventory_is_required_but_the_directory_is_optional():
    root = MODULES.parent
    appendix = next((root / "appendices").glob("appendix-e-*.md")).read_text()
    assert "For HTTP, provide or reference a machine-readable endpoint inventory" in appendix
    assert "An RPC inventory is recommended" in appendix
    assert "recommended location for the required HTTP inventory" in appendix
    for name, label in (("SPECIFICATION.md", "recommended location for the required HTTP inventory"),
                        ("SPECIFICATION.zh-CN.md", "HTTP 清单必备，建议存放在此处")):
        spec = (root / name).read_text()
        assert any(label in line for line in spec.splitlines() if line.strip().startswith("api/"))


def test_static_footnotes_remain_readable_without_keyboard_actions():
    template = next((MODULES.parent / "appendices").glob("appendix-d-*.md")).read_text()
    assert "Keep static footnotes readable" in template
    assert "Interactive citations only: keyboard navigation and screen-reader labels" in template


def test_service_profile_exception_keeps_the_required_metadata():
    import json

    manifest = json.loads((MODULES.parent / "standard_manifest.json").read_bytes())
    rule, = [r for r in manifest["conditionalRequirements"]
             if r["ruleId"] == "worker_service_module_docs_require_interaction_profile"]
    assert rule["requires"]["metadataFields"] == ["Interaction profile"]
    note = rule["requires"]["notes"]
    assert "`headless`" in note and "participates in a product UI" in note
    assert "entry points" in note


@pytest.mark.parametrize("name, replay, coexist, retire", [
    ("SPECIFICATION.md", "all Tier 0 and Tier 1 pipelines", "If both forms must coexist", "If a legacy form exists"),
    ("SPECIFICATION.zh-CN.md", "所有 Tier 0 和 Tier 1 管线", "需要新旧形式并存时", "有旧形式时"),
])
def test_replay_coverage_and_conditional_rollout(name, replay, coexist, retire):
    lines = (MODULES.parent / name).read_text().splitlines()
    row, = [line for line in lines if line.startswith(("| Determinism / replay |", "| 确定性和回放 |"))]
    l1 = row.split("|")[3]
    assert replay in l1 and "§7.3" in l1
    for heading in ("### 11.2 ", "### B.4 "):
        start, = [i for i, line in enumerate(lines) if line.startswith(heading)]
        steps = [line for line in lines[start + 1:start + 10] if line.startswith(("1. ", "- [ ] "))]
        assert len(steps) == 5
        assert ("readers" in steps[2] or "读取方" in steps[2])
        assert coexist in steps[3] and retire in steps[4]
