from flask import Flask, jsonify, request
from flask_cors import CORS
import random


app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes


POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post. Nothing to see here yet."},
    {"id": 2, "title": "Second post", "content": "This is the second post. Still warming up the keyboard."},
    {"id": 3, "title": "Why do programmers prefer dark mode?", "content": "Because light attracts bugs."},
    {"id": 4, "title": "404: Motivation Not Found", "content": "I tried to write a productive post today, but my brain returned a 404 error."},
    {"id": 5, "title": "Coffee.exe has stopped working", "content": "Please insert another espresso shot to reboot the developer."},
    {"id": 6, "title": "It works on my machine", "content": "Famous last words spoken right before deploying to production on a Friday afternoon."},
    {"id": 7, "title": "Git commit -m 'fix'", "content": "Nobody knows what I actually changed, including me five minutes later."},
    {"id": 8, "title": "CSS is awesome", "content": "I spent three hours centering a div and now I need a vacation."},
    {"id": 9, "title": "Infinite Loop", "content": "See post #9 for further details on how to escape an infinite loop."},
    {"id": 10, "title": "Final post (for now)", "content": "Reached double digits! Time to celebrate with snacks."},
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
    """return a list of all posts, can be sorted"""
    posts = POSTS.copy()
    sort_keys = ["id", "title", "content"]
    direction_keys = ["asc", "desc", "random"]
    sort = request.args.get('sort', '').lower()
    direction = request.args.get('direction', '').lower()

    if sort or direction:
        if (sort in sort_keys) and (direction in direction_keys):
            if direction == direction_keys[0]:
                posts.sort(key=lambda x: x.get(sort, ''), reverse=False)
            elif direction == direction_keys[1]:
                posts.sort(key=lambda x: x.get(sort, ''), reverse=True)
            elif direction == direction_keys[2]:
                posts = random.sample(POSTS, k=len(POSTS))

        else:
            return jsonify({"error": "Invalid sorting Key",
                "details": f'Accept only sort:{sort_keys} and '
                           f'direction:{direction_keys}'}), 400

    return jsonify(posts)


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
    """delete a post from the database"""
    post = find_post_by_id(post_id)
    if post is None:
        return jsonify({"error": f'post id: "{post_id}" not found'}), 404
    POSTS.remove(post)
    return jsonify({"message":
        f'Post with id {post_id} has been deleted successfully.'}), 200


@app.route("/api/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id):
    """Update a post from the database"""
    post = find_post_by_id(post_id)
    if post is None:
        return jsonify({"error": f'post id: "{post_id}" not found'}), 404
    data = request.get_json()

    if "title" in data:
        if data["title"]:
            post["title"] = data["title"]

    if "content" in data:
        if data["content"]:
            post["content"] = data["content"]

    return jsonify(post), 200


@app.route('/api/posts/search', methods=['GET'])
def filter_post():
    """return a filtered list of all posts"""
    title = request.args.get('title', '').lower()
    content = request.args.get('content', '').lower()

    if not title and not content:
        return jsonify(POSTS), 200

    filtered_posts = [
        post for post in POSTS
        if (title and title in post.get('title', '').lower())
           or (content and content in post.get('content', '').lower())
    ]
    return jsonify(filtered_posts), 200


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)