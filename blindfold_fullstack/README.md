# 🙈 Blindfold — On-Device Privacy Firewall for AI Agents

> **"An AI agent that can use your screen — without ever actually seeing your sensitive data."**  
> *SIH26171 · On-Device Visual Perception for Light-weight Browser Agents · ISRO / Department of Space*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?style=flat&logo=Python&logoColor=white)](https://python.org)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E.svg?style=flat&logo=JavaScript&logoColor=black)](https://developer.mozilla.org)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Compliance](https://img.shields.io/badge/Compliance-India_DPDP_Act_2023-blueviolet.svg)](#dpdp-act-2023-compliance-mapping)

---

## 📌 What Blindfold Is

Standard visual AI agents ("computer-use" agents) work by capturing screenshots of your display and sending raw pixels or rendered DOM trees to a remote cloud Vision-Language Model (VLM). If you have an **Aadhaar card number, PAN card, bank details, phone number, or password** open on your screen, that sensitive Personally Identifiable Information (PII) is transmitted over the network and stored or logged by cloud providers.

**Blindfold** acts as an on-device privacy firewall. It intercepts the web page locally in the user's browser, detects sensitive fields, and substitutes them with **Typed Placeholder Tokens** (e.g., `<PII:AADHAAR:1>`, `<PII:PAN:1>`, `<PII:PHONE:1>`) **before anything ever leaves the machine**.

The cloud planner reasons entirely over structured placeholder tokens. Once the planned actions return to the user's browser, the real values are substituted back on-device into the DOM to execute the requested action.

```
┌────────────────────────────────────────────────────────────────────────┐
│                      USER'S BROWSER (Trusted Zone)                     │
│                                                                        │
│  1. Detect: Regex + Verhoeff Checksum + NFKC normalization (RAM only)  │
│  2. Redact: Map raw values -> <PII:TYPE:N> placeholder tokens          │
│  3. Kept Local: Placeholder-to-value map NEVER leaves browser tab      │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                       HTTP POST /api/plan
                       (Placeholders ONLY, Zero Raw PII)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   FASTAPI BACKEND (Cloud Untrusted Zone)               │
│                                                                        │
│  • Enforces PII rejection: Rejects raw data with HTTP 400 Bad Request   │
│  • Rule-based / LLM planner generates action sequence on tokens        │
│  • Session Kill Switch: Aborts instantly upon user request             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                       Structured Action Sequence
                       (Contains placeholders only)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                      USER'S BROWSER (Execution)                        │
│                                                                        │
│  4. Local Substitution: <PII:AADHAAR:1> -> Real Value in memory       │
│  5. Action Execution: Local DOM dispatch fills form and submits        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features & What's New

- **Minimalist Aesthetic**: Modern interface built on an `Inter` typography stack, subtle zinc borders, generous breathing room, and restrained monochrome accents.
- **Light & Dark Theme**: Built-in toggle with persistent preferences and smooth transitions.
- **Interactive Live Sandbox**: Edit form fields in real time to see instant on-device detection confidence (`[AADHAAR 98%]`, `[PHONE 96%]`, `[SAFE]`) and placeholder generation.
- **Form Presets**: One-click switching between:
  - *Citizen Portal* (Aadhaar & PAN)
  - *Income Tax e-Filing*
  - *Passport Seva Kendra*
  - *Custom Editable Sandbox*
- **Real Verhoeff Checksum**: Uses UIDAI's exact check-digit algorithm for 12-digit Aadhaar numbers and NFKC Unicode normalization to catch full-width digits and evasive spacing.
- **Cross-Field Stitching**: Detects and catches Aadhaar numbers split across two separate input boxes.
- **Adversarial Robustness Lab**: Test 4 built-in edge cases plus a **Custom Interactive Input Playground** to test any string.
- **Active Backend Kill Switch**: Aborts in-flight fetches via `AbortController` and marks the backend session halted.
- **Unified Single-Port Serving**: FastAPI mounts and serves the static frontend directly from `http://localhost:8000/` with zero CORS issues.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+ (or Python installed on your system)
- Modern web browser (Chrome, Edge, Firefox, Safari)

### 1. Clone & Navigate
```bash
git clone https://github.com/your-username/blindfold.git
cd blindfold/blindfold_fullstack
```

### 2. Start the Website

#### On Windows (Double Click):
Simply double-click `run_website.bat` or run:
```powershell
.\run_website.ps1
```

#### Or via Command Line:
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Open in Browser
Visit **[http://localhost:8000](http://localhost:8000)** in your browser!

---

## 🌐 Sharing the Website with Others

Want to show this project to family, teammates, or evaluators?

### Option 1: On the Same Home Wi-Fi Network (Instant)
Because the server listens on `0.0.0.0:8000`, any phone, tablet, or laptop on the same Wi-Fi can open it directly!

1. Find your computer's local IP address (e.g. `192.168.x.x`).
2. Have the other person open on their device:
   ```
   http://<YOUR-LOCAL-IP>:8000/
   ```
   *(For example: `http://192.168.5.109:8000/`)*

### Option 2: Over the Internet via Tunnel (No Deployment Needed)
If you want to share a public link with anyone worldwide while running it on your laptop:

```bash
# Using Node / npx (localtunnel):
npx localtunnel --port 8000

# Or using Cloudflare Tunnel (cloudflared):
cloudflared tunnel --url http://localhost:8000

# Or using Pinggy / SSH:
ssh -p 443 -R0:localhost:8000 a.pinggy.io
```
You will immediately receive a public `https://...` link that anyone can open in their browser.

### Option 3: Free Permanent Cloud Deployment
You can deploy this repository to **Render**, **Railway**, or **Hugging Face Spaces**:
- **Build Command**: `pip install -r backend/requirements.txt`
- **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

---

## 📁 Repository Structure

```
blindfold/
├── frontend/
│   ├── index.html          # Minimalist web app (Live Sandbox, Leak Sim, Adversarial Lab, Benchmarks)
│   └── pii-engine.js       # Real on-device cryptographic detection & Verhoeff checksum
├── backend/
│   ├── main.py             # FastAPI entrypoint (mounts frontend at root /)
│   ├── requirements.txt    # fastapi, uvicorn, pydantic
│   ├── routes/
│   │   ├── health.py       # GET /api/health
│   │   ├── planner.py      # POST /api/plan (enforces PII rejection & returns actions)
│   │   └── sessions.py     # POST /api/session/start & POST /api/session/{id}/kill
│   ├── services/
│   │   └── planner.py      # Rule-based planner logic using placeholder tokens
│   └── models/
│       └── schemas.py      # Pydantic schemas for requests, responses & placeholders
├── run_website.bat         # 1-click Windows batch launcher
├── run_website.ps1         # 1-click PowerShell launcher
└── README.md               # Documentation
```

---

## 🛡️ Honesty & Evaluation Matrix

| Component | Implementation Status | Technical Mechanism |
| :--- | :--- | :--- |
| **Aadhaar Checksum** | **Real** | Full Verhoeff algorithm ($D_{ij}$ permutation check) matching UIDAI spec. |
| **PAN / Phone / Email** | **Real** | Standard regex + character normalization. |
| **Name Detection** | **Real heuristic** | Capitalized word pattern matching (reported honestly with confidence ~0.88). |
| **Cross-Field Stitching** | **Real** | Re-concatenates split fields to catch fragmented Aadhaar inputs. |
| **Cloud PII Rejection** | **Real** | Server actively rejects non-placeholder payloads with `HTTP 400`. |
| **Kill Switch** | **Real** | Client `AbortController` abort + backend `/kill` returning `HTTP 409` on subsequent requests. |
| **Face / Photo ID** | **Not implemented** | UI placeholder only. A real deployment requires an on-device CV model (e.g. BlazeFace via ONNX Web). Clearly marked in UI. |
| **Image OCR** | **Out of scope** | Marked honestly as out-of-scope in Adversarial Lab (requires Tesseract.js). |
| **Cloud Planner** | **Deterministic rule-based** | Implemented behind the exact request/response contract a real LLM would consume. Labeled `"local-rule-based"`. |

---

## ⚖️ DPDP Act 2023 Compliance Mapping

Blindfold was engineered specifically to adhere to the core tenets of India's **Digital Personal Data Protection Act (DPDP Act 2023)**:

1. **Data Minimization (§6)**: Zero raw citizen identifiers leave client volatile memory.
2. **Purpose Limitation (§7)**: The cloud agent only receives high-level task intent and placeholder tokens.
3. **Storage Limitation (§8)**: Placeholder maps exist only in browser tab memory and vanish when closed.
4. **Notice & Consent (§5)**: Low-confidence fields trigger explicit human confirmation before redaction.
5. **Accountability (§10)**: Full audit trail logs every local action and network payload for verifiable compliance.

---

## 📜 License

This project is licensed under the MIT License — feel free to use and build upon it.
