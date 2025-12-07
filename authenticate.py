#!/usr/bin/env python3
"""
Simple script to authenticate with TickTick OAuth2.
Run this BEFORE using the MCP server in Claude Desktop.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from ticktick.oauth2 import OAuth2
from ticktick.api import TickTickClient
from dotenv import load_dotenv
import os

def main():
    # Load environment variables
    config_dir = Path.home() / '.config' / 'ticktick-mcp'
    env_file = config_dir / '.env'

    if not env_file.exists():
        print(f"✗ Error: .env file not found at {env_file}")
        print("Please make sure your .env file is in the correct location.")
        sys.exit(1)

    load_dotenv(env_file)

    CLIENT_ID = os.getenv('TICKTICK_CLIENT_ID')
    CLIENT_SECRET = os.getenv('TICKTICK_CLIENT_SECRET')
    REDIRECT_URI = os.getenv('TICKTICK_REDIRECT_URI')
    USERNAME = os.getenv('TICKTICK_USERNAME')
    PASSWORD = os.getenv('TICKTICK_PASSWORD')

    if not all([CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, USERNAME, PASSWORD]):
        print("✗ Error: Missing required environment variables in .env file")
        print("Required: TICKTICK_CLIENT_ID, TICKTICK_CLIENT_SECRET, TICKTICK_REDIRECT_URI, TICKTICK_USERNAME, TICKTICK_PASSWORD")
        sys.exit(1)

    token_path = config_dir / '.token-oauth'

    print("=" * 60)
    print("TickTick MCP Authentication")
    print("=" * 60)
    print(f"Config directory: {config_dir}")
    print(f"Token will be saved to: {token_path}")
    print()

    print("Starting OAuth2 authentication...")
    print()
    print("INSTRUCTIONS:")
    print("1. A URL will be printed below")
    print("2. Copy and paste it into your browser")
    print("3. Log in to TickTick and authorize the app")
    print("4. After authorizing, you'll be redirected to a page that won't load")
    print("5. Copy the FULL URL from your browser (e.g., http://127.0.0.1:8080/?code=xxxxx&state=None)")
    print("6. Come back here and paste that URL when prompted")
    print()
    print("-" * 60)

    try:
        auth_client = OAuth2(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            cache_path=str(token_path)
        )

        # This will trigger the OAuth flow
        token = auth_client.get_access_token()

        print()
        print("-" * 60)
        print("✓ OAuth authentication successful!")
        print()

        # Now test the full client
        print("Testing TickTick client initialization...")
        client = TickTickClient(USERNAME, PASSWORD, auth_client)

        print("✓ TickTick client initialized successfully!")
        print()
        print(f"✓ Token saved to: {token_path}")
        print()
        print("=" * 60)
        print("Authentication complete!")
        print("You can now use the TickTick MCP server in Claude Desktop.")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\n✗ Authentication cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Authentication failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
