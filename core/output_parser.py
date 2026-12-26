"""Parser keluaran model.

Model hasil fine-tuning (``Qwen2.5-1.5B-Instruct`` + LoRA merged) menghasilkan
daftar periksa berbahasa Indonesia dengan format tetap::

    Tujuan: <tujuan singkat>
    Estimasi total: <total> menit

    Mulai dari sini:
    1. <langkah> (~<durasi> mnt)
    2. <langkah> (~<durasi> mnt)

    Catatan: <satu kalimat motivasi yang singkat>.

Parser ini juga menerima keluaran JSON (dengan atau tanpa code fence) dan
mengormalkan nama field yang umum dipakai, sehingga tidak mengasumsikan satu
pun field selalu tersedia. Tidak ada data yang dikarang: field yang tidak
dihasilkan model dibiarkan kosong.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

# --------------------------------------------------------------------------------------
# Struktur data
# --------------------------------------------------------------------------------------


@dataclass
class Subtask:
    """Satu langkah kecil dari daftar periksa."""

    index: int
    text: str
    minutes: int = 0
    done: bool = False
    description: str = ""


@dataclass
class TaskBreakdown:
    """Hasil analisis model, lengkap dengan provenance tiap field."""

    title: str = ""
    summary: str = ""
    total_minutes: int = 0
    deadline: str = ""
    priority: str = ""
    encouragement: str = ""
    subtasks: list[Subtask] = field(default_factory=list)
    raw: str = ""
    source: str = "text"
    warnings: list[str] = field(default_factory=list)
    deadline_source: str = ""
    priority_source: str = ""
    extra_fields: dict = field(default_factory=dict)

    @property
    def completed_count(self) -> int:
        return sum(1 for subtask in self.subtasks if subtask.done)

    @property
    def step_count(self) -> int:
        return len(self.subtasks)

    @property
    def progress_percent(self) -> int:
        if not self.subtasks:
            return 0
        return round(self.completed_count / len(self.subtasks) * 100)

    @property
    def total_step_minutes(self) -> int:
        return sum(subtask.minutes for subtask in self.subtasks)


# --------------------------------------------------------------------------------------
# Pola regex
# --------------------------------------------------------------------------------------

_GOAL_RE = re.compile(r"^tujuan\s*[:\-]\s*(.+?)\s*$", re.IGNORECASE)
_TOTAL_RE = re.compile(r"^estimasi\s+total\s*[:\-]\s*(\d{1,4})", re.IGNORECASE)
_START_RE = re.compile(r"^mulai\s+dari\s+sini\s*[:\-]?\s*$", re.IGNORECASE)
_STEP_RE = re.compile(r"^\s*(\d{1,2})\s*[.)]\s*(.+?)\s*$")
_NOTE_RE = re.compile(r"^catatan\s*[:\-]\s*(.+?)\s*$", re.IGNORECASE)
_TITLE_DETAIL_RE = re.compile(r"^(?P<title>[^:]{1,80}?)\s*:\s+(?P<detail>.+)$")
_CONT_LABEL_RE = re.compile(
    r"^(?:catatan|note|detail|contoh|keterangan)\s*[:\-]\s*", re.IGNORECASE
)

#: Batas jumlah langkah yang ditampilkan (sama seperti batas di project aslinya).
MAX_STEPS = 12

_DURATION_TRAIL_RE = re.compile(
    r"\s*[~(]\s*(\d{1,3})\s*(?:mnt|menit|min)\s*\)?\s*$", re.IGNORECASE
)
_DURATION_ANY_RE = re.compile(
    r"[~(\[]*\s*(\d{1,3})\s*(?:mnt|menit|min)\s*[)\]]?", re.IGNORECASE
)
_FENCE_RE = re.compile(r"```(?:json|JSON)?\s*(.*?)\s*```", re.DOTALL)
_MD_PREFIX_RE = re.compile(r"^(?:\*\*|__|```|#{1,6}\s*|>\s?|[-•*]\s+)+")
_BULLET_LINE_RE = re.compile(r"^\s*[-•*]\s+(.+?)\s*$")

# --------------------------------------------------------------------------------------
# Alias nama field (untuk mode JSON)
# --------------------------------------------------------------------------------------

_TITLE_KEYS = ("title", "task_title", "name", "tujuan", "goal", "objective", "task_name")
_SUMMARY_KEYS = ("summary", "task_summary", "description", "ringkasan", "deskripsi", "overview")
_DEADLINE_KEYS = ("deadline", "due_date", "due", "tenggat", "batas_waktu", "deadline_text")
_PRIORITY_KEYS = ("priority", "prioritas", "urgency", "urgensi", "level")
_TOTAL_KEYS = (
    "estimated_total_minutes",
    "total_minutes",
    "estimated_minutes",
    "estimasi_total",
    "total_time",
    "duration_minutes",
    "minutes",
)
_ENCOURAGEMENT_KEYS = (
    "encouragement",
    "motivation",
    "note",
    "catatan",
    "message",
    "pesan",
    "tip",
)
_SUBTASK_KEYS = (
    "subtasks",
    "sub_tasks",
    "steps",
    "langkah",
    "checklist",
    "items",
    "todos",
)
_SUBTASK_TEXT_KEYS = (
    "title",
    "text",
    "name",
    "step",
    "action",
    "task",
    "isi",
    "langkah",
    "description",
)
_SUBTASK_DESC_KEYS = (
    "description",
    "detail",
    "details",
    "notes",
    "note",
    "keterangan",
    "catatan",
)
_SUBTASK_MINUTE_KEYS = (
    "minutes",
    "duration",
    "estimated_minutes",
    "durasi",
    "estimate",
    "time",
)
_KNOWN_RESULT_KEYS = frozenset(
    _TITLE_KEYS
    + _SUMMARY_KEYS
    + _DEADLINE_KEYS
    + _PRIORITY_KEYS
    + _TOTAL_KEYS
    + _ENCOURAGEMENT_KEYS
    + _SUBTASK_KEYS
    + ("raw_output", "success")
)

_PRIORITY_ALIASES = {
    "high": "High",
    "tinggi": "High",
    "urgent": "High",
    "mendesak": "High",
    "critical": "High",
    "p1": "High",
    "1": "High",
    "medium": "Medium",
    "sedang": "Medium",
    "moderate": "Medium",
    "middle": "Medium",
    "normal": "Medium",
    "p2": "Medium",
    "2": "Medium",
    "low": "Low",
    "rendah": "Low",
    "minor": "Low",
    "p3": "Low",
    "3": "Low",
}


def normalize_priority(value: str | None) -> str:
    """Normalisasi prioritas ke ``High`` / ``Medium`` / ``Low`` (atau kosong)."""
    if not value:
        return ""
    key = str(value).strip().lower()
    if key in _PRIORITY_ALIASES:
        return _PRIORITY_ALIASES[key]
    for alias, label in _PRIORITY_ALIASES.items():
        if alias in key:
            return label
    return ""


# --------------------------------------------------------------------------------------
# Helper
# --------------------------------------------------------------------------------------


def _strip_md(text: str) -> str:
    return text.replace("**", "").replace("`", "").strip()


def _clean_line(line: str) -> str:
    """Buang dekorasi markdown di awal baris sebelum pencocokan pola."""
    return _strip_md(_MD_PREFIX_RE.sub("", line.strip()))


def _split_duration(body: str) -> tuple[str, int]:
    """Pisahkan durasi di akhir baris langkah dari teks langkahnya."""
    match = _DURATION_TRAIL_RE.search(body)
    if match:
        return _DURATION_TRAIL_RE.sub("", body).strip(" ()[]~,"), int(match.group(1))

    match = _DURATION_ANY_RE.search(body)
    if match:
        return _DURATION_ANY_RE.sub("", body).strip(" ()[]~,"), int(match.group(1))

    return body.strip(), 0


def _split_title_detail(text: str) -> tuple[str, str]:
    """Pisahkan ``<judul>: <detail>`` jika judul singkat dan detail jelas."""
    match = _TITLE_DETAIL_RE.match(text)
    if not match:
        return text, ""
    title = match.group("title").strip(" -–—")
    detail = match.group("detail").strip()
    if title and detail and len(title) <= 60:
        return title, detail
    return text, ""


def _clean_step(body: str) -> tuple[str, str, int]:
    """Bersihkan satu baris langkah menjadi (judul, deskripsi, durasi)."""
    text, minutes = _split_duration(_strip_md(body))
    text = text.strip().rstrip(":").strip()
    title, detail = _split_title_detail(text)
    return title, detail, minutes


def _first_value(data: dict, keys: tuple[str, ...]):
    for key in keys:
        if key in data and data[key] not in (None, "", [], {}):
            return data[key]
    return None


def _first_str(data: dict, keys: tuple[str, ...]) -> str:
    value = _first_value(data, keys)
    if value is None:
        return ""
    if isinstance(value, (str, int, float)):
        return _strip_md(str(value))
    return ""


def _first_int(data: dict, keys: tuple[str, ...]) -> int:
    value = _first_value(data, keys)
    if value is None:
        return 0
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    match = re.search(r"\d{1,4}", str(value))
    return int(match.group(0)) if match else 0


# --------------------------------------------------------------------------------------
# Ekstraksi JSON
# --------------------------------------------------------------------------------------


def _extract_json(raw: str) -> tuple[dict | None, str]:
    """Coba ambil objek JSON dari keluaran model."""
    text = raw.strip()

    fence = _FENCE_RE.search(text)
    if fence:
        try:
            parsed = json.loads(fence.group(1).strip())
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, dict):
            return parsed, "json-code-fence"

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, dict):
        return parsed, "json"

    start = text.find("{")
    if start != -1:
        try:
            parsed, _ = json.JSONDecoder().raw_decode(text[start:])
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, dict):
            return parsed, "json-embedded"

    return None, ""


# --------------------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------------------


def _normalize_key(text: str) -> str:
    """Kunci pembanding untuk mendeteksi langkah duplikat."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _from_text(raw: str) -> TaskBreakdown:
    """Baca format daftar periksa berbahasa Indonesia."""
    breakdown = TaskBreakdown(raw=raw, source="text")

    goal = ""
    note = ""
    declared_total = 0
    subtasks: list[Subtask] = []
    seen: set[str] = set()
    in_steps = False
    pending_duplicate = False

    for raw_line in raw.splitlines():
        indented = bool(raw_line[:1].isspace())
        bullet_match = _BULLET_LINE_RE.match(raw_line)
        stripped = _clean_line(raw_line)
        if not stripped:
            continue

        step_match = _STEP_RE.match(stripped)

        if (indented or bullet_match) and not step_match:
            # Baris berindentasi atau sub-bullet adalah kelanjutan/deskripsi langkah sebelumnya.
            if pending_duplicate:
                continue
            if subtasks:
                extra, extra_detail, extra_minutes = _clean_step(_CONT_LABEL_RE.sub("", stripped))
                extra_text = f"{extra}: {extra_detail}" if extra_detail else extra
                if extra_text:
                    previous = subtasks[-1]
                    previous.description = (
                        f"{previous.description} · {extra_text}".strip(" ·")
                        if previous.description
                        else extra_text
                    )
                    previous.minutes = previous.minutes or extra_minutes
            continue

        if _GOAL_RE.match(stripped):
            if not goal:
                goal = _strip_md(_GOAL_RE.match(stripped).group(1))
            continue

        if _TOTAL_RE.match(stripped):
            declared_total = int(_TOTAL_RE.match(stripped).group(1))
            continue

        if _NOTE_RE.match(stripped):
            note = _strip_md(_NOTE_RE.match(stripped).group(1))
            continue

        if _START_RE.match(stripped):
            in_steps = True
            continue

        if step_match:
            # Model kadang menulis langkah bernomor tanpa baris "Mulai dari sini:".
            text, desc, minutes = _clean_step(step_match.group(2))
            if not text:
                continue
            key = _normalize_key(f"{text} {desc}".strip())
            if key in seen:
                pending_duplicate = True
                continue
            seen.add(key)
            pending_duplicate = False
            subtasks.append(
                Subtask(
                    index=len(subtasks) + 1,
                    text=text,
                    minutes=minutes,
                    description=desc,
                )
            )
            continue

        if in_steps and not subtasks:
            text, desc, minutes = _clean_step(stripped)
            if text:
                subtasks.append(Subtask(index=1, text=text, minutes=minutes, description=desc))

    if len(subtasks) > MAX_STEPS:
        subtasks = subtasks[:MAX_STEPS]
        breakdown.warnings.append(
            f"Langkah dipotong menjadi {MAX_STEPS} langkah pertama agar tetap ringkas."
        )

    breakdown.title = goal
    breakdown.encouragement = note
    breakdown.subtasks = subtasks
    breakdown.total_minutes = declared_total or breakdown.total_step_minutes

    return breakdown


