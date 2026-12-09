"""Dockerfile ve .dockerignore okuma yardımcıları (Kart #17 testleri için)."""
import fnmatch
import json
import re
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCKERFILE = ROOT / "Dockerfile"
DOCKERIGNORE = ROOT / ".dockerignore"


def parse_dockerfile(text):
    """Dockerfile metnini (KOMUT, argüman) çiftleri listesine çevirir.

    Yorum satırlarını atlar, ``\\`` ile devam eden satırları tek komutta birleştirir.
    """
    instructions = []
    buffer = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not buffer and (not line or line.startswith("#")):
            continue
        if line.endswith("\\"):
            buffer += line[:-1].strip() + " "
            continue
        buffer += line
        keyword, _, args = buffer.partition(" ")
        instructions.append((keyword.upper(), args.strip()))
        buffer = ""
    return instructions


def load_instructions():
    """Depodaki Dockerfile'ı okuyup ayrıştırır."""
    return parse_dockerfile(DOCKERFILE.read_text(encoding="utf-8"))


def args_of(instructions, keyword):
    """Verilen komutun tüm argüman metinlerini sırayla döndürür."""
    return [args for key, args in instructions if key == keyword]


def index_of(instructions, keyword, contains=""):
    """İlk eşleşen komutun sırasını döndürür; yoksa -1."""
    for pos, (key, args) in enumerate(instructions):
        if key == keyword and contains in args:
            return pos
    return -1


def env_vars(instructions):
    """Tüm ENV komutlarındaki değişkenleri sözlük olarak döndürür."""
    result = {}
    for args in args_of(instructions, "ENV"):
        for token in shlex.split(args):
            name, _, value = token.partition("=")
            result[name] = value
    return result


def copy_sources(instructions):
    """COPY komutlarının kaynak yollarını döndürür (bayraklar ve hedef hariç)."""
    sources = []
    for args in args_of(instructions, "COPY"):
        parts = [p for p in shlex.split(args) if not p.startswith("--")]
        sources.extend(parts[:-1])
    return sources


def cmd_argv(instructions):
    """CMD komutunu (JSON dizisi biçiminde) liste olarak döndürür."""
    return json.loads(args_of(instructions, "CMD")[-1])


def healthcheck_command(instructions):
    """HEALTHCHECK komutundaki kabuk komutunu (CMD sonrası) döndürür."""
    args = args_of(instructions, "HEALTHCHECK")[-1]
    _, _, command = args.partition(" CMD ")
    return command.strip()


def healthcheck_path(instructions):
    """HEALTHCHECK komutunun çağırdığı URL yolunu döndürür (örn. ``/_stcore/health``)."""
    match = re.search(r"localhost:\{[^'}]*\}(/[^'\s]*)", healthcheck_command(instructions))
    return match.group(1) if match else ""


def dockerignore_patterns():
    """``.dockerignore`` içindeki geçerli desenleri döndürür."""
    lines = DOCKERIGNORE.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def is_ignored(path, patterns):
    """Yolun (veya üst klasörlerinin) bir desenle dışarıda bırakılıp bırakılmadığını söyler."""
    parts = Path(path).parts
    candidates = ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]
    return any(fnmatch.fnmatch(c, pat) for c in candidates for pat in patterns)
