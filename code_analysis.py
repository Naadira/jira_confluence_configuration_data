import os
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
import pandas as pd
import string
# from WorkFlow import fetch_workflow_schemes

# Load environment variables from .env
# load_dotenv()
load_dotenv(dotenv_path=".env", override=True)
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

def get_custom_fields():
    url = f"{JIRA_SITE}/rest/api/3/field"
    response = requests.get(url, headers=headers, auth=auth)

    if response.status_code != 200:
        raise Exception(f"Failed to fetch custom fields: {response.status_code}")

    fields = response.json()
    custom_fields = [field for field in fields if field.get('custom', False)]
    return custom_fields

def fetch_notification_schemes():
    url = f"{JIRA_SITE}/rest/api/3/notificationscheme"
    auth = HTTPBasicAuth(EMAIL, API_TOKEN)
    headers = {"Accept": "application/json"}

    response = requests.get(url, headers=headers, auth=auth)
    data = response.json()
    schemes = data.get("values", [])

    processed_schemes = []
    assigned_count = 0
    unassigned_count = 0

    for scheme in schemes:
        scheme_name = scheme.get("name")
        project_id = scheme.get("scope", {}).get("project", {}).get("id")

        if project_id:
            project_url = f"{JIRA_SITE}/rest/api/3/project/{project_id}"
            project_response = requests.get(project_url, headers=headers, auth=auth)
            project_name = project_response.json().get("name") if project_response.status_code == 200 else f"(Unknown ID: {project_id})"
            assigned_count += 1
        else:
            project_name = "Not assigned to any project"
            unassigned_count += 1

        processed_schemes.append({
            "Notification Scheme": scheme_name,
            "Project Assigned": project_name
        })

    return {
        "data": processed_schemes,
        "total": len(schemes),
        "assigned": assigned_count,
        "unassigned": unassigned_count
    }

def fetch_permission_schemes():
    url = f"{JIRA_SITE}/rest/api/3/permissionscheme"
    auth = HTTPBasicAuth(EMAIL, API_TOKEN)
    headers = {"Accept": "application/json"}

    response = requests.get(url, headers=headers, auth=auth)
    if response.status_code != 200:
        print("❌ Failed to fetch permission schemes:", response.text)
        return {"data": [], "total": 0}

    data = response.json()
    schemes = data.get("permissionSchemes", [])
    processed_schemes = [{"Permission Scheme": s.get("name", ""), "Description": s.get("description", "")} for s in schemes]

    return {
        "data": processed_schemes,
        "total": len(processed_schemes)
    }

def fetch_priority_schemes():
    url = f"{JIRA_SITE}/rest/api/3/priorityscheme"
    response = requests.get(url, headers=headers, auth=auth)
    if response.status_code != 200:
        print("❌ Failed to fetch priority schemes:", response.text)
        return []

    data = response.json()
    schemes = data.get("values", [])
    for scheme in schemes:
        return [{"Priority Scheme": s.get("name", ""), "Description": s.get("description", "")} for s in schemes]

def fetch_issue_type_screen_schemes():
    url = f"{JIRA_SITE}/rest/api/3/issuetypescreenscheme"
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
            print("❌ Failed to fetch issue type screen schemes:", response.text)
            break

        data = response.json()
        all_schemes.extend(data.get("values", []))

        if data.get("isLast", True):
            break

        start += max_results
    for scheme in all_schemes:
         return [{"Issue Type Screen Scheme": s.get("name", ""), "Description": s.get("description", "")} for s in all_schemes]

def fetch_issue_type():
        url = f"{JIRA_SITE}/rest/api/3/issuetype"
        response = requests.get(url, headers=headers, auth=auth)
        response.raise_for_status()
        issue_types = response.json()

        data = []
        seen_ids = set()
        total_issues = 0
        issue_type_count = 0

        for itype in issue_types:
            itype_id = itype.get("id")
            name = itype.get("name")

            if itype_id in seen_ids:
                continue
            seen_ids.add(itype_id)

            jql = f'issuetype = {itype_id}'
            # print(f"Issues Type :{itype_id},Hello")
            search_url = f"{JIRA_SITE}/rest/api/3/search?jql=issuetype%3D{itype_id.strip()}&maxResults=0"
            try:
                count_response = requests.get(search_url, headers=headers, auth=auth)
                count_response.raise_for_status()
                # print("Response:"count_response.json())
                count = count_response.json()["total"]
            except Exception:
                count = "Error"

            if isinstance(count, int):
                total_issues += count
                issue_type_count += 1

            data.append({
                "ID": itype_id,
                "Issue type": name,
                "Issue Count": count
            })

        data.append({
            "ID": "",
            "Issue type": f"Total Issue Types: {issue_type_count}",
            "Issue Count": f"Total Issue Count: {total_issues}"
        })

        return data  # Just a list of dictionaries — not a DataFrame

