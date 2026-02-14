import hopsworks
import os

def list_my_projects():
    api_key = os.getenv("HOPSWORKS_API_KEY")
    
    if not api_key:
        print("❌ Error: HOPSWORKS_API_KEY is not set in your environment.")
        return

    try:
        # We login without a project name to see what the key can find
        connection = hopsworks.login(api_key_value=api_key)
        
        # This reaches into the backend to fetch all projects tied to this key
        project_api = connection._project_api
        projects = project_api._get_owned_projects()
        
        print("\n--- Hopsworks Diagnostic Report ---")
        if not projects:
            print("⚠️ The login was successful, but ZERO projects were found for this key.")
            print("Check if your API Key has the 'project' scope enabled in Hopsworks settings.")
        else:
            print(f"✅ Found {len(projects)} project(s):")
            for p in projects:
                # This is the exact string you need for your project_name variable
                print(f"👉 Project Name: {p['projectName']}")
        print("-----------------------------------\n")
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    list_my_projects()