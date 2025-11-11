# Testing Guide

## Pre-Testing Checklist

- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `data/` directory exists
- [ ] `models/crop_model.pkl` exists (train if needed: `python train_model.py`)
- [ ] No stale database files (or backup existing ones)

## Test 1: Registration & Login

**Expected**: User can register and login successfully

1. Run: `streamlit run app.py`
2. Register new user:
   - Username: `testuser1`
   - Email: `test@example.com`
   - Password: `password123`
   - Confirm: `password123`
3. Click "Register"
4. **Check**: Success message appears
5. Use same credentials to login
6. **Check**: Redirected to main app, welcome message shows username

### Pass Criteria
- ✅ User registered successfully
- ✅ User can login with credentials
- ✅ Username appears in header

---

## Test 2: Duplicate Registration

**Expected**: Cannot register with same username/email

1. Try to register with same username as Test 1
2. **Check**: Error message: "Username already exists"
3. Register with different username but same email
4. **Check**: Error message: "Email already registered"

### Pass Criteria
- ✅ Duplicate username rejected
- ✅ Duplicate email rejected
- ✅ Appropriate error messages shown

---

## Test 3: Input Validation

**Expected**: Registration form validates all inputs

1. Try to register with:
   - Username: `ab` (too short)
   - **Check**: Error "at least 3 characters"
   
2. Try with:
   - Email: `notanemail`
   - **Check**: Error "Invalid email"
   
3. Try with:
   - Password: `short`
   - **Check**: Error "at least 6 characters"

### Pass Criteria
- ✅ Username length validated
- ✅ Email format validated
- ✅ Password length validated

---

## Test 4: Automatic Prediction Saving

**Expected**: Predictions automatically saved to history

1. Login as `testuser1`
2. Go to "Prediction 🌱" tab
3. Adjust parameters (use presets for speed)
4. Click "🔍 Recommend Crop"
5. **Check**: 
   - Green success message appears
   - "✅ Prediction saved to your history!" shown

### Pass Criteria
- ✅ Prediction computed
- ✅ Save confirmation message shown
- ✅ No errors in terminal

---

## Test 5: History Display

**Expected**: All predictions appear in History tab

1. Stay logged in as `testuser1`
2. Make 3 different predictions (adjust parameters each time)
3. Go to "History 📋" tab
4. **Check**:
   - "Total Predictions: 3" metric shown
   - All 3 predictions appear in table
   - Timestamps are correct (recent first)
   - Input parameters match what you entered
   - Predicted crops are shown

### Pass Criteria
- ✅ Correct prediction count
- ✅ All predictions visible
- ✅ Data matches inputs
- ✅ Table shows most recent first

---

## Test 6: History Statistics

**Expected**: Statistics calculated correctly

1. Make 5 predictions, 3 for same crop (if possible)
2. Go to History tab
3. **Check**:
   - "Total Predictions: 5"
   - "Unique Crops: X" (correct count)
   - "Most Predicted: [crop name] X times"
   - Bar chart shows crop frequencies

### Pass Criteria
- ✅ Counts are correct
- ✅ Most predicted crop identified
- ✅ Chart displays accurately

---

## Test 7: Export History

**Expected**: Download CSV with correct data

1. Go to History tab
2. Click "📥 Download History (CSV)"
3. Open downloaded file in Excel/Notepad
4. **Check**:
   - Column headers: Date, Crop, N, P, K, Temp, Humidity, pH, Rainfall, Confidence
   - Data rows match displayed history
   - Confidence shown as percentage

### Pass Criteria
- ✅ CSV file downloads
- ✅ Correct columns
- ✅ All data present
- ✅ Readable format

---

## Test 8: User Isolation

**Expected**: Each user only sees their predictions

1. Go to History tab (as `testuser1`)
2. Note number of predictions (e.g., 5)
3. Logout (click 🚪 Logout)
4. Register/login as new user `testuser2`
5. Go to History tab
6. **Check**: "No predictions yet" message shown
7. Make 2 predictions
8. **Check**: "Total Predictions: 2"
9. Logout and login as `testuser1`
10. **Check**: History shows original 5 predictions still there

### Pass Criteria
- ✅ User 1 sees only User 1's history
- ✅ User 2 starts with empty history
- ✅ User 2's predictions don't affect User 1
- ✅ Data properly isolated

---

## Test 9: Clear History

**Expected**: Clear button deletes all predictions

1. Go to History tab
2. Click "🗑️ Clear All History"
3. **Check**: Warning "Click again to confirm"
4. Click again
5. **Check**: "✅ History cleared!" message
6. **Check**: "📭 No predictions yet" message
7. Make new prediction
8. **Check**: History shows only 1 prediction