def _from_json(data: dict, raw: str) -> TaskBreakdown:
    """Baca keluaran JSON dan normalisasi nama fieldnya."""
    breakdown = TaskBreakdown(raw=raw, source="json")

    breakdown.title = _first_str(data, _TITLE_KEYS)
    breakdown.summary = _first_str(data, _SUMMARY_KEYS)
    breakdown.deadline = _first_str(data, _DEADLINE_KEYS)
    breakdown.priority = normalize_priority(_first_str(data, _PRIORITY_KEYS))
    breakdown.encouragement = _first_str(data, _ENCOURAGEMENT_KEYS)
    breakdown.total_minutes = _first_int(data, _TOTAL_KEYS)

    if breakdown.deadline:
        breakdown.deadline_source = "model"
    if breakdown.priority:
        breakdown.priority_source = "model"

    items = _first_value(data, _SUBTASK_KEYS)
    if isinstance(items, list):
        for item in items:
            done = False
            description = ""
            if isinstance(item, str):
                text, minutes = _strip_md(item), 0
            elif isinstance(item, dict):
                text = _first_str(item, _SUBTASK_TEXT_KEYS)
                minutes = _first_int(item, _SUBTASK_MINUTE_KEYS)
                desc_candidate = _first_str(item, _SUBTASK_DESC_KEYS)
                if desc_candidate and desc_candidate.strip().lower() != text.strip().lower():
                    description = desc_candidate
                raw_done = item.get("done", item.get("completed", False))
                done = bool(raw_done) if isinstance(raw_done, bool) else False
            else:
                continue
            if text:
                breakdown.subtasks.append(
                    Subtask(
                        index=len(breakdown.subtasks) + 1,
                        text=text,
                        minutes=minutes,
                        done=done,
                        description=description,
                    )
                )

    for key, value in data.items():
        if key not in _KNOWN_RESULT_KEYS and value not in (None, "", [], {}):
            breakdown.extra_fields[key] = value

    if not breakdown.total_minutes:
        breakdown.total_minutes = breakdown.total_step_minutes

    return breakdown


