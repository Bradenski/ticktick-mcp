import datetime
import functools
import json
import logging
from typing import Any, Dict, List, Optional

from .client import TickTickClientSingleton

TaskObject = Dict[str, Any]

# Define the ToolLogicError exception
class ToolLogicError(Exception):
    pass

# --- Helper Function --- #
def format_response(result: Any) -> str:
    """Formats the result from ticktick-py into a JSON string for MCP."""
    if isinstance(result, (dict, list)):
        try:
            return json.dumps(result, indent=2, default=str)
        except TypeError as e:
            logging.error(f"Failed to serialize response object: {e} - Object: {result}", exc_info=True)
            return json.dumps({"error": "Failed to serialize response", "details": str(e)})
    elif result is None:
         return json.dumps(None)
    else:
        logging.warning(f"Formatting unexpected type: {type(result)} - Value: {result}")
        return json.dumps({"result": str(result)})

# --- Decorator for Client Check --- #
def require_ticktick_client(func):
    """Decorator to check if ticktick_client is initialized before calling the tool."""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        # Get the client instance using the singleton's getter method
        ticktick_client = TickTickClientSingleton.get_client()
        if not ticktick_client:
            logging.error("TickTick client is not initialized. Cannot execute tool.")
            # Consider how to communicate this back to the MCP framework/user
            # Maybe raise a specific exception or return an error structure
            # For now, returning an error message in a dict format similar to tool outputs
            return json.dumps({"error": "TickTick client not initialized. Please check credentials and restart."})
        # If client exists, proceed with the original function call
        # Original function will now get the client via TickTickClientSingleton.get_client() itself
        return await func(*args, **kwargs)
    return wrapper

# --- Internal Helper to Get All Tasks --- #
def _get_all_tasks_from_ticktick() -> List[TaskObject]:
    """
    Internal helper to fetch all *uncompleted* tasks from all projects.

    Uses OpenAPI client to fetch tasks from all projects.
    """
    client = TickTickClientSingleton.get_client()
    if not client:
        logging.error("_get_all_tasks_from_ticktick called when client is not initialized.")
        raise ConnectionError("TickTick client not initialized.")

    try:
        # Get all tasks from all projects using OpenAPI
        all_tasks = client.get_tasks()
        logging.info(f"Found {len(all_tasks)} total uncompleted tasks.")
        return all_tasks
    except Exception as e:
        logging.error(f"Failed to get tasks via OpenAPI: {e}", exc_info=True)
        return []

# --- Helper for Due Date Parsing --- #
def _parse_due_date(due_date_str: Optional[str]) -> Optional[datetime.date]:
    """Parses TickTick's dueDate string (e.g., '2024-07-27T...') into a date object."""
    if not due_date_str or not isinstance(due_date_str, str):
        return None
    try:
        # Extract YYYY-MM-DD part.
        if len(due_date_str) >= 10:
            date_part = due_date_str[:10]
            return datetime.datetime.strptime(date_part, "%Y-%m-%d").date()
        else:
            logging.warning(f"dueDate string too short to parse: {due_date_str}")
            return None
    except (ValueError, TypeError) as e:
        logging.warning(f"Could not parse dueDate string '{due_date_str}': {e}")
        return None 