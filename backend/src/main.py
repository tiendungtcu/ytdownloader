"""
Main FastAPI application with CORS and middleware.

This module creates the FastAPI application instance with all necessary
middleware, exception handlers, and API route registration.
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import AsyncGenerator

from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from .config.firebase_config import initialize_firebase
from .services.auth_service import get_auth_service, AuthenticationError
from .api.auth import router as auth_router
from .api.channels import router as channels_router
from .api.downloads import router as downloads_router


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer(auto_error=False)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging."""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """Log incoming requests and responses."""
        start_time = datetime.now()
        
        # Log request
        logger.info(f"Request: {request.method} {request.url.path}")
        
        try:
            response = await call_next(request)
            
            # Log response
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(f"Response: {response.status_code} - {duration:.3f}s")
            
            return response
            
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            logger.error(f"Request failed: {str(e)} - {duration:.3f}s")
            raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    FastAPI lifespan context manager for startup and shutdown events.
    
    Handles Firebase initialization on startup and cleanup on shutdown.
    """
    # Startup
    logger.info("Starting YtDownloader Backend API")
    
    try:
        # Initialize Firebase
        initialize_firebase()
        logger.info("Firebase initialized successfully")
        
        # Additional startup tasks can be added here
        
        yield  # Application runs here
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    finally:
        # Shutdown
        logger.info("Shutting down YtDownloader Backend API")
        # Cleanup tasks can be added here


# Create FastAPI application with comprehensive OpenAPI documentation
app = FastAPI(
    title="YtDownloader Backend API",
    description="""
    ## 🎬 YtDownloader Backend API
    
    A comprehensive backend service for the YtDownloader desktop application that enables:
    
    * **🔐 User Authentication** - Secure JWT-based authentication with device management
    * **📺 Channel Management** - Create, monitor, and manage YouTube channels
    * **⬇️ Download Sessions** - Handle video downloads with real-time progress tracking
    * **🎥 Video Processing** - Advanced video processing with FFmpeg integration
    * **🔄 Real-time Updates** - WebSocket support for live progress updates
    
    ### Authentication
    
    Most endpoints require authentication using JWT Bearer tokens. Obtain a token by logging in via `/auth/login`.
    
    ### Rate Limits
    
    API calls are rate-limited based on account tier:
    - **Basic**: 100 requests/hour
    - **Pro**: 1000 requests/hour  
    - **Premium**: Unlimited
    
    ### Error Handling
    
    All errors follow the standard format:
    ```json
    {
        "detail": "Error description"
    }
    ```
    """,
    version="1.0.0",
    contact={
        "name": "YtDownloader Support",
        "email": "support@ytdownloader.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "User authentication, login, logout, and JWT token management",
        },
        {
            "name": "Channels", 
            "description": "YouTube channel management, creation, and monitoring operations",
        },
        {
            "name": "Downloads",
            "description": "Download session management and video processing operations",
        },
        {
            "name": "Health",
            "description": "API health checks and system status endpoints",
        },
    ],
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React development server
        "http://localhost:8000",  # FastAPI development server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "testserver", "*.yourdomain.com"]
)

app.add_middleware(LoggingMiddleware)


# Authentication dependency
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Dependency to get current authenticated user from JWT token.
    
    Args:
        credentials: HTTP Authorization credentials
        
    Returns:
        dict: User information from JWT token
        
    Raises:
        HTTPException: If token is invalid or missing
    """
    if not credentials:
        raise HTTPException(status_code=401, detail="Authorization token required")
    
    try:
        auth_service = get_auth_service()
        payload = auth_service.verify_token(credentials.credentials)
        return payload
        
    except Exception as e:
        logger.warning(f"Token validation failed: {e}")
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# Exception handlers
@app.exception_handler(AuthenticationError)
async def authentication_exception_handler(request: Request, exc: AuthenticationError) -> JSONResponse:
    """Handle authentication exceptions."""
    logger.warning(f"Authentication error: {exc}")
    return JSONResponse(
        status_code=401,
        content={"error": "authentication_failed", "message": str(exc)}
    )


@app.exception_handler(ValueError)
async def value_error_exception_handler(request: Request, exc: ValueError) -> JSONResponse:
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=422,
        content={"error": "validation_error", "message": str(exc)}
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "internal_server_error", "message": "An unexpected error occurred"}
    )


# Health check endpoint
@app.get(
    "/health",
    tags=["Health"],
    summary="Health Check",
    description="Check the health status of the YtDownloader backend API service",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "service": "ytdownloader-backend",
                        "version": "1.0.0", 
                        "timestamp": "2025-09-26T20:15:30.123456"
                    }
                }
            }
        }
    }
)
async def health_check() -> dict:
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "ytdownloader-backend", 
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }
# Root endpoint
@app.get(
    "/",
    tags=["Health"],
    summary="API Information",
    description="Get basic information about the YtDownloader Backend API",
    responses={
        200: {
            "description": "API information",
            "content": {
                "application/json": {
                    "example": {
                        "message": "YtDownloader Backend API",
                        "version": "1.0.0",
                        "docs_url": "/docs",
                        "health_url": "/health"
                    }
                }
            }
        }
    }
)
async def root() -> dict:
    """Root endpoint with API information."""
    return {
        "message": "YtDownloader Backend API",
        "version": "1.0.0", 
        "docs_url": "/docs",
        "health_url": "/health"
    }


# Register API routers (prefixes and tags already defined in routers)
app.include_router(auth_router)
app.include_router(channels_router)
app.include_router(downloads_router)


# Additional configuration for production
if __name__ == "__main__":
    import uvicorn
    
    # Development server configuration
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )