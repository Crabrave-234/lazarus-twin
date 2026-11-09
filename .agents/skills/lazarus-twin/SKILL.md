---
name: lazarus-twin
description: >-
  Comprehensive guide, 75-day curriculum, and daily tutor for the Lazarus-Twin
  autonomous digital twin self-healing engine on Arch Linux. Use this skill whenever
  the user mentions Lazarus-Twin, Sentinel, daily milestones, or asks to start, review,
  or continue any day (e.g., "start day 1", "let's do day 2") across chats.
---

# Lazarus-Twin 75-Day Engineering Companion

Use this skill to guide the user day-by-day through building **Lazarus-Twin**: an Autonomous "Digital Twin" Crash-Replay & Self-Healing Engine on Arch Linux.

## Project Paths & Files
- **Project Root:** `/home/kaushik/projects/lazarus-twin`
- **Master Blueprint:** `/home/kaushik/projects/lazarus-twin/ROADMAP.md`
- **Progress Tracker:** `/home/kaushik/projects/lazarus-twin/PROGRESS.md`
- **Virtual Environment:** `/home/kaushik/projects/lazarus-twin/venv`

---

## Guiding Principles for Each Session / Day

Whenever the user starts a chat or asks to work on a day (e.g. *"let's start day 1"*, *"start day 2"*, *"where did we leave off?"*):

1. **Check Progress State:**
   - Read `/home/kaushik/projects/lazarus-twin/PROGRESS.md` to identify the current status and pending milestones.
   - If the user specifies a day (e.g. "Start Day 1"), load that day's goal from `/home/kaushik/projects/lazarus-twin/ROADMAP.md`.

2. **Teaching Flow per Day:**
   - **Explain the Concept:** Break down the specific concept in plain, production-grade Linux terms.
   - **Interactive Build:** Write or modify the code in `~/projects/lazarus-twin/` together.
   - **Hands-On Verification:** Run the script or test to prove it works as expected.
   - **Update Progress:** Mark the day as completed `[x]` in `/home/kaushik/projects/lazarus-twin/PROGRESS.md` and commit the milestone.

3. **Environment Rules:**
   - Work strictly within `/home/kaushik/projects/lazarus-twin/venv`.
   - Keep scripts modular and maintain documentation.
