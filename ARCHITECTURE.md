# System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Streamlit Frontend                       │
│                        (app.py - Main UI)                        │
└────────────────┬──────────────────────────────────────────┬─────┘
                 │                                          │
         ┌───────▼────────┐                       ┌────────▼──────┐
         │   Login Page   │                       │   Main App    │
         │  - Register    │                       │  - Predict    │
         │  - Login       │                       │  - History    │
         └────────────────┘                       │  - Train      │
                 │                                │  - Insights   │
                 │                                └───────┬───────┘
                 │                                        │
         ┌───────▼────────────────────────────────────────▼──────┐
         │         Authentication & History Layer                 │
         │  ┌──────────────┐          ┌─────────────────────┐   │
         │  │  auth.py     │          │   history.py        │   │
         │  │ AuthManager  │          │ HistoryManager      │   │
         │  │              │          │                     │   │
         │  │ - register   │          │ - save_prediction   │   │
         │  │ - login      │          │ - get_history       │   │
         │  │ - validate   │          │ - get_statistics    │   │
         │  │ - hash_pass  │          │ - delete_pred       │   │
         │  │ - user_exist │          │ - clear_history     │   │
         │  └──────────────┘          │ - export_csv        │   │
         │                            └─────────────────────┘   │
         └────────────┬─────────────────────────────┬────────────┘
                      │                             │
          ┌───────────▼──────────┐    ┌────────────▼──────────┐
          │   users.db           │    │  predictions.db       │
          │  (SQLite Database)   │    │ (SQLite Database)     │
          │                      │    │                       │
          │ ┌──────────────────┐ │    │ ┌──────────────────┐  │
          │ │ users table      │ │    │ │ predictions      │  │
          │ │ - id             │ │    │ │ - id             │  │
          │ │ - username       │ │    │ │ - user_id        │  │
          │ │ - email          │ │    │ │ - predicted_crop │  │
          │ │ - password_hash  │ │    │ │ - n, p, k        │  │
          │ │ - created_at     │ │    │ │ - temperature... │  │
          │ │ - last_login     │ │    │ │ - confidence     │  │
          │ └──────────────────┘ │    │ │ - created_at     │  │
          │                      │    │ └──────────────────┘  │
          └──────────────────────┘    │                       │
                                      │ ┌──────────────────┐  │
                                      │ │ crop_stats table │  │
                                      │ │ - id             │  │
                                      │ │ - user_id        │  │
                                      │ │ - crop_name      │  │
                                      │ │ - pred_count     │  │
                                      │ │ - last_predicted │  │
                                      │ └──────────────────┘  │
                                      │                       │
                                      └───────────────────────┘
```

## Data Flow Diagrams

### User Registration Flow
```
User Input
    │
    ▼
validate_input()
    │
    ├─ Check username length ─────► Return error if invalid
    │
    ├─ Check email format ────────► Return error if invalid
    │
    └─ Check password length ─────► Return error if invalid
    │
    ▼
hash_password()
    │
    ▼
INSERT INTO users (username, email, password_hash)
    │
    ├─ Username unique? ──────────► Return "username exists" error
    │
    └─ Email unique? ─────────────► Return "email exists" error
    │
    ▼
Success ✓
```

### User Login Flow
```
User Input (username, password)
    │
    ▼
hash_password(input_password)
    │
    ▼
SELECT FROM users WHERE username = ?
    │
    ├─ User not found ─────────► Return "Invalid credentials" error
    │
    ▼
Compare hashes
    │
    ├─ Hashes don't match ─────► Return "Invalid credentials" error
    │
    ▼
UPDATE users SET last_login = NOW()
    │
    ▼
Return user_id to session
    │
    ▼
Success ✓
```

### Prediction & Save Flow
```
User Adjusts Parameters
    │
    ▼
Click "🔍 Recommend Crop"
    │
    ▼
Model Predicts
    │
    ├─ Get prediction
    │
    └─ Get probability/confidence
    │
    ▼
Extract Confidence
    │ (probability of predicted crop)
    │
    ▼
INSERT INTO predictions (
    user_id, predicted_crop, n, p, k,
    temperature, humidity, ph, rainfall,
    confidence, created_at
)
    │
    ▼
