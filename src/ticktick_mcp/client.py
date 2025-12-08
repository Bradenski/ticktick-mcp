import logging
from typing import Optional

# OAuth2 for authentication
from ticktick.oauth2 import OAuth2

# Import config variables and paths
from .config import CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, dotenv_dir_path
from .openapi_client import TickTickOpenAPIClient

class TickTickClientSingleton:
    """
    Singleton class to manage the TickTick OpenAPI client instance.

    Uses OAuth2-only authentication via TickTick's official OpenAPI v1.
    This is more stable than the reverse-engineered v2 internal API.
    """
    _instance: Optional[TickTickOpenAPIClient] = None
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
        """
        Initializes the TickTick OpenAPI client, ensuring it runs only once.

        Uses OAuth2-only authentication - no username/password signin required.
        """
        if self._initialized:
            return # Already initialized

        if not all([CLIENT_ID, CLIENT_SECRET, REDIRECT_URI]):
            logging.error("TickTick OAuth credentials not found in environment variables. "
                         "Ensure TICKTICK_CLIENT_ID, TICKTICK_CLIENT_SECRET, and TICKTICK_REDIRECT_URI are set.")
            TickTickClientSingleton._instance = None
            TickTickClientSingleton._initialized = True
            return

        try:
            logging.info(f"Initializing OAuth2 with cache path: {dotenv_dir_path / '.token-oauth'}")
            auth_client = OAuth2(
                client_id=CLIENT_ID,
                client_secret=CLIENT_SECRET,
                redirect_uri=REDIRECT_URI,
                cache_path=dotenv_dir_path / ".token-oauth"
            )
            auth_client.get_access_token() # Might trigger interactive OAuth flow
            TickTickClientSingleton._oauth_manager = auth_client

            logging.info("Initializing TickTick OpenAPI client (OAuth-only mode)")
            openapi_client = TickTickOpenAPIClient(auth_client)
            logging.info("TickTick OpenAPI client initialized successfully")
            TickTickClientSingleton._instance = openapi_client

        except Exception as e:
            logging.error(f"Error initializing TickTick OpenAPI client: {e}", exc_info=True)
            TickTickClientSingleton._instance = None
        finally:
            # Mark as initialized regardless of success/failure to prevent re-attempts
            TickTickClientSingleton._initialized = True

    @classmethod
    def get_client(cls) -> Optional[TickTickOpenAPIClient]:
        """Returns the initialized TickTick OpenAPI client instance."""
        if not cls._initialized:
            cls() # Ensure __init__ is called if not already initialized
        if cls._instance is None:
            logging.warning("get_client() called, but TickTick OpenAPI client failed to initialize.")
        return cls._instance

    @classmethod
    def get_oauth_manager(cls) -> Optional[OAuth2]:
        """Returns the OAuth2 manager instance."""
        if not cls._initialized:
            cls()
        return cls._oauth_manager 