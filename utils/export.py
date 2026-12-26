"""Ekspor hasil analisis ke JSON, Markdown, dan teks polos."""

from __future__ import annotations

import json
from datetime import datetime

from core.output_parser import TaskBreakdown

_PRIORITY_LABEL_ID = {"High": "Tinggi", "Medium": "Sedang", "Low": "Rendah"}


def _priority_label(priority: str) -> str:
    return _PRIORITY_LABEL_ID.get(priority, priority)


def breakdown_to_dict(
    breakdown: TaskBreakdown,
    source_input: str = "",
    include_raw: bool = True,
) -> dict:
    """Susun struktur JSON hasil analisis."""
    data: dict = {
        "app": "Task Lister",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_input": source_input,
        "task_title": breakdown.title,
        "task_summary": breakdown.summary,
        "estimated_total_minutes": breakdown.total_minutes,
        "deadline": breakdown.deadline,
        "deadline_source": breakdown.deadline_source,
        "priority": breakdown.priority,
        "priority_source": breakdown.priority_source,
        "encouragement": breakdown.encouragement,
        "subtasks": [
            {
                "index": subtask.index,
                "text": subtask.text,
                **({"description": subtask.description} if subtask.description else {}),
                "estimated_minutes": subtask.minutes,
                "completed": subtask.done,
            }
            for subtask in breakdown.subtasks
        ],
        "progress": {
            "completed": breakdown.completed_count,
            "total": breakdown.step_count,
            "percent": breakdown.progress_percent,
        },
        "model_output": {
            "format": breakdown.source,
            "warnings": breakdown.warnings,
        },
    }

    if breakdown.extra_fields:
        data["extra_fields"] = breakdown.extra_fields

    if include_raw:
        data["model_output"]["raw"] = breakdown.raw

    return data


def breakdown_to_json(
    breakdown: TaskBreakdown,
    source_input: str = "",
    include_raw: bool = True,
) -> str:
    """Serialisasi hasil analisis ke JSON rapi."""
    return json.dumps(
        breakdown_to_dict(breakdown, source_input, include_raw),
        ensure_ascii=False,
        indent=2,
    )


def breakdown_to_markdown(
    breakdown: TaskBreakdown,
    source_input: str = "",
) -> str:
    """Susun hasil analisis dalam format Markdown."""
    lines: list[str] = []

    lines.append(f"# {breakdown.title or 'Daftar Periksa Tugas'}")
    lines.append("")

    meta: list[str] = [f"**Estimasi total:** {breakdown.total_minutes} menit"]
    if breakdown.deadline:
        meta.append(f"**Deadline:** {breakdown.deadline}")
    if breakdown.priority:
        meta.append(f"**Prioritas:** {_priority_label(breakdown.priority)}")
    meta.append(f"**Langkah:** {breakdown.step_count}")
    lines.append(" · ".join(meta))
    lines.append("")

    if breakdown.summary:
        lines.append("## Ringkasan")
        lines.append("")
        lines.append(breakdown.summary)
        lines.append("")

    if breakdown.subtasks:
        lines.append("## Langkah")
        lines.append("")
        for subtask in breakdown.subtasks:
            mark = "x" if subtask.done else " "
            duration = f" ({subtask.minutes} mnt)" if subtask.minutes else ""
            lines.append(f"- [{mark}] {subtask.index}. {subtask.text}{duration}")
            if subtask.description:
                lines.append(f"  {subtask.description}")
        lines.append("")
        lines.append(
            f"**Progres:** {breakdown.completed_count} dari {breakdown.step_count} "
            f"langkah selesai ({breakdown.progress_percent}%)"
        )
        lines.append("")

    if breakdown.encouragement:
        lines.append(f"> {breakdown.encouragement}")
        lines.append("")

    if source_input:
        lines.append("---")
        lines.append("")
        lines.append(f"_Deskripsi asli:_ {source_input}")
        lines.append("")

    if breakdown.warnings:
        lines.append("## Catatan")
        lines.append("")
        for warning in breakdown.warnings:
            lines.append(f"- {warning}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def breakdown_to_text(
    breakdown: TaskBreakdown,
    source_input: str = "",
) -> str:
    """Susun hasil analisis dalam teks polos."""
    lines: list[str] = []

    lines.append(breakdown.title or "Daftar Periksa Tugas")
    lines.append("=" * (len(breakdown.title) if breakdown.title else 24))
    lines.append("")

    if breakdown.summary:
        lines.append(breakdown.summary)
        lines.append("")

    lines.append(f"Estimasi total: {breakdown.total_minutes} menit")
    if breakdown.deadline:
        lines.append(f"Deadline: {breakdown.deadline}")
    if breakdown.priority:
        lines.append(f"Prioritas: {_priority_label(breakdown.priority)}")
    lines.append("")

    if breakdown.subtasks:
        lines.append("Mulai dari sini:")
        for subtask in breakdown.subtasks:
            mark = "x" if subtask.done else " "
            duration = f" ({subtask.minutes} mnt)" if subtask.minutes else ""
            lines.append(f"[{mark}] {subtask.index}. {subtask.text}{duration}")
            if subtask.description:
                lines.append(f"    {subtask.description}")
        lines.append("")
        lines.append(
            f"Progres: {breakdown.completed_count} dari {breakdown.step_count} "
            f"langkah selesai ({breakdown.progress_percent}%)"
        )
        lines.append("")

    if breakdown.encouragement:
        lines.append(f"Catatan: {breakdown.encouragement}")
        lines.append("")

    if source_input:
        lines.append("-" * 40)
        lines.append(f"Deskripsi asli: {source_input}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def export_filename(prefix: str, extension: str) -> str:
    """Buat nama file unik berbasis waktu."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{prefix}-{stamp}.{extension}"
