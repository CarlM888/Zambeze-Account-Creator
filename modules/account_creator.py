# modules/account_creator.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import random
import string
import logging
from datetime import datetime
from flask import current_app

logger = logging.getLogger(__name__)

class ZambezeAccountCreator:
    def __init__(self, headless=False, chrome_driver_path=None):
        self.headless = headless
        self.chrome_driver_path = chrome_driver_path or 'chromedriver'
        self.driver = None
        
    def _init_driver(self):
        """Initialize Selenium WebDriver"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        try:
            self.driver = webdriver.Chrome(
                executable_path=self.chrome_driver_path,
                options=chrome_options
            )
            logger.info("WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise
    
    @staticmethod
    def generate_test_email(prefix="test"):
        """Generate unique test email"""
        random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        timestamp = str(int(time.time()))[-6:]
        return f"{prefix}_{random_str}_{timestamp}@testmail.com"
    
    @staticmethod
    def generate_password():
        """Generate secure test password"""
        uppercase = random.choice(string.ascii_uppercase)
        lowercase = ''.join(random.choices(string.ascii_lowercase, k=4))
        numbers = ''.join(random.choices(string.digits, k=3))
        special = random.choice('!@#$%^&*')
        
        password_chars = list(uppercase + lowercase + numbers + special)
        random.shuffle(password_chars)
        return ''.join(password_chars)
    
    def create_account(self, email=None, password=None, first_name="Test", last_name="User", timeout=30):
        """Create account with comprehensive error handling"""
        
        if not self.driver:
            self._init_driver()
        
        if not email:
            email = self.generate_test_email()
        if not password:
            password = self.generate_password()
        
        result = {
            'success': False,
            'email': email,
            'password': password,
            'first_name': first_name,
            'last_name': last_name,
            'error': None,
            'created_at': datetime.utcnow().isoformat()
        }
        
        try:
            logger.info(f"Starting account creation for {email}")
            
            # Navigate to login page
            login_url = current_app.config['ZAMBEZE_LOGIN_URL']
            self.driver.get(login_url)
            self.driver.implicitly_wait(timeout)
            
            time.sleep(3)
            
            # Click join/signup link
            try:
                join_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Sign up')] | //button[contains(text(), 'Sign up')]"))
                )
                join_button.click()
                logger.info("Clicked join button")
                time.sleep(2)
            except TimeoutException:
                logger.warning("Join button not found, attempting to continue")
            
            # Enter email
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "email"))
            )
            email_input.clear()
            email_input.send_keys(email)
            logger.info(f"Entered email: {email}")
            time.sleep(1)
            
            # Click continue
            try:
                continue_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Continue')]")
                continue_btn.click()
                time.sleep(2)
            except NoSuchElementException:
                logger.warning("Continue button not found, trying Enter key")
                email_input.send_keys('\n')
                time.sleep(2)
            
            # Enter password
            password_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "password"))
            )
            password_input.send_keys(password)
            logger.info("Entered password")
            time.sleep(0.5)
            
            # Fill first name
            try:
                first_name_input = self.driver.find_element(By.NAME, "given_name")
                first_name_input.send_keys(first_name)
                time.sleep(0.5)
            except NoSuchElementException:
                logger.warning("First name field not found")
            
            # Fill last name
            try:
                last_name_input = self.driver.find_element(By.NAME, "family_name")
                last_name_input.send_keys(last_name)
                time.sleep(0.5)
            except NoSuchElementException:
                logger.warning("Last name field not found")
            
            # Accept terms if exists
            try:
                terms_checkbox = self.driver.find_element(By.ID, "accept-terms")
                if not terms_checkbox.is_selected():
                    terms_checkbox.click()
                logger.info("Accepted terms")
            except NoSuchElementException:
                logger.info("Terms checkbox not found")
            
            # Submit form
            submit_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Sign up')] | //button[contains(text(), 'Create')] | //button[contains(text(), 'Submit')]"))
            )
            submit_button.click()
            logger.info("Clicked submit button")
            
            time.sleep(5)
            
            # Check for success indicators
            if self._check_success():
                result['success'] = True
                logger.info(f"Account created successfully: {email}")
            else:
                result['success'] = False
                result['error'] = "Account creation may have failed - check manually"
                logger.warning(f"Account creation status unclear for {email}")
        
        except TimeoutException as e:
            result['error'] = f"Timeout: {str(e)}"
            logger.error(f"Timeout creating account: {str(e)}")
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Error creating account: {str(e)}")
        
        return result
    
    def _check_success(self):
        """Check if account creation was successful"""
        try:
            # Check for redirect to main app
            if "redirect" in self.driver.current_url or "www.zambeze" in self.driver.current_url:
                return True
            
            # Check for success message
            success_indicators = [
                "//div[contains(text(), 'success')]",
                "//div[contains(text(), 'created')]",
                "//div[contains(text(), 'welcome')]"
            ]
            
            for indicator in success_indicators:
                try:
                    self.driver.find_element(By.XPATH, indicator)
                    return True
                except:
                    continue
            
            # If no error message visible, assume success
            error_indicators = [
                "//div[contains(text(), 'error')]",
                "//div[contains(text(), 'failed')]",
                "//div[contains(text(), 'invalid')]"
            ]
            
            for indicator in error_indicators:
                try:
                    self.driver.find_element(By.XPATH, indicator)
                    return False
                except:
                    continue
            
            return True
        except:
            return True
    
    def close(self):
        """Close WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")
    
    def __del__(self):
        self.close()
