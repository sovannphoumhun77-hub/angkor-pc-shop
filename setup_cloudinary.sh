#!/bin/bash
set -e

echo "==> Installing Cloudinary packages (in case missing)..."
pip install cloudinary django-cloudinary-storage

echo "==> Adding CLOUDINARY_URL to .env..."
if ! grep -q "CLOUDINARY_URL" .env 2>/dev/null; then
  echo "CLOUDINARY_URL=cloudinary://373558777416725:-rUcy-R6p0iYKaZA71HM9eE5hl8@qogvb3vo" >> .env
  echo "Added to .env."
else
  echo "CLOUDINARY_URL already in .env, skipped."
fi

echo "==> Patching settings.py..."
python3 - <<'EOF'
import re, glob

matches = glob.glob("*/settings.py")
if not matches:
    raise SystemExit("Could not find settings.py automatically.")
path = matches[0]
print(f"Found settings file: {path}")

with open(path, "r") as f:
    content = f.read()

# 1. Set CLOUDINARY_URL as a real env var early, right after decouple import,
#    since the cloudinary library reads os.environ directly.
if "os.environ['CLOUDINARY_URL']" not in content:
    content = content.replace(
        "from decouple import config",
        "from decouple import config\nimport os as _os\n_os.environ['CLOUDINARY_URL'] = config('CLOUDINARY_URL')"
    )

# 2. Add cloudinary apps to INSTALLED_APPS (cloudinary_storage must come
#    before django.contrib.staticfiles)
if "'cloudinary_storage'," not in content:
    content = content.replace(
        "'django.contrib.staticfiles',",
        "'cloudinary_storage',\n    'django.contrib.staticfiles',\n    'cloudinary',"
    )

# 3. Swap default storage backend to Cloudinary
content = content.replace(
    '"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},',
    '"default": {"BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage"},'
)

with open(path, "w") as f:
    f.write(content)

print("settings.py updated for Cloudinary.")
EOF

echo ""
echo "==> Verifying Cloudinary config loads..."
python manage.py shell -c "
import cloudinary
print('Cloud name configured:', cloudinary.config().cloud_name)
"

echo ""
echo "✅ Done. 'Cloud name configured' above should print: qogvb3vo"
echo "Next: go to /admin/, add a Product with an image, then check your"
echo "Cloudinary Media Library (console.cloudinary.com) - the image should appear there."
