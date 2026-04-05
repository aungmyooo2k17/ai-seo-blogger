#!/usr/bin/env python3
"""Generic blog post publisher — driven entirely by publish-config.json."""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone


def log(msg):
    print(f"[publish] {msg}", flush=True)


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def api_request(url, data=None, token=None, method="GET", content_type="application/json",
                extra_headers=None):
    """Generic API request. Returns parsed JSON or None."""
    headers = {"Accept": "application/json"}
    if extra_headers:
        headers.update(extra_headers)
    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = None
    if data is not None:
        if content_type == "application/json":
            headers["Content-Type"] = "application/json; charset=UTF-8"
            body = json.dumps(data).encode("utf-8")
        else:
            body = data
            headers["Content-Type"] = content_type

    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8") if e.fp else ""
        log(f"  API error {e.code}: {error_body[:300]}")
        return None
    except Exception as e:
        log(f"  Request error: {e}")
        return None


def upload_file(url, filepath, field_name, token, extra_headers=None):
    """Upload a file via multipart form data."""
    filename = os.path.basename(filepath)
    ext = os.path.splitext(filename)[1].lower()
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
            ".webp": "image/webp", ".gif": "image/gif"}.get(ext, "application/octet-stream")

    boundary = "----PublishBoundary"
    with open(filepath, "rb") as f:
        file_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'
        f"Content-Type: {mime}\r\n\r\n"
    ).encode("utf-8") + file_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

    return api_request(url, data=body, token=token, method="POST",
                       content_type=f"multipart/form-data; boundary={boundary}",
                       extra_headers=extra_headers)


# ---------------------------------------------------------------------------
# JSON path helpers  (e.g. "data.token" -> obj["data"]["token"])
# ---------------------------------------------------------------------------

def get_nested(obj, path, default=""):
    """Get a nested value by dot path. e.g. 'data.token'"""
    parts = path.split(".")
    current = obj
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return default
    return current


# ---------------------------------------------------------------------------
# Template engine  (resolves {{post.title}} etc in config body templates)
# ---------------------------------------------------------------------------

def resolve_template(template, context):
    """Recursively resolve a config body template against context."""
    if isinstance(template, str):
        # Check if the entire string is a single placeholder -> return raw value (preserves type)
        match = re.fullmatch(r"\{\{(.+?)\}\}", template.strip())
        if match:
            return get_nested(context, match.group(1), "")

        # Otherwise do string interpolation
        def replacer(m):
            val = get_nested(context, m.group(1), "")
            return str(val) if val is not None else ""
        return re.sub(r"\{\{(.+?)\}\}", replacer, template)

    elif isinstance(template, dict):
        return {k: resolve_template(v, context) for k, v in template.items()}
    elif isinstance(template, list):
        return [resolve_template(item, context) for item in template]
    else:
        return template


# ---------------------------------------------------------------------------
# Markdown to HTML
# ---------------------------------------------------------------------------

