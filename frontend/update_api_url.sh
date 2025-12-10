#!/bin/bash
find src/ -type f -name "*.js" -exec sed -i '' 's|http://localhost:5001|http://136.112.125.182:5001|g' {} \;
echo "✅ Updated all API URLs to production VM"
