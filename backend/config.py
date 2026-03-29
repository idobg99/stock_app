import os
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, JWTManager
from flask_restful import Api, Resource
#from flask import Flask, jsonify, request

class Config:
    """Base configuration with default settings."""
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "thebestkeyever")  # Use env var for security
    DEFAULT_TIME = 60  # Default days for stock history
    DEBUG = True
    TESTING = False

    # Database settings
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///database.db") 

    # Caching
    CACHE_TYPE = "simple"  
    CACHE_DEFAULT_TIMEOUT = 300

    # Logging settings
    LOG_LEVEL = "INFO"

    # Stock API settings
    STOCK_API_TIMEOUT = 5  # Timeout for external API calls

    # Scoring constants
    PENALTY_CONSTANT = 50
    REWARD_CONSTANT = 100

class DevelopmentConfig(Config):
    """Development environment settings."""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv("DEV_DATABASE_URL", "sqlite:///dev_database.db")
    LOG_LEVEL = "DEBUG"

class TestingConfig(Config):
    """Testing environment settings."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///test_database.db")
    LOG_LEVEL = "DEBUG"

class ProductionConfig(Config):
    """Production environment settings."""
    SQLALCHEMY_DATABASE_URI = os.getenv("PROD_DATABASE_URL", "sqlite:///prod_database.db")
    LOG_LEVEL = "WARNING"
