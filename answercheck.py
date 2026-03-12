from flask import Flask, request, jsonify
from difflib import SequenceMatcher

app = Flask(__name__)

@app.after_request

def add_cors_headers(response):
    response.headers.setdefault('Access-Control-Allow-Origin', '*')
    response.headers.setdefault('Access-Control-Allow-Methods', 'POST, OPTIONS')
    response.headers.setdefault('Access-Control-Allow-Headers', 'Content-Type')
    return response

def similarity(a: str, b: str) -> float:
    """Return a simple similarity ratio between two strings."""
    return SequenceMatcher(None, a, b).ratio()

def check_answer(submission: str, expected: str, threshold: float = 0.75) -> bool:
    """Check whether the submitted paragraph is 'correct'."""
    sub = submission.strip().lower()
    exp = expected.strip().lower()
    
    if len(exp) <= 100:
        return sub == exp
    
    return similarity(sub, exp) >= threshold

@app.route('/check', methods=['POST', 'OPTIONS'])
def handle_request():
    if request.method == 'OPTIONS':
        return '', 204
    try:
        
        data = request.get_json()
        user_answer = data.get('answer', '')
        expected_answer = data.get('expected', '')

        is_correct = check_answer(user_answer, expected_answer)
        score = similarity(user_answer.strip().lower(), expected_answer.strip().lower())

        return jsonify({
            "correct": is_correct,
            "similarity": round(score, 2)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Check paragraph answers.")
    parser.add_argument("--answer", help="submitted text")
    parser.add_argument("--expected", help="expected answer")
    parser.add_argument("--threshold", type=float, default=0.75,
                        help="similarity threshold for fuzzy check")
    args = parser.parse_args()

    if args.answer is not None and args.expected is not None:
        ok = check_answer(args.answer, args.expected, args.threshold)
        print("correct" if ok else "incorrect")
    else:
        print("Server Tika sedang standby di http://localhost:5000...")
        app.run(port=5000, debug=True)
