from typing import Optional

import requests

BASE_URL = "https://discuit.org/api"


def login(username: str, password: str) -> Optional[dict[str, str]]:
    """
    Login to the API and return session cookies.

    Returns:
        dict: Dictionary containing SID and csrftoken
    """
    initial_url = f"{BASE_URL}/_initial"
    login_url = f"{BASE_URL}/_login"
    payload = {
        "username": username,
        "password": password
    }

    try:
        response = requests.get(initial_url)
        response.raise_for_status()

        cookies = response.cookies
        auth = {
            'SID': cookies.get('SID'),
            'csrftoken': cookies.get('csrftoken'),
        }

        if not auth['SID'] or not auth['csrftoken']:
            print("Error: Failed to retrieve cookies from login response")
            return None

        login_response = requests.post(login_url,
                                       cookies={'SID': auth['SID']},
                                       headers={'X-Csrf-Token': auth['csrftoken']},
                                       json=payload)
        login_response.raise_for_status()

        print("Login successful")
        return auth

    except requests.exceptions.RequestException as e:
        print(f"Login failed: {e}")
        return None


def fetch_community(auth: dict[str, str], community_name: str = None) -> Optional[dict[str, str]]:
    community_url = f"{BASE_URL}/communities/{community_name}?byName=true"
    try:
        response = requests.get(community_url,
                                cookies={'SID': auth['SID']},
                                headers={'X-Csrf-Token': auth['csrftoken']})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch community ({community_name}) info: {e}")
        return None


def fetch_posts(auth: dict[str, str], next_param: str = None) -> Optional[dict[str, str]]:
    posts_url = f"{BASE_URL}/posts"
    params = {
        'feed': 'all',
        'sort': 'latest',
    }

    if next_param:
        params['next'] = next_param

    try:
        response = requests.get(posts_url,
                                cookies={'SID': auth['SID']},
                                headers={'X-Csrf-Token': auth['csrftoken']},
                                params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch posts: {e}")
        return None


def comment(auth: dict[str, str], post_id: str, message: str) -> None:
    posts_url = f"{BASE_URL}/posts/{post_id}/comments"

    try:
        response = requests.post(posts_url,
                                 cookies={'SID': auth['SID']},
                                 headers={'X-Csrf-Token': auth['csrftoken']},
                                 json={
                                     'body': message,
                                 })
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to post message: {e}")
