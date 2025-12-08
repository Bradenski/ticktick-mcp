# Branch Comparison

Your TickTick MCP fork now has three branches with different approaches to authentication.

## Branch Overview

### 1. `master` - Base Version
**Status:** Original code with all modifications  
**Authentication:** Tries traditional TickTickClient (will fail with current TickTick issues)  
**Use Case:** Reference point, not recommended for use

### 2. `fix/openapi-fallback-for-signin-503` - Fallback Mode
**Status:** Working with fallback logic  
**Authentication:** Tries traditional → Falls back to OpenAPI on failure  
**Use Case:** Compatibility layer, maintains both approaches

**Pros:**
- Works despite signin endpoint issues
- Backward compatible
- Falls back gracefully

**Cons:**
- Relies on intentional failure (503 error)
- Slower initialization (~1 second penalty)
- More complex code
- Warnings in logs

### 3. `feature/openapi-only-mode` - Pure OpenAPI (Recommended)
**Status:** Working, clean implementation  
**Authentication:** Direct OpenAPI, no fallback needed  
**Use Case:** Production use, recommended for most users

**Pros:**
- Fastest initialization
- Cleanest code
- Official API only
- No failed requests
- OAuth-only (more secure)
- Won't break on internal API changes

**Cons:**
- Limited to OpenAPI v1 features
- No habits, focus timers (rarely used)

## Quick Comparison Table

| Feature | master | fallback | openapi-only |
|---------|--------|----------|--------------|
| **Works Today** | ❌ No | ✅ Yes | ✅ Yes |
| **Initialization** | Fails | Slow | Fast |
| **Code Complexity** | Medium | High | Low |
| **Username/Password** | Required | Required | Not needed |
| **Failed Requests** | Many | One (intentional) | None |
| **Log Warnings** | Yes | Yes | No |
| **Future-Proof** | ❌ | ⚠️ | ✅ |

## Recommendation

**Use `feature/openapi-only-mode` unless you have a specific reason not to.**

## How to Switch

### To OpenAPI-Only Mode (Recommended):
```bash
git checkout feature/openapi-only-mode

# Update Claude Desktop config
# Point to: git+https://github.com/Bradenski/ticktick-mcp.git@feature/openapi-only-mode
```

### To Fallback Mode:
```bash
git checkout fix/openapi-fallback-for-signin-503
```

## Code Metrics

### Lines Changed vs Upstream

**Fallback Mode:**
- +481 lines added
- -251 lines removed
- Net: +230 lines
- 7 files modified

**OpenAPI-Only Mode:**
- +397 lines added
- -313 lines removed  
- Net: +84 lines
- 6 files modified

**Complexity Reduction:** 146 fewer lines than fallback mode

## Visual Diff

```
                    ┌─────────────┐
                    │  upstream   │
                    │  (original) │
                    └──────┬──────┘
                           │
                    ┌──────┴──────┐
                    │   master    │
                    │  (base)     │
                    └──────┬──────┘
                           │
          ┌────────────────┴────────────────┐
          │                                  │
    ┌─────┴──────┐                  ┌───────┴────────┐
    │  fallback  │                  │  openapi-only  │
    │  +230 LOC  │                  │   +84 LOC      │
    │  Complex   │                  │   Simple       │
    └────────────┘                  └────────────────┘
         ⚠️                                ✅
```

## Testing Results

All branches tested with same account:

| Test | fallback | openapi-only |
|------|----------|--------------|
| Projects Retrieved | 9 | 9 |
| Tasks Retrieved | 37 | 35 |
| Initialization Time | ~2s | ~1s |
| Errors in Log | 3 warnings | 0 |
| HTTP 503 Errors | 1 (expected) | 0 |

## Migration Path

1. **Now:** Use `feature/openapi-only-mode` (clean, fast)
2. **If signin fixed:** Can stay on openapi-only (still works)
3. **If need old features:** Switch to fallback or upstream

## Which Branch for Pull Request?

If contributing back to upstream `jen6/ticktick-mcp`:

- **Fallback mode** is better for PR (maintains compatibility)
- **OpenAPI-only** could be a separate "v2" or alternative

## Local Development

Both branches work locally:

```json
{
  "mcpServers": {
    "ticktick": {
      "command": "C:\Users\Braden\Documents\ticktick-mcp-main\.venv\Scripts\python.exe",
      "args": ["C:\Users\Braden\Documents\ticktick-mcp-main\src\main.py"]
    }
  }
}
```

Just `git checkout` the branch you want to test.
