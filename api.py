import pandas as pd
import requests
import os
from utils import decode_password, find_user_by_email

def get_auth_token(config,endpoints):
    headers = {
        "Content-Type": "application/json",
    }
    login_url = config["base_url"] + endpoints["login"]
    payload = {
        "username": config["admin_username"],
        "password":config["admin_password"]
    }

    print(f" Logging in to {login_url} ...")
    response = requests.post(login_url, json=payload, headers=headers)

    if response.status_code != 200:
        raise Exception(f" Login failed: {response.status_code}\n{response.text}")

    data = response.json()
    token = data["data"]["jwt"]

    if not token:
        raise Exception(f"Token not found in response: {data}")

    print(" Successfully fetched login token\n")
    return token


def fetch_all_tenants(instance_config,endpoints,token):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    fetch_tenent_list_url=instance_config["base_url"] + endpoints["tenants"]
    response = requests.get(fetch_tenent_list_url,headers=headers)
    try:
        res_json = response.json()
    except ValueError:
        res_json = {}
 
    if res_json.get("status") is True:
        print(" fetched tenant list successfully")
        return res_json.get("data",[])
    else:
        print(f"Logout failed: {response.status_code}")
        print("Response Text:", response.text)


def logout_user(logout_url, token, tenant_id):
    if not token.startswith("Bearer "):
        token = "Bearer " + token.strip()
    files = {
        "token": (None, token)  
    }
 
    print(f"Logging out of {logout_url} ...")
    response = requests.post(logout_url, files=files)
 
    print("logout response:", response)
 
    try:
        res_json = response.json()
    except ValueError:
        res_json = {}
 
    if res_json.get("status") is True:
        print(" Logout successful!")
    else:
        print(f"Logout failed: {response.status_code}")
        print("Response Text:", response.text)

def fetch_competencies(headers, config):
    url = config["base_url"] + config["competency_endpoint"]
    allowed = ["All Services & RRRs"]

    print("Fetching competencies...")
    res = requests.get(url, headers=headers)
    data = res.json()

    competency_list = [
        item for item in data.get("data", [])
        if item["name"] in allowed
    ]

    if not competency_list:
        raise Exception(" 'All Services & RRRs' competency missing!")

    print("Fetched competency successfully")
    return competency_list

def fetch_roles(headers, config):
    fetch_roles_url = config["base_url"] + config["roles_endoint"]

    print("Fetching roles...")

    res = requests.get(fetch_roles_url, headers=headers)
    data = res.json()
  
    allowed = ["Corrections", "Senior Examiner", "Tenant Admin"]

    role_ids =[
        item for item in data.get("data", [])
        if item["userRole"] in allowed
    ]

    return role_ids

def create_examiner(user_data, headers, config):
    create_user_url = config["base_url"] + config["create_user_endpoint"]
    competencies = fetch_competencies(headers, config)
    roles = fetch_roles(headers, config)
    # enquiry = fetch_enquiry_types(headers, config)
    payload = {
        "competencies": competencies,
        "enabled": True,
        "isOldUser": False,
        "username": str(user_data["Forename"]).strip(),
        "firstName": str(user_data["Forename"]).strip(),
        "lastName": str(user_data["Family Name"]).strip(),
        "email": str(user_data["Staff Email"]).strip(),
        "phone": str(user_data["Telephone"]).strip(),
        "department": "it",
        "roles": roles,
        "tags": [],
        "enquiries": [],
        "enquiryTypes": []
    }

    response = requests.post(create_user_url, json=payload, headers=headers)
    return response.json()

def fetch_all_users(instance_config,endpoints, headers):
    url = instance_config["base_url"] + endpoints["internal-user"]
    res = requests.get(url, headers=headers)

    try:
        data = res.json()
        return data.get("data", [])
    except:
        return []

def delete_user(user_id, config, headers):
    delete_url = config["base_url"] + f"/api/internal-user/internal-user/{user_id}"

    print(f"Deleting user {user_id} ...")

    response = requests.delete(delete_url, headers=headers)

    if response.status_code in [200, 204]:
        print("✔ User deleted successfully")
        return True

    try:
        print("Delete failed:", response.json())
    except:
        print("Delete failed:", response.text)

    return False

def disable_user(user_id, config, headers):
    disable_url = config["base_url"] + f"/api/internal-user/internal-user/{user_id}/false"

    print(f"Disabling user {user_id} ...")

    response = requests.get(disable_url, headers=headers)

    if response.status_code in [200, 204]:
        print("✔ User disabled successfully")
        return True

    try:
        print("Disable the user got failed:", response.json())
    except:
        print("Disable the user got failed:", response.text)

    return False

def process_csv(tenant_cfg,token,instance_config,endpoints):



    file_path = instance_config["excel_path"]
 
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV/Excel file not found: {file_path}")
 
    try:
        df = pd.read_excel(file_path, sheet_name='Export',engine='openpyxl')
    except Exception:
        df = pd.read_excel(file_path, sheet_name='Export',engine='openpyxl', dtype=str)

    df.columns = df.columns.str.strip().str.replace("\u00A0", " ")
 
    # token = get_auth_token(config)
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "lava-tenant": tenant_cfg["tenant_id"]
    }
 
    tenant_results = {}

    all_users = fetch_all_users(instance_config,endpoints, headers)

    print("all users", all_users)
 
    # for index, row in df.iterrows():
    #     email = row.get("Staff Email")
    #     role = str(row.get("Role", "")).strip().lower()
    #     company = str(row.get("Staff Company", "")).strip().lower()
 
    #     if role != "examiner":
    #         continue

    #     if "revoked" in company:
    #         print(f"{email} is revoked → checking user...")
        
    #         user = find_user_by_email(all_users, email)

    #         if user:
    #             user_id = user.get("id")
    #             print(f"User exists {email}. Disabling the user ID: {user_id} ...")

    #             disabled = disable_user(user_id, config, headers)

    #             if disabled:
    #                 print(f"✔ Disabled revoked user: {email}")
    #             else:
    #                 print(f"✖ Failed to disable the user: {email}")
    #         else:
    #             print(f"No user found for revoked email {email} , So skipping this user")

    #         continue   # skip creation
 
    #     print(f"Creating internal-user: {email} ...")
 
    #     try:
    #         res_json = create_examiner(row, headers, config)
    #         if res_json.get("status") == True:
    #             print(f" ✔ Created internal-user: {email}")
    #         else:
    #             print(f" ✖ Failed to create {email}")
    #             print(" Message:", res_json.get("msg"))
    #         # success = res_json.get("status") == True
    #         # tenant_results[email] = success
 
    #     except Exception as e:
    #         print("Exception occurs"+str(e))
 
    # return tenant_results

