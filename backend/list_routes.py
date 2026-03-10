import os
import sys

# Ensure we can import app
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.main import app

def list_routes():
    output_file = os.path.join(backend_dir, "routes_list.txt")
    with open(output_file, "w") as f:
        f.write(f"{'Method':<10} {'Path':<40} {'Name'}\n")
        f.write("-" * 60 + "\n")
        for route in app.routes:
            methods = getattr(route, "methods", [])
            path = getattr(route, "path", "")
            name = getattr(route, "name", "")
            if methods:
                for method in methods:
                    f.write(f"{method:<10} {path:<40} {name}\n")
            else:
                f.write(f"{'N/A':<10} {path:<40} {name}\n")
    print(f"Routes written to {output_file}")

if __name__ == "__main__":
    list_routes()
