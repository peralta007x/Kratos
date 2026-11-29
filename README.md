# Aegis Ops Demo + FaceMatch Studio

## Live website

[Open the Aegis Ops situational-awareness demo](https://peralta007x.github.io/Kratos/). It is a static presentation prototype with synthetic event data, a schematic map, interactive event filtering, and an on-demand USGS earthquake feed kept separate from the scenario.

The dashboard links to the [official God's Eye View site](https://godseyeview.ai/) and its [GitHub project](https://github.com/bilawalsidhu/gods-eye-view) as an external globe. It does not embed or import that project's feeds. The public-source panel only fetches public earthquake event data from the USGS on request; it does not query people or private information.

The repository also includes the separate local FaceMatch Studio learning prototype described below. GitHub Pages serves only the static Aegis Ops demo; the Python app is not hosted by GitHub Pages.

A polished, local-only face matching demo for learning and evaluation with consenting participants. The app uses OpenCV Haar cascades to detect a single face and OpenCV's LBPH recognizer to compare it with locally enrolled face crops. It is an original implementation and is not affiliated with Tentosoft.

## Features

- Enroll and remove a participant using a clear photo.
- Compare a test photo against the locally enrolled set.
- Keep enrolled face crops on the same computer as the app.
- Require an explicit permission checkbox before enrollment.
- Restrict uploads to 8 MB and require exactly one detected face.
- Use CSRF tokens for state-changing forms.
- Responsive interface with accessible labels and keyboard focus states.

## Run locally

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>. The server binds to loopback only. Enrolled face crops are saved under `data/enrolled/`; use the Delete button to remove them. That folder is excluded from Git.

## Project files

- `app.py` — Flask routes, local face processing, and consent/CSRF checks.
- `templates/index.html` — accessible application interface.
- `static/style.css` — responsive visual design.
- `requirements.txt` — Python dependencies.

## Limitations and responsible use

This is an educational prototype, not a production identity system. LBPH is sensitive to lighting, pose, camera quality, and image conditions. The displayed distance is not a probability, and the included threshold is only a rough heuristic. Do not use this for CCTV surveillance, access control, employment, or other consequential decisions. Only process photos of adults who have explicitly agreed and that you have permission to use.