UPDATE crop_stats (
    prediction_count++,
    last_predicted = NOW()
)
    │
    ├─ If crop exists: UPDATE
    │
    └─ If new crop: INSERT
    │
    ▼
Success ✓ ─────────────────► Display confirmation
```

### History Retrieval Flow
```
User Views History Tab
    │
    ▼
get_user_history(user_id)
    │
    ▼
SELECT * FROM predictions 
WHERE user_id = ? 
ORDER BY created_at DESC 
LIMIT 100
    │
    ▼
get_crop_statistics(user_id)
    │
    ▼
SELECT crop_name, prediction_count, last_predicted 
FROM crop_stats 
WHERE user_id = ? 
ORDER BY prediction_count DESC
    │
    ▼
Display on UI:
├─ Statistics (count, unique crops, most predicted)
├─ Bar chart (top 10 crops)
└─ Detailed table (all predictions)
```

## Component Interaction Diagram

```
┌──────────────────────────────────────────────────────────┐
│                   Streamlit App (app.py)                 │
│                                                            │
│  ┌────────────────────────────────────────────────────┐  │
│  │  Login/Register Page                               │  │
│  │  ├─ Text inputs (username, email, password)       │  │
│  │  └─ Buttons (Register, Login)                     │  │
│  └────────┬───────────────────────────────┬───────────┘  │
│           │                               │              │
│           │ auth_manager.register_user()  │              │
│           │ auth_manager.login_user()     │              │
│           │                               │              │
│  ┌────────▼───────────────────────────────▼───────────┐  │
│  │  Main App (4 Tabs)                                 │  │
│  │                                                     │  │
│  │  Tab 1: Prediction                                 │  │
│  │  ├─ Input parameters in sidebar                   │  │
│  │  ├─ Click "Recommend"                            │  │
│  │  └─ history_manager.save_prediction()            │  │
│  │                                                    │  │
│  │  Tab 2: History                                   │  │
│  │  ├─ history_manager.get_user_history()           │  │
│  │  ├─ history_manager.get_crop_statistics()        │  │
│  │  ├─ Display charts & table                       │  │
│  │  ├─ history_manager.export_history_to_csv()      │  │
│  │  └─ history_manager.clear_user_history()         │  │
│  │                                                    │  │
│  │  Tab 3: Training                                  │  │
│  │  └─ Train ML models                              │  │
│  │                                                    │  │
│  │  Tab 4: Dataset Insights                         │  │
│  │  └─ Explore data patterns                        │  │
│  │                                                    │  │
│  │  Logout Button                                    │  │
│  │  └─ Clear session state                          │  │
│  └────────────────────────────────────────────────────┘  │
│                                                            │
└──────────────────────────────────────────────────────────┘
         │                                    │
         │ Uses                               │ Uses
         │                                    │
    ┌────▼─────────────┐              ┌──────▼──────────┐
    │   auth.py        │              │  history.py     │
    │  AuthManager     │              │ HistoryManager  │
    │                  │              │                 │
    │  • register_user │              │ • save_prediction
    │  • login_user    │              │ • get_user_history
    │  • user_exists   │              │ • get_crop_statistics
    │  • get_user_id   │              │ • delete_prediction
    │  • hash_password │              │ • clear_user_history
    │                  │              │ • export_history_to_csv
    └────┬─────────────┘              └────┬─────────────┘
         │                                  │
         └──────────┬──────────────────────┘
                    │
          ┌─────────▼──────────────────┐
          │   SQLite Databases         │
          │                            │
          │  ├─ users.db              │
          │  │  ├─ users table        │
          │  │  └─ Relationships      │
          │  │                        │
          │  └─ predictions.db        │
          │     ├─ predictions table  │
          │     └─ crop_stats table   │
          │                          │
          └────────────────────────────┘
```

## State Management

### Session State Variables
```python
st.session_state = {
    "logged_in": False,              # Authentication flag
    "username": None,                # Current username
    "user_id": None,                # Current user ID
    
    # Input parameters (sidebar form)
    "N": 50,
    "P": 50,
    "K": 50,
    "temperature": 25.0,
    "humidity": 60.0,
    "ph": 6.5,
    "rainfall": 100.0,
    
    # Confirmation flags
    "confirm_clear": False,          # Clear history confirmation
    
    # ML Model (can be in-session)
    "MODEL": trained_model,          # Optional custom model
    "TRAIN_DF": dataframe,          # Training data used
    "TRAIN_METRICS": {...}          # Training metrics
}
```

### Persistent Data
```
Databases (Persistent across sessions):
├─ data/users.db
│  └─ Survives app restarts
│     └─ Users must re-authenticate
│        └─ Passwords never stored in session
│
└─ data/predictions.db
   └─ Survives app restarts
      └─ Data always available after login
         └─ Properly isolated by user_id
