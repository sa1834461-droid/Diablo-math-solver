from flask import Flask, request, jsonify
import math
import re
import os

app = Flask(__name__)

def clean_expression(expr):
    """Clean and safely transform math expression"""
    if not expr or len(expr) > 200:
        raise ValueError("Expression too long or empty (max 200 chars)")

    # Remove spaces safely
    expr = expr.strip()

    # Replace common symbols
    expr = expr.replace("÷", "/")
    expr = expr.replace("×", "*")
    expr = expr.replace("^", "**")
    expr = expr.replace("π", "math.pi")

    # Fix square root
    expr = re.sub(r"√(\d+(\.\d+)?)", r"math.sqrt(\1)", expr)
    expr = re.sub(r"√\((.*?)\)", r"math.sqrt(\1)", expr)

    # Replace constant e (standalone only)
    expr = re.sub(r"\be\b", "math.e", expr)

    # Replace functions
    functions = {
        "sin": "math.sin",
        "cos": "math.cos",
        "tan": "math.tan",
        "log": "math.log10",
        "ln": "math.log",
        "sqrt": "math.sqrt",
        "abs": "abs"
    }

    for name, replacement in functions.items():
        expr = re.sub(rf"\b{name}\b", replacement, expr)

    # Allow only safe characters
    if not re.match(r"^[0-9+\-*/().,_a-zA-Z*]+$", expr):
        raise ValueError("Invalid characters in expression")

    return expr


@app.route("/api/solve", methods=["GET", "POST", "OPTIONS"])
def solve():

    # Handle CORS
    if request.method == "OPTIONS":
        response = jsonify({"status": "ok"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        return response

    try:
        # GET
        if request.method == "GET":
            expression = request.args.get("expression", "")

            # 🔥 FIX: Convert URL spaces back to +
            if expression:
                expression = expression.replace(" ", "+")

        # POST
        else:
            data = request.get_json(silent=True) or {}
            expression = data.get("expression", "")

        if not expression:
            return jsonify({
                "success": False,
                "error": "Missing expression parameter"
            }), 400

        clean_expr = clean_expression(expression)

        # Safe eval
        allowed_globals = {
            "math": math,
            "abs": abs,
            "__builtins__": {}
        }

        result = eval(clean_expr, allowed_globals)

        response = jsonify({
            "success": True,
            "expression": expression,
            "cleaned": clean_expr,
            "result": result,
            "type": type(result).__name__
        })

    except Exception as e:
        response = jsonify({
            "success": False,
            "error": str(e)
        }), 400

    response.headers.add("Access-Control-Allow-Origin", "*")
    return response


@app.route("/")
def home():
    return jsonify({
        "message": "Advanced Math Solving API",
        "fixed_plus_issue": True,
        "examples": [
            "/api/solve?expression=2+2",
            "/api/solve?expression=10÷2",
            "/api/solve?expression=5×6",
            "/api/solve?expression=√(16+9)",
            "/api/solve?expression=2^10",
            "/api/solve?expression=sin(π/2)"
        ]
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=True)