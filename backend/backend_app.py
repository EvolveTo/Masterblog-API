from flask import Flask, jsonify, request
from flask_cors import CORS


app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes


POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


def validate_post(post):
    """return a list of errors,
    validate if post exists, and is not empty."""
    errors = []
    if "title" not in post or not post["title"]:
        errors.append({"missing_field": "title"})
    if "content" not in post or not post["content"]:
        errors.append({"missing_field": "content"})
    return errors


def find_post_by_id(post_id):
    """ Find the post with the id `post_id`.
    If there is no post with this id, return None. """
    post = next((i for i in POSTS if i["id"] == post_id), None)
    return post


@app.route('/api/posts', methods=['GET'])
def get_posts():
    return jsonify(POSTS)


@app.route('/api/posts', methods=['POST'])
def add_post():
    """add a new post to the database"""
    new_post = request.get_json()
    errors = validate_post(new_post)
    if errors:
        return jsonify({"error": "Invalid post data", "details": errors}), 400
    new_id = max(p["id"] for p in POSTS) + 1 if POSTS else 1
    new_post['id'] = new_id
    POSTS.append(new_post)
    return jsonify(new_post), 201


@app.route("/api/posts/<int:post_id>", methods=['DELETE'])
def delete_post(post_id):
    post = find_post_by_id(post_id)
    if post is None:
        return jsonify({"error": f'post id: "{post_id}" not found'}), 404
    POSTS.remove(post)
    return jsonify({"message": f'Post with id {post_id} has been deleted successfully.'}), 200


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
