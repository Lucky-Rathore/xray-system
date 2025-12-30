# Quick Start Guide

Get the X-Ray system running in 5 minutes.

## 1. Install Dependencies

### Backend
```bash
cd backend
pip install -r requirements.txt
```

### Frontend
```bash
cd frontend
npm install
```

## 2. Start the Backend

From the `backend/` directory:

```bash
python -m uvicorn api.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Keep this terminal open.

## 3. Start the Frontend

In a **new terminal**, from the `frontend/` directory:

```bash
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
```

## 4. Open the Dashboard

Open your browser to: **http://localhost:3000**

You should see the X-Ray Dashboard with an empty trace list.

## 5. Run the Demo

Click the **"Run Demo Pipeline"** button in the top-right corner of the dashboard.

This will:
1. Execute the competitor selection pipeline
2. Generate a trace with 5 steps
3. Save it to `backend/traces/`
4. Display it in the dashboard

You can also run the demo from the command line:

```bash
cd backend
python demo/competitor_selection.py
```

## 6. Explore the Trace

Click on the trace in the sidebar to view details.

Click the **+** button on each step to expand and see:
- Input data
- Output data
- Reasoning (why the decision was made)
- Metadata (filters, evaluations, etc.)

## Troubleshooting

### Port 8000 already in use
Change the backend port:
```bash
python -m uvicorn api.main:app --reload --port 8001
```

Then update the API_BASE in `frontend/src/App.jsx` to `http://localhost:8001`

### Port 3000 already in use
Vite will automatically use the next available port (3001, 3002, etc.)

### Module not found errors
Make sure you're running commands from the correct directory:
- Backend commands: run from `backend/`
- Frontend commands: run from `frontend/`

### CORS errors
Make sure the backend is running before starting the frontend.

## What's Next?

- Read the full README.md for detailed documentation
- Explore the X-Ray library code in `backend/xray/`
- Try modifying the demo pipeline in `backend/demo/competitor_selection.py`
- Customize the dashboard UI in `frontend/src/`

Enjoy debugging! 🔍
