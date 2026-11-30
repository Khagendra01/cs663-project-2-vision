# Cloud Run backend (copy; the current source is in the app repo)

This folder is an older copy of the Cloud Run backend from the Week 11 lab.
The backend the app uses, and its full README (endpoints, local run,
deploy steps), is in the app repo (repo 1, GitHub B):
https://github.com/Khagendra01/cs663-project-2-app, folder `cloud-run-backend/`.

The code here (`index.js`, `deploy.sh`, `.env.example`) matches that copy,
including the tuned-model default, so a deploy from either folder serves the
same Model B.

## What is deployed

| Item | Value |
|---|---|
| Google Cloud project | `cs663-dog-training` (project number 917815040923) |
| Cloud Run service | `cs663-gemini-service`, region `us-central1` |
| Revision | `cs663-gemini-service-00003-rms` (serving since Nov 30, 2026) |
| URL | https://cs663-gemini-service-917815040923.us-central1.run.app |
| Tuned model (Model B v2) | endpoint `projects/917815040923/locations/us/endpoints/3106533764839243776`, client location `us`, tuning job 2177832170381377536, tuned on dataset v4 |
| Base model (coaching, Model lab) | `gemini-3-flash-preview`, location `global` |
| Credentials | Vertex AI through the service account's ADC; no API key is needed |

The earlier v1 tuned endpoint (`.../endpoints/514008491845746688`, tuning job
1708100736908263424, dataset v3) was the default before Nov 30, 2026. It is
no longer the default anywhere in this code.

## Endpoints

| Endpoint | Model |
|---|---|
| `POST /api/gemini` (alias `/api/base-gemini`) | Base Gemini |
| `POST /api/fine-tuned-gemini` | Fine-tuned Gemini (Model B v2) |
| `GET /health` | Status, for example `{"status":"ok","mockMode":false,...}` |
| `GET /` | Browser test page |

Request body: `{ "prompt": "...", "imageBase64": "...", "mimeType": "image/jpeg" }`.
Response: `{ "text": "..." }`.

## Run or deploy

`index.js` does not load a `.env` file. Export the variables listed in
`.env.example` in your shell, then:

```sh
npm install
npm start          # local, PORT 8080
./deploy.sh        # Cloud Run; defaults are the values in the table above
```
