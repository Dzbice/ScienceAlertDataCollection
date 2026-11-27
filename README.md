# Science Alert annotated dataset
## Overview
A JSON containing annotated science news obtained from [Science Alert](https://www.sciencealert.com/) from June 2014 to March 2026. \
Evolving dataset. 
## Structure

The file is a JSON array. Each element is one task, meaning one article.

### Task-level fields
| Field | Desciption
|---|---|
|`article_type` | "Focal" or "Topic", describes article type. 

### `data`: article metadata

| Field | Description |
|---|---|
| `text` |Actual article text|
| `title` | Article title |
| `authors` | Author name(s). |
| `url` | Original ScienceAlert URL. |
| `category` | One of Environment, Space, Humans, Physics, Nature, Health, Tech, Society, or Opinion |
| `date` | Publication date as a string, e.g. `"18 June 2014"`. |

### `annotations[0]`: Labels

Each task has one annotation. The important field is `result`, a list holding two kinds of items.

**Label spans** (`"type": "labels"`) mark a stretch of `data.text`:

```json
{
  "id": "pre000",
  "from_name": "label",
  "to_name": "text",
  "type": "labels",
  "value": {
    "start": 3,
    "end": 26,
    "text": "(Guidetti et al 2014) \n",
    "labels": ["teasingImg"]
  }
}
```

- `start` and `end` are character offsets into `data.text`. `end` is exclusive.
- `id` is the span's identifier within this annotation. Relations use it.
- Spans can overlap. For example, a `Human Quote` often sits inside a `focalPaper` span (about 2,300 cases).

**Relations** (`"type": "relation"`) connect two spans by their `id`:

```json
{ "from_id": "pre005", "to_id": "pre004", "type": "relation", "direction": "right" }
```
Extra Fields on 2 label types
| Field | On| Desciption
|---|---|---|
|`paper_link` |`url1`| Url behind link |
|`image_url` | `teasingImg` or `img`| image link for teasing images|

### Label vocabulary

| Label | Meaning |
|---|---|
| `Human Quote` | Quote from someone in article |
| `focalPaper` | The narrative and general whole of article, related to papers.  |
| `teasingImg` |  Credit line for preview image, every article has one |
| `url1` |  The text that points to the focal paper, such as "The research has been published in...". |
| `heading` |  Subheadings inside article |
| `img` |  An image caption or credit for an image in the body, other than the preview. |
| `Citations` |  A reference to other (non-focal) work. |
| `video` |  An embedded-video remnant. |
| `Social media` |  An embedded social media post, such as a tweet. |
| `helperlink` |  Rare, informal label. |
| `url2` |  The text that points to a cited (non-focal) paper. |