```

## Security Architecture

```
┌──────────────────────────────────────┐
│     User Input (Registration)        │
│   (username, email, password)        │
└─────────────┬────────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Input Validation   │
    │ - Min length checks │
    │ - Format validation │
    │ - Uniqueness check  │
    └─────────┬───────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Password Hashing   │
    │   SHA-256 (one-way) │
    └─────────┬───────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Store in Database  │
    │  (password_hash)    │
    │  NOT plaintext      │
    └────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  During Login       │
    │                     │
    │ 1. Hash input pwd   │
    │ 2. Compare hashes   │
    │ 3. Set session      │
    │ 4. NOT store pwd    │
    └────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Data Isolation     │
    │                     │
    │ All queries use     │
    │ WHERE user_id = ?   │
    │                     │
    │ Each user only      │
    │ sees own data       │
    └────────────────────┘
```

## File Organization

```
d:\Sakthi\AI_based_crop\
│
├── Python Scripts
│   ├── app.py ..................... Main Streamlit application
│   ├── auth.py .................... Authentication module
│   ├── history.py ................. History tracking module
│   ├── train_model.py ............. Model training script
│   ├── train_model_new.py ......... Alternative trainer
│   └── test_streamlit.py .......... Testing file
│
├── Configuration & Documentation
│   ├── requirements.txt ........... Python dependencies
│   ├── README.md .................. Main documentation
│   ├── QUICKSTART.md .............. Getting started guide
│   ├── TESTING_GUIDE.md ........... Test procedures
│   ├── API_REFERENCE.md ........... API documentation
│   └── IMPLEMENTATION_SUMMARY.md .. Technical details
│
├── Data Directory
│   ├── Crop_recommendation.csv .... Training dataset
│   ├── users.db ................... User accounts (auto-created)
│   └── predictions.db ............. Prediction history (auto-created)
│
├── Models Directory
│   ├── crop_model.pkl ............. Trained ML model
│   └── metadata.json .............. Model metadata
│
└── Cache Directory
    └── __pycache__/ ............... Python cache
```

## Deployment Architecture

### Single User (Development)
```
┌─────────────┐
│  Browser    │
└──────┬──────┘
       │ localhost:8501
       ▼
┌─────────────────┐
│  Streamlit App  │
│   (app.py)      │
└────────┬────────┘
         │
    ┌────┴────┐
    │          │
    ▼          ▼
auth.py    history.py
    │          │
    └────┬─────┘
         │
    ┌────┴────────────┐
    │                 │
    ▼                 ▼
users.db      predictions.db
(SQLite)      (SQLite)
```

### Multi-User (Production Recommended)
```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Browser 1  │  │   Browser 2  │  │   Browser N  │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       └─────────────────┼─────────────────┘
                         │ HTTPS
                         ▼
              ┌──────────────────────┐
              │  Streamlit Server    │
              │  (app.py with SSL)   │
              └──────────┬───────────┘
                         │
                    ┌────┴────┐
                    │          │
                    ▼          ▼
                auth.py     history.py
                    │          │
                    └────┬─────┘
                         │
              ┌──────────┴──────────┐
              │                     │
              ▼                     ▼
         PostgreSQL          PostgreSQL
         (users table)       (predictions table)
         (Production DB)     (Production DB)
```

## Error Handling Strategy

```
User Action
    │
    ▼
Try to execute operation
    │
    ├─ Validation Error ────────► User-friendly message
    │  (e.g., "Password too short")
    │
    ├─ Database Error ──────────► Log + Generic message
    │  (e.g., "Database connection failed")
    │
    ├─ Authentication Error ───► "Invalid credentials"
    │
    └─ Unexpected Error ───────► Log + "An error occurred"
                                 Report to user with details
```

---

**System Architecture Complete** ✅
