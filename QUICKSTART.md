# Quick Start Guide

## Getting Started in 3 Steps

### Step 1: Start the App
```powershell
cd d:\Sakthi\AI_based_crop
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

### Step 2: Register Your Account
On the login page:
- Enter **Username** (min 3 characters)
- Enter **Email** (must be valid format)
- Enter **Password** (min 6 characters)
- Click **Register**

### Step 3: Login & Make Predictions
- Login with your credentials
- Adjust parameters in the sidebar:
  - **N, P, K**: Soil nitrogen, phosphorus, potassium
  - **Temperature**: In °C
  - **Humidity**: Percentage (0-100%)
  - **pH**: Soil pH (0-14)
  - **Rainfall**: In mm
- Click **🔍 Recommend Crop**
- **Your prediction is automatically saved!**

## Using the Tabs

### 🌱 Prediction Tab
- Make crop recommendations
- See model confidence scores
- View top 3 recommended crops

### 📋 History Tab (NEW!)
- View all your past predictions
- See statistics about your predictions
- Most predicted crops chart
- Download history as CSV
- Clear history if needed

### 🔧 Training Tab
- Train your own ML models
- Upload custom datasets
- Download trained models

### 📊 Dataset Insights Tab
- Explore data distributions
- View correlation patterns
- Compare your inputs with dataset

## Tips

✨ **Use Presets**: Click preset buttons to quickly fill parameters
📊 **Check History**: See all your predictions anytime
💾 **Download**: Export your history as CSV for analysis
🎨 **Customize Colors**: Pick your own theme colors in the sidebar

## Key Features

✅ **Secure Login**: Your password is hashed for security
✅ **Private History**: Each user has their own prediction history
✅ **Auto-Save**: Predictions saved automatically
✅ **Export Data**: Download predictions as CSV
✅ **Statistics**: Track your prediction patterns

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Model not found" | Run `python train_model.py` first |
| Can't login | Check username/password exactly |
| History not showing | Make sure you're logged in with correct user |
| Import errors | Run `pip install -r requirements.txt` again |

## Database Files

The app creates two databases in the `data/` folder:

1. **users.db** - Stores your account information
2. **predictions.db** - Stores your prediction history

These are created automatically on first use.

**⚠️ Warning**: Deleting these files will delete all accounts and history!

## Making Multiple Predictions

1. Login once
2. Make a prediction
3. Change parameters
4. Make another prediction
5. **All saved to your history automatically!**
6. Go to History tab to see all your predictions

## Sharing Data

1. Go to History tab
2. Click "📥 Download History (CSV)"
3. Share the CSV file with others
4. They can open it in Excel, Google Sheets, etc.

## Account Management

- **Login**: Use whenever you open the app
- **Logout**: Click 🚪 Logout button in sidebar
- **Change Password**: Currently not supported (delete account and register new one)
- **Delete Account**: Delete the users.db file and register again

---

**Happy Crop Predicting! 🌾**
