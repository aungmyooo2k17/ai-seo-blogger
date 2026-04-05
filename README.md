# AI SEO Blogger

Autonomous blog generation system powered by Claude Code CLI. Plans weekly content, generates SEO/AEO-optimized blog posts, and outputs standardized JSON + Markdown files.

Built for managing multiple clients from a single system.

## How It Works

1. **Plan** — Claude reads your keyword bank and creates a weekly schedule
2. **Generate** — Claude writes each blog post (markdown + metadata + schema + images)
3. **Publish** — Your external scripts pull from the output directory and push to any backend

## Directory Structure

```
blogger/
├── CLAUDE.md                          # Instructions for Claude Code
├── clients.json                       # List of active clients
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
│       └── output/
│           └── {slug}/
│               ├── post.json          # Structured post metadata
│               ├── content.md         # Post body (markdown)
│               └── images/            # Unsplash images
├── templates/
│   ├── post-schema.json               # Standard post.json structure
│   ├── content-skeleton.md            # Markdown content template
│   └── planner-viewer.html            # Web UI for planning & monitoring
├── scripts/
│   ├── plan.sh                        # Generate weekly plan
│   ├── generate.sh                    # Generate one post
│   └── batch.sh                       # Generate all today's posts
└── cron/
    └── schedule.md                    # Cron job examples
```

## Requirements

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code)
- Python 3 (for the web server, no pip packages needed)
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

### 5. Use the web UI

```bash
./serve.sh
# Open http://localhost:3000/templates/planner-viewer.html
```

The web UI lets you:
- Select a client from the dropdown
- Run Plan (with configurable posts/day)
- Run Batch (generates all today's planned posts)
- Generate individual posts
- Monitor progress with live log and elapsed timer
- Stop running jobs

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

## Automation with Cron

```cron
# Plan every Monday at 6am
0 6 * * 1  /path/to/scripts/plan.sh yourclient 3

# Generate daily at 8am
0 8 * * *  /path/to/scripts/batch.sh yourclient
```

See `cron/schedule.md` for multi-client examples.

## Multi-Client Setup

Each client has its own knowledge base, keywords, and output. They all share the same templates, scripts, and CLAUDE.md instructions.

```
clients/client-a/  →  your script  →  Client A backend
clients/client-b/  →  your script  →  Client B backend
clients/client-c/  →  your script  →  Client C backend
```

Only `clients/example/` is tracked in git. Real client folders are gitignored.
