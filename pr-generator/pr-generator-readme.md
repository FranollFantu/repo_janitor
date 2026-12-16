# PR Generator

A developer productivity tool that automatically generates Pull Request documentation by analyzing:

- Git commit history
- Changed files
- Branch names
- Azure DevOps work items
- Azure DevOps acceptance criteria
- Developer notes

The generated output follows the team's standard PR template and reduces the amount of manual effort required when creating pull requests.

---

# Features

## Git Analysis

Automatically retrieves:

- Current branch name
- Commit history
- Changed files relative to the default branch

Example:

```text
feature/#108444-update-azure-seed-data-and-json-version
```

---

## Work Item Detection

Automatically extracts work item IDs from branch names.

Example:

```text
feature/#108444-update-azure-seed-data-and-json-version
```

Detected:

```text
108444
```

---

## Azure DevOps Integration

Retrieves work item information including:

- Title
- Description
- State
- Assigned User
- Acceptance Criteria

Example:

```text
#108444
Update Azure Seed Data and JSON Versioning
```

---

## Commit Categorization

Automatically categorizes commits into:

- Features
- Fixes
- Tests
- Refactoring

Example:

```text
feat: add holiday feature extraction
fix: handle null values
test: add unit tests
refactor: simplify date parsing
```

---

## Risk Analysis

Calculates a basic PR risk level based on:

- Number of files changed
- Dependency changes
- Database changes

Possible values:

```text
Low
Medium
High
```

---

## Acceptance Criteria Integration

Acceptance criteria are automatically pulled from Azure DevOps and included in the generated PR.

This helps reviewers validate:

- Requirements
- Testing coverage
- Completion criteria

---

## Automated PR Generation

Produces:

```markdown
### What does this PR do?

### Related Work Items

### Screenshots/ Demos

### How to Test (Required)

### Additional Notes

### Checklist
```

### AI-Enhanced PR Generation (Optional)

The tool supports AI-generated pull requests using Ollama-hosted local LLMs.

When enabled, the model receives:

- PR Template
- Azure DevOps Work Item Details
- Acceptance Criteria
- Branch Information
- Commit Categories
- Risk Assessment
- Developer Notes

The model generates a completed PR description while following the team's PR template.

Supported via:

- Ollama
- llama3.1

---

# Project Structure

```text
pr-generator/

├── main.py
│
├── models/
│   └── pr_context.py
│
├── services/
│   ├── azure_devops_service.py
│   ├── commit_parser.py
│   ├── file_analyzer.py
│   ├── git_service.py
│   ├── ollama_service.py
│   ├── pr_generator.py
│   └── risk_analyzer.py
│
├── inputs/
│   ├── notes.txt
│   └── pull_request_template.md
│
├── outputs/
│   ├── generated_pr.md
│   ├── last_prompt.txt
│   └── last_response.md
│
├── test_ado.py
├── requirements.txt
└── .env
```

---

# Environment Setup

## Prerequisites

### Python

Recommended:

```text
Python 3.12+
```

Verify:

```bash
python3 --version
```

---

# Create a Virtual Environment

From the pr-generatory directory:

```bash
python3 -m venv .venv
```

Activate:

```bash
source .venv/bin/activate
```

Your prompt should change to:

```text
(.venv)
```

---

## Install Dependencies

```bash
pip install requests
pip install python-dotenv
pip install beautifulsoup4
pip install ollama
```

Or:

```bash
pip install -r requirements.txt
```

---

# requirements.txt

Recommended contents:

```text
requests>=2.31.0
python-dotenv>=1.0.0
beautifulsoup4>=4.12.0
ollama>=0.4.0
```

---

# Azure DevOps Setup

## Create a Personal Access Token (PAT) (if you don't already have one)

Navigate to:

```text
Azure DevOps
→ User Settings
→ Personal Access Tokens
```

Required permissions:

```text
Work Items: Read
Code: Read
```

Generate and save the token.

---

# Create .env
Still in the pr-generator directory:
Create a file named:

```text
.env
```

in the project root.

Example:

```env
AZDO_ORG=ssc-spc-cio-its
AZDO_PROJECT=CTOB - CanAI Garage
AZDO_PAT=your_pat_here
```

Do not commit this file.

Note: there is a .env.example file you can copy