### Pass Criteria
- ✅ Confirmation required
- ✅ History cleared
- ✅ Can add new predictions after clear

---

## Test 10: Logout & Login Again

**Expected**: Session properly managed

1. Logout from current user
2. **Check**: Redirected to login page
3. Login with same credentials
4. **Check**: 
   - Redirected to main app
   - Username displayed
   - History tab shows all previous predictions
   - Session state preserved

### Pass Criteria
- ✅ Logout clears session
- ✅ Login restores access
- ✅ Data persists across sessions
- ✅ Wrong password rejected

---

## Test 11: Confidence Scores

**Expected**: Model confidence shown with predictions

1. Make a prediction
2. Check prediction tab
3. **Check**:
   - "Model Confidence" table shown
   - Probability (%) column visible
   - Confidence values between 0-100%
   - Top crop has highest probability
   - In History tab: Confidence shown as percentage

### Pass Criteria
- ✅ Confidence displayed
- ✅ Values make sense
- ✅ Highest probability on top
- ✅ Consistent with history

---

## Test 12: Database Files

**Expected**: Database files created and functional

1. Check `data/` folder
2. **Check**: `users.db` file exists
3. **Check**: `predictions.db` file exists
4. Both files not empty (size > 0 bytes)

Optional - Query databases:
```powershell
# Check users
sqlite3 data/users.db "SELECT COUNT(*) FROM users;"

# Check predictions
sqlite3 data/predictions.db "SELECT COUNT(*) FROM predictions;"
```

### Pass Criteria
- ✅ Database files created
- ✅ Files contain data
- ✅ No corruption errors

---

## Test 13: Error Handling

**Expected**: Graceful handling of errors

1. Manually delete `models/crop_model.pkl`
2. Go to Prediction tab
3. **Check**: Warning "Model not found" shown
4. Can still access other tabs

2. Manually corrupt `users.db` file
3. Try to login
4. **Check**: Error message shown, not app crash
5. Restore database from backup

### Pass Criteria
- ✅ Missing model handled gracefully
- ✅ Database errors caught
- ✅ App doesn't crash
- ✅ Error messages helpful

---

## Test 14: Performance

**Expected**: App responds quickly

1. Register user (should be instant)
2. Login (should be instant)
3. Make prediction (< 2 seconds)
4. View history with 50+ predictions (should load in < 3 seconds)
5. Change tabs (instant)

### Pass Criteria
- ✅ No lag in UI
- ✅ Responsive interactions
- ✅ Database queries fast
- ✅ Charts render quickly

---

## Test 15: Browser Close & Reopen

**Expected**: Session lost, must login again

1. Login as user
2. Make prediction
3. Close browser/tab completely
4. Reopen app in new tab: `http://localhost:8501`
5. **Check**: Login page shown (not main app)
6. Login again
7. **Check**: History shows all previous predictions

### Pass Criteria
- ✅ Session cleared on browser close
- ✅ Must re-authenticate
- ✅ Data persists in database
- ✅ No stale sessions

---

## Test 16: Special Characters

**Expected**: Handle special characters in inputs

1. Register with:
   - Username: `user@123`
   - Email: `test+user@example.com`
   - Password: `P@ssw0rd!`
2. **Check**: Registration succeeds
3. Login with same credentials
4. **Check**: Login succeeds

### Pass Criteria
- ✅ Special chars allowed in username
- ✅ Email with + works
- ✅ Special chars in password work
- ✅ Login accurate

---

## Summary Report Template

```
Test Results - Date: ___________

Total Tests: 16
Passed: ___
Failed: ___
Errors: ___

Critical Issues:
- 

Minor Issues:
- 

Overall Status: [ ] PASS [ ] FAIL

Notes:
```

---

## Performance Benchmarks

Target metrics:
- Registration: < 1 second
- Login: < 1 second
- Prediction: < 2 seconds
- History load (50 items): < 3 seconds
- CSV export (100 items): < 5 seconds

Record actual times:
- Registration: _____ seconds
- Login: _____ seconds
- Prediction: _____ seconds
- History load: _____ seconds
- CSV export: _____ seconds

---

## Known Limitations

1. SQLite on network drives may be slow
2. No concurrent user support (single deployment)
3. Password cannot be changed after registration
4. Email not verified (any email works)
5. No backup/recovery features

## Recommended for Production

If moving to production, consider:
1. Moving to PostgreSQL/MySQL
2. Adding email verification
3. Adding password reset
4. User role management
5. Automated backups
6. API rate limiting
7. Audit logging

---

**Happy Testing! 🧪**
