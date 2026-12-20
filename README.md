# Kurdish Textile Museum — front desk

Daily ticket closing, product sales, expenses and notes for the Kurdish Textile Museum (Erbil Citadel), in Kurdish (Sorani) and English.

Open: https://balenhawar.github.io/Kurdish-Textile-Museum/

- Works without internet after the first visit; can be installed on a phone (Add to Home screen).
- Everyone signs in with a username and password.
- Data is saved on each device. Use Settings → Backup to download or automatically save a backup file, and restore it on another device.

Never upload backup files here: this repository is public.

## Source

`source/` holds what the site is built from: `online-index.html` (the main page), `build_offline.py` (makes the standalone site), the embedded fonts, the logo generator, and the local-server scripts.
Rebuild the website with: `cd source && SITE=1 OUT=../index.html python3 build_offline.py`
