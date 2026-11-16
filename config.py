import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class."""
    SECRET_KEY = os.getenv("SECRET_KEY", "devvault-super-secret-key-change-in-prod")
    PORT = int(os.getenv("PORT", 5000))
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/devvault")
    DB_NAME = os.getenv("DB_NAME", "devvault")
    TESTING = False
    DEBUG = False


class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True


class TestingConfig(Config):
    """Testing environment configuration."""
    TESTING = True
    DEBUG = True
    DB_NAME = os.getenv("TEST_DB_NAME", "devvault_test")
    # In tests, MONGO_URI can point to test instance or mongomock
    MONGO_URI = os.getenv("TEST_MONGO_URI", "mongodb://localhost:27017/devvault_test")


class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