def fetch_field_configurations():
    url = f"{JIRA_SITE}/rest/api/3/fieldconfiguration"
    start_at = 0
    max_results = 50
    all_field_configs = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            raise Exception(f"Failed to fetch field configs: {response.status_code} - {response.text}")

        data = response.json()
        values = data.get("values", [])

        for config in values:
            all_field_configs.append({
                "ID": config.get("id"),
                "Name": config.get("name"),
                "Description": config.get("description", ""),
            })

        if data.get("isLast", True):
            break

        start_at += max_results

    # Add total row
    all_field_configs.append({
        "ID": "",
        "Name": f"Total Count: {len(all_field_configs)}",
        "Description": "",
    })

    return all_field_configs

def fetch_field_configurations_scheme():
    url = f"{JIRA_SITE}/rest/api/3/fieldconfigurationscheme"
    start_at = 0
    max_results = 50
    total_config_schemes = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            raise Exception(f"❌ Failed to fetch: {response.status_code} - {response.text}")

        data = response.json()
        schemes = data.get("values", [])

        if not schemes:
            break

        for scheme in schemes:
            total_config_schemes.append({
                "ID": scheme.get("id"),
                "Name": scheme.get("name"),
                "Description": scheme.get("description", "")
            })

        if len(schemes) < max_results:
            break

        start_at += max_results

    # Add total row
    total_config_schemes.append({
        "ID": "",
        "Name": f"Total Count: {len(total_config_schemes)}",
        "Description": ""
    })

    return total_config_schemes

def fetch_priorities():
    url = f"{JIRA_SITE}/rest/api/3/priority"
    response = requests.get(url, headers=headers, auth=auth)

    if response.status_code != 200:
        raise Exception(f"Error fetching priorities: {response.status_code} - {response.text}")

    priorities = response.json()
    return [{
        "ID": p.get("id"),
        "Name": p.get("name"),
        "Description": p.get("description", "")
    } for p in priorities]

# === FETCH STATUSES ===
def fetch_statuses():
    url = f"{JIRA_SITE}/rest/api/3/status"
    response = requests.get(url, headers=headers, auth=auth)

    if response.status_code != 200:
        print(f"❌ Failed to fetch statuses: {response.status_code} - {response.text}")
        return []

    statuses = response.json()
    all_statuses = []

    for status in statuses:
        all_statuses.append({
            "ID": status.get("id"),
            "Name": status.get("name"),
            "Description": status.get("description", ""),
            "Category": status.get("statusCategory", {}).get("name", ""),
        })

    # Add total row
    all_statuses.append({
        "ID": "",
        "Name": f"Total Count: {len(all_statuses)}",
        "Description": "",
        "Category": "",
    })

    return all_statuses

def fetch_resolutions():
    url = f"{JIRA_SITE}/rest/api/3/resolution"
    response = requests.get(url, headers=headers, auth=auth)

    if response.status_code != 200:
        print(f"❌ Failed to fetch resolutions: {response.status_code} - {response.text}")
        return []

    resolutions = response.json()
    all_resolutions = []

    for res in resolutions:
        all_resolutions.append({
            "ID": res.get("id"),
            "Name": res.get("name"),
            "Description": res.get("description", "")
        })

    # Add total row
    all_resolutions.append({
        "ID": "",
        "Name": f"Total Count: {len(all_resolutions)}",
        "Description": ""
    })

    return all_resolutions

# === FETCH ISSUE SECURITY SCHEMES ===
def fetch_issue_security_schemes():
    url = f"{JIRA_SITE}/rest/api/3/issuesecurityschemes"
    response = requests.get(url, headers=headers, auth=auth)

    if response.status_code != 200:
        print(f"❌ Failed to fetch issue security schemes: {response.status_code} - {response.text}")
        return []

    schemes_data = response.json()
    schemes = schemes_data.get("issueSecuritySchemes", [])

    all_schemes = []
    for scheme in schemes:
        all_schemes.append({
            "ID": scheme.get("id"),
            "Name": scheme.get("name"),
            "Description": scheme.get("description", ""),
        })

    return all_schemes

