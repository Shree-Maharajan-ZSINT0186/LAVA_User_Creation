import base64

def decode_password(encoded_pwd):
    return base64.b64decode(encoded_pwd).decode()

def find_user_by_email(all_users, email):
    email = email.strip().lower()
    for user in all_users:
        if str(user.get("email", "")).strip().lower() == email:
            return user
    return None

def filter_enabled_tenants(all_tenants_list):
    enabled_tenants = []

    for tenant in all_tenants_list:
        if tenant.get("enabled") == True:
            enabled_tenants.append({
                "tenant_name": tenant.get("name"),
                "tenant_id": tenant.get("id")
            })

    return enabled_tenants

def remove_restricted_tenants(enabled_tenants, restricted_tenants):

    filtered_tenants = []

    for tenant in enabled_tenants:
        if tenant["tenant_name"] not in restricted_tenants:
            filtered_tenants.append(tenant)

    return filtered_tenants