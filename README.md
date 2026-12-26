# Task Lister

Aplikasi Streamlit (frontend ringan) yang mengubah deskripsi tugas akademik
kompleks menjadi daftar periksa kecil yang terstruktur dan mudah dikerjakan.
Seluruh inferensi model **Qwen2.5-1.5B-Instruct + LoRA (merged)** dijalankan
secara remote di **Google Colab GPU** melalui FastAPI dan ngrok.

---

## 1. Fitur

| Fitur | Keterangan |
|---|---|
| Landing Dashboard | Hero editorial gelap dengan visual 3D neural brain dan ringkasan alur kerja |
| Breakdown Workspace | Halaman khusus input tugas natural-language dengan opsi deadline & prioritas |
| Checklist Interaktif | Klik di mana saja pada card subtask untuk mencentang/melepas centang |
| Progress Tracking | Persentase & progress bar dinamis dihitung langsung dari state checklist |
| My Tasks & History | Daftar tugas sesi nyata dengan filter status (`All` / `In progress` / `Completed`) |
| Status API | Indikator `Online` / `Offline` / `Error` / `Setup` di navbar + detail telemetri saat hover |
| Export | Unduh hasil dalam format JSON, Markdown, atau TXT |
| Raw Output | Keluaran mentah model/API tersedia untuk debugging |

---

## 2. Konfigurasi API Eksternal

Konfigurasi **wajib** diset sebelum menjalankan analisis (jangan pernah hardcode
URL atau API key di kode maupun commit `.streamlit/secrets.toml` ke GitHub):

### Opsi A — Streamlit Secrets (disarankan)

Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`:

```toml
API_URL = "https://YOUR-NGROK-URL.ngrok-free.app"
API_KEY = "YOUR_API_KEY"
```

File `.streamlit/secrets.toml` sudah tercantum di `.gitignore`.

### Opsi B — Environment Variables

```bash
export API_URL="https://YOUR-NGROK-URL.ngrok-free.app"
export API_KEY="YOUR_API_KEY"
```

### Kontrak Endpoint

- `GET /health` — pemeriksaan status server API
- `POST /generate` — inferensi pemecahan tugas
  - Header: `Content-Type: application/json`, `X-API-Key: <API_KEY>`
  - Body: `{"text": "Deskripsi tugas akademik..."}`
  - Response:
    ```json
    {
      "result": {
        "task_title": "...",
        "task_summary": "...",
        "deadline": "...",
        "priority": "high",
        "estimated_total_minutes": 120,
        "encouragement": "...",
        "subtasks": []
      },
      "raw_output": "...",
      "success": true
    }
    ```

---

## 3. Menjalankan Aplikasi

```bash
# 1. Aktifkan virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Pasang dependency ringan
pip install -r requirements.txt

# 3. Konfigurasi API_URL dan API_KEY (.streamlit/secrets.toml atau env var)

# 4. Jalankan aplikasi
streamlit run app.py
```

Aplikasi terbuka di <http://localhost:8501>.

> **Catatan:** tanpa mengaktifkan virtual environment, jalankan `./.venv/bin/streamlit run app.py`.

---

## 4. Struktur Project

```
task-lister-interface/
├── app.py                        # entry point + routing 4 halaman + session state
├── requirements.txt              # dependency ringan (streamlit, requests)
├── README.md
├── .gitignore
├── assets/
│   └── neural_brain.jpg          # visual hero 3D neural brain lokal
├── .streamlit/
│   ├── config.toml               # tema gelap dasar Streamlit
│   ├── secrets.toml.example      # template konfigurasi API (aman untuk Git)
│   └── secrets.toml              # rahasia lokal (di-ignore Git, buat manual)
│
├── components/
│   ├── topnav.py                 # navbar atas minimal-to-detailed hover + status API
│   ├── hero.py                   # hero section + kinetic marquee + how it works
│   ├── task_input.py             # workspace input tugas + opsi deadline/prioritas
│   ├── task_result.py            # kartu overview, AI recommendation, export, raw output
│   ├── task_checklist.py         # checklist subtask interaktif (full-card clickable)
│   ├── progress.py               # progress bar dinamis
│   └── views.py                  # halaman My Tasks & Task History
│
├── core/
│   ├── api_client.py             # klien HTTP FastAPI (/health, /generate)
│   └── output_parser.py          # parser dinamis hasil API (JSON & teks)
│
└── utils/
    ├── export.py                 # ekspor JSON / Markdown / TXT
    └── theme.py                  # design system CSS & animasi
```
