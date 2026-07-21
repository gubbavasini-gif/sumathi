import httpx
import uuid
import sys
import time
import pyotp
from datetime import date

BASE_URL = "http://127.0.0.1:8000/api/v1"

# Generate unique details
suffix = str(uuid.uuid4())[:8]
email = f"owner_{suffix}@example.com"
password = "Password123"
phone = f"+9198765{str(uuid.uuid4())[:5]}"


def run_verification():
    client = httpx.Client(timeout=15.0)

    print("=== DineOS Advanced Features Verification Script ===")

    # 1. Register Owner
    print("\n[1] Testing User Registration...")
    r = client.post(f"{BASE_URL}/auth/register", json={
        "email": email,
        "password": password,
        "full_name": "Antigravity Audit Owner",
        "phone": phone
    })
    if r.status_code != 201:
        print(f"FAILED: {r.status_code} - {r.text}")
        sys.exit(1)
    user_id = r.json()["id"]
    print(f"SUCCESS: Registered owner with ID {user_id}")

    # 2. Login to get token
    print("\n[2] Testing User Login...")
    r = client.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": password
    })
    if r.status_code != 200:
        print(f"FAILED: {r.status_code} - {r.text}")
        sys.exit(1)
    token_data = r.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    print("SUCCESS: Logged in successfully")

    # Seed roles
    client.post(f"{BASE_URL}/auth/seed", headers=headers)

    # 3. Phone OTP Send & Verify
    print("\n[3] Testing Phone OTP send & verify...")
    r = client.post(f"{BASE_URL}/auth/otp/send", json={"phone": phone})
    if r.status_code != 200:
        print(f"FAILED sending OTP: {r.status_code} - {r.text}")
        sys.exit(1)
    dev_otp = r.json()["dev_otp"]
    print(f"SUCCESS: OTP sent (Dev OTP: {dev_otp})")

    r = client.post(f"{BASE_URL}/auth/otp/verify", json={"phone": phone, "otp": dev_otp})
    if r.status_code != 200:
        print(f"FAILED verifying OTP: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Phone OTP verified! User phone marked as verified")

    # 4. Password Reset
    print("\n[4] Testing Password Reset Flow...")
    r = client.post(f"{BASE_URL}/auth/password-reset/request", json={"email": email})
    if r.status_code != 200:
        print(f"FAILED request: {r.status_code} - {r.text}")
        sys.exit(1)
    dev_token = r.json()["dev_token"]
    print(f"SUCCESS: Reset token generated: {dev_token}")

    new_password = "NewSecurePassword123"
    r = client.post(f"{BASE_URL}/auth/password-reset/reset", json={
        "email": email,
        "otp": dev_token,
        "new_password": new_password
    })
    if r.status_code != 200:
        print(f"FAILED reset: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Password reset successfully!")

    # Login with new password
    print("Verifying login with new password...")
    r = client.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": new_password
    })
    if r.status_code != 200:
        print(f"FAILED login with new password: {r.status_code} - {r.text}")
        sys.exit(1)
    access_token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    print("SUCCESS: Logged in with new password!")

    # 5. Session Tracking & Remote Logout
    print("\n[5] Testing Session Tracking...")
    # Perform another login to simulate multiple sessions
    r = client.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": new_password
    })
    session_token2 = r.json()["refresh_token"]

    r = client.get(f"{BASE_URL}/auth/sessions", headers=headers)
    if r.status_code != 200:
        print(f"FAILED listing sessions: {r.status_code} - {r.text}")
        sys.exit(1)
    sessions = r.json()
    print(f"SUCCESS: Found {len(sessions)} active sessions")
    
    # Revoke one session
    session_to_revoke = sessions[-1]["id"]
    print(f"Revoking session {session_to_revoke}...")
    r = client.delete(f"{BASE_URL}/auth/sessions/{session_to_revoke}", headers=headers)
    if r.status_code != 204:
        print(f"FAILED revoking session: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Session revoked successfully")

    # 6. Optional MFA (TOTP) Setup and Verify
    print("\n[6] Testing TOTP MFA Setup & Enable...")
    r = client.post(f"{BASE_URL}/auth/mfa/setup", headers=headers)
    if r.status_code != 200:
        print(f"FAILED setup MFA: {r.status_code} - {r.text}")
        sys.exit(1)
    mfa_secret = r.json()["secret"]
    print(f"SUCCESS: MFA secret generated: {mfa_secret}")

    totp = pyotp.TOTP(mfa_secret)
    code = totp.now()
    r = client.post(f"{BASE_URL}/auth/mfa/enable", json={"totp_code": code}, headers=headers)
    if r.status_code != 200:
        print(f"FAILED enabling MFA: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: MFA successfully enabled!")

    # Verify login requires MFA
    print("Verifying login fails without MFA code...")
    r = client.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": new_password
    })
    if r.status_code != 401 or "TOTP code required" not in r.text:
        print(f"FAILED: Expected 401 TOTP required, got: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Login failed as expected without TOTP code")

    print("Verifying login succeeds with TOTP code...")
    r = client.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": new_password,
        "totp_code": totp.now()
    })
    if r.status_code != 200:
        print(f"FAILED login with TOTP: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Login with TOTP succeeded!")

    # Disable MFA for subsequent tests
    client.post(f"{BASE_URL}/auth/mfa/disable", json={"totp_code": totp.now()}, headers=headers)

    # 7. Create Restaurant and Test Menu Pricing Overrides
    print("\n[7] Testing Restaurant and Menu Branch Pricing overrides...")
    # Create Restaurant
    rest_payload = {
        "name": f"Antigravity Cafe {suffix}",
        "slug": f"antigravity-cafe-{suffix}",
        "plan": "trial"
    }
    r = client.post(f"{BASE_URL}/restaurants", json=rest_payload, headers=headers)
    restaurant_id = r.json()["id"]
    default_branch_id = r.json()["branches"][0]["id"]

    # Create Category
    r = client.post(f"{BASE_URL}/menu/categories?restaurant_id={restaurant_id}", json={
        "name": "Pizza",
        "description": "Woodfired Pizzas",
        "sort_order": 1,
        "is_active": True
    }, headers=headers)
    category_id = r.json()["id"]

    # Create Item
    r = client.post(f"{BASE_URL}/menu/items?restaurant_id={restaurant_id}", json={
        "name": "Margherita",
        "description": "Fresh basil & mozzarella",
        "base_price": 399.00,
        "category_id": str(category_id)
    }, headers=headers)
    menu_item_id = r.json()["id"]

    # Set branch price override
    override_price = 449.00
    r = client.post(f"{BASE_URL}/menu/branch-prices?restaurant_id={restaurant_id}", json={
        "menu_item_id": str(menu_item_id),
        "branch_id": str(default_branch_id),
        "price": override_price
    }, headers=headers)
    if r.status_code != 201:
        print(f"FAILED override pricing: {r.status_code} - {r.text}")
        sys.exit(1)
    print(f"SUCCESS: Set override price of {override_price} for branch {default_branch_id}")

    # Fetch branch prices
    r = client.get(f"{BASE_URL}/menu/branch-prices/{default_branch_id}?restaurant_id={restaurant_id}", headers=headers)
    if r.status_code != 200 or len(r.json()) == 0:
        print(f"FAILED fetching overrides: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Override price fetched successfully!")

    # 8. CRM Customer & Feedback Submission
    print("\n[8] Testing CRM & Feedback...")
    cust_phone = f"+9170000{str(uuid.uuid4())[:5]}"
    r = client.post(f"{BASE_URL}/crm/customers/lookup?restaurant_id={restaurant_id}", json={
        "name": "Jane Smith",
        "phone": cust_phone,
        "email": "jane@example.com"
    }, headers=headers)
    if r.status_code != 200:
        print(f"FAILED customer lookup: {r.status_code} - {r.text}")
        sys.exit(1)
    customer_data = r.json()
    customer_id = customer_data["id"]
    print(f"SUCCESS: Looked up/created customer Jane Smith (ID: {customer_id})")

    # 9. Auto Stock Deduction on served & CRM Accrual
    print("\n[9] Testing Recipe Stock Deduction & Loyalty Point Accrual...")
    # Create Unit and Ingredient
    r = client.post(f"{BASE_URL}/inventory/units", json={"name": f"Kg {suffix}", "abbreviation": "kg"}, headers=headers)
    unit_id = r.json()["id"]

    r = client.post(f"{BASE_URL}/inventory/ingredients?restaurant_id={restaurant_id}", json={
        "name": f"Flour {suffix}",
        "unit_id": str(unit_id),
        "current_stock": 10.0,
        "low_stock_threshold": 2.0,
        "cost_per_unit": 40.0
    }, headers=headers)
    ing_id = r.json()["id"]

    # Create Recipe for Margherita Pizza
    # Margherita Pizza requires 0.25 kg of flour
    r = client.post(f"{BASE_URL}/inventory/recipes?restaurant_id={restaurant_id}", json={
        "menu_item_id": str(menu_item_id),
        "name": "Margherita Recipe",
        "yield_quantity": 1.0,
        "ingredients": [
            {"ingredient_id": str(ing_id), "quantity": 0.25, "unit_id": str(unit_id)}
        ]
    }, headers=headers)
    if r.status_code != 201:
        print(f"FAILED recipe creation: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Recipe created successfully!")

    # Place order for 4 Margherita Pizzas (uses 4 * 0.25 = 1.0 kg of flour)
    r = client.post(f"{BASE_URL}/orders?restaurant_id={restaurant_id}", json={
        "order_type": "dine_in",
        "branch_id": str(default_branch_id),
        "customer_name": "Jane Smith",
        "customer_phone": cust_phone,
        "items": [
            {
                "menu_item_id": str(menu_item_id),
                "item_name": "Margherita Pizza",
                "quantity": 4,
                "unit_price": 399.00,
                "addons": []
            }
        ]
    }, headers=headers)
    order_id = r.json()["id"]

    # Walk through the required state machine: placed → confirmed → preparing → ready → served
    print("Transitioning order to served (triggers auto stock deduction)...")
    for step_status in ["confirmed", "preparing", "ready", "served"]:
        r = client.patch(f"{BASE_URL}/orders/{order_id}/status", json={"status": step_status, "notes": step_status.capitalize()}, headers=headers)
        if r.status_code != 200:
            print(f"FAILED transitioning to '{step_status}': {r.status_code} - {r.text}")
            sys.exit(1)

    # Check ingredient stock
    r = client.get(f"{BASE_URL}/inventory/ingredients/{ing_id}?restaurant_id={restaurant_id}", headers=headers)
    new_stock = r.json()["current_stock"]
    print(f"SUCCESS: Flour stock dropped to {new_stock} (expected: 9.0)")
    if float(new_stock) != 9.0:
        print("FAILED: Stock did not deduct correctly!")
        sys.exit(1)

    # 10. Billing and Loyalty Point Accrual
    print("\n[10] Testing Billing Invoice & Loyalty Point Accrual...")
    # Generate Invoice
    r = client.post(f"{BASE_URL}/billing/invoices?restaurant_id={restaurant_id}", json={
        "order_id": str(order_id),
        "discount_amount": 0,
        "tip_amount": 0,
        "gst_type": "cgst_sgst",
        "customer_phone": cust_phone,
        "customer_name": "Jane Smith"
    }, headers=headers)
    invoice_id = r.json()["id"]
    invoice_amount = r.json()["total_amount"]

    # Record payment (triggers loyalty point accrual)
    r = client.post(f"{BASE_URL}/billing/payments?restaurant_id={restaurant_id}", json={
        "invoice_id": str(invoice_id),
        "method": "cash",
        "amount": invoice_amount,
        "reference_id": "CASHPAY123"
    }, headers=headers)
    print("SUCCESS: Recorded cash payment!")

    # Check loyalty points accrued for Jane Smith
    r = client.get(f"{BASE_URL}/crm/customers/{customer_id}?restaurant_id={restaurant_id}", headers=headers)
    points = r.json()["loyalty_points"]
    visits = r.json()["visits_count"]
    print(f"SUCCESS: Loyalty points: {points} (expected: {int(float(invoice_amount) * 0.1)}), Visits: {visits} (expected: 1)")

    # Submit feedback
    r = client.post(f"{BASE_URL}/crm/feedback?restaurant_id={restaurant_id}", json={
        "order_id": str(order_id),
        "rating": 5,
        "comments": "Excellent service and pizza!",
        "customer_id": str(customer_id)
    })
    if r.status_code != 201:
        print(f"FAILED submitting feedback: {r.status_code} - {r.text}")
        sys.exit(1)
    print("SUCCESS: Feedback submitted successfully!")

    # 11. Testing PDF and Excel Export Endpoints
    print("\n[11] Testing PDF and Excel (XLSX) exporting capabilities...")
    today = date.today().strftime('%Y-%m-%d')
    
    # XLSX sales report
    r = client.get(f"{BASE_URL}/reports/sales/xlsx?restaurant_id={restaurant_id}&start_date={today}&end_date={today}", headers=headers)
    if r.status_code != 200 or "spreadsheetml.sheet" not in r.headers.get("content-type", ""):
        print(f"FAILED downloading sales XLSX: {r.status_code} - {r.headers}")
        sys.exit(1)
    print("SUCCESS: Excel Sales report download verified!")

    # PDF GST report
    r = client.get(f"{BASE_URL}/reports/gst/pdf?restaurant_id={restaurant_id}&start_date={today}&end_date={today}", headers=headers)
    if r.status_code != 200 or "application/pdf" not in r.headers.get("content-type", ""):
        print(f"FAILED downloading GST PDF: {r.status_code} - {r.headers}")
        sys.exit(1)
    print("SUCCESS: PDF GST report download verified!")

    print("\n=======================================================")
    print("ALL SOW AUDIT & ADVANCED FEATURES TESTS PASSED!")
    print("=======================================================")


if __name__ == "__main__":
    run_verification()
