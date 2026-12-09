"""Container başlatma komutunun yerel doğrulaması (Kart #17).

ÖNEMLİ: Bu testler Docker KULLANMAZ. Dockerfile'daki CMD ve HEALTHCHECK komutlarını,
Dockerfile'daki ortam değişkenleriyle yerel bir süreç olarak çalıştırır. Yani "uygulama
Dockerfile'ın komutuyla ayağa kalkıyor ve sağlık kontrolü çalışıyor" iddiasını kanıtlar;
"docker build/run başarılı" iddiasını KANITLAMAZ. Windows'ta (sh yok) atlanır.
"""
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

from tests import helpers_docker as dk

pytestmark = pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("sh") is None,
    reason="Bu test POSIX 'sh' gerektirir (Linux/macOS/CI).",
)
pytest.importorskip("streamlit")


def _free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _env(tmp_path, port):
    """Dockerfile ENV değerlerini, yolları geçici klasöre çevirerek hazırlar."""
    env = dict(os.environ)
    env.update(dk.env_vars(dk.load_instructions()))
    env["PORT"] = str(port)
    env["ARAC_DB_PATH"] = str(tmp_path / "data" / "arac_bakim.db")
    env["ARAC_LOG_DIR"] = str(tmp_path / "logs")
    # HEALTHCHECK 'python' çağırır; test ortamında 'python' yoksa yorumlayıcıya yönlendir.
    shim = tmp_path / "bin"
    shim.mkdir(exist_ok=True)
    link = shim / "python"
    if not link.exists():
        link.symlink_to(sys.executable)
    env["PATH"] = str(shim) + os.pathsep + env.get("PATH", "")
    return env


def _health(port, path="/_stcore/health"):
    url = f"http://127.0.0.1:{port}{path}"
    with urllib.request.urlopen(url, timeout=2) as resp:
        return resp.status, resp.read().decode()


def _wait_healthy(port, proc, log_path, timeout=60):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            break
        try:
            return _health(port)
        except (urllib.error.URLError, OSError):
            time.sleep(0.5)
    tail = log_path.read_text(encoding="utf-8", errors="replace")[-1500:]
    raise AssertionError(f"Sunucu sağlıklı hale gelmedi. Log:\n{tail}")


@pytest.fixture
def server(tmp_path):
    """Dockerfile'daki CMD ile uygulamayı başlatır; (port, env) döndürür."""
    port = _free_port()
    env = _env(tmp_path, port)
    cmd = dk.cmd_argv(dk.load_instructions())
    log_path = tmp_path / "server.log"
    with open(log_path, "wb") as log:
        proc = subprocess.Popen(cmd, cwd=dk.ROOT, env=env, stdout=log, stderr=log,
                                start_new_session=True)
    try:
        status = _wait_healthy(port, proc, log_path)
        yield {"port": port, "env": env, "status": status}
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)


def _run_healthcheck(env):
    command = dk.healthcheck_command(dk.load_instructions())
    return subprocess.run(["sh", "-c", command], env=env, capture_output=True, timeout=30)


def test_tc24_cmd_from_dockerfile_serves_health_endpoint(server):
    """TC-24: Dockerfile CMD'si ile uygulama $PORT'ta açılır, sağlık ucu 200/ok döner."""
    status, body = server["status"]
    assert status == 200
    assert body.strip() == "ok"


def test_tc25_healthcheck_command_passes_while_server_is_up(server):
    """TC-25: HEALTHCHECK komutu sunucu ayaktayken 0 ile çıkar."""
    result = _run_healthcheck(server["env"])
    assert result.returncode == 0, result.stderr.decode()


def test_tc26_healthcheck_path_really_is_the_health_endpoint(server):
    """TC-26: HEALTHCHECK'in çağırdığı yol gerçekten 'ok' döner.

    Streamlit bilinmeyen yollara da 200 (HTML) döndürür; bu yüzden çıkış kodu tek başına
    yetmez, gövdenin 'ok' olduğu da denetlenir.
    """
    path = dk.healthcheck_path(dk.load_instructions())
    status, body = _health(server["port"], path)
    assert (status, body.strip()) == (200, "ok")


def test_tc27_healthcheck_command_fails_when_nothing_listens(tmp_path):
    """TC-27: Hata yolu: dinleyen süreç yokken HEALTHCHECK 0'dan farklı çıkar."""
    env = _env(tmp_path, _free_port())
    result = _run_healthcheck(env)
    assert result.returncode != 0
