# API Reference - Auth & History Modules

## AuthManager Class

### Constructor
```python
from auth import AuthManager

auth = AuthManager(db_path="data/users.db")
```

### Methods

#### `register_user(username: str, email: str, password: str) -> tuple[bool, str]`
Register a new user account.

**Parameters:**
- `username` (str): 3+ characters, alphanumeric + special chars
- `email` (str): Valid email format
- `password` (str): 6+ characters

**Returns:**
- `(True, message)` on success
- `(False, error_message)` on failure

**Errors:**
- Username too short
- Invalid email format
- Password too short
- Username already exists
- Email already registered

**Example:**
```python
success, msg = auth.register_user("john_doe", "john@example.com", "secure123")
if success:
    print(msg)  # "User 'john_doe' registered successfully!"
else:
    print(msg)  # Error message
```

---

#### `login_user(username: str, password: str) -> tuple[bool, str]`
Authenticate a user with username and password.

**Parameters:**
- `username` (str): Registered username
- `password` (str): User's password

**Returns:**
- `(True, message)` on successful authentication
- `(False, error_message)` on failure

**Process:**
1. Hash the provided password
2. Query database for username
3. Compare hashes
4. Update last_login timestamp
5. Return result

**Example:**
```python
success, msg = auth.login_user("john_doe", "secure123")
if success:
    print(msg)  # "Welcome back, john_doe!"
    user_id = auth.get_user_id("john_doe")
else:
    print(msg)  # "Invalid username or password."
```

---

#### `user_exists(username: str) -> bool`
Check if a username exists in the database.

**Parameters:**
- `username` (str): Username to check

**Returns:**
- `True` if user exists
- `False` if user doesn't exist

**Example:**
```python
if auth.user_exists("john_doe"):
    print("User found")
else:
    print("User not found")
```

---

#### `get_user_id(username: str) -> int | None`
Get the user ID for a given username.

**Parameters:**
- `username` (str): Username to lookup

**Returns:**
- User ID (int) if found
- `None` if user doesn't exist

**Example:**
```python
user_id = auth.get_user_id("john_doe")
if user_id:
    print(f"User ID: {user_id}")
else:
    print("User not found")
```

---

#### `hash_password(password: str) -> str` (Static)
Hash a password using SHA-256.

**Parameters:**
- `password` (str): Plain text password

**Returns:**
- SHA-256 hash string (64 characters)

**Example:**
```python
hashed = AuthManager.hash_password("mypassword")
# Returns: "25f9e7...abc123"
```

---

## HistoryManager Class

### Constructor
```python
from history import HistoryManager

history = HistoryManager(db_path="data/predictions.db")
```

### Methods

#### `save_prediction(user_id: int, predicted_crop: str, params: dict, confidence: float = None) -> bool`
Save a crop prediction to history.

**Parameters:**
- `user_id` (int): User ID from auth
- `predicted_crop` (str): Name of predicted crop
- `params` (dict): Input parameters with keys: N, P, K, temperature, humidity, ph, rainfall
- `confidence` (float, optional): Model confidence score (0.0-1.0)

**Returns:**
- `True` on success
- `False` on failure

**Saves to:**
- predictions table (main record)
- crop_stats table (aggregated statistics)

**Example:**
```python
params = {
    "N": 50, "P": 50, "K": 50,
    "temperature": 25.0, "humidity": 60.0,
    "ph": 6.5, "rainfall": 100.0
}
success = history.save_prediction(
    user_id=1,
    predicted_crop="Rice",
    params=params,
    confidence=0.95
)
```

---

#### `get_user_history(user_id: int, limit: int = 100, order: str = "DESC") -> list[dict]`
Retrieve prediction history for a user.

**Parameters:**
- `user_id` (int): User ID
- `limit` (int): Maximum records to return (default 100)
- `order` (str): "DESC" for newest first, "ASC" for oldest first

**Returns:**
- List of dict with keys: id, predicted_crop, n, p, k, temperature, humidity, ph, rainfall, confidence, created_at
- Empty list if no predictions

**Example:**
```python
history = history_manager.get_user_history(user_id=1, limit=50)
for pred in history:
    print(f"{pred['created_at']}: {pred['predicted_crop']}")
```

---

#### `get_crop_statistics(user_id: int) -> dict`
Get aggregated statistics of predicted crops for a user.

**Parameters:**
- `user_id` (int): User ID

**Returns:**
- Dictionary with crop names as keys
- Each value is dict with: count (int), last_predicted (str)
- Empty dict if no predictions

