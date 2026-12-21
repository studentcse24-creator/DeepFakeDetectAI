# AI-Based Deepfake Detection System

A full-stack starter project for uploading and inspecting image, video, and audio files.

## Technology stack
- **Notebook:** Jupyter / Google Colab (`project1.ipynb`)
- **Frontend:** Next.js, React, Tailwind CSS
- **Backend:** Python, FastAPI, OpenCV, Pillow, Librosa
- **Database:** MongoDB Atlas (optional for local testing)
- **Deployment:** Vercel (frontend), Render (backend)

## Important model limitation
This is currently a **media inspection starter**, not a validated deepfake classifier. The included notebook uses ImageNet-pretrained EfficientNet-B0 for general image classification and extracts video frames/audio MFCC features. It does not have a model trained to classify deepfakes. The API therefore reports `NOT_DETERMINED` and must not be presented as a real/fake detector until a suitable trained and evaluated model is integrated.

## Project structure
```text
AI-Deepfake-Detection/
├── project1.ipynb
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── globals.css
│   │   └── page.tsx
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.mjs
│   ├── postcss.config.js
│   ├── tailwind.config.ts
│   ├── next-env.d.ts
│   └── .env.example
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── database.py
│   ├── requirements.txt
│   ├── .env.example
│   └── render.yaml (if included)
├── .gitignore
└── README.md
```

## Run the backend locally (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again. API docs: http://127.0.0.1:8000/docs

## Run the frontend locally
Open a second VS Code terminal:
```powershell
cd frontend
npm install
```
Copy `frontend/.env.example` to `frontend/.env.local` and set `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`, then run:
```powershell
npm run dev
```
Open http://localhost:3000

## MongoDB Atlas (optional)
Copy `backend/.env.example` to `backend/.env` and set `MONGODB_URI` to your Atlas connection string. Keep credentials private; never commit `.env` files. Configure the Atlas network access rules and database user before connecting.

## Deploy
1. Push this repository to GitHub.
2. **Render:** create a Web Service from the repository, set Root Directory to `backend`, Build Command to `pip install -r requirements.txt`, and Start Command to `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Set backend environment variables on Render: `MONGODB_URI` (optional), `DATABASE_NAME=deepfake_detection`, `FRONTEND_ORIGIN=https://YOUR-VERCEL-DOMAIN`, and `MAX_UPLOAD_MB=50`.
4. **Vercel:** import the same repository, set Root Directory to `frontend`, and add `NEXT_PUBLIC_API_URL=https://YOUR-RENDER-SERVICE.onrender.com`.
5. Redeploy the Vercel app after setting the environment variable.

## Security and privacy
Uploads may contain sensitive media. This starter processes temporary uploads and stores analysis metadata, not the original media. Review the code, access controls, retention requirements, and applicable privacy rules before public deployment.
