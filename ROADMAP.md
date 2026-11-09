# Lazarus-Twin: 75-Day Master Blueprint

**Project Location:** `~/projects/lazarus-twin`
**Target Environment:** Arch Linux
**Core Mission:** Autonomous "Digital Twin" Crash-Replay & Self-Healing Engine with Closed-Loop AI Verification and Cryptographic Audit Ledger.

---

## Phase 1: Real-World Python, SQL & Web Payloads (Days 1–18)
*Goal: Build your core engineering foundation from zero—learning how Python talks to Arch Linux, tracks file changes, queries SQLite, and sends HTTP JSON payloads.*

- **Day 1 (Virtual Environments):** Set up `python -m venv venv`, learn `pip` and `requirements.txt`, understand PEP 668 on Arch Linux.
- **Day 2 (Dictionaries & JSON Files):** Master converting Python dictionaries (`dict`) into `.json` files and back using the built-in `json` module.
- **Day 3 (Running Arch Commands in Python):** Use `subprocess.run()` to run `ps aux`, `df -h`, and `free -m`, capturing their text output into Python variables.
- **Day 4 (Hardware Telemetry with `psutil`):** Install `psutil` to read exact CPU, RAM, and swap metrics directly as Python numbers instead of parsing text.
- **Day 5 (Exception Handling & Loops):** Master `try / except / finally` inside a `while True:` loop with `time.sleep()` so your background monitor never crashes on unexpected errors.
- **Day 6 (Detecting Config Changes with `difflib`):** Since you know file management, learn Python's built-in `difflib` module. Write a script that compares two versions of a `.conf` text file and highlights the exact line that changed.
- **Day 7 (Cryptographic Hashing with `hashlib`):** Learn `hashlib.sha256()`. Write a function that generates a unique digital fingerprint for any configuration file so your program instantly knows the second a file is modified.
- **Day 8 (SQLite in Python — Part 1):** Use Python's built-in `sqlite3` library to create `lazarus.db` and run `CREATE TABLE` queries from code.
- **Day 9 (SQLite in Python — Part 2):** Write parameterized `INSERT` and `SELECT` functions in Python to store and retrieve RAM spikes safely (preventing SQL injection).
- **Day 10 (How HTTP & JSON Payloads Work):** Learn the anatomy of web communication: URLs, Headers, Status Codes (`200`, `404`, `500`), `GET` requests, and `POST` JSON payloads.
- **Day 11 (Sending Payloads with `requests`):** Install `requests`. Send a custom dictionary of your Arch system stats via `requests.post()` to a test endpoint (`https://httpbin.org/post`) and inspect the JSON response.
- **Day 12 (Building a Local API with FastAPI):** Install `FastAPI` and `uvicorn`. Write a 20-line local server (`localhost:8000`) that returns your live system stats and recent config file changes as JSON.
- **Day 13 (Payload Validation with Pydantic):** Use `Pydantic` models to guarantee that any JSON payload entering or leaving your program follows strict data types.
- **Day 14 (Reading Arch `journald` Logs):** Run `journalctl -n 20 -p err -o json` via Python `subprocess` and parse each JSON log line into a clean Python dictionary.
- **Day 15 (Your First `systemd` Service):** Write `~/.config/systemd/user/lazarus.service` so Arch Linux runs your Python script silently in the background on boot.
- **Day 16 (Git & GitHub Setup):** Initialize Git, create a proper `.gitignore`, and push your foundational scripts to GitHub.
- **Day 17–18 (Phase 1 Mini-Build):** Combine Days 1–16 into a background daemon that watches a folder of config files and system RAM, logging every file edit (`difflib`) and RAM spike into SQLite.

---

## Phase 2: The Arch Black-Box Recorder & Tamper-Proof Ledger (Days 19–36)
*Goal: Build the "Flight Recorder" that captures the exact system state before and during a crash, storing it in a tamper-evident database.*

- **Day 19 (Modular Architecture):** Split your codebase cleanly into `recorder.py`, `differ.py`, `ledger.py`, `detector.py`, and `cli.py`.
- **Day 20 (The Flight-Recorder Ring Buffer):** Learn `collections.deque(maxlen=60)`. Keep a rolling 60-second memory buffer of CPU, RAM, and top processes in RAM at all times—just like an airplane's black box—so when a crash happens, you already have the 60 seconds leading *up* to the crash.
- **Day 21 (Process Tree Snapshot):** Use `psutil` to capture not just the top memory process, but its open ports, command-line arguments, and environment structure.
- **Day 22 (Config Snapshot Engine):** Write a module that automatically backs up monitored configuration files whenever their SHA-256 hash changes, saving the exact line-by-line diff in SQLite.
- **Day 23 (Anomaly & Crash Detector):** Write the detection rules: trigger a "Crash Event" if a monitored service stops, throws 5 errors in 10 seconds, or exceeds its memory limit.
- **Day 24 (Alert Deduplication):** Add a state machine (`NORMAL` -> `INCIDENT_OPEN` -> `REPLAYING` -> `RESOLVED`) so one crash only triggers one investigation workflow.
- **Day 25 (Building the Hash-Chained Ledger):** Make your SQLite audit table tamper-proof: every new row includes a `prev_hash` column calculated from the SHA-256 hash of the previous row.
- **Day 26 (Ledger Verification Script):** Write `verify_ledger()`—a function that scans your SQLite table and alerts you immediately if anyone manually altered or deleted a historical log entry.
- **Day 27 (Bundling the "Crash Capsule"):** When an incident happens, package the 60-second ring buffer, the recent `journalctl` errors, and the latest config diff into a single portable `.json` "Crash Capsule."
- **Day 28–29 (Terminal UI with `Rich`):** Use the `rich` library to display live Crash Capsules, color-coded config diffs (red for deleted lines, green for added lines), and ledger integrity status in your terminal.
- **Day 30–31 (CLI Commands with `Typer`):** Build commands like `lazarus status`, `lazarus capsule <id>`, and `lazarus verify-ledger`.
- **Day 32–33 (Synthetic Failure Generator):** Write `break_things.py`—a script that intentionally corrupts a test config file or spikes memory so you can watch your Black-Box Recorder capture the exact diff and 60-second history.
- **Day 34–35 (Unit Testing Phase 2):** Write `pytest` tests for your diff detector, ring buffer, and SHA-256 hash chain.
- **Day 36 (Phase 2 Checkpoint):** Tag `v0.1.0-blackbox` on GitHub.

