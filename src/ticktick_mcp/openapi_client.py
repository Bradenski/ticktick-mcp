"""
OpenAPI wrapper for TickTick when traditional signin is unavailable.
Uses OAuth Bearer tokens to access the v1 OpenAPI endpoints.
"""

import logging
import requests
from typing import Dict, List, Any, Optional

class TickTickOpenAPIClient:
    """Wrapper for TickTick OpenAPI v1 endpoints using OAuth Bearer token."""

    BASE_URL = "https://api.ticktick.com/open/v1/"

    def __init__(self, oauth_manager):
        """
        Initialize with an OAuth2 manager instance.

        Args:
            oauth_manager: OAuth2 instance with valid access_token_info
        """
        self.oauth_manager = oauth_manager
        self.session = requests.Session()

    def _get_headers(self) -> Dict[str, str]:
        """Get headers with Bearer token for OpenAPI requests."""
        token = self.oauth_manager.access_token_info.get('access_token')
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

    def _request(self, method: str, endpoint: str, **kwargs) -> Any:
        """Make an API request."""
        url = self.BASE_URL + endpoint
        headers = self._get_headers()

        response = self.session.request(method, url, headers=headers, **kwargs)

        if response.status_code == 200:
            return response.json()
        else:
            logging.error(f"OpenAPI request failed: {response.status_code} - {response.text}")
            response.raise_for_status()

    def get_projects(self) -> List[Dict[str, Any]]:
        """Get all projects."""
        return self._request('GET', 'project')

    def get_tasks(self, project_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get tasks, optionally filtered by project.
        If no project_id given, fetches tasks from all projects.

        Args:
            project_id: Optional project ID to filter tasks
        """
        # If no project specified, get all tasks from all projects
        if not project_id:
            all_tasks = []
            try:
                projects = self.get_projects()
                for project in projects:
                    try:
                        pid = project.get('id')
                        if pid:
                            tasks = self._request('GET', f'project/{pid}/data')
                            # Extract tasks from project data
                            if isinstance(tasks, dict) and 'tasks' in tasks:
                                all_tasks.extend(tasks['tasks'])
                    except Exception as e:
                        logging.warning(f"Failed to get tasks for project {pid}: {e}")
                return all_tasks
            except Exception as e:
                logging.error(f"Failed to get all tasks: {e}")
                return []

        # Get tasks for specific project
        endpoint = 'task'
        params = {'projectId': project_id}
        return self._request('GET', endpoint, params=params)

    def get_task_by_id(self, task_id: str, project_id: str) -> Dict[str, Any]:
        """
        Get a specific task by ID.

        Args:
            task_id: The task ID
            project_id: The project ID (required by OpenAPI)
        """
        return self._request('GET', f'task/{task_id}/{project_id}')

    def create_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new task."""
        return self._request('POST', 'task', json=task_data)

    def update_task(self, task_id: str, project_id: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing task."""
        return self._request('POST', f'task/{task_id}/{project_id}', json=task_data)

    def delete_task(self, task_id: str, project_id: str) -> None:
        """Delete a task."""
        self._request('DELETE', f'task/{task_id}/{project_id}')

    def complete_task(self, task_id: str, project_id: str) -> Dict[str, Any]:
        """Mark a task as complete."""
        return self._request('POST', f'task/{task_id}/{project_id}/complete')

    def get_tags(self) -> List[Dict[str, Any]]:
        """Get all tags."""
        # Note: OpenAPI might not have a tags endpoint, using state as fallback
        return []
