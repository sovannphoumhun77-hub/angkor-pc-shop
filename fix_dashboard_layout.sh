#!/bin/bash
set -e

FILE="templates/dashboard/admin.html"

echo "==> Patching $FILE..."
python3 - <<'EOF'
path = "templates/dashboard/admin.html"
with open(path, "r") as f:
    content = f.read()

# 1. Remove the redundant page header block (title/superuser/subtitle)
old_header = '''    <div class="page-hdr">
      <div>
        <h1>Angkor PC Shop Admin <span class="badge">Superuser</span></h1>
        <p>Full control over Angkor PC Shop</p>
      </div>
    </div>

    '''
new_header = '    '
if old_header in content:
    content = content.replace(old_header, new_header)
    print("Removed redundant page header.")
else:
    print("Header block not found exactly - may already be edited, skipping that part.")

# 2. Fix stat-grid CSS: force one clean row, wrap only on small screens
old_stat_css = ".stat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-bottom:24px}"
new_stat_css = ".stat-grid{display:flex;flex-wrap:wrap;gap:16px;margin-bottom:24px}\n    .stat-card{flex:1 1 150px;min-width:150px}"
content = content.replace(old_stat_css, new_stat_css)

# 3. Fix actions row CSS: force one clean row, wrap only on small screens
old_actions_css = ".actions{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-bottom:20px}"
new_actions_css = ".actions{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:20px}\n    .action{flex:1 1 130px;min-width:130px}"
content = content.replace(old_actions_css, new_actions_css)

# 4. Fix charts-row to stack on narrow screens instead of squeezing
old_charts_css = ".charts-row{display:grid;grid-template-columns:1fr 1.4fr;gap:20px;margin-bottom:20px}"
new_charts_css = ".charts-row{display:grid;grid-template-columns:1fr 1.4fr;gap:20px;margin-bottom:20px}\n    @media(max-width:900px){.charts-row{grid-template-columns:1fr}}"
content = content.replace(old_charts_css, new_charts_css)

# 5. Same safety net for grid2
old_grid2_css = ".grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px}"
new_grid2_css = ".grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px}\n    @media(max-width:900px){.grid2{grid-template-columns:1fr}}"
content = content.replace(old_grid2_css, new_grid2_css)

# 6. Give .main a sane max-width so content doesn't stretch oddly on ultra-wide screens
old_main_css = ".main{flex:1;padding:30px}"
new_main_css = ".main{flex:1;padding:30px;max-width:1400px;margin:0 auto;width:100%}"
content = content.replace(old_main_css, new_main_css)

with open(path, "w") as f:
    f.write(content)

print("Layout CSS patched.")
EOF

echo "✅ Done."
