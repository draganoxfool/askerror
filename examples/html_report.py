import askerror
from askerror.html import generate_html_report
import json
import sys

askerror.install()

def simulate_crash():
    name = "Alice"
    age = 30
    scores = [95, 87, 92]
    result = scores[10]
    print(result)

try:
    simulate_crash()
except Exception:
    typ, val, tb = sys.exc_info()
    from askerror.main import format_error
    print(format_error(typ, val, tb))

    info = {
        "type_name": typ.__name__,
        "message": str(val),
        "suggestions": [
            "List index out of range — check the list length before accessing",
            "The list 'scores' has 3 elements, valid indexes are 0-2",
        ],
        "traceback": {
            "frames": [
                {
                    "filename": "examples/html_report.py",
                    "lineno": 15,
                    "function": "simulate_crash",
                    "source_line": "result = scores[10]",
                    "vars_display": {"name": "'Alice'", "age": "30", "scores": "[95, 87, 92]"},
                }
            ]
        },
    }

    html = generate_html_report(info)
    with open("error_report.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("\nHTML report saved: error_report.html")
