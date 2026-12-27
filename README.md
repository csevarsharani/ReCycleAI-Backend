# ReCycleAI – AI Waste Classification Backend

The ReCycleAI backend is a Python-based REST API built with FastAPI. It powers the AI waste classification platform by processing uploaded images, predicting waste categories using a MobileNetV2 deep learning model, and providing recycling recommendations.

## 🌐 Deployment

- **Live Backend:** https://recycleai-backend-1.onrender.com
- **Interactive API Documentation:** https://recycleai-backend-1.onrender.com/docs
- **Frontend Application:** https://re-cycle-ai-frontend.vercel.app/

## ✨ Features

- AI-powered waste image classification.
- Seven supported waste categories.
- MobileNetV2 transfer learning architecture.
- Image validation and preprocessing.
- Category-specific recycling recommendations.
- Environmental impact information.
- AI-powered recycling assistant using Google Gemini.
- MongoDB-based analysis history.
- RESTful API architecture.
- Interactive Swagger API documentation.

## 🧠 Machine Learning Model

The backend uses MobileNetV2 with transfer learning for image classification.

| Parameter | Details |
|---|---|
| Architecture | MobileNetV2 |
| Framework | TensorFlow / Keras |
| Input Shape | 224 × 224 × 3 |
| Output Classes | 7 |
| Test Accuracy | Approximately 90.46% |

### Supported Waste Categories

1. Plastic
2. Paper
3. Cardboard
4. Glass
5. Metal
6. Organic
7. Trash

The model predicts the dominant waste category in an uploaded image. It does not currently perform multi-object detection.

## 🛠️ Technology Stack

- **Language:** Python
- **API Framework:** FastAPI
- **Machine Learning:** TensorFlow, Keras
- **Model Architecture:** MobileNetV2
- **Database:** MongoDB Atlas
- **AI Integration:** Google Gemini API
- **Image Processing:** Pillow, NumPy
- **Server:** Uvicorn
- **Deployment:** Render

## 🏗️ Backend Architecture

```text
Client Request
     |
     v
FastAPI Application
     |
     v
API Router
     |
     +----> Health Endpoint
     |
     +----> Image Analysis Endpoint
     |          |
     |          v
     |      Image Validation
     |          |
     |          v
     |      Preprocessing
     |          |
     |          v
     |      MobileNetV2 Model
     |          |
     |          v
     |      Prediction Result
     |          |
     |          v
     |      Recycling Guidance
     |
     +----> Analysis History
     |
     +----> Gemini AI Assistant
     |
     v
MongoDB Atlas
```

## 📂 Project Structure

```text
server/
|
|-- app/
|   |-- api/
|   |   |-- endpoints/
|   |   |   |-- health.py
|   |   |   |-- analyze.py
|   |   |   |-- history.py
|   |   |   |-- assistant.py
|   |   |-- router.py
|   |
|   |-- core/
|   |-- services/
|   |-- ml/
|   |-- db/
|   |
|   |-- main.py
|
|-- models/
|   |-- waste_classifier.keras
|
|-- scripts/
|-- requirements.txt
|-- .env.example
|-- .python-version
```

*Note: Folder names and files may vary slightly with the current implementation.*

## 🔌 API Endpoints

Base URL:

```text
https://recycleai-backend-1.onrender.com
```

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Check backend health |
| GET | `/api/v1/model/status` | Check ML model status |
| POST | `/api/v1/analyze` | Classify uploaded waste image |
| POST | `/api/v1/assistant` | Ask recycling-related questions |

### Image Analysis

**Endpoint:**

```http
POST /api/v1/analyze
```

Content type:

```text
multipart/form-data
```

Request field:

```text
image
```

The endpoint validates the uploaded image, preprocesses it, runs model inference, and returns the classification result with recycling information.

### API Documentation

Explore and test all available endpoints through Swagger UI:

https://recycleai-backend-1.onrender.com/docs

## 🚀 Run Backend Locally

### 1. Clone the repository

```bash
git clone https://github.com/csevarsharani/ReCycleAI-Backend.git
```

### 2. Navigate to backend

```bash
cd ReCycleAI-Backend
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure the required values for:

- MongoDB connection
- Gemini API key
- Allowed frontend origins

Never commit real API keys or database credentials.

### 7. Start the API server

```bash
python -m uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## 📊 Model Performance

The trained model achieved approximately 90.46% test accuracy on the prepared dataset.

Actual predictions may vary depending on image quality, lighting, background, and real-world waste variations.

## 🔐 Security & Reliability

- Environment-based configuration.
- Image input validation.
- CORS configuration.
- Separation of API routes and service logic.
- Database connectivity checks.
- Dedicated model-loading and inference components.

## 🔮 Future Improvements

- Real-time multi-object waste detection.
- Improved robustness on real-world images.
- Expanded waste categories.
- Advanced analytics and environmental reporting.
- Optimized model inference and response time.

## 👩‍💻 Developer

**Varsha Rani**

Computer Science Engineering | Full Stack Developer

- GitHub: https://github.com/csevarsharani

## 🔗 Related Repository

**Frontend:** https://github.com/csevarsharani/ReCycleAI-Frontend

**Live Application:** https://re-cycle-ai-frontend.vercel.app/

---

*ReCycleAI – Using Artificial Intelligence to make waste classification and recycling smarter.*