# Authentication API Contracts

## POST /auth/login
**Description**: Authenticate user and manage single-device login policy

### Request
```json
{
  "email": "user@example.com",
  "password": "user_password",
  "device_id": "device_abc123"
}
```

### Response 200 - Success
```json
{
  "access_token": "jwt_token_string",
  "user_id": "firebase_user_id",
  "account_tier": "Pro",
  "expiration_date": "2024-12-31T23:59:59Z",
  "device_conflict": false
}
```

### Response 409 - Device Conflict  
```json
{
  "error": "device_conflict",
  "message": "Account already logged in on another device",
  "current_device_id": "device_xyz789",
  "device_conflict": true
}
```

### Response 401 - Invalid Credentials
```json
{
  "error": "invalid_credentials", 
  "message": "Email or password is incorrect"
}
```

### Response 403 - Account Expired
```json
{
  "error": "account_expired",
  "message": "Account subscription has expired",
  "expiration_date": "2024-09-01T00:00:00Z"
}
```

## POST /auth/logout
**Description**: Logout user and clear device session

### Request
```json
{
  "device_id": "device_abc123"
}
```

### Response 200 - Success
```json
{
  "message": "Logged out successfully"
}
```

## POST /auth/force-login  
**Description**: Force login by logging out other device

### Request
```json
{
  "email": "user@example.com",
  "password": "user_password", 
  "device_id": "device_abc123",
  "force_logout": true
}
```

### Response 200 - Success
```json
{
  "access_token": "jwt_token_string",
  "user_id": "firebase_user_id", 
  "account_tier": "Pro",
  "expiration_date": "2024-12-31T23:59:59Z",
  "previous_device_logged_out": true
}
```

## GET /auth/profile
**Description**: Get current user profile and account status

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "user_id": "firebase_user_id",
  "email": "user@example.com", 
  "account_tier": "Pro",
  "expiration_date": "2024-12-31T23:59:59Z",
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-09-26T10:30:00Z",
  "active_device_id": "device_abc123",
  "days_until_expiry": 97
}
```

### Response 401 - Unauthorized
```json
{
  "error": "unauthorized",
  "message": "Invalid or expired token"
}
```