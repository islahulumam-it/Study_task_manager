# Study Task Manager

Aplikasi CLI Python sederhana untuk menyimpan daftar tugas belajar ke file JSON.

## Menjalankan

Python 3.10 atau lebih baru diperlukan.

```powershell
python study_task_manager.py
python study_task_manager.py list
python study_task_manager.py add "Baca bab 3" "Biologi" --due 2026-12-20
python study_task_manager.py complete 1
python study_task_manager.py delete 1
```

Menjalankan tanpa perintah akan menampilkan daftar tugas.

Data disimpan ke `study_tasks.json` di folder program. Gunakan opsi `--data`
untuk memilih file lain; letakkan opsi tersebut sebelum perintah, misalnya:

```powershell
python study_task_manager.py --data tugas-saya.json list
```

## Pengujian

```powershell
python -m unittest -v
```
