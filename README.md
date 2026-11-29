# Aegis Ops Demo + FaceMatch Studio

## Live website

[Open the Aegis Ops situational-awareness demo](https://peralta007x.github.io/Kratos/). It is a static presentation prototype with synthetic scenario data, interactive event filtering, and an interactive globe that plots recent USGS earthquakes and NASA EONET natural-event locations on demand. Selecting a marker focuses the globe and shows its source details.

The public globe is inspired by the 3D globe interaction in [God's Eye View](https://godseyeview.ai/) and uses [globe.gl](https://globe.gl/) with NASA Blue Marble imagery. It is an original feature and does not embed or import God's Eye View feeds. The globe displays public events from the [USGS GeoJSON feeds](https://earthquake.usgs.gov/earthquakes/feed/) and [NASA EONET](https://eonet.gsfc.nasa.gov/docs/v3); it does not query people or private information. The camera-wall section contains schematic demo scenes only; there are no live camera feeds, identity matching, aircraft, or vessel tracking.

The demo includes source-literacy and general civilian safety notes. It does not provide military or tactical guidance, or copy code from other projects.

## Synthetic ontology explorer

The dashboard includes an original, local graph view for browsing fictional site, sensor, event, and scenario-token records, with selectable objects, properties, relationships, and a JSON preview. It is conceptually informed by Palantir's [Defense Ontology Explorer example](https://github.com/palantir/defense-sdk-examples/tree/develop/Defense-Ontology-Explorer-App), but does not reuse its source code or connect to Palantir Foundry/OSDK. The upstream example is Apache-2.0 licensed and requires a configured Foundry environment with the Defense Ontology installed; this GitHub Pages demo has neither.

The repository also includes the separate local FaceMatch Studio learning prototype described below. GitHub Pages serves only the static Aegis Ops demo; the Python app is not hosted by GitHub Pages.

## Start the dashboard with Docker

The public Aegis Ops dashboard runs without API keys or a `.env` file. With Docker Desktop installed, from this directory run:

```powershell
docker compose up --build
```

Open <http://localhost:3000>. Compose maps host port 3000 to the Nginx container serving `index.html`; it does not show the Nginx welcome page. Stop it with `Ctrl+C`, or run `docker compose down` in another terminal. To choose another host port, copy `.env.example` to `.env` and change `APP_PORT`.

GitHub repository visibility is public. The static app source is an original, single-page implementation with the interactive globe, public hazard feeds, simulated camera schematics, and synthetic ontology explorer. It contains no required secrets. Loading USGS/NASA data requires an internet connection in the browser.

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

