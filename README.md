# Antigravity Skills Backup

Backup seluruh custom skills Antigravity (43 skills) dari `~/.gemini/config/skills` dan `~/.agents/skills`.

## Cara Restore di Komputer Baru

### Windows (PowerShell)
```powershell
git clone https://github.com/thebink14/antigravity-skills.git "$env:TEMP\antigravity-skills"
New-Item -ItemType Directory -Path "$env:USERPROFILE\.gemini\config\skills" -Force | Out-Null
Copy-Item -Path "$env:TEMP\antigravity-skills\skills\*" -Destination "$env:USERPROFILE\.gemini\config\skills\" -Recurse -Force
```

### macOS / Linux
```bash
git clone https://github.com/thebink14/antigravity-skills.git /tmp/antigravity-skills
mkdir -p ~/.gemini/config/skills
cp -r /tmp/antigravity-skills/skills/* ~/.gemini/config/skills/
```

Setelah selesai, restart Antigravity agar semua skill otomatis terdeteksi.

> **Catatan:** Beberapa skill membutuhkan tool/CLI pendukung di sistem (misalnya Node.js, Python, FFmpeg, Manim, HyperFrames, Higgsfield CLI). Untuk skill berbasis Node seperti `directing-stickman-videos`, jalankan `npm install` di dalam folder skill-nya jika diperlukan.
