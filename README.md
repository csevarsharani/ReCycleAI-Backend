# ReCycleAI backend

FastAPI backend for secure image validation, MobileNetV2 waste classification,
category-based recycling guidance, optional Gemini explanations, and MongoDB history.

## Install and run

Windows PowerShell:

```powershell
cd server
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend does not start with a fake model. If `models/waste_classifier.keras`
and `models/class_labels.json` are absent, `/api/v1/analyze` returns `503` with a
clear model-not-ready response.

## Configuration

Copy `.env.example` to `.env`. `CLIENT_ORIGINS` is a JSON array of explicit origins.
Do not use a wildcard with credentials.

- `MONGO_URI`: MongoDB Atlas or local MongoDB connection string.
- `DATABASE_NAME`: database name; defaults to `recycleai`.
- `GEMINI_API_KEY`: optional; the assistant falls back safely when absent.
- `GEMINI_MODEL`: Gemini model name.
- `MODEL_PATH`: trained Keras model path.
- `CLASS_LABELS_PATH`: JSON array in output-index order.
- `MAX_UPLOAD_SIZE_MB`: maximum upload size.
- `MODEL_INPUT_SIZE`: classifier input size.

MongoDB is accessed lazily. The application can start without MongoDB, but history
operations return `503` and the health endpoint reports database availability.

## API

All routes use `/api/v1`.

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Server, database, and model status |
| GET | `/model/status` | Model files, supported categories, input size |
| POST | `/analyze` | Multipart `image`; validates and classifies |
| GET | `/history?page=1&limit=20&category=plastic&search=name` | Paginated history |
| GET | `/history/{id}` | Get one record |
| DELETE | `/history/{id}` | Delete one record |
| POST | `/assistant` | Gemini explanation or safe fallback |

`POST /assistant` body:

```json
{
  "category": "plastic",
  "question": "How should I prepare this item?",
  "context": {
    "prediction": {"category": "plastic", "confidence": 0.96},
    "recycling": {}
  }
}
```

Errors use:

```json
{"success": false, "error": {"code": 503, "message": "..."}}
```

## Dataset and CPU training

Use a license-compatible waste dataset that contains all seven required classes.
For example, obtain a dataset from Kaggle or another public source, verify its
license and data provenance, and confirm that its labels can be mapped to:
`plastic`, `paper`, `cardboard`, `glass`, `metal`, `organic`, `trash`.
Do not download unknown or copyrighted data without checking permission.

Organize images:

```text
dataset/
  train/
    plastic/
    paper/
    cardboard/
    glass/
    metal/
    organic/
    trash/
  validation/
    plastic/
    paper/
    cardboard/
    glass/
    metal/
    organic/
    trash/
```

The training script uses ImageNet-pretrained MobileNetV2 as a frozen feature
extractor, adds a seven-class softmax head, uses categorical cross-entropy,
early stopping, and best-model checkpointing. CPU execution is supported.

```powershell
python scripts/train.py --dataset dataset --batch-size 32 --epochs 20
```

The script writes `models/waste_classifier.keras` and
`models/class_labels.json`. The labels file must remain in the exact category
order shown above.

Evaluate a validation/test dataset:

```powershell
python scripts/evaluate.py --dataset dataset/validation --output evaluation
```

Evaluation writes `classification_report.json` and `confusion_matrix.json`.
The script reports test metrics only; it does not mark mocked results as real
model evaluation.

## Test image classification

After training, start the API and send a JPG, PNG, or WEBP image:

```powershell
curl.exe -F "image=@C:\path\to\item.jpg" http://127.0.0.1:8000/api/v1/analyze
```

The confidence is the actual model softmax output. ImageNet pretrained weights
are never used as waste-category predictions.

## Tests

```powershell
pytest -q
```

Tests mock model and Gemini services and do not require credentials or a trained
model.