---

## Phase 3: The "Digital Twin" Docker Replay Sandbox (Days 37–55)
*Goal: Teach your Python program to spin up an isolated Docker clone of a broken service and deterministically reproduce the crash.*

- **Day 37 (Docker Fundamentals on Arch):** Install Docker via `pacman`. Learn how images, containers, volumes, and port mappings work from the terminal.
- **Day 38 (Setting Up the "Production" Target):** Run a primary Docker container (e.g., an Nginx web server or a small Python web app) named `prod-service` whose config files live in a local folder monitored by Lazarus.
- **Day 39 (Docker SDK for Python):** Install the `docker` Python library (`pip install docker`). Write a script that inspects `prod-service`, reads its image name, environment variables, and mounted config files.
- **Day 40–41 (Building the Twin Cloner):** Write `twin_engine.py`: a Python function that reads a Crash Capsule and spins up a second, completely isolated container (`twin-sandbox`) with the exact same image, memory limits, and broken configuration file—disconnected from the public network.
- **Day 42–43 (Replaying the Crash):** Inside `twin-sandbox`, have your Python script automatically replay the health check or request that caused `prod-service` to fail, confirming that the Twin crashes with the exact same error code.
- **Day 44–45 (Automated Snapshot Diffing):** Write a comparator that compares the exit code and stderr logs of `prod-service` against `twin-sandbox`. When they match, mark the incident as `REPRODUCED_IN_TWIN`.
- **Day 46–47 (The Patch Tester Function):** Write `test_patch_in_twin(proposed_config_or_cmd)`. This function applies a candidate fix *only* inside `twin-sandbox`, restarts the Twin, and hammers it with 20 test requests via `requests.get()` to prove it stays alive for 10 seconds without errors.
- **Day 48–49 (Sandbox Cleanup & Resource Limits):** Ensure `twin-sandbox` is capped at 128MB RAM (`mem_limit="128m"`) and is automatically destroyed (`container.remove(force=True)`) after testing so it never eats your laptop's resources.
- **Day 50–51 (Testing Manual Fixes via the Twin):** Add a CLI command (`lazarus test-fix <incident_id>`) that lets you test a fix in the Twin and prints a green `VERIFIED IN SANDBOX` badge if it passes.
- **Day 52–54 (Integration Testing the Twin Engine):** Run end-to-end tests: corrupt the `prod-service` config -> watch Lazarus detect the crash -> capture the diff -> spin up `twin-sandbox` -> reproduce the failure automatically.
- **Day 55 (Phase 3 Checkpoint):** Tag `v0.2.0-digital-twin` on GitHub.

---

## Phase 4: Closed-Loop AI Verification, MCP & Launch (Days 56–75)
*Goal: Connect the AI agent so it proposes patches, tests its own ideas inside the Digital Twin until they pass, and presents a verified fix for your approval.*

- **Day 56 (Connecting the LLM API):** Write `ai_agent.py` to send your Crash Capsule (logs + config diff + 60s metrics) as an HTTP JSON payload to the Gemini API (or local Ollama).
- **Day 57 (Structured Patch Generation):** Force the AI to return a strict JSON payload containing `{"root_cause": "...", "patched_config_content": "...", "verification_cmd": "..."}`.
- **Day 58–59 (The Self-Correcting AI Loop):** When the AI returns a patch, Python automatically feeds it into `test_patch_in_twin()`. If the Twin still crashes, the Twin's new error log is sent back to the AI (up to 3 retry attempts) until it succeeds or fails safely.
- **Day 60–61 (Exposing via MCP Server):** Wrap your Twin Engine and Black-Box Ledger into a standard Model Context Protocol (`mcp`) server.
- **Day 62 (Command Sanitization & Allowlists):** Add strict Python regex and allowlist guards so the AI can only modify designated sandbox files and run pre-approved diagnostic commands.
- **Day 63 (SQLite Diagnosis Caching):** Cache verified patches by hashing config diff + error message for instant zero-token replay fixes.
- **Day 64–65 (One-Click Production Promotion):** Build `lazarus apply <incident_id>` to promote a twin-verified patch to production and record recovery time in the ledger.
- **Day 66–67 (Prometheus & Grafana Dashboard):** Expose `/metrics` via FastAPI and graph MTTR, Twin-caught hallucinations, and crash reproduction rates.
- **Day 68–69 (Split-Screen Terminal UI Polish):** Build a 3-column `Rich` live dashboard: `PROD STATUS`, `DIGITAL TWIN SANDBOX`, and `AI VERIFICATION LOOP`.
- **Day 70 (GitHub Actions CI):** Add automated `pytest` workflows.
- **Day 71–72 (Architecture Diagram & Documentation):** Complete diagrams and production README.
- **Day 73 (60-Second Demo Video):** Produce terminal recording showcasing bad config injection -> twin reproduction -> AI self-correction loop -> verified fix.
- **Day 74 (Fresh Clone Verification):** Verify smooth installation from a fresh `git clone`.
- **Day 75 (Launch & Resume Update):** Public release and resume documentation.
