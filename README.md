# AI SEO Blogger

Autonomous blog generation and publishing system powered by Claude Code CLI. Plans weekly content, generates SEO/AEO-optimized blog posts, and publishes them to any backend API.

Built for managing multiple clients from a single system.

## How It Works

```
Plan → Generate → Publish
```

1. **Plan** — Claude reads your keyword bank and creates a weekly schedule (N posts/day)
2. **Generate** — Claude writes each blog post (markdown + metadata + JSON-LD schema + Unsplash images)
3. **Publish** — Pushes generated posts to your backend API (config-driven, works with any REST API)

## Directory Structure

```
blogger/
├── CLAUDE.md                          # Instructions for Claude Code
├── clients.json                       # List of active clients (for web UI)
├── server.py                          # Web server (static files + API)
├── serve.sh                           # Start the server
├── clients/
│   └── {client-name}/
│       ├── knowledge-base/
│       │   ├── company.md             # Brand, voice, services
│       │   ├── audience.md            # Target readers
│       │   ├── seo-playbook.md        # SEO/AEO rules
│       │   ├── style-guide.md         # Writing tone, formatting
│       │   ├── competitors/           # Per-competitor analysis
│       │   └── our-posts.md           # Index of published posts
│       ├── planner.json               # Keyword bank + weekly schedule
│       ├── publish-config.json        # API config for publishing (credentials, endpoints, body templates)
│       └── output/
│           └── {slug}/
│               ├── post.json          # Structured post metadata
│               ├── content.md         # Post body (markdown)
│               └── images/            # Unsplash images
├── templates/
│   ├── post-schema.json               # Standard post.json structure
│   ├── content-skeleton.md            # Markdown content template
│   └── planner-viewer.html            # Web UI for planning, generating & publishing
├── scripts/
│   ├── plan.sh                        # Generate weekly plan
│   ├── generate.sh                    # Generate one post
│   ├── batch.sh                       # Generate all today's posts
│   ├── publish.sh                     # Publish posts to backend API
│   └── publish.py                     # Generic publish engine (config-driven)
└── cron/
    └── schedule.md                    # Cron job examples
```

## Requirements

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code)
- Python 3 (for web server and publish script — no pip packages needed)
- Bash

## Quick Start

### 1. Create a client

```bash
cp -r clients/example clients/yourclient
```

Fill in the knowledge base files:
- `company.md` — your brand, services, USPs, contact info
- `audience.md` — target reader personas
- `seo-playbook.md` — SEO/AEO rules
- `style-guide.md` — writing tone and formatting
- `competitors/` — one file per competitor
- `our-posts.md` — index of existing published posts

Add the client to `clients.json`:
```json
["example", "yourclient"]
```

### 2. Add keywords to planner.json

```json
{
  "client": "yourclient",
  "weekOf": "",
  "defaults": {
    "author": "Your Name",
    "categories": ["Blog"],
    "language": "en"
  },
  "keywordBank": [
    {
      "keyword": "your target keyword",
      "relatedKeywords": ["related 1", "related 2"],
      "priority": "high",
      "intent": "informational",
      "used": false
    }
  ],
  "schedule": {}
}
```

### 3. Run the planner

```bash
./scripts/plan.sh yourclient 3
```

This creates a 7-day schedule with 3 posts per day from your keyword bank.

### 4. Generate posts

```bash
# Generate all planned posts for today
./scripts/batch.sh yourclient

# Or generate a single post
./scripts/generate.sh yourclient your-post-slug
```

### 5. Publish posts

```bash
# Publish all generated posts for today
./scripts/publish.sh yourclient

# Or publish a specific post
./scripts/publish.sh yourclient your-post-slug
```

### 6. Use the web UI

```bash
./serve.sh
# Open http://localhost:3000/templates/planner-viewer.html
```

The web UI lets you:
- Select a client from the dropdown
- **Run Plan** — create weekly schedule (configurable posts/day)
- **Run Batch** — generate all today's planned posts
- **Publish** — push today's generated posts to the backend API
- **Per-card actions** — generate or publish individual posts
- **Live log** — monitor progress with elapsed timer
- **Stop** — kill running jobs

## Publishing Setup

