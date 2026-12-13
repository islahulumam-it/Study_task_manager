#!/usr/bin/env python3
"""Simple CLI for managing a personal study task list."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any


DEFAULT_DATA_FILE = Path(__file__).with_name("study_tasks.json")


class TaskError(Exception):
    """Raised when a task operation cannot be completed."""


@dataclass
class Task:
    id: int
    title: str
    subject: str
    due: str | None
    completed: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        try:
            task = cls(
                id=int(data["id"]),
                title=str(data["title"]),
                subject=str(data["subject"]),
                due=data.get("due"),
                completed=bool(data.get("completed", False)),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise TaskError("File data tugas tidak valid.") from error

        if task.id < 1 or not task.title.strip() or not task.subject.strip():
            raise TaskError("File data tugas tidak valid.")
        if task.due is not None:
            validate_due_date(task.due)
        return task


def validate_due_date(value: str) -> None:
    try:
        date.fromisoformat(value)
    except ValueError as error:
        raise TaskError("Tanggal harus menggunakan format YYYY-MM-DD.") from error


def load_tasks(path: Path) -> list[Task]:
    if not path.exists():
        return []

    try:
        raw_data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise TaskError("File data tugas bukan JSON yang valid.") from error
    except OSError as error:
        raise TaskError(f"Tidak dapat membaca file data: {error}") from error

    if not isinstance(raw_data, list):
        raise TaskError("Format file data tugas harus berupa daftar.")

    tasks = [Task.from_dict(item) for item in raw_data]
    ids = [task.id for task in tasks]
    if len(ids) != len(set(ids)):
        raise TaskError("File data tugas memiliki ID duplikat.")
    return tasks


def save_tasks(path: Path, tasks: list[Task]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
            json.dump([asdict(task) for task in tasks], temp_file, indent=2)
            temp_file.write("\n")
        os.replace(temp_name, path)
    except OSError as error:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise TaskError(f"Tidak dapat menyimpan file data: {error}") from error


def add_task(path: Path, title: str, subject: str, due: str | None) -> Task:
    tasks = load_tasks(path)
    if due is not None:
        validate_due_date(due)
    task = Task(
        id=max((item.id for item in tasks), default=0) + 1,
        title=title.strip(),
        subject=subject.strip(),
        due=due,
    )
    if not task.title or not task.subject:
        raise TaskError("Judul dan mata pelajaran wajib diisi.")
    tasks.append(task)
    save_tasks(path, tasks)
    return task


def complete_task(path: Path, task_id: int) -> Task:
    tasks = load_tasks(path)
    for task in tasks:
        if task.id == task_id:
            task.completed = True
            save_tasks(path, tasks)
            return task
    raise TaskError(f"Tugas dengan ID {task_id} tidak ditemukan.")


def delete_task(path: Path, task_id: int) -> Task:
    tasks = load_tasks(path)
    for index, task in enumerate(tasks):
        if task.id == task_id:
            tasks.pop(index)
            save_tasks(path, tasks)
            return task
    raise TaskError(f"Tugas dengan ID {task_id} tidak ditemukan.")


def print_tasks(tasks: list[Task]) -> None:
    if not tasks:
        print("Belum ada tugas belajar.")
        return

    print("ID | Status  | Mata Pelajaran | Tenggat | Tugas")
    print("-" * 72)
    for task in tasks:
        status = "Selesai" if task.completed else "Belum"
        due = task.due or "-"
        print(
            f"{task.id:<2} | {status:<7} | {task.subject:<14} | "
            f"{due:<10} | {task.title}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Kelola daftar tugas belajar menggunakan file JSON."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="Lokasi file JSON (default: study_tasks.json di folder program)",
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.required = False
    parser.set_defaults(command="list")

    add_parser = subparsers.add_parser("add", help="Tambahkan tugas")
    add_parser.add_argument("title", help="Judul tugas")
    add_parser.add_argument("subject", help="Mata pelajaran")
    add_parser.add_argument(
        "--due", help="Tanggal tenggat dalam format YYYY-MM-DD"
    )

    complete_parser = subparsers.add_parser(
        "complete", help="Tandai tugas sudah selesai"
    )
    complete_parser.add_argument("id", type=int, help="ID tugas")

    delete_parser = subparsers.add_parser("delete", help="Hapus tugas")
    delete_parser.add_argument("id", type=int, help="ID tugas")

    subparsers.add_parser("list", help="Tampilkan semua tugas")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "add":
            task = add_task(args.data, args.title, args.subject, args.due)
            print(f"Tugas #{task.id} ditambahkan.")
        elif args.command == "complete":
            task = complete_task(args.data, args.id)
            print(f"Tugas #{task.id} ditandai selesai.")
        elif args.command == "delete":
            task = delete_task(args.data, args.id)
            print(f"Tugas #{task.id} dihapus.")
        else:
            print_tasks(load_tasks(args.data))
    except TaskError as error:
        print(f"Error: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
