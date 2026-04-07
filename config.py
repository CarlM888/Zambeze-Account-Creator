# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///accounts.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Zambeze Settings
    ZAMBEZE_LOGIN_URL = os.getenv('ZAMBEZE_LOGIN_URL', 'https://login.zambeze.tab.com.au/login')
    ZAMBEZE_API_URL = os.getenv('ZAMBEZE_API_URL', 'https://api.zambeze.beta.tab.com.au')
    
    # Email Settings
    EMAIL_PROVIDER = os.getenv('EMAIL_PROVIDER', 'gmail')  # gmail, temp-mail, etc
    TEST_EMAIL = os.getenv('TEST_EMAIL', '')
    TEST_EMAIL_PASSWORD = os.getenv('TEST_EMAIL_PASSWORD', '')
    
    # Selenium Settings
    HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'True') == 'True'
    CHROME_DRIVER_PATH = os.getenv('CHROME_DRIVER_PATH', 'chromedriver')
    
    # App Settings
    MAX_BATCH_SIZE = 50
    ACCOUNTS_PER_PAGE = 20
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