def parse_model_output(raw: str) -> TaskBreakdown:
    """Ubah keluaran mentah model menjadi :class:`TaskBreakdown`.

    Aman terhadap code fence, JSON tak valid, whitespace berlebih, dan field
    opsional yang tidak ada. Tidak pernah membuat data palsu: kalau parsing
    gagal, field yang tidak terbaca dikosongkan dan alasannya dicatat di
    ``warnings``.
    """
    raw = (raw or "").strip()
    if not raw:
        return TaskBreakdown(
            source="empty",
            warnings=["Model tidak menghasilkan keluaran apa pun."],
        )

    payload, kind = _extract_json(raw)
    if payload is not None:
        breakdown = _from_json(payload, raw)
        if not breakdown.subtasks:
            breakdown.warnings.append(
                "Keluaran JSON model tidak memuat daftar langkah yang bisa dibaca."
            )
        return breakdown

    breakdown = _from_text(raw)

    looks_like_json = raw.lstrip().startswith(("{", "["))
    if looks_like_json:
        breakdown.warnings.append(
            "Keluaran model tidak valid JSON, isinya diparse sebagai teks biasa."
        )
    if not breakdown.subtasks:
        breakdown.warnings.append(
            "Tidak ada langkah bernomor yang bisa dibaca dari keluaran model."
        )
    if not breakdown.title:
        breakdown.warnings.append("Judul/tujuan tidak terbaca dari keluaran model.")

    return breakdown


