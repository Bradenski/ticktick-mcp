# Changes and Fixes

## OpenAPI Fallback Implementation

This branch contains fixes for authentication issues when TickTick's traditional signin endpoint is unavailable.

### Problems Solved

1. **TickTick Signin Endpoint Issues**
   - TickTick's `/api/v2/user/signin` endpoint changed to `/api/v2/user/signon`
   - The endpoint frequently returns 503 Service Unavailable errors
   - Traditional username/password signin becomes unreliable

2. **Empty Client State**
   - When signin fails, the client initializes but has no data in state
   - MCP tools return empty results even though user has tasks/projects
   - OAuth token works but cannot be utilized without signin

### Solutions Implemented

#### 1. New OpenAPI Client (`src/ticktick_mcp/openapi_client.py`)
- Implements TickTick OpenAPI v1 endpoints
- Uses OAuth Bearer tokens exclusively (no signin required)
- Provides methods for:
  - `get_projects()` - Retrieve all projects
  - `get_tasks()` - Retrieve tasks (from all projects or specific project)
  - `create_task()` - Create new tasks
  - `update_task()` - Update existing tasks
  - `delete_task()` - Delete tasks
  - `complete_task()` - Mark tasks complete

#### 2. Client Singleton with Fallback (`src/ticktick_mcp/client.py`)
- Attempts traditional TickTickClient initialization first
- On failure, automatically falls back to OpenAPI-only client
- Stores OAuth manager separately for fallback use
- Provides `is_openapi_mode()` to check which client type is active

#### 3. Helper Function Updates (`src/ticktick_mcp/helpers.py`)
- `_get_all_tasks_from_ticktick()` detects OpenAPI mode
- Falls back to OpenAPI when traditional client state is empty
- Creates temporary OpenAPI client when needed

#### 4. Tool Updates (`src/ticktick_mcp/tools/task_tools.py`)
- `ticktick_get_all()` handles both client types
- Uses OpenAPI fallback when state is empty
- Maintains backward compatibility with traditional client

#### 5. ticktick-py Library Patches (`~/.venv/Lib/site-packages/ticktick/api.py`)
**Note: These patches are temporary workarounds applied to the virtual environment**

Changes made:
- Line 94: `'user/signin'` → `'user/signon'` (endpoint fix)
- Lines 104-123: Added OAuth fallback in `_login()` method
- Lines 152-163: Made `_settings()` gracefully handle failures
- Lines 177-195: Made `sync()` gracefully handle failures

**Important:** These patches modify the installed package. They will be lost if you recreate the virtual environment. Consider:
- Contributing the endpoint fix back to ticktick-py upstream
- Or using OpenAPI-only mode to avoid needing these patches

### Authentication Helper (`authenticate.py`)
- Standalone script for initial OAuth authentication
- Handles the interactive OAuth flow properly
- Useful for troubleshooting authentication issues

### Testing the Fixes

```bash
# Test that tasks are retrieved
python -c "
import sys, asyncio
sys.path.insert(0, 'src')
from ticktick_mcp.tools.task_tools import ticktick_get_all
result = asyncio.run(ticktick_get_all('tasks'))
print(result[:500])
"

# Test that projects are retrieved
python -c "
import sys, asyncio
sys.path.insert(0, 'src')
from ticktick_mcp.tools.task_tools import ticktick_get_all
result = asyncio.run(ticktick_get_all('projects'))
print(result[:500])
"
```

### Configuration

No changes to `.env` required. The system automatically:
1. Tries traditional client with username/password
2. Falls back to OpenAPI-only if signin fails
3. Works seamlessly either way

### Future Improvements

**Option 1: Pure OpenAPI Mode (Recommended)**
Skip the traditional client entirely and use OpenAPI from the start:
```python
# In client.py, replace the try/except with:
client = TickTickOpenAPIClient(auth_client)
TickTickClientSingleton._instance = client
```

**Benefits:**
- Faster initialization (no failed signin attempt)
- No dependency on unreliable signin endpoint
- OAuth-only (more secure)
- Cleaner code

**Tradeoffs:**
- Limited to OpenAPI v1 functionality
- Some advanced features unavailable (habits, detailed settings)

**Option 2: Health Check First**
Check signin endpoint health before attempting traditional client.

**Option 3: Configuration Flag**
Add `TICKTICK_USE_OPENAPI_ONLY=true` to `.env` for user control.

### Files Modified

**New Files:**
- `src/ticktick_mcp/openapi_client.py` - OpenAPI client implementation
- `authenticate.py` - OAuth authentication helper
- `.gitignore` - Git ignore patterns
- `CHANGES.md` - This file

**Modified Files:**
- `src/ticktick_mcp/client.py` - Added fallback logic
- `src/ticktick_mcp/helpers.py` - Added OpenAPI fallback
- `src/ticktick_mcp/tools/task_tools.py` - Added OpenAPI support

**External Patches (not in repo):**
- `.venv/Lib/site-packages/ticktick/api.py` - Multiple patches for resilience

### Compatibility

- ✅ Works with broken signin endpoint
- ✅ Works when signin endpoint is healthy
- ✅ Backward compatible with existing MCP tools
- ✅ No breaking changes to configuration

### Notes

This is a **working solution** but relies on intentional failure (503 error) to trigger fallback. For production use, consider implementing pure OpenAPI mode to avoid the failure path entirely.