# === FETCH PROJECTS ===
def fetch_projects():
    url = f"{JIRA_SITE}/rest/api/3/project/search"
    start_at = 0
    max_results = 50
    all_projects = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            print(f"❌ Failed to fetch projects: {response.status_code} - {response.text}")
            return []

        data = response.json()
        projects = data.get("values", [])

        for proj in projects:
            all_projects.append({
                "ID": proj.get("id"),
                "Key": proj.get("key"),
                "Name": proj.get("name"),
                "Project Type": proj.get("projectTypeKey", ""),
            })

        if start_at + max_results >= data.get("total", 0):
            break

        start_at += max_results

    return all_projects

# === FETCH ISSUE LINK TYPES ===
def fetch_issue_link_types():
    url = f"{JIRA_SITE}/rest/api/3/issueLinkType"
    response = requests.get(url, headers=headers, auth=auth)

    if response.status_code != 200:
        print(f"❌ Failed to fetch issue link types: {response.status_code} - {response.text}")
        return []

    data = response.json()
    link_types = data.get("issueLinkTypes", [])

    results = []
    for lt in link_types:
        results.append({
            "ID": lt.get("id"),
            "Name": lt.get("name"),
            "Inward Description": lt.get("inward"),
            "Outward Description": lt.get("outward"),
        })

    return results

# === FETCH FILTERS ===
def fetch_filters():
    url = f"{JIRA_SITE}/rest/api/3/filter/search"
    start_at = 0
    max_results = 50
    all_filters = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            print(f"❌ Failed to fetch filters: {response.status_code} - {response.text}")
            break

        data = response.json()
        filters = data.get("values", [])
        if not filters:
            break

        for f in filters:
            all_filters.append({
                "ID": f.get("id"),
                "Name": f.get("name"),
            })

        if data.get("isLast", True):
            break

        start_at += max_results

    return all_filters

# === FETCH BOARDS ===
def fetch_boards():
    url = f"{JIRA_SITE}/rest/agile/1.0/board"
    start_at = 0
    max_results = 50
    all_boards = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            print(f"❌ Failed to fetch boards: {response.status_code} - {response.text}")
            break

        data = response.json()
        boards = data.get("values", [])
        if not boards:
            break

        for board in boards:
            all_boards.append({
                "ID": board.get("id"),
                "Name": board.get("name"),
                "Type": board.get("type"),
                "Project Key": board.get("location", {}).get("projectKey"),
                "Location Name": board.get("location", {}).get("name"),
            })

        if start_at + max_results >= data.get("total", 0):
            break

        start_at += max_results

    return all_boards

# === FETCH DASHBOARDS ===
def fetch_dashboards():
    url = f"{JIRA_SITE}/rest/api/3/dashboard"
    start_at = 0
    max_results = 50
    all_dashboards = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            print(f"❌ Failed to fetch dashboards: {response.status_code} - {response.text}")
            break

        data = response.json()
        dashboards = data.get("dashboards", [])
        if not dashboards:
            break

        for dash in dashboards:
            all_dashboards.append({
                "ID": dash.get("id"),
                "Name": dash.get("name"),
                "Owner": dash.get("owner", {}).get("displayName"),
                "View URL": dash.get("view"),
            })

        if start_at + max_results >= data.get("total", 0):
            break

        start_at += max_results

    return all_dashboards

# === FETCH GROUPS ===
def fetch_all_groups():
    groups = []
    seen_names = set()

    for letter in string.ascii_lowercase:
        start = 0

        while True:
            url = f"{JIRA_SITE}/rest/api/3/groups/picker?startAt={start}&maxResults=50&query={letter}"
            response = requests.get(url, headers=headers, auth=auth)

            if response.status_code != 200:
                print(f"❌ Failed for '{letter}' - {response.status_code}")
                break

            data = response.json()
            group_list = data.get("groups", [])

            if not group_list:
                break

            new_found = 0
            for group in group_list:
                name = group.get("name")
                if name and name not in seen_names:
                    seen_names.add(name)
                    groups.append({
                        "Name": name,
                        "Group ID": group.get("groupId"),
                    })
                    new_found += 1

            if new_found == 0 or len(group_list) < 50:
                break

            start += 50

    return groups

# === FETCH ALL USERS ===
def fetch_all_users():
    url = f"{JIRA_SITE}/rest/api/3/users/search"
    start_at = 0
    max_results = 50
    all_users = []

    while True:
        response = requests.get(
            f"{url}?startAt={start_at}&maxResults={max_results}",
            headers=headers,
            auth=auth
        )

        if response.status_code != 200:
            print("❌ Failed to fetch users:", response.status_code, response.text)
            return []

        users = response.json()
        if not users:
            break

        for user in users:
            all_users.append({
                "Account ID": user.get("accountId"),
                "Display Name": user.get("displayName"),
                "Email": user.get("emailAddress", "N/A"),
                "Active": user.get("active"),
                "Account Type": user.get("accountType")
            })

        start_at += max_results

    return all_users