def parse_api_result(result: object, raw_output: str = "") -> TaskBreakdown:
    """Ubah respons terstruktur dari API ``/generate`` menjadi :class:`TaskBreakdown`.

    Menangani skema JSON yang dinamis: field opsional maupun field tambahan
    tetap disimpan tanpa mengarang nilai yang tidak diberikan server.
    Jika ``result`` tidak memuat ``subtasks``, parser mencoba membaca langkah
    dari ``raw_output`` (apabila tersedia) sebagai fallback murni dari keluaran model.
    """
    raw_text = (raw_output or "").strip()

    if isinstance(result, dict):
        display_raw = raw_text or json.dumps(result, ensure_ascii=False, indent=2)
        breakdown = _from_json(result, display_raw)
        breakdown.source = "api-json"

        # Jika server tidak mengirim subtasks di objek result, coba baca dari raw_output asli model.
        if not breakdown.subtasks and raw_text:
            fallback = parse_model_output(raw_text)
            if fallback.subtasks:
                breakdown.subtasks = fallback.subtasks
                breakdown.source = "api-hybrid"
            if not breakdown.title and fallback.title:
                breakdown.title = fallback.title
            if not breakdown.encouragement and fallback.encouragement:
                breakdown.encouragement = fallback.encouragement
            if not breakdown.total_minutes and fallback.total_minutes:
                breakdown.total_minutes = fallback.total_minutes

        if not breakdown.title:
            breakdown.warnings.append("Field judul (`task_title`) tidak tersedia dari respons model.")
        if not breakdown.subtasks:
            breakdown.warnings.append(
                "Respons model belum memuat daftar langkah (`subtasks`). "
                "Buka 'Keluaran mentah model' untuk memeriksa detailnya."
            )
        return breakdown

    if isinstance(result, str) and result.strip():
        breakdown = parse_model_output(result)
        if raw_text:
            breakdown.raw = raw_text
        return breakdown

    if raw_text:
        return parse_model_output(raw_text)

    return TaskBreakdown(
        source="empty",
        warnings=["API tidak mengembalikan field `result` maupun `raw_output` yang dapat dibaca."],
    )


def apply_context(
    breakdown: TaskBreakdown,
    deadline: str = "",
    priority: str = "",
) -> TaskBreakdown:
    """Isi deadline dan prioritas dari konteks pengguna bila model tidak menyediakannya."""
    if deadline and not breakdown.deadline:
        breakdown.deadline = deadline
        breakdown.deadline_source = "context"
    if priority and not breakdown.priority:
        breakdown.priority = priority
        breakdown.priority_source = "context"
    return breakdown
