#!/bin/bash
set -e

echo "==> Creating .env..."
cat > .env <<'EOF'
DATABASE_URL=postgresql://neondb_owner:npg_OYWXQh8MRT5A@ep-square-union-ayh9vrna-pooler.c-5.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
EOF
echo ".env created."

echo "==> Updating .gitignore..."
touch .gitignore
for line in ".env" "venv/" ".venv-1/" "__pycache__/" "*.pyc" "db.sqlite3"; do
  grep -qxF "$line" .gitignore || echo "$line" >> .gitignore
done
echo ".gitignore updated."

echo "==> Patching settings.py..."
python3 - <<'EOF'
import re, glob

# find settings.py automatically (works whether it's core/ or angkorpc/ etc.)
matches = glob.glob("*/settings.py")
if not matches:
    raise SystemExit("Could not find settings.py automatically. Edit it manually.")
path = matches[0]
print(f"Found settings file: {path}")

with open(path, "r") as f:
    content = f.read()

# 1. Add imports after pathlib import
if "import dj_database_url" not in content:
    content = content.replace(
        "from pathlib import Path",
        "from pathlib import Path\nimport dj_database_url\nfrom decouple import config"
    )

# 2. Replace DATABASES block
old_db_pattern = re.compile(r"DATABASES = \{.*?\n\}\n", re.DOTALL)
new_db_block = "DATABASES = {\n    'default': dj_database_url.parse(config('DATABASE_URL'))\n}\n"
content = old_db_pattern.sub(new_db_block, content, count=1)

with open(path, "w") as f:
    f.write(content)

print("settings.py updated.")
EOF

echo ""
echo "==> Verifying..."
python manage.py shell -c "from django.conf import settings; print(settings.DATABASES)"

echo ""
echo "✅ Done. Check above - HOST should show something ending in neon.tech, not localhost."
