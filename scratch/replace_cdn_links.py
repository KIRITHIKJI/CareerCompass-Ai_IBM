import os

templates_dir = "templates"
replacements = {
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css": "/static/css/bootstrap.min.css",
    "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css": "/static/css/bootstrap-icons.min.css",
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js": "/static/js/bootstrap.bundle.min.js",
    "https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js": "/static/js/chart.umd.min.js"
}

for root, _, files in os.walk(templates_dir):
    for file in files:
        if file.endswith(".html"):
            path = os.path.join(root, file)
            print(f"Processing {path}...")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            
            modified = False
            for cdn, local in replacements.items():
                if cdn in content:
                    content = content.replace(cdn, local)
                    modified = True
            
            if modified:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f"Updated {path}")