---

# Verify Azure DevOps Connectivity

Run:

```bash
python test_ado.py
```

Expected output:

```python
{
    'id': 108444,
    'title': 'Update Azure Seed Data and JSON Versioning',
    'state': 'Closed',
    ...
}
```

If successful, Azure DevOps connectivity has been configured correctly.

--- 
# Ollama Setup (Optional) 
- The project supports local AI-generated pull requests using Ollama. 
### Install Ollama WSL / Linux: 
```bash 
curl -fsSL https://ollama.com/install.sh | sh
 ```
- Verify installation
```bash 
ollama --version 
```
- Download a Model
```bash
ollama pull llama3.1
```
- Verify
```bash
ollama list
```
- Expected Output:
```bash
NAME
llama3.1
```
### Testing the Model
- Run
```bash
ollama run llama3.1
```
- Type in a prompt to ensure the model runs.
- If the model responds successfully, Ollama is configured correctly

### Install Python Ollama Client
- Inside the virtual environment:
```bash
pip install ollama
```

---

# Running the Tool

## Basic Usage 

### Rule Based Generation

```bash
python main.py \
  --repo "/path/to/repository"
```

Example:

```bash
python main.py \
  --repo "/mnt/c/Users/QadriQ/Documents/project_work/ai-predictive-systems/predictive"
```

### Ollama Based Generation
- Uses Ollama and a local LLM
```bash
python main.py \
  --repo "/path/to/repository" \
  --use-ai
```

---

# What Happens During Execution

The tool performs the following steps:

1. Reads the target Git repository
2. Detects the current branch
3. Extracts the Azure DevOps work item number
4. Retrieves work item metadata
5. Retrieves commit history
6. Retrieves changed files
7. Performs file analysis
8. Calculates PR risk
9. Generates markdown output
10. Writes output to file

## AI Processing

When the --use-ai flag is provided, the system:

1. Loads the PR template 
2. Retrieves Azure DevOps work item information 
3. Retrieves acceptance criteria 
4. Categorizes commits 
5. Calculates risk 
6. Builds an LLM prompt 
7. Sends context to Ollama 
8. Generates a completed PR

The prompt contains: 
- Work Item ID 
- Work Item Title 
- Description 
- Acceptance Criteria 
- Branch Name 
- Risk Level 
- Features 
- Fixes 
- Tests 
- Refactors 
- Developer Notes 
- PR Template

---

# Generated Output

Generated PRs are written to:

```text
outputs/generated_pr.md
```

Example:

```markdown
### What does this PR do?

This PR implements work item #108444:
Update Azure Seed Data and JSON Versioning.

### Related Work Items

- #108444 Update Azure Seed Data and JSON Versioning

### How to Test (Required)

Acceptance Criteria:
...

### Additional Notes

Risk Level: Low
```

---

# Testing

## Test Azure DevOps Integration

```bash
python test_ado.py
```

Verifies:

- PAT validity
- Azure DevOps connectivity
- Work item retrieval

---

## Test Full PR Generation

Make sure there is an azure repo cloned somewhere on your machine. Then, using the path to the repo, in WSL, run the following:

```bash
python main.py \
  --repo "/path/to/repository"
```

Verify:

```text
outputs/generated_pr.md
```

has been generated successfully.

---

# Current Limitations

- Acceptance criteria formatting is basic
- Risk analysis is rule-based
- PR templates are currently generated from code rather than dynamically loaded
- Linked work items beyond branch-derived IDs are not yet supported

---

# Future Enhancements

## Planned

- Dynamic PR template loading
- Linked work item discovery
- PR readiness scoring
- Validation checks
- Automatic test step generation
- Direct Azure DevOps pull request creation
- AI-generated summaries
- Reviewer recommendations
- Repository-specific configuration

---

# Example Workflow

Developer creates branch:

```text
feature/#108444-update-azure-seed-data-and-json-version
```

Developer makes changes and commits:

```text
feat: update seed data versioning
test: add versioning tests
refactor: simplify upload processing
```

Run:

```bash
python main.py \
  --repo "/mnt/c/Users/QadriQ/Documents/project_work/ai-predictive-systems/predictive"
```

Output:

```text
outputs/generated_pr.md
```

Ready to copy directly into an Azure DevOps Pull Request.