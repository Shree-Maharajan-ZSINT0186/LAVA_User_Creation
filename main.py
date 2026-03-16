import json
import os
from api import (
    get_auth_token,
    logout_user,
    process_csv,
    fetch_all_tenants
)

from utils import (
    filter_enabled_tenants,
    remove_restricted_tenants
)

def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    with open(config_path) as f:
        return json.load(f)


if __name__ == "__main__":

    # === Load config.json ===
    config_path = os.path.join(os.path.dirname(__file__), "config.json")

    with open(config_path) as f:
        config_data = json.load(f)

    instances = config_data["instances"]
    endpoints = config_data["endpoints"]
    restricted_tenants = config_data["restricted_tenants"]

    # === Read instance names from input file ===
    input_file_path = os.path.join(os.path.dirname(__file__), "input_LAVA_Tenants.json")

    if not os.path.exists(input_file_path):
        raise FileNotFoundError("input_LAVA_Tenants.json not found!")

    with open(input_file_path, "r") as f:
        data = json.load(f)

    selected_instances = data.get("instances", [])
    selected_tenants = data.get("tenants", [])

    print("\nInstances requested for processing:", selected_instances)

    if selected_tenants:
        print("Filtered-Tenants Mode")

    else:
        print("All-Tenants Mode")

        # === Process only matching instance names ===
        for instance_name in selected_instances:

            instance_config = instances.get(instance_name)
            if not instance_config:
                print(f"Skipping invalid instance: {instance_name}")
                continue

            print("\n=============================================")
            print(f" Processing Instance: {instance_name}")
            print("=============================================\n")

            try:
        
                token = get_auth_token(instance_config,endpoints)

                all_Teanants_list=fetch_all_tenants(instance_config,endpoints,token)

                if selected_tenants:
                    print("Filtered-Tenants Mode")

                else:
                    print("All-Tenants Mode")

                

                filter_enabled_tenants_list= filter_enabled_tenants(all_Teanants_list)

                tenants_list=remove_restricted_tenants(filter_enabled_tenants_list,restricted_tenants)

                for tenant in tenants_list:

                    tenant_cfg = {
                        "tenant_name": tenant["tenant_name"],
                        "tenant_id": tenant["tenant_id"],
                    }

                    print(f"\nProcessing tenant: {tenant_cfg['tenant_name']}")

                    results = process_csv(tenant_cfg, token,instance_config,endpoints)

                    print(f"Finished tenant: {tenant_cfg['tenant_name']}")


                # #  Example: Build logout URL using common function
                # logout_url = tenant_cfg["base_url"] + tenant_cfg["logout_endpoint"]

                # #  Call logout
                # logout_user(logout_url, token)

                print(f"Completed instance: {instance_name}\n")

            except Exception as e:
                print(f"Error in instance {instance_name}: {e}\n")

        print("\nCompleted processing selected instances")
    