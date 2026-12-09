"""CI iş akışı testleri (Kart #16).

Workflow dosyasının yapısını denetler: tetikleyiciler, Python kurulumu, pytest adımı.
Not: Bu testler dosyanın doğruluğunu kontrol eder; iş akışının GitHub üzerinde gerçekten
çalışması ancak depoya gönderildikten sonra Actions sekmesinden doğrulanabilir.
"""
import pytest
import yaml

from tests.helpers_docker import ROOT, load_instructions, args_of

WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
REQ_DEV = ROOT / "requirements-dev.txt"


@pytest.fixture(scope="module")
def workflow():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _triggers(wf):
    # PyYAML (YAML 1.1) 'on' anahtarını bool True olarak okur.
    return wf.get("on", wf.get(True))


def _run_lines(job):
    return [step["run"] for step in job["steps"] if "run" in step]


def test_tc01_workflow_file_is_valid_yaml_with_jobs(workflow):
    """TC-01: workflow dosyası var, geçerli YAML ve en az bir iş tanımlı."""
    assert WORKFLOW.is_file()
    assert isinstance(workflow, dict)
    assert workflow["jobs"]
    assert "test" in workflow["jobs"]


def test_tc02_triggers_on_push(workflow):
    """TC-02: push işleminde pipeline tetikleniyor."""
    assert "push" in _triggers(workflow)


def test_tc03_triggers_on_pull_request_to_main(workflow):
    """TC-03: main'e açılan Pull Request'te pipeline tetikleniyor."""
    pr = _triggers(workflow)["pull_request"]
    assert "main" in pr["branches"]


def test_tc04_push_is_not_limited_to_main(workflow):
    """TC-04: feature branch'e push da CI'ı tetikliyor (PR açılmadan geri bildirim)."""
    push = _triggers(workflow)["push"] or {}
    branches = push.get("branches")  # None => tüm dallar
    assert branches is None or branches != ["main"]


def test_tc05_python_version_matches_dockerfile(workflow):
    """TC-05: CI'daki Python sürümü Dockerfile taban imajıyla aynı (3.12)."""
    steps = workflow["jobs"]["test"]["steps"]
    setup = next(s for s in steps if str(s.get("uses", "")).startswith("actions/setup-python"))
    ci_version = str(setup["with"]["python-version"])
    from_args = args_of(load_instructions(), "FROM")[0]
    assert f"python:{ci_version}" in from_args


def test_tc06_test_job_installs_dev_requirements_and_runs_pytest(workflow):
    """TC-06: test işi checkout yapar, requirements-dev.txt kurar ve pytest çalıştırır."""
    job = workflow["jobs"]["test"]
    uses = [str(s.get("uses", "")) for s in job["steps"]]
    assert any(u.startswith("actions/checkout") for u in uses)
    runs = _run_lines(job)
    assert any("pip install -r requirements-dev.txt" in r for r in runs)
    assert any(r.strip().startswith("pytest") for r in runs)


def test_tc07_dev_requirements_content():
    """TC-07: requirements-dev.txt uygulama bağımlılıklarını, pytest ve pyyaml'ı içerir."""
    lines = [ln.strip() for ln in REQ_DEV.read_text(encoding="utf-8").splitlines()]
    assert "-r requirements.txt" in lines
    assert any(ln.startswith("pytest") for ln in lines)
    assert any(ln.lower().startswith("pyyaml") for ln in lines)


def test_tc08_docker_job_depends_on_tests(workflow):
    """TC-08: docker işi testlerden sonra çalışır ve docker build yapar."""
    job = workflow["jobs"]["docker"]
    assert job["needs"] == "test" or "test" in job["needs"]
    assert any("docker build" in r for r in _run_lines(job))


def test_tc09_failures_cannot_be_masked(workflow):
    """TC-09: hiçbir adım hatayı gizlemiyor (continue-on-error veya '|| true' yok)."""
    for name, job in workflow["jobs"].items():
        assert not job.get("continue-on-error"), name
        for step in job["steps"]:
            assert not step.get("continue-on-error"), (name, step)
            assert "|| true" not in step.get("run", ""), (name, step)


def test_tc10_pytest_finds_tests_with_repo_config():
    """TC-10: pytest.ini testpaths=tests ve tests/ altında test dosyaları mevcut."""
    ini = (ROOT / "pytest.ini").read_text(encoding="utf-8")
    assert "testpaths = tests" in ini
    assert list((ROOT / "tests").glob("test_*.py"))
