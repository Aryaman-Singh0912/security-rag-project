// Settings the frontend needs in more than one place.

// Where the backend lives. Vite copies any variable that starts with VITE_
// from the .env file into the app while it builds.
export const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Keep this number equal to MAX_CODE_CHARS in backend/app/config.py. The
// backend is the one that really enforces it. The frontend copy only lets us
// warn the person before they press the button.
export const MAX_CODE_CHARS = 10000;

// A big file is reviewed piece by piece, so one scan can take a while. After
// this many milliseconds we stop waiting and show an error.
export const REQUEST_TIMEOUT_MS = 180000;

// How many past scans the browser keeps before the oldest one is dropped.
export const MAX_HISTORY = 20;