**Example:**
```python
stats = history_manager.get_crop_statistics(user_id=1)
# Returns:
# {
#     "Rice": {"count": 5, "last_predicted": "2025-01-15 10:30:00"},
#     "Wheat": {"count": 3, "last_predicted": "2025-01-14 09:15:00"}
# }

most_predicted = max(stats.items(), key=lambda x: x[1]["count"])
print(f"Most predicted: {most_predicted[0]} ({most_predicted[1]['count']} times)")
```

---

#### `delete_prediction(prediction_id: int, user_id: int) -> bool`
Delete a specific prediction (with authorization check).

**Parameters:**
- `prediction_id` (int): ID of prediction to delete
- `user_id` (int): Current user ID (for authorization)

**Returns:**
- `True` if deleted
- `False` if not found or unauthorized

**Example:**
```python
# Delete prediction with ID 42 for user 1
success = history_manager.delete_prediction(prediction_id=42, user_id=1)
```

---

#### `clear_user_history(user_id: int) -> bool`
Delete all predictions for a user.

**Parameters:**
- `user_id` (int): User ID

**Returns:**
- `True` on success
- `False` on failure

**Clears:**
- All records in predictions table for user
- All records in crop_stats table for user

**Example:**
```python
success = history_manager.clear_user_history(user_id=1)
if success:
    print("All history cleared")
```

---

#### `export_history_to_csv(user_id: int) -> str | None`
Export prediction history to CSV format string.

**Parameters:**
- `user_id` (int): User ID

**Returns:**
- CSV formatted string with headers and data
- `None` if error or no data

**CSV Columns:**
- id, user_id, predicted_crop, n, p, k, temperature, humidity, ph, rainfall, confidence, created_at

**Example:**
```python
csv_data = history_manager.export_history_to_csv(user_id=1)
if csv_data:
    with open("history.csv", "w") as f:
        f.write(csv_data)
```

---

## Integration Example

### Complete Workflow
```python
from auth import AuthManager
from history import HistoryManager

# Initialize managers
auth = AuthManager()
history = HistoryManager()

# 1. Register user
success, msg = auth.register_user(
    "farmer_john",
    "john@farm.com",
    "secure_pass123"
)
print(msg)

# 2. Login
success, msg = auth.login_user("farmer_john", "secure_pass123")
if success:
    user_id = auth.get_user_id("farmer_john")
    print(f"Logged in. User ID: {user_id}")

# 3. Save predictions
for i in range(5):
    params = {
        "N": 50 + i*10, "P": 50, "K": 50,
        "temperature": 25.0, "humidity": 60.0,
        "ph": 6.5, "rainfall": 100.0
    }
    history.save_prediction(
        user_id=user_id,
        predicted_crop=["Rice", "Wheat", "Corn", "Barley", "Maize"][i],
        params=params,
        confidence=0.85 + i*0.02
    )

# 4. Get statistics
stats = history.get_crop_statistics(user_id)
print(f"Unique crops: {len(stats)}")
for crop, data in stats.items():
    print(f"  {crop}: {data['count']} predictions")

# 5. Export
csv_data = history.export_history_to_csv(user_id)
with open("predictions.csv", "w") as f:
    f.write(csv_data)
```

---

## Database Schema Details

### users table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
)
```

### predictions table
```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    predicted_crop TEXT NOT NULL,
    n INTEGER,
    p INTEGER,
    k INTEGER,
    temperature REAL,
    humidity REAL,
    ph REAL,
    rainfall REAL,
    confidence REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
```

### crop_stats table
```sql
CREATE TABLE crop_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    crop_name TEXT NOT NULL,
    prediction_count INTEGER DEFAULT 1,
    last_predicted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, crop_name),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
```

---

## Error Handling

### Common Exceptions
```python
try:
    success, msg = auth.register_user("ab", "invalid", "pass")
except Exception as e:
    print(f"Unexpected error: {e}")

try:
    history.save_prediction(999, "Crop", {})
except Exception as e:
    print(f"Failed to save: {e}")
```

### Validation Rules

**Username:**
- Min 3 characters
- Must be unique
- No database escape required (using parameterized queries)

**Email:**
- Must contain @
- Must be unique
- No verification required

**Password:**
- Min 6 characters
- Stored as SHA-256 hash
- Never stored in plaintext

**Crop Name:**
- Any string (0-255 characters typical)
- Can contain spaces and special chars

**Parameters (N, P, K, etc):**
- Must be numeric
- Stored as integers or floats
- No validation on range

---

## Performance Notes

- **Registration**: Typically < 100ms
- **Login**: Typically < 100ms (hashing takes ~50ms)
- **Save Prediction**: Typically < 50ms (2 SQL inserts)
- **Get History**: Typically < 200ms for 100 records
- **Export CSV**: Typically < 500ms for 100 records

For production with 10,000+ users:
- Consider adding database indexes
- Implement caching layer
- Archive old predictions
- Monitor query performance

---

**API Reference Complete** ✅
