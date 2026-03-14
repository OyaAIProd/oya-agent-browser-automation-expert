---
name: hackernews
display_name: "Hacker News"
description: "Search and read Hacker News — top stories, new posts, comments, and full-text search"
category: social
icon: message-circle
skill_type: sandbox
catalog_type: addon
requirements: "httpx>=0.25"
tool_schema:
  name: hackernews
  description: "Search and read Hacker News — top stories, new posts, comments, and full-text search"
  parameters:
    type: object
    properties:
      action:
        type: "string"
        description: "Which operation to perform"
        enum: ['get_top', 'get_new', 'get_best', 'search', 'get_comments']
      query:
        type: "string"
        description: "Search query -- for search"
        default: ""
      story_id:
        type: "integer"
        description: "Story ID -- for get_comments"
        default: 0
      limit:
        type: "integer"
        description: "Number of results to return (default 10)"
        default: 10
      sort_by:
        type: "string"
        description: "Sort order for search: popularity or date (default popularity)"
        default: "popularity"
    required: [action]
---
# Hacker News

Search and read Hacker News stories, comments, and discussions.

## Actions
- **get_top** -- Current front page stories
- **get_new** -- Latest stories
- **get_best** -- Highest-scoring recent stories
- **search** -- Full-text search across all stories. Provide `query`, optionally `sort_by` (popularity or date)
- **get_comments** -- Read comments on a story. Provide `story_id`

## Tips
- Use `search` to find discussions about specific topics, products, or technologies
- Use `get_top` to see what the HN community is talking about right now
- Use `get_comments` to understand community sentiment on a topic
