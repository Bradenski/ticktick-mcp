#!/bin/bash
# Quick reference for comparing branches

echo "========================================"
echo "Branch Comparison Commands"
echo "========================================"
echo ""

echo "1. FILES CHANGED between master and feature branch:"
echo "   git diff master..fix/openapi-fallback-for-signin-503 --name-only"
echo ""

echo "2. SUMMARY of changes (lines added/removed per file):"
echo "   git diff master..fix/openapi-fallback-for-signin-503 --stat"
echo ""

echo "3. FULL DIFF between branches:"
echo "   git diff master..fix/openapi-fallback-for-signin-503"
echo ""

echo "4. CHANGES vs ORIGINAL REPO:"
echo "   git diff upstream/main..fix/openapi-fallback-for-signin-503 --stat"
echo ""

echo "5. VIEW CHANGES for specific file:"
echo "   git diff master..fix/openapi-fallback-for-signin-503 -- src/ticktick_mcp/client.py"
echo ""

echo "6. COMMITS unique to feature branch:"
echo "   git log master..fix/openapi-fallback-for-signin-503 --oneline"
echo ""

echo "7. GRAPHICAL log view:"
echo "   git log --graph --oneline --all"
echo ""

echo "========================================"
echo "Current branch comparison vs upstream:"
echo "========================================"
git diff upstream/main..HEAD --stat
