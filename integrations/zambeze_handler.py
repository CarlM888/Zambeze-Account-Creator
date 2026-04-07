from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import time

def create_account(self, email, password):
    """Create account with proper SPA/JS handling"""
    try:
        self.logger.info(f"Creating account for {email}")
        self.logger.info("Navigating to signup page...")
        
        self.driver.get('https://login.zambeze.tab.com.au/u/signup')
        
        # ⭐ CRITICAL: Wait for JavaScript to render the form
        wait = WebDriverWait(self.driver, 20)
        
        # Wait for ANY input field to appear (means JS has rendered)
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, 'input')))
            self.logger.info("✓ Form rendered by JavaScript")
        except:
            self.logger.error("✗ Form never rendered - JavaScript may have failed")
            raise Exception("Form failed to load - JavaScript rendering timeout")
        
        # Additional wait for stability
        time.sleep(2)
        
        # Now enter email
        self.enter_email(email)
        self.enter_password(password)
        self.submit_form()
        
    except Exception as e:
        self.logger.error(f"✗ Error creating account: {e}")
        raise

def enter_email(self, email):
    """Enter email - handles Auth0 form structure"""
    try:
        wait = WebDriverWait(self.driver, 10)
        
        # Auth0 typically uses input[type="email"]
        email_input = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="email"]'))
        )
        
        # Scroll into view
        self.driver.execute_script("arguments[0].scrollIntoView(true);", email_input)
        time.sleep(1)
        
        # Clear and enter email
        email_input.clear()
        email_input.send_keys(email)
        
        self.logger.info(f"✓ Entered email: {email}")
        
    except Exception as e:
        self.logger.error(f"Error entering email: {e}")
        raise

def enter_password(self, password):
    """Enter password"""
    try:
        wait = WebDriverWait(self.driver, 10)
        
        # Auth0 password field
        password_input = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="password"]'))
        )
        
        self.driver.execute_script("arguments[0].scrollIntoView(true);", password_input)
        time.sleep(1)
        
        password_input.clear()
        password_input.send_keys(password)
        
        self.logger.info("✓ Entered password")
        
    except Exception as e:
        self.logger.error(f"Error entering password: {e}")
        raise

def submit_form(self):
    """Submit the signup form"""
    try:
        wait = WebDriverWait(self.driver, 10)
        
        # Look for submit button - Auth0 usually has a specific class/text
        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Sign') or contains(text(), 'Create') or contains(text(), 'Continue')]"))
        )
        
        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        time.sleep(1)
        
        submit_button.click()
        
        self.logger.info("✓ Form submitted")
        
    except Exception as e:
        self.logger.error(f"Error submitting form: {e}")
        raise
