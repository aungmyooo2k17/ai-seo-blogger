# SEO & AEO Playbook

## On-Page SEO Rules

### Title & Headings
- H1: One per post, must contain primary keyword
- H2: 4-8 per post, include secondary keywords naturally
- H3: Use for subsections when needed, don't force keywords

### Keyword Placement
- Primary keyword in H1, first 100 words, meta title, meta description, and conclusion
- Secondary keywords distributed naturally throughout H2 headings and body
- LSI keywords woven into body content — never forced
- Keyword density: 1-2% for primary, don't obsess over exact numbers

### Meta Tags
- Meta title: Under 60 characters, primary keyword near the front
- Meta description: 140-160 characters, compelling with primary keyword, include a value proposition
- Avoid keyword stuffing in meta tags

### Content Structure
- Short paragraphs (3-4 sentences max)
- Bullet lists and numbered lists for scannability
- Bold key phrases (not just keywords — useful phrases readers scan for)
- Use tables for comparisons when applicable

### Internal Linking
- Link to 2-4 existing posts per article (check our-posts.md)
- Use descriptive anchor text, not "click here"
- Link where it adds value to the reader, not just for SEO

### Images
- Descriptive filename (e.g., cheap-car-rental-singapore.jpg, not IMG_001.jpg)
- Alt text that describes the image and includes keyword if natural
- One featured image minimum per post

## AEO (AI Answer Engine Optimization)

### Snippet Targeting
- Opening paragraph must directly answer the search intent in 2-3 clear sentences
- Each H2 section should start with a concise answer before elaborating
- Use "What is [X]?" and "How to [X]" patterns in headings

### FAQ Section
- Every post must have a "Frequently Asked Questions" section
- 4-6 questions matching "People Also Ask" patterns
- Answers: 2-3 sentences each, direct and self-contained
- Each answer should make sense without reading the rest of the article

### Structured Data
- Every post must have JSON-LD schema
- Required types: BlogPosting, FAQPage, BreadcrumbList
- FAQ schema must match the FAQ section content exactly

### Conversational Answers
- Write as if answering a real person's question
- Avoid jargon unless the audience expects it
- Include specific numbers, dates, and facts where possible

## Technical SEO Notes
- Canonical URL: set if the post could appear on multiple URLs
- Reading time: calculate based on ~200 words per minute
- Word count: track in post.json metadata
