# Pemasangan

[Kembali ke fskill](../README.id.md) · [English](installation.md)

<a href="#agent-yang-didukung"><img src="https://img.shields.io/badge/agent-79%20target%20pasang-e9ebe0?style=flat-square&labelColor=171b19" alt="79 target pemasangan agent"></a>

### Kebutuhan

- Agent AI yang mendukung format terbuka Agent Skills (`SKILL.md`). Lihat [Agent yang didukung](#agent-yang-didukung).
- Python 3.10 atau lebih baru, dengan `openpyxl` untuk file Excel: `pip install openpyxl`.
- Git, atau ZIP dari rilis terbaru.

### Pasang

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
python tools/install.py <agent>
```

Pemasang hanya menyalin bagian skill ke folder yang dibaca agent Anda, dan hanya mengganti folder yang dipasangnya sendiri.

| Opsi | Fungsi |
|---|---|
| `--list` | Menampilkan semua agent yang didukung dan lokasi pemasangannya |
| `--project <folder>` | Memasang untuk satu proyek, bukan untuk pengguna |
| `--path <folder>` | Memasang ke folder tertentu |
| `--safety <folder>` | Sekaligus menulis pengaturan pengaman Claude Code di folder itu |
| `--dry-run` | Menampilkan lokasi pemasangan tanpa mengubah apa pun |
| `--check` | Menampilkan semua pemasangan fskill beserta versinya, dibandingkan dengan rilis terbaru |
| `update` | `git pull`, lalu memperbarui semua pemasangan yang dibuat pemasang (`--no-pull` melewati pull) |
| `--update-hook` | Khusus Claude Code: menambahkan pengecekan saat sesi dimulai yang menampilkan satu baris jika ada rilis baru (`~/.claude/settings.json`; cadangan dibuat dulu) |

fskill juga bisa dipasang dengan skills CLI terbuka, yang membutuhkan Node.js. Yang disalin hanya folder skill-nya, `skills/fskill/`:

```bash
npx skills add redsandr/fskill -a <agent> -g
```

### Panduan per platform

<details open>
<summary><b>Claude Code</b></summary>

<br>

```bash
python tools/install.py claude-code
python tools/install.py claude-code --safety <folder tempat Anda bekerja>
```

Dipasang di `~/.claude/skills/fskill`. Perintah kedua menambahkan [pengaturan pengaman](#pengaturan-pengaman) di folder kerja Anda. Buka Claude Code di sana, lalu ajukan pertanyaan finance atau ketik `/fskill`.

Di Windows, Claude Code menjalankan perintah lewat Git Bash; pasang [Git for Windows](https://git-scm.com/download/win) kalau perintah gagal, dan pakai `py` kalau `python` tidak dikenali.

</details>

<details>
<summary><b>Aplikasi Claude (web dan desktop)</b></summary>

<br>

```bash
python tools/install.py claude-apps
```

Membuat `dist/fskill-<versi>.zip`. Di Claude, buka Settings, Capabilities, Skills, lalu unggah. Fitur menjalankan kode harus aktif agar cek bisa berjalan.

</details>

<details>
<summary><b>ChatGPT</b></summary>

<br>

```bash
python tools/install.py chatgpt
```

Membuat `dist/fskill-<versi>.zip`. Di ChatGPT, buka Skills, pilih Create, lalu Upload from your computer. Rujukan: [Skills in ChatGPT](https://help.openai.com/articles/20001066).

</details>

<details>
<summary><b>Codex</b></summary>

<br>

```bash
python tools/install.py codex
```

Dipasang di `~/.agents/skills/fskill`; dengan `--project`, di `<repo>/.agents/skills/fskill`. Jalankan ulang Codex setelah memasang. Rujukan: [Codex Agent Skills](https://developers.openai.com/codex/skills).

</details>

<details>
<summary><b>Cursor</b></summary>

<br>

```bash
python tools/install.py cursor
```

Dipasang di `~/.cursor/skills/fskill`; dengan `--project`, di `<proyek>/.agents/skills/fskill`. Rujukan: [Cursor Agent Skills](https://cursor.com/docs/skills).

</details>

<details>
<summary><b>GitHub Copilot</b></summary>

<br>

```bash
python tools/install.py github-copilot
```

Dipasang di `~/.copilot/skills/fskill`, dibaca oleh Copilot CLI dan Copilot coding agent. Copilot juga membaca `~/.claude/skills/`. Rujukan: [About Agent Skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills).

</details>

<details>
<summary><b>Gemini CLI</b></summary>

<br>

```bash
python tools/install.py gemini-cli
```

Dipasang di `~/.gemini/skills/fskill`. Pastikan dengan `gemini skills list`. Rujukan: [Gemini CLI Agent Skills](https://geminicli.com/docs/cli/skills/).

</details>

<details>
<summary><b>Antigravity</b></summary>

<br>

```bash
python tools/install.py antigravity
```

Dipasang di `~/.gemini/config/skills/fskill`; dengan `--project`, di `<workspace>/.agents/skills/fskill`. Pakai `antigravity-cli` untuk versi baris perintah. Rujukan: [Antigravity agent skills](https://antigravity.google/docs/skills).

</details>

<details>
<summary><b>OpenCode</b></summary>

<br>

```bash
python tools/install.py opencode
```

Dipasang di `~/.config/opencode/skills/fskill`; dengan `--project`, di `<proyek>/.agents/skills/fskill`.

</details>

<details>
<summary><b>Pi</b></summary>

<br>

```bash
python tools/install.py pi
```

Dipasang di `~/.agents/skills/fskill`; dengan `--project`, di `<proyek>/.agents/skills/fskill`.

</details>

<details>
<summary><b>Hermes Agent</b></summary>

<br>

```bash
python tools/install.py hermes-agent
```

Dipasang di `~/.hermes/skills/fskill`; dengan `--project`, di `<proyek>/.hermes/skills/fskill`. Jalankan ulang sesi yang sedang aktif setelahnya.

</details>

<details>
<summary><b>Goose</b></summary>

<br>

```bash
python tools/install.py goose
```

Dipasang di `~/.config/goose/skills/fskill`; dengan `--project`, di `<proyek>/.goose/skills/fskill`.

</details>

<details>
<summary><b>Windsurf</b></summary>

<br>

```bash
python tools/install.py windsurf
```

Dipasang di `~/.codeium/windsurf/skills/fskill`; dengan `--project`, di `<proyek>/.windsurf/skills/fskill`.

</details>

<details>
<summary><b>Kiro CLI</b></summary>

<br>

```bash
python tools/install.py kiro-cli
```

Dipasang di `~/.kiro/skills/fskill`. Untuk agent Kiro kustom, tambahkan `"skill://.kiro/skills/**/SKILL.md"` ke `resources` di `.kiro/agents/<agent>.json`.

</details>

<details>
<summary><b>Droid (Factory)</b></summary>

<br>

```bash
python tools/install.py droid
```

Dipasang di `~/.factory/skills/fskill`; dengan `--project`, di `<proyek>/.agents/skills/fskill`.

</details>

<details>
<summary><b>Amp, Cline, Kilo Code, Roo Code, Qwen Code, Warp, Zed dan lainnya</b></summary>

<br>

```bash
python tools/install.py amp
python tools/install.py cline
python tools/install.py kilo
python tools/install.py roo
python tools/install.py qwen-code
```

Setiap agent di tabel berikut dipasang dengan cara yang sama memakai id-nya. Untuk agent yang tidak ada di daftar, cari folder skill-nya di dokumentasi agent tersebut dan pakai `--path <folder skill>/fskill`.

</details>

### Agent yang didukung

Pemasang mengenali 79 ID agent beserta folder skillnya. Ini jumlah target pemasangan; alur kerja lengkapnya belum diuji pada semua aplikasi tersebut.

<details>
<summary><b>Semua 79 agent dan foldernya</b></summary>

<br>

<!-- AGENTS_TABLE:start -->
| Agent | Id | Folder pengguna | Folder proyek |
|---|---|---|---|
| AdaL | `adal` | `~/.adal/skills/fskill` | `.adal/skills/fskill` |
| AiderDesk | `aider-desk` | `~/.aider-desk/skills/fskill` | `.aider-desk/skills/fskill` |
| Amp | `amp` | `~/.config/agents/skills/fskill` | `.agents/skills/fskill` |
| Antigravity | `antigravity` | `~/.gemini/config/skills/fskill` | `.agents/skills/fskill` |
| Antigravity CLI | `antigravity-cli` | `~/.gemini/config/skills/fskill` | `.agents/skills/fskill` |
| AstrBot | `astrbot` | `~/.astrbot/data/skills/fskill` | `data/skills/fskill` |
| Augment | `augment` | `~/.augment/skills/fskill` | `.augment/skills/fskill` |
| Autohand Code CLI | `autohand-code` | `~/.autohand/skills/fskill` | `.autohand/skills/fskill` |
| Claude Code | `claude-code` | `~/.claude/skills/fskill` | `.claude/skills/fskill` |
| Cline | `cline` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Code Studio | `codestudio` | `~/.codestudio/skills/fskill` | `.codestudio/skills/fskill` |
| CodeArts Agent | `codearts-agent` | `~/.codeartsdoer/skills/fskill` | `.codeartsdoer/skills/fskill` |
| CodeBuddy | `codebuddy` | `~/.codebuddy/skills/fskill` | `.codebuddy/skills/fskill` |
| Codemaker | `codemaker` | `~/.codemaker/skills/fskill` | `.codemaker/skills/fskill` |
| Codex | `codex` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Command Code | `command-code` | `~/.commandcode/skills/fskill` | `.commandcode/skills/fskill` |
| Continue | `continue` | `~/.continue/skills/fskill` | `.continue/skills/fskill` |
| Cortex Code | `cortex` | `~/.snowflake/cortex/skills/fskill` | `.cortex/skills/fskill` |
| Crush | `crush` | `~/.config/crush/skills/fskill` | `.crush/skills/fskill` |
| Cursor | `cursor` | `~/.cursor/skills/fskill` | `.agents/skills/fskill` |
| Deep Agents | `deepagents` | `~/.deepagents/agent/skills/fskill` | `.agents/skills/fskill` |
| Devin for Terminal | `devin` | `~/.config/devin/skills/fskill` | `.devin/skills/fskill` |
| Dexto | `dexto` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Droid (Factory) | `droid` | `~/.factory/skills/fskill` | `.agents/skills/fskill` |
| Eve | `eve` | hanya proyek | `agent/skills/fskill` |
| Firebender | `firebender` | `~/.firebender/skills/fskill` | `.agents/skills/fskill` |
| ForgeCode | `forgecode` | `~/.forge/skills/fskill` | `.forge/skills/fskill` |
| fx | `fx` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Gemini CLI | `gemini-cli` | `~/.gemini/skills/fskill` | `.agents/skills/fskill` |
| GitHub Copilot | `github-copilot` | `~/.copilot/skills/fskill` | `.agents/skills/fskill` |
| Goose | `goose` | `~/.config/goose/skills/fskill` | `.goose/skills/fskill` |
| Grok Build | `grok` | `~/.grok/skills/fskill` | `.grok/skills/fskill` |
| Hermes Agent | `hermes-agent` | `~/.hermes/skills/fskill` | `.hermes/skills/fskill` |
| IBM Bob | `bob` | `~/.bob/skills/fskill` | `.bob/skills/fskill` |
| iFlow CLI | `iflow-cli` | `~/.iflow/skills/fskill` | `.iflow/skills/fskill` |
| inference.sh | `inference-sh` | `~/.inferencesh/skills/fskill` | `.inferencesh/skills/fskill` |
| Jazz | `jazz` | `~/.jazz/skills/fskill` | `.jazz/skills/fskill` |
| Junie | `junie` | `~/.junie/skills/fskill` | `.junie/skills/fskill` |
| Kilo Code | `kilo` | `~/.kilo/skills/fskill` | `.agents/skills/fskill` |
| Kimchi | `kimchi` | `~/.config/kimchi/harness/skills/fskill` | `.kimchi/skills/fskill` |
| Kimi Code CLI | `kimi-code-cli` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Kiro CLI | `kiro-cli` | `~/.kiro/skills/fskill` | `.kiro/skills/fskill` |
| Kode | `kode` | `~/.kode/skills/fskill` | `.kode/skills/fskill` |
| Lingma | `lingma` | `~/.lingma/skills/fskill` | `.lingma/skills/fskill` |
| Loaf | `loaf` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| MCPJam | `mcpjam` | `~/.mcpjam/skills/fskill` | `.mcpjam/skills/fskill` |
| MiniMax Code | `minimax-code` | `~/.minimax/skills/fskill` | `.minimax/skills/fskill` |
| Mistral Vibe | `mistral-vibe` | `~/.vibe/skills/fskill` | `.vibe/skills/fskill` |
| Moxby | `moxby` | `~/.moxby/skills/fskill` | `.moxby/skills/fskill` |
| Mux | `mux` | `~/.mux/skills/fskill` | `.mux/skills/fskill` |
| Neovate | `neovate` | `~/.neovate/skills/fskill` | `.neovate/skills/fskill` |
| Ona | `ona` | `~/.ona/skills/fskill` | `.ona/skills/fskill` |
| OpenClaw | `openclaw` | `~/.openclaw/skills/fskill` | `skills/fskill` |
| OpenCode | `opencode` | `~/.config/opencode/skills/fskill` | `.agents/skills/fskill` |
| OpenHands | `openhands` | `~/.openhands/skills/fskill` | `.openhands/skills/fskill` |
| Pi | `pi` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Pochi | `pochi` | `~/.pochi/skills/fskill` | `.pochi/skills/fskill` |
| Posit Assistant | `posit-assistant` | `~/.posit/assistant/skills/fskill` | `.posit/assistant/skills/fskill` |
| PromptScript | `promptscript` | hanya proyek | `.agents/skills/fskill` |
| Qoder | `qoder` | `~/.qoder/skills/fskill` | `.qoder/skills/fskill` |
| Qoder CN | `qoder-cn` | `~/.qoder-cn/skills/fskill` | `.qoder/skills/fskill` |
| Qwen Code | `qwen-code` | `~/.qwen/skills/fskill` | `.qwen/skills/fskill` |
| Reasonix | `reasonix` | `~/.reasonix/skills/fskill` | `.reasonix/skills/fskill` |
| Replit | `replit` | `~/.config/agents/skills/fskill` | `.agents/skills/fskill` |
| Roo Code | `roo` | `~/.roo/skills/fskill` | `.roo/skills/fskill` |
| Rovo Dev | `rovodev` | `~/.rovodev/skills/fskill` | `.rovodev/skills/fskill` |
| Sarvam Code | `sarvam-code` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Tabnine CLI | `tabnine-cli` | `~/.tabnine/agent/skills/fskill` | `.tabnine/agent/skills/fskill` |
| Terramind | `terramind` | `~/.terramind/skills/fskill` | `.terramind/skills/fskill` |
| Tinycloud | `tinycloud` | `~/.tinycloud/skills/fskill` | `.tinycloud/skills/fskill` |
| Trae | `trae` | `~/.trae/skills/fskill` | `.trae/skills/fskill` |
| Trae CN | `trae-cn` | `~/.trae-cn/skills/fskill` | `.trae/skills/fskill` |
| Universal (.agents) | `universal` | `~/.config/agents/skills/fskill` | `.agents/skills/fskill` |
| Warp | `warp` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Windsurf | `windsurf` | `~/.codeium/windsurf/skills/fskill` | `.windsurf/skills/fskill` |
| ZCode | `zcode` | `~/.zcode/skills/fskill` | `.zcode/skills/fskill` |
| Zed | `zed` | `~/.agents/skills/fskill` | `.agents/skills/fskill` |
| Zencoder | `zencoder` | `~/.zencoder/skills/fskill` | `.zencoder/skills/fskill` |
| Zenflow | `zenflow` | `~/.zencoder/skills/fskill` | `.zencoder/skills/fskill` |
<!-- AGENTS_TABLE:end -->

Ditambah `claude-apps` dan `chatgpt`, yang membuat zip untuk diunggah. Nama pendek juga bisa: `copilot`, `hermes`, `kiro`, `qwen`, `factory`, `kimi`.

</details>

### Pengaturan pengaman

Untuk menerapkan koreksi pada file produksi atau upgrade dari 1.x, ikuti [panduan setup operator](produksi.md).

Untuk Claude Code, `python tools/install.py claude-code --safety <folder>` menulis [templates/claude-settings.json](../templates/claude-settings.json) ke `<folder>/.claude/settings.json`. Claude Code lalu menolak mengubah atau menulis file Excel, memblokir akses web, penghapusan dan `git push`, hanya mengizinkan menulis di `fskill-output/`, dan meminta izin sebelum menjalankan skrip Python lain. Pengaturan yang sudah ada tidak pernah ditimpa. Penjelasan: [templates/README.md](../templates/README.md).

### Memperbarui dan menghapus

```bash
python tools/install.py --check
python tools/install.py update
```

`--check` menanyakan rilis terbaru ke GitHub. `update` menjalankan `git pull`, memperbarui pemasangan yang dibuat pemasang, dan menampilkan pemasangan yang dibuat dengan cara lain. Kalau memasang dengan skills CLI, pakai `npx skills update -g`. Untuk zip yang diunggah, unduh zip baru, hapus skill lama di aplikasi, lalu unggah yang baru. Di Claude Code, `python tools/install.py claude-code --update-hook` menambahkan pengecekan saat sesi dimulai: paling sering sehari sekali, menampilkan satu baris jika ada rilis baru. Di luar hook sesi, skill sendiri menjalankan `fcheck.py update-check` sekali per percakapan dan menyebut baris yang sama. Set `FSKILL_NO_UPDATE_CHECK=1` untuk mematikan pengecekan jaringan. Supaya dapat email tiap ada versi baru, klik **Watch**, **Custom**, **Releases** di halaman repositori. [Rilis GitHub](https://github.com/redsandr/fskill/releases)

Untuk menghapus, hapus folder `fskill` yang disebutkan pemasang, atau jalankan `npx skills remove fskill -g` untuk pemasangan lewat npx. Untuk zip yang diunggah, hapus skill-nya di aplikasi. Perubahan per rilis: [CHANGELOG.md](../CHANGELOG.md).

### Pemberitahuan update

fskill bisa memberi tahu kamu kalau ada rilis yang lebih baru. Ada tiga cara, dan masing-masing hanya mencetak satu baris; tidak ada yang terpasang atau berubah tanpa perintah dari kamu.

| Di mana | Cara kerjanya | Hidupkan atau matikan |
|---|---|---|
| Skill itu sendiri | Sekali per percakapan, agen menjalankan `checks/fcheck.py update-check --quiet` dan menyebut barisnya sekali kalau ada | Selalu aktif; `FSKILL_NO_UPDATE_CHECK=1` mematikannya |
| Awal sesi Claude Code | `python tools/install.py claude-code --update-hook` menambahkan hook `SessionStart` yang menjalankan pengecekan yang sama saat sesi dimulai | Ditambahkan sekali; hapus entri hook di `~/.claude/settings.json` untuk menghentikannya |
| Email GitHub | **Watch**, **Custom**, **Releases** di [repositori](https://github.com/redsandr/fskill) | Diatur di GitHub, per akun |

Yang dilakukan pengecekan:

- Menanyakan rilis terbaru ke GitHub (`api.github.com/repos/redsandr/fskill/releases/latest`), paling sering sekali sehari. Hasilnya disimpan di `~/.fskill/update-check.json` beserta waktu pengecekannya.
- Permintaannya hanya berisi nama repositori dan User-Agent umum. Tidak ada nama berkas, data, atau informasi pribadi yang dikirim.
- Kalau GitHub tidak bisa dihubungi, tidak ada yang dicetak dan skill tetap berjalan.
- Barisnya menyebut versi baru dan perintah update sesuai cara kamu memasang (`python tools/install.py update`, `npx skills update -g`, atau zip di halaman rilis).

Menambahkan hook mengubah pengaturan Claude Code kamu. Pengaturan lain tetap dipertahankan, file disalin ke `settings.json.fskill-bak` lebih dulu, dan hook tidak ditambahkan dua kali kalau sudah ada. Untuk mencoba pengecekan secara manual, jalankan `python checks/fcheck.py update-check` dari folder skill yang terpasang; kalau versimu sudah terbaru, tidak ada yang dicetak.

### Mengatasi masalah

| Masalah | Yang perlu dilakukan |
|---|---|
| Agent tidak memakai skill | Jalankan ulang agent. Jalankan perintah pasang dengan `--dry-run` untuk melihat foldernya, dan pastikan `SKILL.md` ada langsung di dalam `fskill/`. Sebut namanya, misalnya "pakai fskill". |
| `python` tidak dikenali (Windows) | Pakai `py`, atau pasang Python dari python.org dan centang "Add to PATH". |
| "Reading .xlsx needs openpyxl" | Jalankan `pip install openpyxl` di Python yang sama dengan yang dipakai agent. |
| Cek tidak pernah berjalan di ChatGPT atau aplikasi Claude | Aktifkan fitur menjalankan kode di workspace itu. |
| "exists and was not installed by this script" | Sudah ada folder bernama `fskill` di sana. Hapus, atau tambahkan `--force` untuk menggantinya. |
