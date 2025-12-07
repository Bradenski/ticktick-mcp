import logging
from typing import Optional, Union

# TickTick library imports
from ticktick.api import TickTickClient
from ticktick.oauth2 import OAuth2

# Import config variables and paths
from .config import CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, USERNAME, PASSWORD, dotenv_dir_path
from .openapi_client import TickTickOpenAPIClient

# Global client variable -> Removed, replaced by singleton
# ticktick_client: Optional[TickTickClient] = None

class TickTickClientSingleton:
    """Singleton class to manage the TickTickClient instance."""
    _instance: Optional[Union[TickTickClient, TickTickOpenAPIClient]] = None
    _oauth_manager: Optional[OAuth2] = None
    _initialized: bool = False

    def __new__(cls):
        # Standard singleton pattern: __new__ controls object creation
        if cls._instance is None:
            # Only create the instance if it doesn't exist
            # But defer actual client initialization to __init__
            # to ensure it happens only once even if __new__ is called multiple times
            # before __init__ completes (though unlikely in typical singleton usage).
            pass # Object creation handled by Python automatically
        return super(TickTickClientSingleton, cls).__new__(cls) # Return the instance (or create if needed)

    def __init__(self):
        """Initializes the TickTick client within the singleton instance, ensuring it runs only once."""
        if self._initialized:
            return # Already initialized

        if not all([CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, USERNAME, PASSWORD]):
            logging.error("TickTick credentials not found in environment variables (checked in config.py). Ensure .env file is correct.")
            TickTickClientSingleton._instance = None # Ensure instance is None if creds are missing
            TickTickClientSingleton._initialized = True # Mark as initialized (attempted)
            return

        try:
            logging.info(f"Initializing OAuth2 with cache path: {dotenv_dir_path / '.token-oauth'}")
            auth_client = OAuth2(
                client_id=CLIENT_ID,
                client_secret=CLIENT_SECRET,
                redirect_uri=REDIRECT_URI,
                cache_path=dotenv_dir_path / ".token-oauth" # Use path from config
            )
            auth_client.get_access_token() # Might trigger interactive OAuth flow
            TickTickClientSingleton._oauth_manager = auth_client

            try:
                logging.info(f"Attempting to initialize TickTickClient with username: {USERNAME}")
                client = TickTickClient(USERNAME, PASSWORD, auth_client)
                logging.info(f"TickTick client initialized successfully within singleton.")
                TickTickClientSingleton._instance = client
            except Exception as e:
                # If traditional client fails (e.g., signin endpoint down), use OpenAPI client
                logging.warning(f"Traditional TickTick client failed ({e}), falling back to OpenAPI client")
                logging.info("Initializing OpenAPI client (OAuth-only mode)")
                openapi_client = TickTickOpenAPIClient(auth_client)
                logging.info("OpenAPI client initialized successfully (limited functionality)")
                TickTickClientSingleton._instance = openapi_client

        except Exception as e:
            logging.error(f"Error initializing TickTick client within singleton: {e}", exc_info=True)
            TickTickClientSingleton._instance = None # Ensure instance is None on error
        finally:
            # Mark as initialized regardless of success/failure to prevent re-attempts
            TickTickClientSingleton._initialized = True

    @classmethod
    def get_client(cls) -> Optional[Union[TickTickClient, TickTickOpenAPIClient]]:
        """Returns the initialized TickTick client instance (traditional or OpenAPI)."""
        if not cls._initialized:
            cls() # Ensure __init__ is called if not already initialized
        if cls._instance is None:
            logging.warning("get_client() called, but TickTick client failed to initialize.")
        return cls._instance

    @classmethod
    def get_oauth_manager(cls) -> Optional[OAuth2]:
        """Returns the OAuth2 manager instance."""
        if not cls._initialized:
            cls()
        return cls._oauth_manager

    @classmethod
    def is_openapi_mode(cls) -> bool:
        """Returns True if using OpenAPI client (OAuth-only mode)."""
        return isinstance(cls._instance, TickTickOpenAPIClient)

# Removed the old function
# def initialize_ticktick_client():
# ... existing code ... 