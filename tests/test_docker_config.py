"""Dockerfile ve .dockerignore statik testleri (Kart #17).

Bu testler Docker gerektirmez; dosyaların içeriğini ve uygulama koduyla tutarlılığını denetler.
Image'ın gerçekten derlenmesi ve container'ın çalışması ayrıca ``docker build/run`` ile
doğrulanmalıdır (bkz. docs/docker-notlari.md).
"""
import ast

import pytest

from tests import helpers_docker as dk


@pytest.fixture(scope="module")
def ins():
    return dk.load_instructions()


def test_tc11_dockerfile_uses_python_312_base(ins):
    """TC-11: Dockerfile mevcut ve Python 3.12 taban imajı kullanıyor."""
    assert dk.DOCKERFILE.is_file()
    assert dk.args_of(ins, "FROM")[0].startswith("python:3.12")


def test_tc12_dependencies_installed_before_source_copy(ins):
    """TC-12: requirements.txt önce kopyalanıp kurulur, kaynak kod sonra (katman önbelleği)."""
    req_copy = dk.index_of(ins, "COPY", "requirements.txt")
    pip_run = dk.index_of(ins, "RUN", "pip install")
    src_copy = dk.index_of(ins, "COPY", "src")
    assert -1 not in (req_copy, pip_run, src_copy)
    assert req_copy < pip_run < src_copy


def test_tc13_pip_install_uses_requirements_without_cache(ins):
    """TC-13: bağımlılıklar requirements.txt'ten, önbelleksiz kurulur ve streamlit içerir."""
    pip_args = next(a for a in dk.args_of(ins, "RUN") if "pip install" in a)
    assert "--no-cache-dir" in pip_args
    assert "-r requirements.txt" in pip_args
    reqs = (dk.ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    assert "streamlit" in reqs and "pandas" in reqs


def test_tc14_copied_sources_exist_and_cover_app_imports(ins):
    """TC-14: COPY kaynakları depoda var ve app.py'nin yerel import'larını kapsıyor."""
    sources = dk.copy_sources(ins)
    for src in sources:
        assert (dk.ROOT / src).exists(), src
    tree = ast.parse((dk.ROOT / "app.py").read_text(encoding="utf-8"))
    local = set()
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        elif isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        for name in names:
            top = name.split(".")[0]
            if (dk.ROOT / top).is_dir() or (dk.ROOT / f"{top}.py").is_file():
                local.add(top)
    assert "src" in local
    for top in local:
        assert top in sources or f"{top}.py" in sources, top


def test_tc15_runs_as_non_root_user(ins):
    """TC-15: container root olmayan kullanıcıyla çalışır (USER, CMD'den önce)."""
    user_pos = dk.index_of(ins, "USER")
    cmd_pos = dk.index_of(ins, "CMD")
    assert user_pos != -1 and user_pos < cmd_pos
    assert dk.args_of(ins, "USER")[-1] not in ("root", "0")


def test_tc16_env_vars_are_read_by_config(ins):
    """TC-16: Dockerfile'daki ARAC_* değişkenleri src/config.py'nin okuduğu adlarla aynı."""
    config_text = (dk.ROOT / "src" / "config.py").read_text(encoding="utf-8")
    arac_vars = {k: v for k, v in dk.env_vars(ins).items() if k.startswith("ARAC_")}
    assert "ARAC_DB_PATH" in arac_vars and "ARAC_LOG_DIR" in arac_vars
    for name in arac_vars:
        assert f'"{name}"' in config_text, name


def test_tc17_database_lives_on_declared_volume(ins):
    """TC-17: veritabanı yolu VOLUME ile tanımlı klasörün altında (veri kaybolmaz)."""
    volume = dk.args_of(ins, "VOLUME")[0].strip('[]" ')
    assert dk.env_vars(ins)["ARAC_DB_PATH"].startswith(volume + "/")


def test_tc18_expose_matches_default_port(ins):
    """TC-18: EXPOSE edilen port PORT ortam değişkeninin varsayılanıyla aynı."""
    assert dk.args_of(ins, "EXPOSE")[0] == dk.env_vars(ins)["PORT"]


def test_tc19_cmd_starts_streamlit_headless_on_all_interfaces(ins):
    """TC-19: CMD, app.py'yi streamlit ile $PORT üzerinde, headless ve 0.0.0.0'da başlatır."""
    command = " ".join(dk.cmd_argv(ins))
    assert "streamlit run app.py" in command
    assert "--server.port=${PORT}" in command
    assert "--server.address=0.0.0.0" in command
    assert "--server.headless=true" in command


def test_tc20_healthcheck_uses_streamlit_health_endpoint(ins):
    """TC-20: HEALTHCHECK tanımlı ve Streamlit sağlık uç noktasını çağırır."""
    assert dk.healthcheck_path(ins) == "/_stcore/health"


def test_tc21_dockerignore_excludes_secrets_and_keeps_required_files():
    """TC-21: .dockerignore .git ve veritabanını dışarıda bırakır, gerekli dosyaları bırakmaz."""
    patterns = dk.dockerignore_patterns()
    assert dk.is_ignored(".git/config", patterns)
    assert dk.is_ignored("data/arac_bakim.db", patterns)
    for needed in ("app.py", "requirements.txt", "src/config.py", "src/ui/common.py"):
        assert not dk.is_ignored(needed, patterns), needed


def test_tc22_parser_handles_continuations_and_comments():
    """TC-22: Dockerfile ayrıştırıcısı yorum ve '\\' devam satırlarını doğru işler."""
    text = "# yorum\nFROM a:1\nENV X=1 \\\n    Y=2\n\nCMD [\"x\"]\n"
    parsed = dk.parse_dockerfile(text)
    assert parsed == [("FROM", "a:1"), ("ENV", "X=1 Y=2"), ("CMD", '["x"]')]
    assert dk.env_vars(parsed) == {"X": "1", "Y": "2"}


def test_tc23_is_ignored_negative_cases():
    """TC-23: is_ignored boş desen listesinde ve eşleşmeyen yolda False döner."""
    assert not dk.is_ignored("app.py", [])
    assert not dk.is_ignored("src/config.py", [".git", "*.db"])
    assert dk.is_ignored("tests/test_x.py", ["tests"])