Publishing is config-driven via `publish-config.json`. The publish engine is generic — it works with any REST API by using templates.

Copy the example config:
```bash
cp clients/example/publish-config.example.json clients/yourclient/publish-config.json
```

### Config structure

```json
{
  "apiBaseUrl": "https://your-api.example.com/api",
  "headers": { "User-Agent": "...", "Origin": "..." },

  "auth": {
    "endpoint": "/auth/login",
    "requestBody": { "email": "...", "password": "..." },
    "tokenPath": "data.token"
  },

  "contentFormat": "html",

  "categories": {
    "listEndpoint": "/categories",
    "createEndpoint": "/categories",
    "createBody": { "name": "{{name}}", "slug": "{{slug}}" },
    "responseIdField": "id"
  },

  "imageUpload": {
    "endpoint": "/upload?path=blog/images",
    "fieldName": "file",
    "responsePathField": "url"
  },

  "post": {
    "createEndpoint": "/posts",
    "responseIdField": "id",
    "body": {
      "title": "{{post.title}}",
      "slug": "{{post.slug}}",
      "content": "{{content_html}}",
      "excerpt": "{{post.excerpt}}",
      "categoryIds": "{{category_ids}}",
      "schemaMarkup": "{{schema_json}}",
      "status": "published"
    }
  }
}
```

### Available template variables

| Variable | Description |
|---|---|
| `{{post.title}}` | Post title from post.json |
| `{{post.slug}}` | URL slug |
| `{{post.excerpt}}` | Post excerpt |
| `{{post.seo.metaTitle}}` | SEO meta title |
| `{{post.seo.metaDescription}}` | SEO meta description |
| `{{post.seo.canonicalUrl}}` | Canonical URL |
| `{{post.featuredImage.alt}}` | Image alt text |
| `{{content_html}}` | Content converted to HTML |
| `{{content_md}}` | Raw markdown content |
| `{{image_url}}` | Uploaded image URL/path from API response |
| `{{category_ids}}` | Array of resolved category IDs |
| `{{schema_json}}` | JSON-LD schema as string |
| `{{now_iso}}` | Current UTC timestamp (ISO 8601) |

Use dot notation to access nested fields from `post.json` (e.g. `{{post.keywords.primary}}`).

## Output Format

Each generated post produces:

**post.json** — standardized metadata:
```json
{
  "title": "...",
  "slug": "...",
  "excerpt": "...",
  "content": "./content.md",
  "author": "...",
  "status": "draft",
  "keywords": { "primary": "...", "secondary": [], "lsi": [] },
  "categories": [],
  "tags": [],
  "featuredImage": { "path": "...", "alt": "...", "source": "unsplash" },
  "seo": { "metaTitle": "...", "metaDescription": "...", "canonicalUrl": "" },
  "schema": { "@context": "https://schema.org", "@graph": [...] }
}
```

**content.md** — SEO/AEO-optimized markdown with:
- H1 with primary keyword
- H2 sections with secondary keywords
- FAQ section (for featured snippets and AI answer engines)
- Conclusion with CTA

**images/** — featured image downloaded from Unsplash

## Post Lifecycle

```
planned → generated → published
```

| Status | Meaning |
|---|---|
| `planned` | Scheduled in planner, not yet written |
| `generating` | Claude is currently writing this post |
| `generated` | Post files created in output directory |
| `published` | Pushed to backend API |

## Automation with Cron

```cron
# Plan every Monday at 6am (3 posts per day)
0 6 * * 1  /path/to/scripts/plan.sh yourclient 3

# Generate daily at 8am
0 8 * * *  /path/to/scripts/batch.sh yourclient

# Publish daily at 12pm (after generation finishes)
0 12 * * *  /path/to/scripts/publish.sh yourclient
```

See `cron/schedule.md` for multi-client examples with staggered times.

## Multi-Client Setup

Each client has its own knowledge base, keywords, publish config, and output. They all share the same templates, scripts, and CLAUDE.md instructions.

```
clients/freshcars/   → publish-config.json → FreshCars API
clients/client-b/    → publish-config.json → Client B API
clients/client-c/    → publish-config.json → Client C API
```

Only `clients/example/` is tracked in git. Real client folders are gitignored.
