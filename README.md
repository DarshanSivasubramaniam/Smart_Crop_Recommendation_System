# AI-Based Crop Recommendation System

A comprehensive Streamlit application for recommending crops based on soil and weather inputs, with user authentication, prediction history tracking, and ML model training capabilities.

## 🎯 New Features

### 1. **User Authentication System** 🔐
- **Registration**: Create new user accounts with username, email, and password
- **Login**: Secure login system with password hashing (SHA-256)
- **Session Management**: User sessions are maintained throughout the app
- User data stored in SQLite database (`data/users.db`)

### 2. **Prediction History Tracking** 📋
- **Automatic Saving**: Every prediction is automatically saved to the user's history
- **Detailed Records**: Each prediction stores input parameters, predicted crop, model confidence, and timestamp
- **User-Specific**: Each user has their own isolated prediction history
- **Statistics Dashboard**: View total predictions, unique crops, most predicted crop
- **Crop Analytics**: Chart showing which crops you predict most frequently
- **Export**: Download your entire prediction history as CSV
- **Management**: Clear history if needed

## ✨ All Features

### Prediction 🌱
- Enter soil parameters (N, P, K) and weather data
- Get crop recommendations with probability estimates
- View model confidence scores
- **Automatic history saving!**

### History 📋 (NEW)
- View all past predictions
- Statistics and charts
- Download as CSV
- Clear history option

### Training 🔧
- Train ML models
- Upload custom datasets
- Training metrics and feature importance
- Download models

### Dataset Insights 📊
- Explore distributions
- Correlation analysis
- Permutation importance

## Prerequisites
- Python 3.8+ (recommended)
- git (optional)

## Setup (PowerShell)

1. Navigate to project:
```powershell
cd d:\Sakthi\AI_based_crop
```

2. Activate virtual environment:
```powershell
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:
```powershell
pip install -r requirements.txt
```

## Run the App

```powershell
streamlit run app.py
```

Opens at `http://localhost:8501`

## First Time Usage

1. **Register**: Username, email, password
2. **Login**: Use your credentials
3. **Predict**: Make crop predictions (auto-saved!)

## File Structure

```
AI_based_crop/
├── app.py                      # Main application
├── auth.py                     # Authentication
├── history.py                  # History management
├── requirements.txt            # Dependencies
├── README.md                   # Documentation
├── data/
│   ├── Crop_recommendation.csv
│   ├── users.db               # User database (auto-created)
│   └── predictions.db         # History database (auto-created)
└── models/
    └── crop_model.pkl         # Trained model
```

## Databases

- **users.db**: Stores user accounts with hashed passwords
- **predictions.db**: Stores each user's predictions and statistics

Both databases are automatically created on first use.

## Troubleshooting

**Model not found:**
```powershell
python train_model.py
```

**Import errors:**
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

**Reset databases:**
Delete `data/*.db` files (deletes all users and history)

## Security

- SHA-256 password hashing
- User data isolation
- Session management
- Always logout when done

## Contact
- Developed by Darshan