import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from study_task_manager import (
    TaskError,
    add_task,
    complete_task,
    delete_task,
    load_tasks,
    main,
)


class StudyTaskManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.data_file = Path(temporary_directory.name) / "tasks.json"

    def test_add_and_load_task(self) -> None:
        task = add_task(self.data_file, "Baca bab 3", "Biologi", "2026-12-20")

        loaded = load_tasks(self.data_file)

        self.assertEqual(task.id, 1)
        self.assertEqual(loaded[0].title, "Baca bab 3")
        self.assertEqual(loaded[0].subject, "Biologi")
        self.assertEqual(loaded[0].due, "2026-12-20")

    def test_complete_task(self) -> None:
        add_task(self.data_file, "Latihan soal", "Matematika", None)

        completed = complete_task(self.data_file, 1)

        self.assertTrue(completed.completed)
        self.assertTrue(load_tasks(self.data_file)[0].completed)

    def test_delete_task(self) -> None:
        add_task(self.data_file, "Rangkuman", "Sejarah", None)

        deleted = delete_task(self.data_file, 1)

        self.assertEqual(deleted.title, "Rangkuman")
        self.assertEqual(load_tasks(self.data_file), [])

    def test_invalid_due_date_is_rejected(self) -> None:
        with self.assertRaises(TaskError):
            add_task(self.data_file, "Tugas", "Fisika", "20-12-2026")

    def test_no_arguments_lists_tasks(self) -> None:
        output = StringIO()
        with (
            patch("study_task_manager.DEFAULT_DATA_FILE", self.data_file),
            redirect_stdout(output),
        ):
            exit_code = main([])

        self.assertEqual(exit_code, 0)
        self.assertIn("Belum ada tugas belajar.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