def save_to_excel(workflow_schemes, workflow_names, screens, screen_schemes, custom_fields, notification_schemes,permission_schemes,priority_schemes,issue_type_screen_schemes, issue_types_data, field_configs,field_config_schemes, priority, statuses, resolutions, issue_security_schemes, projects, issue_link_types, filters, boards, dashboards, groups,users, filename="wellframe.xlsx"):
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

    # Custom Fields
    df_custom_fields = pd.DataFrame([{
        "ID": f.get("id"),
        "Name": f.get("name")
    } for f in custom_fields])
    df_custom_fields.loc[len(df_custom_fields.index)] = {
        "ID": "",
        "Name": f"Total custom fields: {len(custom_fields)}"
    }

    # Notification Schemes
    df_notification_schemes = pd.DataFrame(notification_schemes.get("data", []))

    # Add total, assigned, and unassigned summary rows
    df_notification_schemes.loc[len(df_notification_schemes.index)] = {
        "Notification Scheme": f"Total Notification Schemes: {notification_schemes.get('total', 0)}",
        "Project Assigned": ""
    }
    df_notification_schemes.loc[len(df_notification_schemes.index)] = {
        "Notification Scheme": f"Assigned to Projects: {notification_schemes.get('assigned', 0)}",
        "Project Assigned": ""
    }
    df_notification_schemes.loc[len(df_notification_schemes.index)] = {
        "Notification Scheme": f"Unassigned: {notification_schemes.get('unassigned', 0)}",
        "Project Assigned": ""
    }

    # Permission Schemes
    df_permission_schemes = pd.DataFrame(permission_schemes.get("data", []))
    df_permission_schemes.loc[len(df_permission_schemes.index)] = {
            "Permission Scheme": f"Total Permission Schemes: {permission_schemes.get('total', 0)}",
            "Description": ""
        }
    
    # Priority Schemes sheet
    df_priority_scheme = pd.DataFrame(priority_schemes)
    df_priority_scheme.loc[len(df_priority_scheme.index)] = {
        "Priority Scheme": f"Total priority schemes: {len(priority_schemes)}",
        "Description": ""
    }
    
    # Issue Type Screen Scheme Sheet
    df_its_schemes = pd.DataFrame(issue_type_screen_schemes)
    df_its_schemes.loc[len(df_its_schemes.index)] = {
        "Issue Type Screen Scheme": f"Total issue type screen schemes: {len(issue_type_screen_schemes)}",
        "Description": ""
    }

    # Issue Types (convert data to DataFrame here)
    df_issue_types = pd.DataFrame(issue_types_data)
    
    #Field Configuration
    df_field_configs = pd.DataFrame(field_configs)

    #Field Configuration Schemes
    df_field_config_schemes = pd.DataFrame(field_config_schemes)

    # Priority
    if priority:
            df_priorities = pd.DataFrame(priority)
            df_priorities.loc[len(df_priorities.index)] = {
                "ID": "",
                "Name": f"Total Priorities: {len(priority)}",
                "Description": ""
            }
    
    # Statuses
    df_statuses = pd.DataFrame(statuses)

    # Resolutions
    df_resolutions = pd.DataFrame(resolutions)

    # === ISSUE SECURITY SCHEMES SHEET ===
    df_security = pd.DataFrame(issue_security_schemes)
    if not df_security.empty:
        total_row = pd.DataFrame([{
            "ID": "",
            "Name": f"Total Count: {len(df_security)}",
            "Description": "",
        }])
        df_security = pd.concat([df_security, total_row], ignore_index=True)

    # === PROJECTS ===
    df_projects = pd.DataFrame(projects)
    if not df_projects.empty:
        total_row = pd.DataFrame([{
            "ID": "",
            "Key": "",
            "Name": f"Total Count: {len(df_projects)}",
            "Project Type": "",
        }])
        df_projects = pd.concat([df_projects, total_row], ignore_index=True)

    # === ISSUE LINK TYPES ===
    df_links = pd.DataFrame(issue_link_types)
    if not df_links.empty:
        df_links = pd.concat([
            df_links,
            pd.DataFrame([{
                "ID": "",
                "Name": f"Total Count: {len(df_links)}",
                "Inward Description": "",
                "Outward Description": "",
            }])
        ], ignore_index=True)

     # Filters
    df_filters = pd.DataFrame(filters)
    df_filters.loc[len(df_filters.index)] = {
        "ID": "",
        "Name": f"Total filters: {len(df_filters)}"
    }

    # Boards
    df_boards = pd.DataFrame(boards)
    df_boards.loc[len(df_boards.index)] = {
        "ID": "",
        "Name": f"Total Count: {len(boards)}",
        "Type": "",
        "Project Key": "",
        "Location Name": ""
    }

     # Dashboards
    df_dashboards = pd.DataFrame(dashboards)
    df_dashboards.loc[len(df_dashboards.index)] = {
        "ID": "",
        "Name": f"Total Count: {len(dashboards)}",
        "Owner": "",
        "View URL": ""
    }
    # Groups
    df_groups = pd.DataFrame(groups)
    df_groups.loc[len(df_groups.index)] = {
        "Name": f"Total Groups = {len(groups)}",
        "Group ID": ""
    }

    # ➤ Users
    df_users = pd.DataFrame(users)
    df_users.loc[len(df_users.index)] = {
            "Account ID": "",
            "Display Name": f"Total Users: {len(users)}",
            "Email": "",
            "Active": "",
            "Account Type": ""
        }
    
    # Write all to Excel
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df_schemes.to_excel(writer, sheet_name="Workflow Schemes", index=False)
        df_workflows.to_excel(writer, sheet_name="Workflows", index=False)
        df_screens.to_excel(writer, sheet_name="Screens", index=False)
        df_screen_schemes.to_excel(writer, sheet_name="Screen Schemes", index=False)
        df_custom_fields.to_excel(writer, sheet_name="Custom Fields", index=False)
        df_notification_schemes.to_excel(writer, sheet_name="Notification Schemes", index=False)
        df_permission_schemes.to_excel(writer, sheet_name="Permission Schemes", index=False)
        df_priority_scheme.to_excel(writer, sheet_name="Priority Schemes", index=False)
        df_its_schemes.to_excel(writer, sheet_name="Issue Type Screen Schemes", index=False)
        df_issue_types.to_excel(writer, sheet_name="Issue Types", index=False)
        df_field_configs.to_excel(writer, sheet_name="Field Configurations", index=False)
        df_field_config_schemes.to_excel(writer, sheet_name="Field Config Schemes", index=False)
        df_priorities.to_excel(writer, sheet_name="Priority", index=False)
        df_statuses.to_excel(writer, sheet_name="Statuses", index=False)
        df_resolutions.to_excel(writer, sheet_name="Resolutions", index=False)
        df_security.to_excel(writer, sheet_name="Issue Security Schemes", index=False)
        df_projects.to_excel(writer, sheet_name="Projects", index=False)
        df_links.to_excel(writer, sheet_name="Issue Link Types", index=False)
        df_filters.to_excel(writer, sheet_name="Filters", index=False)
        df_boards.to_excel(writer, sheet_name="Boards", index=False)
        df_dashboards.to_excel(writer, sheet_name="Dashboards", index=False)
        df_groups.to_excel(writer, sheet_name="Groups", index=False)
        df_users.to_excel(writer, sheet_name="Users", index=False)



    print(f"\n Data saved to {filename} with 23 sheets.")


