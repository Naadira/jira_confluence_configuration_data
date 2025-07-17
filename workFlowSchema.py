import os
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
import pandas as pd

# Load environment variables from .env
load_dotenv()

JIRA_SITE = os.getenv("JIRA_SITE")
EMAIL = os.getenv("EMAIL")
API_TOKEN = os.getenv("API_TOKEN")

# print(JIRA_SITE, EMAIL, API_TOKEN)
auth = HTTPBasicAuth(EMAIL, API_TOKEN)
headers = {"Accept": "application/json"}

def fetch_workflow_schemes():
    url = f"{JIRA_SITE}/rest/api/3/workflowscheme"
    # auth = HTTPBasicAuth(EMAIL, API_TOKEN)
    # headers = {"Accept": "application/json"}

    start_at = 0
    max_results = 50
    workflow_schemes = []

    while True:
        params = {"startAt": start_at, "maxResults": max_results}
        response = requests.get(url, headers=headers, auth=auth, params=params)

        if response.status_code != 200:
            raise Exception(f"Error {response.status_code}: {response.text}")

        data = response.json()
        workflow_schemes.extend(data.get("values", []))

        if data.get("isLast", True):
            break
        start_at += max_results

    return workflow_schemes

def fetch_workflows():
    url = f"{JIRA_SITE}/rest/api/3/workflow/search"
    start_at = 0
    max_results = 50
    workflow_names = []

    while True:
        params = {"startAt": start_at, "maxResults": max_results}
        response = requests.get(url, headers=headers, auth=auth, params=params)

        if response.status_code != 200:
            raise Exception(f"Error fetching workflows: {response.status_code}")

        data = response.json()
        values = data.get("values", [])
        for wf in values:
            name = wf.get("id", {}).get("name")
            if name:
                workflow_names.append(name)

        if data.get("isLast", True):
            break
        start_at += max_results

    return workflow_names

def fetch_screens():
    url = f"{JIRA_SITE}/rest/api/3/screens"
    start_at = 0
    max_results = 100
    all_screens = []

    while True:
        params = {"startAt": start_at, "maxResults": max_results}
        response = requests.get(url, headers=headers, auth=auth, params=params)
        if response.status_code != 200:
            raise Exception(f"Error fetching screens: {response.status_code}")
        data = response.json()
        screens = data.get("values", []) 
    
        all_screens.extend(screens)
        if data.get("isLast", True):
            break
        start_at += max_results

    return all_screens

def fetch_screen_schemes():
    url = f"{JIRA_SITE}/rest/api/3/screenscheme"
    start = 0
    max_results = 50
    all_schemes = []

    while True:
        response = requests.get(
            f"{url}?startAt={start}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )
        if response.status_code != 200:
            raise Exception(f"Error fetching screen schemes: {response.status_code}")
        data = response.json()
        all_schemes.extend(data.get("values", []))
        if data.get("isLast", True):
            break
        start += max_results

    return all_schemes

# def save_to_excel(workflow_schemes, workflow_names, screens, filename="jira_workflow_data.xlsx"):
#     # Workflow Schemes sheet
#     df_schemes = pd.DataFrame([{
#         "Name": ws.get("name"),
#         "Description": ws.get("description", "")
#     } for ws in workflow_schemes])
#     df_schemes.loc[len(df_schemes.index)] = {
#         "Name": f"Total workflow schemes: {len(df_schemes)}",
#         "Description": ""
#     }

#     # Workflows sheet
#     df_workflows = pd.DataFrame({"Workflow Name": workflow_names})
#     df_workflows.loc[len(df_workflows.index)] = {
#         "Workflow Name": f"Total workflows: {len(workflow_names)}"
#     }

#     # Screens sheet
#     df_screens = pd.DataFrame({"Screen Name": [s.get("name", "Unnamed") for s in screens]})
#     df_screens.loc[len(df_screens.index)] = {
#         "Screen Name": f"Total screens: {len(screens)}"
#     }

#     # Save to Excel with 3 sheets
#     with pd.ExcelWriter(filename, engine="openpyxl") as writer:
#         df_schemes.to_excel(writer, sheet_name="Workflow Schemes", index=False)
#         df_workflows.to_excel(writer, sheet_name="Workflows", index=False)
#         df_screens.to_excel(writer, sheet_name="Screens", index=False)

#     print(f"\n✅ Data saved to {filename} with 3 sheets.")

def save_to_excel(workflow_schemes, workflow_names, screens, screen_schemes, filename="jira_workflow_data.xlsx"):
    # Workflow Schemes
    df_schemes = pd.DataFrame([{
        "Name": ws.get("name"),
        "Description": ws.get("description", "")
    } for ws in workflow_schemes])
    df_schemes.loc[len(df_schemes.index)] = {
        "Name": f"Total workflow schemes: {len(df_schemes)}",
        "Description": ""
    }

    # Workflows
    df_workflows = pd.DataFrame({"Workflow Name": workflow_names})
    df_workflows.loc[len(df_workflows.index)] = {
        "Workflow Name": f"Total workflows: {len(workflow_names)}"
    }

    # Screens
    df_screens = pd.DataFrame({"Screen Name": [s.get("name", "Unnamed") for s in screens]})
    df_screens.loc[len(df_screens.index)] = {
        "Screen Name": f"Total screens: {len(screens)}"
    }

    # Screen Schemes
    df_screen_schemes = pd.DataFrame([{
        "Name": ss.get("name"),
        "Description": ss.get("description", "")
    } for ss in screen_schemes])
    df_screen_schemes.loc[len(df_screen_schemes.index)] = {
        "Name": f"Total screen schemes: {len(df_screen_schemes)}",
        "Description": ""
    }

    # Write all to Excel
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df_schemes.to_excel(writer, sheet_name="Workflow Schemes", index=False)
        df_workflows.to_excel(writer, sheet_name="Workflows", index=False)
        df_screens.to_excel(writer, sheet_name="Screens", index=False)
        df_screen_schemes.to_excel(writer, sheet_name="Screen Schemes", index=False)

    print(f"\n✅ Data saved to {filename} with 4 sheets.")


if __name__ == "__main__":
    try:
        workflow_schemes = fetch_workflow_schemes()
        workflow_names = fetch_workflows()
        screens = fetch_screens()
        screen_schemes = fetch_screen_schemes()
        save_to_excel(workflow_schemes, workflow_names, screens, screen_schemes)
        
    except Exception as e:
        print(f"❌ {e}")
