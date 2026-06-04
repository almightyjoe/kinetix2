import json
import os
from pathlib import Path

MAX_HIGH_SCORES = 10
DEFAULT_INITIALS = "AAA"
FILE_NAME = "kinetix_highscores.json"
ENV_VAR = "KINETIX_HIGHSCORES_PATH"


def _is_writable_dir(path):
    try:
        path.mkdir(parents=True, exist_ok=True)
        test_file = path / ".kinetix_write_test"
        with open(test_file, "w", encoding="utf-8") as handle:
            handle.write("test")
        test_file.unlink(missing_ok=True)
        return True
    except Exception:
        return False


def get_high_score_path():
    override = os.environ.get(ENV_VAR, "").strip()
    if override:
        override_path = Path(override).expanduser()
        if override_path.suffix:
            parent = override_path.parent
            if _is_writable_dir(parent):
                return override_path
        elif _is_writable_dir(override_path):
            return override_path / FILE_NAME

    candidates = []

    try:
        script_dir = Path(__file__).resolve().parent
        candidates.append(script_dir)
    except Exception:
        pass

    try:
        candidates.append(Path.cwd())
    except Exception:
        pass

    home = Path.home()
    candidates.extend([
        home / "Documents",
        home / "My Documents",
        home / ".local" / "share" / "kinetix",
        home / ".kinetix",
        home,
    ])

    seen = set()
    for candidate in candidates:
        try:
            resolved = candidate.expanduser().resolve()
        except Exception:
            resolved = candidate
        key = str(resolved)
        if key in seen:
            continue
        seen.add(key)
        if _is_writable_dir(resolved):
            return resolved / FILE_NAME

    return Path(FILE_NAME)


HIGH_SCORE_PATH = get_high_score_path()


def sanitize_initials(value):
    cleaned = "".join(ch for ch in str(value).upper() if ch.isalnum())[:3]
    if not cleaned:
        cleaned = DEFAULT_INITIALS
    return cleaned.ljust(3, "_")


def default_scores():
    return [{"name": "---", "score": 0} for _ in range(MAX_HIGH_SCORES)]


def load_scores():
    path = HIGH_SCORE_PATH
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, list):
            raise ValueError("High score file did not contain a list")
        cleaned = []
        for entry in data:
            if not isinstance(entry, dict):
                continue
            name = sanitize_initials(entry.get("name", DEFAULT_INITIALS))
            try:
                score = max(0, int(entry.get("score", 0)))
            except Exception:
                score = 0
            cleaned.append({"name": name, "score": score})
        cleaned.sort(key=lambda item: item["score"], reverse=True)
        cleaned = cleaned[:MAX_HIGH_SCORES]
        while len(cleaned) < MAX_HIGH_SCORES:
            cleaned.append({"name": "---", "score": 0})
        return cleaned
    except Exception:
        scores = default_scores()
        save_scores(scores)
        return scores


def save_scores(scores):
    path = HIGH_SCORE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = []
    for entry in scores[:MAX_HIGH_SCORES]:
        cleaned.append({
            "name": sanitize_initials(entry.get("name", DEFAULT_INITIALS)),
            "score": max(0, int(entry.get("score", 0))),
        })
    while len(cleaned) < MAX_HIGH_SCORES:
        cleaned.append({"name": "---", "score": 0})
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(cleaned, handle, indent=2)


def qualifies(score, scores=None):
    if scores is None:
        scores = load_scores()
    try:
        score = int(score)
    except Exception:
        score = 0
    if len(scores) < MAX_HIGH_SCORES:
        return score > 0
    return score > scores[-1]["score"]


def insert_score(name, score, scores=None):
    if scores is None:
        scores = load_scores()
    updated = list(scores)
    updated.append({"name": sanitize_initials(name), "score": max(0, int(score))})
    updated.sort(key=lambda item: item["score"], reverse=True)
    updated = updated[:MAX_HIGH_SCORES]
    save_scores(updated)
    return updated
