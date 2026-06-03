from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    """Handle display and form submission on the homepage.

    On GET the wishlist is loaded and shown.  On POST the form data is
    converted to a dict, appended to the JSON file, and the user is
    redirected back to GET to display the updated list.
    """
    json_path = os.path.join(os.path.dirname(__file__), 'wishlist.json')

    # process submitted form
    if request.method == 'POST':
        # collect expected fields from form
        keys = [
            'title', 'description', 'category', 'status',
            'image_url', 'link_url', 'timeframe', 'priority', 'date_added'
        ]
        new_item = {k: request.form.get(k, '') for k in keys}
        # optional conversion of priority
        try:
            new_item['priority'] = int(new_item.get('priority') or 0)
        except ValueError:
            new_item['priority'] = 0

        # load existing items
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                items = json.load(f)
                if not isinstance(items, list):
                    items = []
        except (FileNotFoundError, json.JSONDecodeError):
            items = []

        items.append(new_item)
        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(items, f, indent=4)
        except Exception:
            pass

        return redirect(url_for('home'))

    # GET path, just show current list
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            items = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        items = []
    return render_template('home.html', items=items)


@app.route('/add', methods=['POST'])
def add_item():
    """Accept a JSON payload and append it to wishlist.json.

    Expects the request body to be application/json containing an object
    with the same keys as the items already stored (title, description, etc.).
    Returns a JSON response indicating success or failure.
    """
    try:
        new_item = request.get_json(force=True)
        if not isinstance(new_item, dict):
            raise ValueError("Payload must be a JSON object")
    except Exception as e:
        return jsonify({"error": "invalid JSON", "message": str(e)}), 400

    json_path = os.path.join(os.path.dirname(__file__), 'wishlist.json')

    # load existing items
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            items = json.load(f)
            if not isinstance(items, list):
                items = []
    except (FileNotFoundError, json.JSONDecodeError):
        items = []

    items.append(new_item)

    # write back to file
    try:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(items, f, indent=4)
    except Exception as e:
        return jsonify({"error": "could not save item", "message": str(e)}), 500

    # return a simple success message or redirect
    return jsonify({"success": True, "item": new_item}), 201

if __name__ == '__main__':
    app.run(debug=True)