def md_to_html(md_content):
    """Convert markdown to HTML."""
    try:
        import markdown
        return markdown.markdown(md_content, extensions=["tables", "fenced_code"])
    except ImportError:
        pass

    html = md_content
    html = re.sub(r"^######\s+(.+)$", r"<h6>\1</h6>", html, flags=re.MULTILINE)
    html = re.sub(r"^#####\s+(.+)$", r"<h5>\1</h5>", html, flags=re.MULTILINE)
    html = re.sub(r"^####\s+(.+)$", r"<h4>\1</h4>", html, flags=re.MULTILINE)
    html = re.sub(r"^###\s+(.+)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
    html = re.sub(r"^##\s+(.+)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^#\s+(.+)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)
    html = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", html)
    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
    html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)

    lines = html.split("\n")
    result = []
    in_list = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- "):
            if not in_list:
                result.append("<ul>")
                in_list = True
            result.append(f"<li>{stripped[2:]}</li>")
        else:
            if in_list:
                result.append("</ul>")
                in_list = False
            if stripped and not stripped.startswith("<"):
                result.append(f"<p>{stripped}</p>")
            else:
                result.append(line)
    if in_list:
        result.append("</ul>")
    return "\n".join(result)


# ---------------------------------------------------------------------------
# Core publish logic (all config-driven)
# ---------------------------------------------------------------------------

def login(config):
    """Authenticate using config. Returns token string or None."""
    auth_cfg = config["auth"]
    url = config["apiBaseUrl"] + auth_cfg["endpoint"]
    headers = config.get("headers", {})

    log(f"Logging in...")
    result = api_request(url, data=auth_cfg["requestBody"], method="POST",
                         extra_headers=headers)
    if not result:
        log("  Login FAILED")
        return None

    token = get_nested(result, auth_cfg["tokenPath"])
    if token:
        log("  Login successful")
        return token

    log(f"  Login FAILED — could not find token at '{auth_cfg['tokenPath']}'")
    return None


def fetch_categories(config, token):
    """Fetch existing categories. Returns {slug: id} map."""
    cat_cfg = config.get("categories")
    if not cat_cfg or not cat_cfg.get("listEndpoint"):
        return {}

    url = config["apiBaseUrl"] + cat_cfg["listEndpoint"]
    headers = config.get("headers", {})
    log("Fetching categories...")
    result = api_request(url, token=token, extra_headers=headers)

    if result and isinstance(result, list):
        slug_field = cat_cfg.get("responseSlugField", "slug")
        id_field = cat_cfg.get("responseIdField", "id")
        cat_map = {c[slug_field]: c[id_field] for c in result if slug_field in c and id_field in c}
        log(f"  Found {len(cat_map)} categories")
        return cat_map
    return {}


def create_category(config, token, name, cat_map):
    """Create a category via config template. Returns ID or None."""
    cat_cfg = config.get("categories")
    if not cat_cfg or not cat_cfg.get("createEndpoint"):
        return None

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    url = config["apiBaseUrl"] + cat_cfg["createEndpoint"]
    headers = config.get("headers", {})

    context = {"name": name, "slug": slug}
    body = resolve_template(cat_cfg["createBody"], context)

    log(f"  Creating category: {name} ({slug})")
    result = api_request(url, data=body, token=token, method="POST", extra_headers=headers)

    id_field = cat_cfg.get("responseIdField", "id")
    if result and result.get(id_field):
        return result[id_field]
    return None


def resolve_category_ids(config, token, category_names, cat_map):
    """Resolve category names to IDs, creating missing ones."""
    ids = []
    for name in category_names:
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        if slug in cat_map:
            ids.append(cat_map[slug])
        else:
            new_id = create_category(config, token, name, cat_map)
            if new_id:
                cat_map[slug] = new_id
                ids.append(new_id)
            else:
                log(f"  Warning: could not resolve category '{name}'")
    return ids


def publish_post(config, token, post_dir, cat_map):
    """Publish a single post using config-driven templates."""
    post_json_path = os.path.join(post_dir, "post.json")
    content_md_path = os.path.join(post_dir, "content.md")
    headers = config.get("headers", {})

    if not os.path.isfile(post_json_path):
        log(f"  Skipping {post_dir} — no post.json")
        return False

    with open(post_json_path) as f:
        post = json.load(f)

    slug = post.get("slug", os.path.basename(post_dir))
    log(f"Publishing: {post.get('title', slug)}")

    # Read and convert content
    content_html = ""
    content_md = ""
    if os.path.isfile(content_md_path):
        with open(content_md_path) as f:
            content_md = f.read()
        content_format = config.get("contentFormat", "html")
        content_html = md_to_html(content_md) if content_format == "html" else content_md

    # Upload featured image
    image_url = ""
    img_cfg = config.get("imageUpload")
    if img_cfg and img_cfg.get("endpoint"):
        images_dir = os.path.join(post_dir, "images")
        if os.path.isdir(images_dir):
            image_files = [f for f in os.listdir(images_dir)
                           if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif"))]
            if image_files:
                image_path = os.path.join(images_dir, image_files[0])
                log(f"  Uploading image: {image_files[0]}")
                upload_url = config["apiBaseUrl"] + img_cfg["endpoint"]
                result = upload_file(upload_url, image_path,
                                     img_cfg.get("fieldName", "file"), token, headers)
                resp_field = img_cfg.get("responsePathField", "url")
                if result and result.get(resp_field):
                    image_url = result[resp_field]
                    log(f"  Image uploaded: {image_url}")
                else:
                    log("  Image upload failed")

    # Resolve categories
    categories = post.get("categories", [])
    category_ids = resolve_category_ids(config, token, categories, cat_map)

    # Build schema JSON string
    schema_json = json.dumps(post["schema"]) if post.get("schema") else ""

    # Build template context (flat + nested access via dot notation)
    context = {
        "post": post,
        "content_html": content_html,
        "content_md": content_md,
        "image_url": image_url,
        "category_ids": category_ids,
        "schema_json": schema_json,
        "now_iso": datetime.now(timezone.utc).isoformat(),
        "slug": slug,
    }

    # Resolve post body template from config
    post_cfg = config["post"]
    body = resolve_template(post_cfg["body"], context)

    post_url = config["apiBaseUrl"] + post_cfg["createEndpoint"]
    log(f"  Creating post: {slug}")
    result = api_request(post_url, data=body, token=token, method="POST",
                         extra_headers=headers)

    id_field = post_cfg.get("responseIdField", "id")
    if result and result.get(id_field):
        log(f"  Published! ID: {result[id_field]}")
        return True
    else:
        log("  Failed to create post")
        return False


# ---------------------------------------------------------------------------
# Planner status update
# ---------------------------------------------------------------------------

def update_planner_status(planner_path, slug, new_status="published"):
    if not os.path.isfile(planner_path):
        return
    with open(planner_path) as f:
        data = json.load(f)
    for date, entries in data.get("schedule", {}).items():
        posts = entries if isinstance(entries, list) else [entries]
        for post in posts:
            if post.get("suggestedSlug") == slug:
                post["status"] = new_status
    with open(planner_path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Usage: publish.py <client-name> [slug]")
        print("  Without slug: publishes all 'generated' posts for today")
        print("  With slug: publishes that specific post")
        sys.exit(1)

    client = sys.argv[1]
    target_slug = sys.argv[2] if len(sys.argv) > 2 else None

    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    client_dir = os.path.join(project_dir, "clients", client)
    config_path = os.path.join(client_dir, "publish-config.json")
    planner_path = os.path.join(client_dir, "planner.json")
    output_dir = os.path.join(client_dir, "output")

    if not os.path.isfile(config_path):
        log(f"Error: publish-config.json not found for client '{client}'")
        sys.exit(1)

    with open(config_path) as f:
        config = json.load(f)

    # Login
    token = login(config)
    if not token:
        sys.exit(1)

    # Fetch categories
    cat_map = fetch_categories(config, token)

    # Determine which posts to publish
    if target_slug:
        slugs = [target_slug]
    else:
        today = datetime.now().strftime("%Y-%m-%d")
        slugs = []
        if os.path.isfile(planner_path):
            with open(planner_path) as f:
                planner = json.load(f)
            entries = planner.get("schedule", {}).get(today, [])
            posts = entries if isinstance(entries, list) else [entries]
            slugs = [p["suggestedSlug"] for p in posts
                     if p.get("status") == "generated" and p.get("suggestedSlug")]
        if not slugs:
            log(f"No generated posts found for {today}")
            sys.exit(0)

    log(f"Posts to publish: {len(slugs)}")
    published = 0
    failed = 0

    for slug in slugs:
        post_dir = os.path.join(output_dir, slug)
        if not os.path.isdir(post_dir):
            log(f"  Output directory not found: {slug}")
            failed += 1
            continue

        if publish_post(config, token, post_dir, cat_map):
            update_planner_status(planner_path, slug, "published")
            published += 1
        else:
            failed += 1

    log(f"Done. Published {published}/{len(slugs)} posts. Failed: {failed}")


if __name__ == "__main__":
    main()
