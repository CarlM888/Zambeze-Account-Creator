"""
Create accounts via API using email validation + OTP flow
"""
import requests
import json
import time
from datetime import datetime

class ZambezeAccountCreator:
    """API-based account creation"""
    
    def __init__(self):
        self.base_url = "https://api.zambeze.beta.tab.com.au"
        self.auth0_url = "https://login.zambeze.tab.com.au"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'Content-Type': 'application/json',
        })
    
    def validate_email(self, email, channel="TABCOMAU"):
        """Step 1: Validate email with channel"""
        print(f"\n📧 Step 1: Validating email: {email}")
        
        try:
            endpoint = f"{self.base_url}/v1/account-service/tab/registration/validate-email"
            payload = {
                "email": email,
                "channel": channel
            }
            
            print(f"   Endpoint: {endpoint}")
            print(f"   Payload: {json.dumps(payload, indent=2)}")
            
            response = self.session.post(endpoint, json=payload, timeout=10)
            
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            
            if response.status_code in [200, 201]:
                print(f"   ✓ Email validation successful")
                return True, response.json() if response.text else {}
            else:
                print(f"   ✗ Email validation failed")
                return False, None
                
        except Exception as e:
            print(f"   ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return False, None
    
    def start_passwordless_otp(self, email, channel="TABCOMAU"):
        """Step 2: Start passwordless/OTP process"""
        print(f"\n🔐 Step 2: Starting OTP process for: {email}")
        
        try:
            endpoint = f"{self.auth0_url}/passwordless/start"
            payload = {
                "client_id": "WGHIzGPzUUWni1sO3E4X4s41hyw8lJvh",
                "connection": "email",
                "email": email,
                "channel": channel,
                "send": "code"
            }
            
            print(f"   Endpoint: {endpoint}")
            print(f"   Payload: {json.dumps(payload, indent=2)}")
            
            response = self.session.post(endpoint, json=payload, timeout=10)
            
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:500]}")
            
            if response.status_code in [200, 201]:
                print(f"   ✓ OTP request successful")
                response_data = response.json() if response.text else {}
                return True, response_data
            else:
                print(f"   ✗ OTP request failed")
                return False, None
                
        except Exception as e:
            print(f"   ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return False, None
    
    def verify_otp(self, email, otp_code, channel="TABCOMAU"):
        """Step 3: Verify OTP code"""
        print(f"\n✅ Step 3: Verifying OTP for: {email}")
        print(f"   OTP Code: {otp_code}")
        
        try:
            endpoint = f"{self.auth0_url}/oauth/token"
            payload = {
                "client_id": "WGHIzGPzUUWni1sO3E4X4s41hyw8lJvh",
                "username": email,
                "otp": otp_code,
                "realm": "email",
                "channel": channel,
                "audience": "https://api.zambeze.beta.tab.com.au",
                "grant_type": "http://auth0.com/oauth/grant-type/passwordless/otp"
            }
            
            print(f"   Endpoint: {endpoint}")
            print(f"   Payload: {json.dumps({**payload, 'otp': '***'}, indent=2)}")
            
            response = self.session.post(endpoint, json=payload, timeout=10)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code in [200, 201]:
                print(f"   ✓ OTP verification successful")
                data = response.json()
                access_token = data.get('access_token', '')
                print(f"   Token: {access_token[:30]}..." if len(access_token) > 30 else f"   Token: {access_token}")
                return True, data
            else:
                print(f"   ✗ OTP verification failed: {response.text[:200]}")
                return False, None
                
        except Exception as e:
            print(f"   ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return False, None
    
    def complete_registration(self, email, password, access_token=None, channel="TABCOMAU"):
        """Step 4: Complete registration with password"""
        print(f"\n🎉 Step 4: Completing registration for: {email}")
        
        try:
            endpoint = f"{self.base_url}/v1/account-service/tab/registration/complete"
            
            payload = {
                "email": email,
                "password": password,
                "channel": channel
            }
            
            headers = self.session.headers.copy()
            if access_token:
                headers['Authorization'] = f'Bearer {access_token}'
            
            print(f"   Endpoint: {endpoint}")
            print(f"   Payload: {json.dumps({**payload, 'password': '***'}, indent=2)}")
            
            response = self.session.post(endpoint, json=payload, headers=headers, timeout=10)
            
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            
            if response.status_code in [200, 201]:
                print(f"   ✓ Registration complete!")
                return True, response.json() if response.text else {}
            else:
                print(f"   ✗ Registration failed")
                return False, None
                
        except Exception as e:
            print(f"   ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return False, None
    
    def create_account(self, email, password, channel="TABCOMAU"):
        """Full account creation flow"""
        print(f"\n{'='*70}")
        print(f"🚀 Creating account: {email}")
        print(f"{'='*70}")
        
        # Step 1: Validate email
        valid, validate_response = self.validate_email(email, channel)
        if not valid:
            print(f"❌ Email validation failed - skipping this account")
            return False
        
        # Step 2: Start OTP
        otp_sent, otp_data = self.start_passwordless_otp(email, channel)
        if not otp_sent:
            print(f"❌ OTP request failed - skipping this account")
            return False
        
        # Step 3: Wait for manual OTP entry
        print(f"\n⏳ Waiting for OTP code...")
        print(f"📧 Check email: {email} for the code")
        otp_code = input("Enter OTP code (6 digits): ").strip()
        
        if not otp_code:
            print(f"❌ No OTP code provided")
            return False
        
        verified, token_data = self.verify_otp(email, otp_code, channel)
        if not verified:
            print(f"❌ OTP verification failed")
            return False
        
        access_token = token_data.get('access_token') if token_data else None
        
        # Step 4: Complete registration
        success, reg_response = self.complete_registration(email, password, access_token, channel)
        
        if success:
            print(f"\n✅ Account created successfully!")
            return True
        else:
            print(f"\n❌ Account creation failed")
            return False


def main():
    """Test account creation"""
    
    creator = ZambezeAccountCreator()
    
    print("\n" + "="*70)
    print("🔧 Zambeze Account Creator - API Method")
    print("="*70)
    
    while True:
        print("\n📋 Options:")
        print("  1. Create single account")
        print("  2. Create multiple accounts")
        print("  3. Test API endpoints only")
        print("  4. Exit")
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == '1':
            email = input("Enter email: ").strip()
            password = input("Enter password: ").strip()
            channel = input("Enter channel (default: TABCOMAU): ").strip() or "TABCOMAU"
            
            creator.create_account(email, password, channel)
        
        elif choice == '2':
            count = int(input("How many accounts? "))
            base_email = input("Base email (e.g., test+{n}@gmail.com): ").strip()
            password = input("Password for all: ").strip()
            channel = input("Enter channel (default: TABCOMAU): ").strip() or "TABCOMAU"
            
            for i in range(count):
                email = base_email.format(n=i+1)
                print(f"\n[{i+1}/{count}]", end=" ")
                try:
                    creator.create_account(email, password, channel)
                except KeyboardInterrupt:
                    print("\n⏹️  Interrupted")
                    break
                except Exception as e:
                    print(f"❌ Error: {e}")
                
                time.sleep(2)
        
        elif choice == '3':
            print("\n🧪 Testing API endpoints...")
            email = input("Enter test email: ").strip()
            
            print("\n1️⃣  Testing validate-email endpoint...")
            valid, resp = creator.validate_email(email)
            
            print("\n2️⃣  Testing passwordless/start endpoint...")
            sent, resp = creator.start_passwordless_otp(email)
        
        elif choice == '4':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid option")


if __name__ == '__main__':
    main()