if __name__ == "__main__":
    try:
        # workflow_schemes = fetch_workflow_schemes(JIRA_SITE,headers,auth,requests)
        workflow_schemes = fetch_workflow_schemes()
        workflow_names = fetch_workflows()
        screens = fetch_screens()
        screen_schemes = fetch_screen_schemes()
        custom_fields = get_custom_fields()
        notification_schemes = fetch_notification_schemes()
        permission_schemes = fetch_permission_schemes()
        priority_schemes = fetch_priority_schemes()
        issue_type_screen_schemes = fetch_issue_type_screen_schemes()
        issue_types_data = fetch_issue_type()
        field_configs = fetch_field_configurations()
        field_config_schemes = fetch_field_configurations_scheme()  
        priority = fetch_priorities()
        statuses = fetch_statuses()
        resolutions = fetch_resolutions()
        issue_security_schemes = fetch_issue_security_schemes()
        projects = fetch_projects()
        issue_link_types = fetch_issue_link_types()
        filters = fetch_filters()
        boards = fetch_boards()
        dashboards = fetch_dashboards()
        groups = fetch_all_groups()
        users = fetch_all_users()

        # issue_types_data = fetch_issue_type()
        # print(issue_types_data)
        save_to_excel(workflow_schemes, workflow_names, screens, screen_schemes, custom_fields, notification_schemes, permission_schemes, priority_schemes, issue_type_screen_schemes, issue_types_data , field_configs , field_config_schemes , priority, statuses, resolutions, issue_security_schemes, projects, issue_link_types, filters,boards, dashboards, groups, users )

        
    except Exception as e:
        print(f"❌ {e}")
