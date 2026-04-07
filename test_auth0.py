"""
Test Auth0 form interaction
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time

def test_auth0_form():
    """Test interacting with Auth0 signup form"""
    
    options = webdriver.ChromeOptions()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        print("🌐 Navigating to Auth0 signup...")
        driver.get('https://login.zambeze.tab.com.au/u/signup')
        
        print("⏳ Waiting for form to render...")
        wait = WebDriverWait(driver, 20)
        
        # Wait for input fields to appear
        email_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="email"]')))
        print("✓ Email input found!")
        
        # Try to find password field
        try:
            password_input = driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
            print("✓ Password input found!")
        except:
            print("✗ Password input not found yet (may appear after email)")
        
        # Try to find submit button
        try:
            buttons = driver.find_elements(By.TAG_NAME, 'button')
            print(f"✓ Found {len(buttons)} buttons")
            for i, btn in enumerate(buttons):
                print(f"  Button {i}: {btn.text}")
        except:
            print("✗ No buttons found")
        
        # List all input fields for reference
        print("\n📋 ALL INPUT FIELDS:")
        inputs = driver.find_elements(By.TAG_NAME, 'input')
        print(f"Total inputs: {len(inputs)}")
        for i, inp in enumerate(inputs):
            print(f"  {i}: type={inp.get_attribute('type')}, name={inp.get_attribute('name')}, id={inp.get_attribute('id')}")
        
        # Take screenshot
        driver.save_screenshot('auth0_form_loaded.png')
        print("\n📸 Screenshot saved: auth0_form_loaded.png")
        
        print("\n✅ Form successfully loaded!")
        time.sleep(10)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()

if __name__ == '__main__':
    test_auth0_form()
