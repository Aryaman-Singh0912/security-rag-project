# Code Security Review: frontend

React + Vite + Tailwind. It talks to the FastAPI backend in `../backend`.

## Run it

1. Start the backend in one terminal: `cd backend`, then `uvicorn app.main:app --reload`
2. In a second terminal: `cd frontend`, `npm install`, `npm run dev`
3. Open http://localhost:5173 (not 127.0.0.1, the backend only allows `localhost`)

"View a sample report" shows the report screen with made-up data and needs no backend.

## Settings

- `.env` (copy from `.env.example`): `VITE_API_URL` is the backend address.
- `src/config.js`: input limit, request timeout, history size.
- `src/index.css`: every colour and font.

## Where things are

- `src/App.jsx`: which screen shows, the saved history, the scan request.
- `src/api.js`: the two backend calls and their error messages.
- `src/history.js`: scan history in the browser (localStorage).
- `src/components/`: ScanForm, ReportView, FindingItem, SeverityTag, HistoryList, Header.
- `src/sampleReport.js`: made-up report for building the screens without the backend.

## Design rules (so later edits do not drift)

Palette is dusty purple, charcoal and gold. Avoid these common "AI-made site" tells:
arrows on buttons, dots between words, eyebrow labels, cream backgrounds, one
italic word in a headline, sparkle icons, putting everything in cards, numbered
sections, pulsing green dots, blurry glows, Instrument Serif, coloured left
borders, rows of three icon cards, pills above the headline, made-up stats,
two-word sentences, sections that fade in on scroll, and dithering.

## Before deploying

- Set `VITE_API_URL` to the deployed backend and `ALLOWED_ORIGINS` in the backend `.env` to the deployed frontend address.
- `npm run build` writes the site to `dist/`.
