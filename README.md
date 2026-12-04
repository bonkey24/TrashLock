# 🔐 TrashLock

> **Your body as a password**

An educational prototype exploring facial biometric authentication, live threshold tuning, error trade-offs, and presentation attack testing.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.45.1-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.2.2%2Bcpu-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Status](https://img.shields.io/badge/Status-Educational%20Prototype-F59E0B)]()

**[🌐 Open the Live Demo](https://trashlock-7hde24rxyh4bdqjp2jnlwc.streamlit.app/)**

> **Note:** TrashLock is an educational prototype and is **not** meant for production security.

---

## 💡 What is TrashLock?

TrashLock is a face-login demo where you can drag the matching threshold slider live and watch strangers get in or real users get locked out. Instead of hiding matching behind a black box, it shows the exact cosine distance, similarity score, and decision boundary on every login attempt. It also plots error trade-off curves on a benchmark face dataset and provides a structured log for recording spoofing experiments. Everything runs locally on CPU or inside an isolated browser session in live demo mode.

---

## ⚡ Try It in 60 Seconds

Open the **[Live Demo](https://trashlock-7hde24rxyh4bdqjp2jnlwc.streamlit.app/)** (the free host may take a moment to wake up if it has gone to sleep):

1. **Enrol with 3 photos**: On the **Enrol** page, type a display name and a 4-digit PIN, capture at least 3 webcam photos (up to 5), and click **Save enrolment**.
2. **Log in**: Switch to **Login** in the sidebar and take a photo to match against your enrolled template.
3. **Drag the threshold slider**: Move the **Match threshold** slider in the sidebar between `0.10 Strict` and `0.80 Lenient`, then retake or test with someone else to see how false accepts and false rejects happen in real time.
4. **Open Analysis**: Visit **Analysis** in the sidebar to inspect how changing that same slider shifts the operating point across precomputed FAR and FRR curves.

---

## 📸 Screenshots

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/enroll.png" alt="TrashLock Enrol page showing name and PIN form, enrolled participants list, and webcam capture progress" width="100%"/>
      <br/><sub><b>Enrol:</b> Capture 3–5 webcam snapshots to build an averaged 512-d face template.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/login-granted.png" alt="TrashLock Login page displaying an Access granted badge, cosine distance, and similarity metrics" width="100%"/>
      <br/><sub><b>Login (Access Granted):</b> Live cosine distance comparison against enrolled templates.</sub>
    </td>
  </tr>
  <!-- Missing screenshot: docs/screenshots/login-denied.png (Login Denied view) -->
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/analysis.png" alt="TrashLock Analysis page displaying FAR vs FRR curve, distance histogram, and metrics table" width="100%"/>
      <br/><sub><b>Analysis:</b> LFW FAR/FRR curves, EER marker, and distance distributions.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/test-log.png" alt="TrashLock Test Log page showing verification scenario form and Pass/Fail table" width="100%"/>
      <br/><sub><b>Test Log:</b> Record lighting, accessory, and spoof test cases with CSV export.</sub>
    </td>
  </tr>
</table>

---

## ✨ Features

| Page / Feature | What It Does |
|---|---|
| **Enrol** | Captures 3 to 5 webcam photos, averages their 512-dimensional face embeddings, stores the template with a salted SHA-256 PIN hash, and lists enrolled participants with delete controls. |
| **Login** | Matches a live webcam frame against enrolled templates using cosine distance, displaying an Access granted/denied badge, closest match, distance, similarity, and decision rule. |
| **Analysis** | Loads precomputed LFW benchmark distances (`data/lfw_results.npz`) — or recomputes locally when `lfw_data/` is present — to plot FAR/FRR curves, EER, distance histograms, and a summary table. |
| **Test Log** | Provides a form with preset scenarios (own face, classmate, phone photo, printed photo, dim light, glasses, wrong PIN) to log Pass/Fail outcomes and download them as CSV. |
| **About** | Summarizes core biometric terminology, local template-only storage, and structural risks such as template permanence, spoofing, bias, passive capture, and 2FA. |
| **Optional PIN Second Factor** | Toggleable **Require PIN** switch on the Login page that adds salted SHA-256 PIN verification after a successful face match. |

---

## 🔍 How It Works

```mermaid
flowchart TD
    A["Webcam Photo"] --> B["Face Detection & Alignment (MTCNN)"]
    B --> C["512-d Numeric Template (InceptionResnetV1)"]
    C --> D["Cosine Distance vs. Stored Templates"]
    E[("Stored Templates")] --> D
    D --> F{"Best Distance < Threshold?"}
    F -- "No (Distance ≥ Threshold)" --> G["Access Denied"]
    F -- "Yes (Distance < Threshold)" --> H{"Require PIN Enabled?"}
    H -- "No" --> I["Access Granted"]
    H -- "Yes" --> J["Verify Salted SHA-256 PIN Hash"]
    J -- "Valid PIN" --> I
    J -- "Invalid PIN" --> G
```

- **Template**: A 512-number vector extracted from a cropped face by `InceptionResnetV1`; raw webcam photos are processed in memory and never saved to disk.
- **Distance**: Cosine distance (`1 - cosine similarity`) measures how far apart two face vectors point, ranging from `0.0` (identical) to `2.0` (opposite).
- **Threshold**: The decision cut-off (between `0.10` and `0.80`) set in the sidebar; a match succeeds only when the closest stored template has a distance strictly below this value.

---

## 🔄 Enrol and Login Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit Page
    participant Model as Face Model (MTCNN + InceptionResnetV1)
    participant Store as Storage (SQLite / Session State)

    rect rgba(90, 85, 96, 0.25)
        Note over User,Store: Enrolment (3 to 5 photos)
        User->>UI: Enter Name, PIN, and capture 3–5 photos
        loop For each captured photo
            UI->>Model: Send image bytes
            Model-->>UI: Return 512-d embedding
        end
        User->>UI: Click Save enrolment
        UI->>UI: Average embeddings into one template
        UI->>Store: Save Name, salted SHA-256 PIN hash, 512-d template
        Store-->>UI: Enrolment saved
    end

    rect rgba(70, 52, 78, 0.25)
        Note over User,Store: Login (with optional PIN)
        User->>UI: Capture webcam photo
        UI->>Model: Send probe image bytes
        Model-->>UI: Return 512-d probe embedding
        UI->>Store: Load enrolled templates
        Store-->>UI: Return stored templates and PIN hashes
        UI->>UI: Find minimum cosine distance and check threshold
        alt Distance < Threshold
            opt Require PIN toggled on
                User->>UI: Enter 4-digit PIN
                UI->>UI: Verify salted SHA-256 PIN hash
            end
            UI-->>User: Access granted
        else Distance >= Threshold
            UI-->>User: Access denied
        end
    end
```

---

## 🧪 The Threshold Experiment

Evaluation on a small subset of the public Labeled Faces in the Wild (LFW) dataset (**14 people**, **136 genuine pairs**, **2,210 impostor pairs**) illustrates how the cosine distance threshold controls the security-vs-usability trade-off:

| Threshold | FAR | FRR | Meaning |
|:---:|:---:|:---:|---|
| **0.40** | 0.05% | 17.65% | Strict security: almost all impostors are blocked, but roughly 1 in 6 genuine attempts is rejected. |
| **0.50** | 0.23% | 8.82% | Balanced default: keeps impostor accepts under 0.25% while keeping genuine rejections under 10%. |
| **0.59** | 1.46% | 1.46% | Equal Error Rate (EER): crossover point where false accepts and false rejects are equal. |

The default threshold is set to **0.50** because it keeps false accepts very low (`0.23%`) without forcing genuine users above a `10%` rejection rate. Because this evaluation sample is small and relatively clean, real-world error rates would be higher across different lighting conditions, poses, cameras, and broader populations.

---

## 🛠️ Tech Stack

| Layer | Tool | Purpose |
|---|---|---|
| Language | Python (`3.11+`) | Runtime and application modules |
| Interface | `streamlit==1.45.1` | Multi-page web UI, camera input, `@st.cache_resource`, and `@st.cache_data` |
| Face Detection | `facenet-pytorch==2.6.0` (`MTCNN`) | Face detection and 160x160 alignment on CPU |
| Embedding Model | `facenet-pytorch==2.6.0` (`InceptionResnetV1`, `vggface2`) | Pretrained model extracting 512-d face embeddings on CPU |
| Deep Learning | `torch==2.2.2+cpu`, `torchvision==0.17.2+cpu` | CPU-only tensor operations and inference |
| Matching & Data | `numpy==1.26.4`, `pandas==2.3.3` | Cosine distance calculations, template averaging, tables, and CSV export |
| Storage & Hashing | `sqlite3`, `hashlib`, `secrets` | Local SQLite storage (or `st.session_state` in `LIVE_DEMO`) and salted SHA-256 PIN hashing |
| Charts | `matplotlib==3.8.4` | FAR/FRR curve and genuine/impostor distance histogram plots |
| Dataset & Imaging | `scikit-learn==1.5.2`, `pillow==10.2.0`, `opencv-python-headless==4.10.0.84` | Precomputing LFW benchmark distances (`precompute_lfw.py`) and in-memory image decoding |

---

## 🏛️ Architecture

```mermaid
flowchart LR
    subgraph Frontend["Streamlit Frontend"]
        PAGES["Pages: Enrol, Login, Analysis, Test Log, About"]
    end

    subgraph Modules["Application Modules"]
        APP["app.py (Routing, State & Mode Adapters)"]
        UI["ui.py (Theme CSS, Cards, Badges, Chart Styling)"]
        FACE["face_utils.py (MTCNN + InceptionResnetV1 + Distance)"]
        DB["db.py (SQLite CRUD & Salted PIN Hashing)"]
    end

    subgraph Data["Storage & Precomputed Data"]
        SQL[("users.db (Local SQLite)")]
        SESS[("st.session_state (Live Demo)")]
        NPZ[("data/lfw_results.npz")]
    end

    PAGES <--> APP
    APP --> UI
    APP <--> FACE
    APP <--> DB
    DB <--> SQL
    APP <--> SESS
    NPZ --> PAGES
```

Everything runs in a single Streamlit Python process, so no separate backend server is needed.

---

## 🔀 Two Modes

| Aspect | Local Mode (`LIVE_DEMO = false`, default) | Live Demo Mode (`LIVE_DEMO = true`) |
|---|---|---|
| **How it is enabled** | Default when `LIVE_DEMO` is unset or `false` | Set `LIVE_DEMO = true` in `st.secrets` or `LIVE_DEMO=true` env var |
| **Enrolment storage** | Persistent SQLite database (`users.db`) | Current visitor's `st.session_state` only (never touches SQLite) |
| **Visitor isolation** | Shared local database across sessions on the machine | Each browser tab is isolated; visitors cannot see or match each other's faces |
| **Test Log storage** | Persistent SQLite `test_logs` table | Session-only memory (cleared when the tab closes) |
| **Consent notice** | Standard privacy card on Enrol | Explicit notice before camera input on Enrol and Login |
| **Data deletion control** | **Delete** per user and **Delete all users** on Enrol | **Delete my data** button in the sidebar and on Enrol |

---

## 🚀 Quick Start (Run Locally)

### Windows (PowerShell)

```powershell
git clone https://github.com/bonkey24/TrashLock.git
cd TrashLock
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
git clone https://github.com/bonkey24/TrashLock.git
cd TrashLock
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open **`http://localhost:8501`** in your browser.

> **First-run note:** On your first run, `facenet-pytorch` downloads the pretrained `InceptionResnetV1` (`vggface2`) and `MTCNN` weights (~107 MB), and the very first face match is slower while PyTorch loads the models into CPU memory. Subsequent matches run much faster.

### Optional: Regenerate Analysis Data

```bash
python precompute_lfw.py
```

This local helper downloads LFW into `lfw_data/` (if not already present), extracts 512-d embeddings locally, computes genuine and impostor cosine distances, and saves only the distance arrays and pair counts to `data/lfw_results.npz` (no raw images).

---

## ☁️ Deploy Your Own Copy

```mermaid
flowchart LR
    A["Push Repo to GitHub"] --> B["Streamlit Community Cloud Builds (requirements.txt)"]
    B --> C["Live Public URL (LIVE_DEMO = true)"]
```

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with your GitHub account.
2. Click **Create app** and choose your GitHub repository (`bonkey24/TrashLock` or your fork).
3. Set the branch to **`main`** and the main file path to **`app.py`**.
4. Under **Advanced settings**, choose Python **`3.11`** (matching `.devcontainer/devcontainer.json`).
5. In **App settings → Secrets**, add the live demo flag in TOML format:
   ```toml
   LIVE_DEMO = true
   ```
6. Click **Deploy**. Note that `requirements.txt` uses `--extra-index-url https://download.pytorch.org/whl/cpu` to install CPU-only PyTorch (`torch==2.2.2+cpu`, `torchvision==0.17.2+cpu`) and `opencv-python-headless`, avoiding heavy CUDA downloads.

---

## 📁 Project Structure

```
TrashLock/
├── .devcontainer/
│   └── devcontainer.json       # Container setup pinning Python 3.11 and Streamlit port 8501
├── .streamlit/
│   └── config.toml             # Dark theme palette and Streamlit browser telemetry setting
├── data/
│   └── lfw_results.npz         # Precomputed LFW genuine/impostor distances and pair counts
├── docs/
│   └── screenshots/            # App screenshots used in this README
│       ├── .gitkeep            # Keeps the screenshots directory tracked
│       ├── analysis.png        # Analysis page screenshot
│       ├── enroll.png          # Enrol page screenshot
│       ├── login-granted.png   # Login granted screenshot
│       └── test-log.png        # Test Log page screenshot
├── .gitignore                  # Excludes venv, caches, lfw_data, and local SQLite databases
├── app.py                      # Main Streamlit entry point and all 5 pages
├── db.py                       # SQLite schema, user/test log CRUD, and salted PIN hashing
├── face_utils.py               # Cached CPU MTCNN + InceptionResnetV1 model loader and cosine distance
├── precompute_lfw.py           # Local script to rebuild data/lfw_results.npz from LFW
├── README.md                   # Project documentation
├── requirements.txt            # Pinned CPU-only PyTorch and app dependencies
├── ui.py                       # Custom CSS, cards, badges, HTML test log table, and plot styling
└── users.db                    # Local SQLite database (created at runtime, git-ignored)
```

---

## 🔒 Privacy and Ethics

- **Numeric templates only**: Webcam photos are processed strictly in memory and immediately discarded; only 512-dimensional numeric embeddings are stored.
- **Salted PIN hashing**: Fallback PINs are combined with a 32-character random salt and hashed with SHA-256 before storage.
- **Local database git-ignored**: `users.db` and `*.db` are listed in `.gitignore` so local enrolments are never committed to version control.
- **Ephemeral live demo**: With `LIVE_DEMO = true`, nothing is written to disk or shared across visitors—all session templates vanish when the tab closes or **Delete my data** is clicked.
- **Consent and sensitivity**: Face embeddings represent sensitive biometric data; only enrol your own face or people who explicitly agree to participate.

---

## ⚠️ Limitations and Roadmap

### Known Limitations
- **No liveness detection**: RGB webcam frames cannot distinguish a real person from a printed photograph or phone screen replay.
- **Small evaluation sample**: The benchmark metrics come from 14 people in LFW, so real-world accuracy will vary across wider demographics and environments.
- **Lighting and pose sensitivity**: Dim lighting, strong backlight, or sharp head angles can cause face detection failures or false rejections.
- **Unencrypted templates**: Numeric templates in `users.db` are stored as JSON arrays rather than encrypted at rest.

### Roadmap
- [ ] Blink-based liveness detection
- [ ] Larger and more varied dataset
- [ ] Encrypted templates

---

## 🔧 Troubleshooting

<details>
<summary>PowerShell script execution blocked when activating venv</summary>

If Windows blocks `venv\Scripts\activate`, allow local scripts for your user account and retry:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
</details>

<details>
<summary>Port 8501 already in use</summary>

Launch Streamlit on another port such as `8502`:

```bash
streamlit run app.py --server.port 8502
```
</details>

<details>
<summary>Webcam not detected or permission blocked</summary>

Make sure your browser is allowed to access the camera for `localhost` (or the Streamlit Cloud domain), close other apps locking the camera, and verify OS privacy settings permit browser webcam access.
</details>

<details>
<summary>"No face detected" error</summary>

MTCNN needs a clear, unobstructed view of your face:
- Look directly toward the camera.
- Use even front lighting and avoid harsh backlighting.
- Remove items that cover your eyes, nose, or mouth.
</details>

<details>
<summary>Live demo app asleep or slow on first load</summary>

Free Streamlit Community Cloud apps sleep after inactivity and can take a short wait to wake up. On the first face capture after startup, loading `MTCNN` and `InceptionResnetV1` weights into CPU memory also adds a brief delay before matching becomes fast.
</details>

<details>
<summary>What happens if the embedding model ever changes?</summary>

Embeddings from different face recognition models are not compatible. If the embedding model in `face_utils.py` is ever changed, delete `users.db` (or clear enrolled users) and re-enrol every participant so stored templates match the new vector space.
</details>

---

*TrashLock is an educational prototype and is not intended for production security use.*
