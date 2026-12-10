# RecipeBox — my wife finds a recipe by ingredient and reads it in the kitchen

RecipeBox is a multi-device, no-install recipe keeper for my wife at home: any phone or tablet on the home network opens one link, with no account, and she keeps the recipes she already has, finds one by an ingredient, and reads it while cooking — without scrolling through paper notebooks, notes, chats and screenshots.

## User

One user: my wife. She cooks at home most days and keeps recipes in WhatsApp, Instagram, screenshots, links and a few handwritten cards. She uses her phone or a tablet in the kitchen, reads from the device and does not print; she wants one link, not another account. She speaks Turkish, English and French, and is learning Luxembourgish; her current recipes are mainly Turkish, with some in English and French. She shares the recipe text with friends and neighbours in those languages; they do not use the app.

## Problem

When she wants to cook, she cannot quickly find the recipe she means — especially the one built around an ingredient she has — because her recipes are scattered across paper notebooks, notes, chats and screenshots.

## Requirements

- **Save a recipe in any language.** Title, ingredients (one per line), steps (one per line) and the recipe's language (Turkish, English, French or other); title, at least one ingredient and one step are required. A saved recipe can be edited or deleted; delete asks for confirmation. Example: "Nohut yemeği" in Turkish with 3 ingredients and 2 steps → accepted; blank title → refused with a visible message; edit the title → the list shows the new title; delete → it disappears.
- **Find, read and use a recipe on a phone or tablet.** Search is case-insensitive over title and ingredient text, across languages; opening a result shows ingredients and numbered steps in a responsive layout that fits a phone or tablet, not just a desktop. Example: "Nohut yemeği" (Turkish) and "Pancakes" (English) saved; search "nohut" → only the Turkish recipe; search "panc" → only the English one; open on a 360×640 phone viewport → ingredients and steps visible, no horizontal scroll, tap targets at least 44×44 px; the same page works at 768×1024 and 1280×800.
- **Use the same box from any device at home.** All devices read one SQLite database on the server, with no login; add on one device, refresh another → the recipe appears. Data lives in a SQLite file (`/data/recipebox.db` in the course, `./data/app.db` at home) and survives a reload, a browser restart and a redeploy. Example: add "Nohut yemeği" on the phone; refresh the laptop → it appears; delete it on the laptop; refresh the phone → it is gone; restart the service (or the container) → the remaining recipes are still there.
- **Use the UI in her languages.** A language selector switches the labels between English, French and Turkish; each recipe is stored in the language it is written in (mainly Turkish, but English and French too) and displayed as written; there is no automatic translation. Example: switch to Turkish → the labels for "Recipes", "Add" and "Search" are Turkish; the recipe titles stay as written; add a French recipe, switch the UI to English → the recipe text remains French.

## Out of scope

- Accounts, login, per-user data.
- Native mobile apps, offline/PWA, push notifications.
- Photos, camera uploads, image storage (nice-to-have; backlog).
- Import from URL, Instagram, WhatsApp, OCR or PDF.
- Shopping list, meal planner, weekly menu.
- Servings scaler, unit conversion, nutrition.
- Categories by season, type (salty/sweet), difficulty or time; tags/folders/favourites; ratings.
- Linked translations of the same recipe, automatic translation, Luxembourgish UI.
- Export/import, public recipe links, in-app sharing.
- Cook mode (step check-off, timers, screen-awake), printing/PDF (she reads from the phone/tablet).
- Analytics, admin, multi-household.

Everything above goes to the backlog; none of it is needed for the demo.

## Open questions

None for now. I will seed the first 20 recipes from her screenshots for the home instance; the app itself has no import in v1. If bulk import becomes necessary, it is the first backlog item.

## Technology

Python 3.12 + FastAPI + Jinja2 + SQLite (stdlib `sqlite3`), tested with pytest, dependencies locked with `uv`. **The container is a course vehicle, not the product**: Docker is used to build and run the course deployment on Hetzner and to test the deployment mechanics; the delivered home product is the same code running natively, with no Docker at all. Three machines, one codebase, **no compiled extension**: the course server is an ARM64 container and the image is built **on that server** from this Dockerfile (no cross-build, no multi-arch manifest — each environment builds what it runs); the home machine is an **x86_64** Linux box running the app natively with `uv sync` + uvicorn, one worker, no Docker, SQLite in `./data`; and every client is an iPhone or tablet that only opens the URL, so no application code runs on the client and its architecture never enters the question. Course: port 8000, `/data/recipebox.db`, `/` answers 200, runtime well under 512 MB. Linux only — no Windows. Run it under a real ASGI server, not `python -m http.server` or the dev reload server.

SQLite, not DuckDB: embedded in Python, row-oriented for CRUD, a few MB of cache; DuckDB is columnar analytics, defaults to 80% of RAM as its memory limit, and ships 64-bit builds only — wrong tool for a 20-recipe app on 1 GB. The same code runs two ways: at home on the LAN, no login, real recipes (the home LAN is trusted); on the course server, public URL, sample recipes only. The public demo is writable by anyone with the URL; it holds sample data only, never personal recipes. Recipes are stored in the language they are written in; the UI labels switch; no automatic translation. One service, no external API, no secret. Phone-first responsive CSS: viewport meta, fluid layout, 16px+ body text, tap targets at least 44×44 px; tested at 360×640, 768×1024 and 1280×800 with no horizontal scroll. Server-rendered pages, no JS framework.

## Demo

Before the demo: "Pancakes" (English), "Soupe à l'oignon" (French) and "Mercimek çorbası" (Turkish) are already in the course database; the local copy has the same sample data and is the fallback if the network fails.

1. 0:00–0:30 — The problem: recipes in paper notebooks, notes, chats and screenshots; she scrolls and gives up; sharing in 3 languages is messy.
2. 0:30–1:15 — Add "Nohut yemeği" (Turkish) with 3 ingredients and 2 steps; show the blank-title refusal.
3. 1:15–2:00 — Open the same URL in a second window (or phone); refresh → "Nohut yemeği" is there. Multi-device, no login.
4. 2:00–2:45 — Search "nohut" → only "Nohut yemeği"; search "panc" → only "Pancakes"; open "Nohut yemeği"; show it at 360×640 (phone) and 768×1024 (tablet) with no horizontal scroll and 44×44 px tap targets; switch the UI to French, then Turkish; labels change, recipe text stays.
5. 2:45–3:15 — Edit and delete; reload; mention SQLite in `/data` (course) or `./data` (home) survives a restart/redeploy.
6. 3:15–4:45 — One GSE-One Gate: when she said "multi-device", I changed the architecture from localStorage to a server (FastAPI) + SQLite in `/data`; I cut photos, shopping list, categories and linked translations. Show the advisor ticket and my decision.
7. 4:45–5:45 — One lesson: "Multi-device is a server + database decision, not a sync feature. One container + SQLite in `/data`; the home instance is LAN-only, the public course URL is a sample-data demo. Network placement is the security boundary."
8. 5:45–6:00 — Close: what is next in the backlog (photos, import, sharing) and the four requirements that stayed.

## Milestones

Card validated on day 4 · plan at 16:30 on day 5 · delivery at 11:30 on day 6.

Sprints of about 3 points; each ends with tests green and a commit. The four requirements are the line; everything else is backlog.