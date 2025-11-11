import streamlit as st
from pathlib import Path
import numpy as np
import pandas as pd
import pickle
import os
from auth import AuthManager
from history import HistoryManager

# Initialize auth and history managers
auth_manager = AuthManager()
history_manager = HistoryManager()

# --- Page config ---
st.set_page_config(
    page_title="Crop Recommendation 🌾",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def load_model(model_path: str = "models/crop_model.pkl"):
    """Load and cache the ML model. Returns None if model not found."""
    import pickle
    p = Path(model_path)
    if not p.exists():
        return None
    with open(p, "rb") as f:
        return pickle.load(f)


@st.cache_data(ttl=60 * 60)
def load_data(csv_path: str = "data/Crop_recommendation.csv") -> pd.DataFrame:
    p = Path(csv_path)
    if not p.exists():
        return pd.DataFrame()
    # Try utf-8 first, fall back to cp1252 (common on Windows)
    try:
        return pd.read_csv(p)
    except UnicodeDecodeError:
        try:
            return pd.read_csv(p, encoding='cp1252')
        except Exception:
            # Last resort: read with latin1 to avoid crashes (may mangle characters)
            return pd.read_csv(p, encoding='latin1')


MODEL = load_model()
DATA = load_data()


def inject_css(primary='#0ea5a4', accent='#10b981'):
    """Inject a small, colourful CSS theme that respects the chosen primary/accent colors."""
    css = f"""
    <style>
    :root {{ --primary: {primary}; --accent: {accent}; }}
    .stApp {{ background: linear-gradient(180deg, #f7fffb 0%, #ffffff 100%); color: #06383b }}
    .header {{ background: linear-gradient(90deg, var(--primary), var(--accent)); padding: 18px; border-radius:12px; color: white; display:flex; justify-content:space-between; align-items:center }}
    .brand-badge {{ font-size:0.9rem; opacity:0.95; padding:6px 10px; border-radius:8px; background: rgba(255,255,255,0.08) }}
    h1, h2, h3 {{ color: #06383b; margin:0 }}
    .stButton>button {{ background-color: var(--accent); color: white; border-radius: 8px; padding: 8px 16px; box-shadow: 0 2px 6px rgba(16,24,40,0.06); }}
    .stButton>button:hover {{ opacity: 0.95 }}
    .card {{ border-radius:12px; padding:14px; background: #ffffff; box-shadow: 0 6px 18px rgba(16,24,40,0.06); }}
    .metric-container .stMetric {{ background: transparent }}
    .small-muted {{ color: #475569; font-size:0.9rem }}
    .auth-container {{ background: linear-gradient(135deg, var(--primary), var(--accent)); padding: 30px; border-radius: 12px; color: white; }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def show_login_page():
    """Show login and registration page."""
    primary = '#0ea5a4'
    accent = '#10b981'
    inject_css(primary=primary, accent=accent)
    
    st.markdown("<div class='header'><h1>🌾 AI Crop Recommender</h1><p>Login to get started</p></div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔐 Login")
        with st.form("login_form"):
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            login_btn = st.form_submit_button("Login", use_container_width=True)
        
        if login_btn:
            if username and password:
                success, message = auth_manager.login_user(username, password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.user_id = auth_manager.get_user_id(username)
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("Please enter both username and password.")
    
    with col2:
        st.markdown("### 📝 Register")
        with st.form("register_form"):
            reg_username = st.text_input("Username", key="reg_username")
            reg_email = st.text_input("Email", key="reg_email")
            reg_password = st.text_input("Password", type="password", key="reg_password")
            reg_confirm = st.text_input("Confirm Password", type="password", key="reg_confirm")
            register_btn = st.form_submit_button("Register", use_container_width=True)
        
        if register_btn:
            if not all([reg_username, reg_email, reg_password, reg_confirm]):
                st.warning("Please fill in all fields.")
            elif reg_password != reg_confirm:
                st.error("Passwords do not match.")
            else:
                success, message = auth_manager.register_user(reg_username, reg_email, reg_password)
                if success:
                    st.success(message)
                    st.info("Now you can login with your credentials!")
                else:
                    st.error(message)


@st.cache_data(ttl=60 * 5)
def compute_dataset_stats(df: pd.DataFrame, params: list):
    """Precompute distributions and correlation to speed up repeated plotting."""
    stats = {}
    for p in params:
        if p in df.columns:
            arr = pd.to_numeric(df[p], errors='coerce').dropna()
            stats[p] = {
                'count': int(len(arr)),
                'min': float(arr.min()) if not arr.empty else None,
                'max': float(arr.max()) if not arr.empty else None,
                'median': float(arr.median()) if not arr.empty else None,
                'q1': float(arr.quantile(0.25)) if not arr.empty else None,
                'q3': float(arr.quantile(0.75)) if not arr.empty else None,
            }
    try:
        corr = df[params].corr()
    except Exception:
        corr = pd.DataFrame()
    stats['corr'] = corr
    return stats


def download_button_df(df: pd.DataFrame, label: str = "Download CSV", file_name: str = "data.csv"):
    b = df.to_csv(index=False).encode('utf-8')
    return st.download_button(label=label, data=b, file_name=file_name, mime='text/csv')


def main():
    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = None
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    
    # Show login page if not logged in
    if not st.session_state.logged_in:
        show_login_page()
        return
    
    # Main app for logged-in users
    primary = '#0ea5a4'
    accent = '#10b981'
    inject_css(primary=primary, accent=accent)
    
    st.markdown(f"<div class='header'><h1>🌾 AI Crop Recommender</h1><p>Welcome, {st.session_state.username}!</p></div>", unsafe_allow_html=True)

    # Sidebar with logout
    st.sidebar.header("🧾 Input Parameters")
    st.sidebar.markdown("Choose a color theme and enter input parameters below.")
    
    # Logout button
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.user_id = None
            st.rerun()
    
    with col2:
        st.write("")  # Placeholder for alignment

    primary = st.sidebar.color_picker("Primary color", value="#0ea5a4")
    accent = st.sidebar.color_picker("Accent color", value="#10b981")
    inject_css(primary=primary, accent=accent)

    st.sidebar.markdown("---")

    # Presets to quickly fill inputs
    preset = st.sidebar.selectbox("Presets", ["Custom", "Fertile (High NPK)", "Sandy (Low moisture)", "Clay (High moisture)"], index=0)
    if st.sidebar.button("Apply preset"):
        if preset == "Fertile (High NPK)":
            st.session_state.update({"N": 140, "P": 90, "K": 120, "temperature": 27.0, "humidity": 65.0, "ph": 6.8, "rainfall": 120.0})
        elif preset == "Sandy (Low moisture)":
            st.session_state.update({"N": 40, "P": 30, "K": 20, "temperature": 30.0, "humidity": 30.0, "ph": 6.0, "rainfall": 20.0})
        elif preset == "Clay (High moisture)":
            st.session_state.update({"N": 80, "P": 70, "K": 90, "temperature": 22.0, "humidity": 80.0, "ph": 7.2, "rainfall": 180.0})

    # Ensure session state defaults exist so number_inputs reflect them
    defaults = {"N": 50, "P": 50, "K": 50, "temperature": 25.0, "humidity": 60.0, "ph": 6.5, "rainfall": 100.0}
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    with st.sidebar.form(key="input_form"):
        N = st.number_input("Nitrogen (N)", min_value=0, max_value=200, value=st.session_state.get("N", 50), step=1, key="N")
        P = st.number_input("Phosphorus (P)", min_value=0, max_value=200, value=st.session_state.get("P", 50), step=1, key="P")
        K = st.number_input("Potassium (K)", min_value=0, max_value=200, value=st.session_state.get("K", 50), step=1, key="K")
        temperature = st.number_input("Temperature (°C)", min_value=0.0, max_value=50.0, value=st.session_state.get("temperature", 25.0), step=0.5, key="temperature")
        humidity = st.number_input("Humidity (%)", min_value=0.0, max_value=100.0, value=st.session_state.get("humidity", 60.0), step=0.5, key="humidity")
        ph = st.number_input("Soil pH", min_value=0.0, max_value=14.0, value=st.session_state.get("ph", 6.5), step=0.1, key="ph")
        rainfall = st.number_input("Rainfall (mm)", min_value=0.0, max_value=300.0, value=st.session_state.get("rainfall", 100.0), step=1.0, key="rainfall")
        submitted = st.form_submit_button("🔍 Recommend Crop")

    # Initialize variables used in tabs
    train_clicked = False
    download_model = False

    # Add Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Prediction 🌱", "History 📋", "Training 🔧", "Dataset Insights 📊"])
    
    # Initialize confirmation state for clear history
    if "confirm_clear_history" not in st.session_state:
        st.session_state.confirm_clear_history = False
    
    # Tab 1: Prediction
    with tab1:
        st.markdown("### Prediction 🌱")
        if MODEL is None:
            st.warning("Model not found. Run `python train_model.py` to generate the model, then refresh (Ctrl+R).")
        else:
            if submitted:
                input_data = np.array([[N, P, K, temperature, humidity, ph, rainfall]])
                cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
                input_df = pd.DataFrame(input_data, columns=cols)
                try:
                    model_for_pred = st.session_state.get("MODEL", MODEL)
                    prediction = model_for_pred.predict(input_df)[0]
                except Exception as e:
                    st.error(f"Prediction failed: {e}")
                    prediction = None

                if prediction is not None:
                    st.success(f"🌱 Recommended Crop: **{str(prediction).capitalize()}**")

                    # Extract confidence
                    confidence = None
                    if hasattr(model_for_pred, "predict_proba"):
                        proba = model_for_pred.predict_proba(input_df)[0]
                        crops = getattr(model_for_pred, "classes_", None)
                        if crops is None:
                            crops = [f"class_{i}" for i in range(len(proba))]
                        if len(crops) != len(proba):
                            minlen = min(len(crops), len(proba))
                            crops = list(crops)[:minlen]
                            proba = proba[:minlen]
                        
                        # Get confidence of predicted crop
                        pred_idx = list(crops).index(prediction) if prediction in crops else 0
                        confidence = float(proba[pred_idx])
                        
                        df = pd.DataFrame({"Crop": crops, "Probability (%)": np.round(proba * 100, 2)})
                        df = df.sort_values("Probability (%)", ascending=False)
                        st.markdown("#### Model Confidence")
                        st.dataframe(df, hide_index=True, use_container_width=True)

                        # Friendly horizontal bar with top-3 emphasized
                        import plotly.express as px
                        topn = df.head(6).copy()
                        fig = px.bar(topn, x="Probability (%)", y="Crop", orientation="h",
                                     color="Probability (%)", color_continuous_scale=[primary, accent])
                        fig.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=0, r=0, t=20, b=20), height=320)
                        st.plotly_chart(fig, use_container_width=True)

                        # Show top-3 as small metric cards for quick scanning
                        with st.container():
                            small = df.head(3)
                            cols_metrics = st.columns(len(small))
                            for c, (_, row) in zip(cols_metrics, small.iterrows()):
                                c.metric(label=str(row['Crop']).capitalize(), value=f"{row['Probability (%)']}%")
                    else:
                        st.info("ℹ️ This model does not provide probability estimates.")

                    # Save prediction to history
                    params_dict = {
                        "N": N, "P": P, "K": K, "temperature": temperature, 
                        "humidity": humidity, "ph": ph, "rainfall": rainfall
                    }
                    success = history_manager.save_prediction(
                        st.session_state.user_id,
                        str(prediction),
                        params_dict,
                        confidence
                    )
                    if success:
                        st.info("✅ Prediction saved to your history!")
                    else:
                        st.warning("⚠️ Failed to save prediction to history.")

    # Tab 2: Prediction History
    with tab2:
        st.markdown("### 📋 Your Prediction History")
        
        user_history = history_manager.get_user_history(st.session_state.user_id, limit=100)
        
        if user_history:
            # Display stats
            st.markdown("#### 📊 Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Predictions", len(user_history))
            
            crop_stats = history_manager.get_crop_statistics(st.session_state.user_id)
            with col2:
                st.metric("Unique Crops", len(crop_stats))
            
            if crop_stats:
                most_common = max(crop_stats.items(), key=lambda x: x[1]["count"])
                with col3:
                    st.metric("Most Predicted", most_common[0], f"{most_common[1]['count']} times")
            
            # Most predicted crops
            st.markdown("#### 🌾 Most Predicted Crops")
            if crop_stats:
                crop_df = pd.DataFrame([
                    {"Crop": crop, "Times Predicted": stats["count"], "Last Predicted": stats["last_predicted"]}
                    for crop, stats in crop_stats.items()
                ]).sort_values("Times Predicted", ascending=False)
                
                import plotly.express as px
                fig = px.bar(crop_df.head(10), x="Times Predicted", y="Crop", orientation="h",
                             color="Times Predicted", color_continuous_scale=[primary, accent])
                st.plotly_chart(fig, use_container_width=True)
            
            # Full history table
            st.markdown("#### 📝 Detailed History")
            if user_history:
                history_df = pd.DataFrame(user_history)
                
                # Select and rename columns
                cols_to_show = ['id', 'created_at', 'predicted_crop', 'n', 'p', 'k', 'temperature', 'humidity', 'ph', 'rainfall', 'confidence']
                available_cols = [col for col in cols_to_show if col in history_df.columns]
                history_df = history_df[available_cols]
                
                # Rename columns
                col_mapping = {
                    'created_at': 'Date',
                    'predicted_crop': 'Crop',
                    'n': 'N',
                    'p': 'P',
                    'k': 'K',
                    'temperature': 'Temp(°C)',
                    'humidity': 'Humidity(%)',
                    'ph': 'pH',
                    'rainfall': 'Rainfall(mm)',
                    'confidence': 'Confidence'
                }
                history_df.rename(columns={k: v for k, v in col_mapping.items() if k in history_df.columns}, inplace=True)
                
                # Format confidence
                if 'Confidence' in history_df.columns:
                    history_df['Confidence'] = history_df['Confidence'].apply(
                        lambda x: f"{x*100:.1f}%" if pd.notna(x) else "N/A"
                    )
                
                # Display table
                st.dataframe(history_df.sort_values('Date', ascending=False), use_container_width=True, hide_index=True)
                
                # Delete individual predictions
                st.markdown("#### 🗑️ Delete Individual Predictions")
                col1, col2 = st.columns([2, 1])
                with col1:
                    selected_idx = st.selectbox(
                        "Select a prediction to delete",
                        options=range(len(user_history)),
                        format_func=lambda idx: f"{user_history[idx]['predicted_crop']} - {user_history[idx]['created_at']}"
                    )
                with col2:
                    if st.button("🗑️ Delete Selected", use_container_width=True, key="delete_pred_btn"):
                        pred_id = user_history[selected_idx].get('id')
                        if pred_id:
                            if history_manager.delete_prediction(pred_id, st.session_state.user_id):
                                st.success(f"✅ Deleted prediction")
                                st.rerun()
                            else:
                                st.error("Failed to delete prediction")
            else:
                st.info("📋 No prediction history yet. Make some predictions to see them here!")
            
            # Download history
            st.markdown("#### 📥 Download History")
            csv_data = history_manager.export_history_to_csv(st.session_state.user_id)
            if csv_data:
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv_data,
                    file_name=f"predictions_history_{st.session_state.username}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            # Clear all history
            st.markdown("#### ⚠️ Clear All Predictions")
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("🗑️ Clear All", use_container_width=True, key="clear_history_btn"):
                    st.session_state.confirm_clear_history = True
            
            if st.session_state.confirm_clear_history:
                with col2:
                    if st.button("✅ Confirm", use_container_width=True, key="confirm_delete_btn"):
                        if history_manager.clear_user_history(st.session_state.user_id):
                            st.session_state.confirm_clear_history = False
                            st.success("✅ All history cleared!")
                            st.rerun()
                        else:
                            st.error("Failed to clear history.")
                
                with col3:
                    if st.button("❌ Cancel", use_container_width=True, key="cancel_delete_btn"):
                        st.session_state.confirm_clear_history = False
                        st.rerun()
                
                st.warning("⚠️ This cannot be undone! All predictions will be deleted permanently.")
        else:
            st.info("📭 No predictions yet. Start by making a prediction in the 'Prediction' tab!")

    # Tab 3: Training and Model Management
    with tab3:
        st.markdown("### Model Training & Management")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("""
            #### Training Options
            1. Choose model type (RandomForest or ExtraTrees)
            2. Upload custom dataset (optional)
            3. Click 'Train model' to start training
            """)
            
            model_choice = st.selectbox("Model type", ["RandomForest", "ExtraTrees"], 
                                      help="RandomForest is more robust, ExtraTrees is faster")
            
            uploaded = st.file_uploader("Upload dataset (CSV)", type=["csv"],
                                      help="Must have same columns as original dataset")
            
        with col2:
            st.markdown("#### Actions")
            train_clicked = st.button("Train model", use_container_width=True)
            if MODEL or "MODEL" in st.session_state:
                download_model = st.button("Download model", use_container_width=True)
        
        # Training process
        if train_clicked:
            # Determine training dataset
            if uploaded is not None:
                try:
                    # First try UTF-8
                    train_df = pd.read_csv(uploaded)
                except UnicodeDecodeError:
                    try:
                        # If UTF-8 fails, try with cp1252 (Windows default)
                        train_df = pd.read_csv(uploaded, encoding='cp1252')
                    except Exception as e:
                        st.error(f"Failed to read the uploaded file. Please ensure it's a valid CSV file. Error: {str(e)}")
                        return
            else:
                train_df = DATA.copy()
                
            # Quick diagnostics before training
            if not train_df.empty:
                st.markdown("**Dataset diagnostics (pre-training)**")
                # show head and label distribution
                st.dataframe(train_df.head(5), use_container_width=True)
                if 'label' in train_df.columns:
                    vc = train_df['label'].value_counts()
                    st.markdown(f"- Classes: {len(vc)} | Total rows: {len(train_df)}")
                    import plotly.express as px
                    # Build a simple two-column DataFrame safely to avoid duplicate column-name issues
                    vc_df = vc.reset_index()
                    vc_df.columns = ['label', 'count']
                    fig_vc = px.bar(vc_df, x='label', y='count', title='Label distribution')
                    st.plotly_chart(fig_vc, use_container_width=True)
                # duplicates and missing
                dup_count = train_df.duplicated().sum()
                na_counts = train_df.isna().sum()
                st.markdown(f"- Duplicate rows: {dup_count}")
                st.markdown("- Missing values per column:")
                st.dataframe(na_counts[na_counts>0], use_container_width=True)

            if train_df.empty:
                st.error("No dataset available. Upload a CSV or ensure data/Crop_recommendation.csv exists.")
            else:
                try:
                    required_cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"]
                    missing_cols = [col for col in required_cols if col not in train_df.columns]
                    if missing_cols:
                        st.error(f"Dataset missing required columns: {', '.join(missing_cols)}")
                        return
                    
                    from sklearn.model_selection import train_test_split
                    if model_choice == "RandomForest":
                        from sklearn.ensemble import RandomForestClassifier
                        clf = RandomForestClassifier(n_estimators=300, class_weight='balanced_subsample', random_state=42)
                    else:
                        from sklearn.ensemble import ExtraTreesClassifier
                        clf = ExtraTreesClassifier(n_estimators=300, class_weight='balanced_subsample', random_state=42)
                    
                    X = train_df.drop('label', axis=1)
                    y = train_df['label']
                    # stratify to preserve class distribution
                    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
                    
                    with st.spinner('Training model...'):
                        clf.fit(X_train, y_train)
                        
                    from sklearn.metrics import accuracy_score, classification_report, balanced_accuracy_score
                    acc = accuracy_score(y_test, clf.predict(X_test))
                    bal_acc = balanced_accuracy_score(y_test, clf.predict(X_test))
                    os.makedirs('models', exist_ok=True)
                    with open('models/crop_model.pkl', 'wb') as f:
                        pickle.dump(clf, f)
                    
                    st.success(f"✅ Model trained successfully!")
                    
                    # Show metrics
                    st.markdown("#### Training Results")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Accuracy", f"{acc*100:.1f}%")
                    with col2:
                        st.metric("Balanced Accuracy", f"{bal_acc*100:.1f}%")
                    with col3:
                        st.metric("Test Set Size", f"{len(X_test):,}")
                    
                    # Feature importance
                    importances = pd.DataFrame({
                        'feature': X.columns,
                        'importance': clf.feature_importances_
                    }).sort_values('importance', ascending=False)
                    
                    st.markdown("#### Feature Importance")
                    
                    import plotly.express as px
                    fig = px.bar(importances, x='importance', y='feature', orientation='h',
                                title='Which factors matter most?')
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Detailed classification report
                    st.markdown("#### Detailed Performance")
                    y_pred = clf.predict(X_test)
                    report = classification_report(y_test, y_pred)
                    st.text(report)
                    
                except Exception as e:
                    st.error(f"Training failed: {str(e)}")
                    return
                
                # Store in session for immediate use
                st.session_state['MODEL'] = clf
                # Keep a copy of the dataset used to train this model so the UI can show it
                try:
                    st.session_state['TRAIN_DF'] = train_df.copy()
                except Exception:
                    st.session_state['TRAIN_DF'] = train_df
                # store metrics for UI
                try:
                    st.session_state['TRAIN_METRICS'] = {
                        'accuracy': float(acc),
                        'balanced_accuracy': float(bal_acc)
                    }
                except Exception:
                    st.session_state['TRAIN_METRICS'] = {'accuracy': None, 'balanced_accuracy': None}
        
        if download_model:
            # pick the in-session model first
            m = st.session_state.get('MODEL', MODEL)
            if m is None:
                st.error('No model available to download')
            else:
                # Ensure models directory exists and, if model was trained in-session,
                # save a copy to disk so users can also find it locally.
                try:
                    os.makedirs('models', exist_ok=True)
                    if 'MODEL' in st.session_state:
                        # Save a named copy for this session to avoid overwriting the on-disk model
                        session_path = Path('models/crop_model_session.pkl')
                        with open(session_path, 'wb') as _f:
                            pickle.dump(m, _f)
                        st.info(f"A local copy was saved to: {session_path.resolve()}")
                except Exception:
                    # If saving fails, proceed with download anyway
                    pass

                b = pickle.dumps(m)
                st.download_button(
                    label='Download model (.pkl)', 
                    data=b,
                    file_name='crop_model.pkl',
                    mime='application/octet-stream',
                    use_container_width=True
                )

    # Tab 4: Dataset Insights
    with tab4:
        st.markdown("### Dataset Insights 📊")

        # Choose which dataset to inspect
        train_df_session = st.session_state.get('TRAIN_DF', None)
        data_options = ["Built-in dataset"]
        if train_df_session is not None:
            data_options.append('Current training dataset (in-session)')
        data_choice = st.selectbox("Dataset to inspect", data_options, index=len(data_options)-1 if train_df_session is not None else 0)

        ds = DATA if data_choice == "Built-in dataset" else train_df_session
        if ds is None or ds.empty:
            st.warning("No dataset available to inspect.")
            return

        st.markdown(f"Showing: **{data_choice}** — rows: {len(ds):,} | columns: {len(ds.columns)}")
        # Quick actions
        col_down, col_filter = st.columns([1, 2])
        with col_down:
            download_button_df(ds, label="Download dataset (CSV)", file_name=f"{data_choice.replace(' ', '_')}.csv")
        with col_filter:
            # Allow filtering by crop label if available
            if 'label' in ds.columns:
                crops = sorted(ds['label'].dropna().unique().tolist())
                selected_crops = st.multiselect("Filter crops", options=crops, default=crops[:6])
                if selected_crops:
                    ds = ds[ds['label'].isin(selected_crops)]

        st.dataframe(ds.head(10), use_container_width=True)

        params = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

        # Precompute lightweight stats for speed
        stats = compute_dataset_stats(ds, params)

        st.markdown("#### Input vs Dataset Distributions")
        # Plot type and bins
        plot_type = st.selectbox("Plot type", ["Histogram", "Box", "Violin"], index=0)
        bins = st.slider("Bins / Resolution", min_value=8, max_value=80, value=20)

        import plotly.express as px
        import plotly.graph_objects as go

        # Two-column layout for parameter plots
        for i, param in enumerate(params):
            if param not in ds.columns:
                continue
            if i % 2 == 0:
                cols = st.columns(2)
            cidx = i % 2
            with cols[cidx]:
                title = f"{param} Distribution"
                if plot_type == 'Histogram':
                    fig = px.histogram(ds, x=param, nbins=bins, title=title, color_discrete_sequence=[accent])
                    # vline for user's current input if available
                    user_val = None
                    try:
                        user_val = float(st.session_state.get(param, None))
                    except Exception:
                        user_val = None
                    if user_val is not None:
                        fig.add_vline(x=user_val, line_color='red', line_width=2, annotation_text='Your Input', annotation_position='top right')
                    st.plotly_chart(fig, use_container_width=True)
                elif plot_type == 'Box':
                    fig = px.box(ds, y=param, points='outliers', title=title, color_discrete_sequence=[primary])
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    fig = px.violin(ds, y=param, box=True, points='all', title=title, color_discrete_sequence=[primary])
                    st.plotly_chart(fig, use_container_width=True)

                # Show simple percentile comparison for user's input
                pstat = stats.get(param, {})
                if pstat:
                    user_val = st.session_state.get(param, None)
                    if user_val is not None:
                        arr = pd.to_numeric(ds[param], errors='coerce').dropna()
                        if not arr.empty:
                            pct = (arr < float(user_val)).mean() * 100
                            st.markdown(f"Your input: **{user_val}** — ~**{pct:.1f}** percentile")

        st.markdown("#### Correlation Heatmap")
        corr = stats.get('corr', pd.DataFrame())
        if not corr.empty:
            hm = go.Figure(data=go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, colorscale='Teal'))
            hm.update_layout(height=420, margin=dict(l=0, r=0, t=20, b=20))
            st.plotly_chart(hm, use_container_width=True)
        else:
            st.info('Not enough numeric columns to compute correlation.')

        # Model / Training Info and simple permutation importance option
        st.markdown("#### Model / Training Info & Explainability")
        active_model = st.session_state.get('MODEL', MODEL)
        if active_model is None:
            st.info("No model loaded in session. The app will use the on-disk model if available.")
        else:
            st.write(f"Active model type: {type(active_model).__name__}")

        st.markdown("Optional: compute permutation importance (quick). This uses sklearn and is cached for 5 minutes.")
        if active_model is not None and st.button('Compute permutation importance'):
            try:
                from sklearn.inspection import permutation_importance
                # choose a small sample for speed
                sample = ds.sample(min(len(ds), 1000), random_state=42)
                if 'label' not in sample.columns:
                    st.warning('Dataset has no label column to compute importance against.')
                else:
                    X = sample.drop('label', axis=1, errors='ignore')
                    # Keep only numeric columns present in model
                    X = X.select_dtypes(include=[float, int])
                    y = sample['label']
                    with st.spinner('Computing...'):
                        r = permutation_importance(active_model, X, y, n_repeats=8, random_state=42, n_jobs=1)
                    imp_df = pd.DataFrame({'feature': X.columns, 'importance': r.importances_mean}).sort_values('importance', ascending=False)
                    fig = px.bar(imp_df, x='importance', y='feature', orientation='h', title='Permutation importance')
                    st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f'Failed to compute permutation importance: {e}')

        # show saved metadata if present
        import json
        meta_path = Path('models/metadata.json')
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding='utf-8'))
                st.json(meta)
            except Exception:
                st.text('Failed to read models/metadata.json')


if __name__ == "__main__":
    main()
