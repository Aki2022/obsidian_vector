# Obsidian Vector

This repository contains scripts for vectorizing Obsidian data.

## Background

Obsidian is a powerful note-taking application that organizes information using Markdown files. However, creating tags and links manually can be tedious. By leveraging vectorization techniques, you can automatically detect relationships between notes and improve search and information extraction. This repository provides scripts and instructions for that purpose.

## Usage Example

You can use the `search` command to perform vector searches on markdown files in a specified directory. The results can be further utilized by AI for advanced applications.

```markdown
# Found 50 results for 'dementia':

1. 20250811*Medication Adherence in Dementia Patients: Predictors and Strategies for Improvement (Score: 0.859)
   File: 20250811*Medication Adherence in Dementia Patients: Predictors and Strategies for Improvement.md
   Preview: This should be kept in mind that the older the patients are, the more likely they are to have severa...
   Path: /Users/secret/My Drive/apps/obsidian/vault/paper/20250811_Medication Adherence in Dementia Patients: Predictors and Strategies for Improvement.md

2. ...
```

## Requirements

- Python 3.x
- uv (fast Python package manager, optional)
- `.env` file (for environment variables, optional)
- `script/background_vector.py` (Python script for vectorization)
- `script/background_slack.sh` (script for Slack notifications, optional)

## Installation Example

Using uv:

```sh
uv pip install -r requirements.txt
```

Using pip:

```sh
pip install -r requirements.txt
```

## How to Use

1. Prepare the required dependencies and files.
2. Create `.env` as needed.
3. Run the following command to execute vectorization:

```sh
bash script/vector.sh [update|init|search] [search_query]
```

### Command Examples

- `update` : Update and vectorize data (runs in background)
- `init` : Initialization (runs in background)
- `search [query]` : Vector search (runs immediately)

---
