import argparse
import re
from pathlib import Path

from services.git_service import GitService
from services.file_analyzer import FileAnalyzer
from services.risk_analyzer import RiskAnalyzer
from services.commit_parser import CommitParser
from services.pr_generator import PRGenerator
from services.azure_devops_service import AzureDevOpsService
from services.html_cleaner import HtmlCleaner

INPUT_DIR = Path("inputs")
OUTPUT_DIR = Path("outputs")


def main():

    parser = argparse.ArgumentParser(
        description="Generate a Pull Request description from a Git repository."
    )

    parser.add_argument(
        "--repo",
        required=True,
        help="Path to the target repository"
    )
    parser.add_argument(
        "--use-ai",
        action="store_true",
        help="Use Ollama to generate PR content"
    )

    args = parser.parse_args()

    target_repo = str(
        Path(args.repo).resolve()
    )

    use_ai = args.use_ai

    notes_file = INPUT_DIR / "notes.txt"

    notes = ""

    if notes_file.exists():
        notes = notes_file.read_text(
            encoding="utf-8"
        )

    template_file = (
        INPUT_DIR /
        "pull_request_template.md"
    )

    pr_template = ""

    if template_file.exists():

        pr_template = (
            template_file.read_text(
                encoding="utf-8"
            )
        )

    git_service = GitService(
        target_repo
    )

    file_analyzer = FileAnalyzer()
    risk_analyzer = RiskAnalyzer()
    commit_parser = CommitParser()
    pr_generator = PRGenerator()
    ado_service = AzureDevOpsService()

    print(
        f"Analyzing repository: {target_repo}"
    )

    # -------------------------
    # Branch Information
    # -------------------------

    branch_name = (
        git_service.get_current_branch()
    )

    print(
        f"Current branch: {branch_name}"
    )

    match = re.search(
        r"#(\d+)",
        branch_name
    )

    work_item_id = (
        match.group(1)
        if match
        else None
    )

    if work_item_id:
        print(
            f"Detected work item: "
            f"#{work_item_id}"
        )
    else:
        print(
            "No work item ID detected."
        )

    # -------------------------
    # Azure DevOps Work Item
    # -------------------------

    work_item_title = None
    work_item_state = None
    work_item_description = None
    assigned_to = None
    acceptance_criteria = None

    html_cleaner = HtmlCleaner()

    if work_item_id:

        try:

            work_item = (
                ado_service.get_work_item_details(
                    work_item_id
                )
            )

            work_item_title = (
                work_item.get("title")
            )

            work_item_state = (
                work_item.get("state")
            )

            raw_description = (
                work_item.get(
                    "description"
                )
            )

            work_item_description = (
                html_cleaner.clean(
                    raw_description
                )
            )

            assigned_to = (
                work_item.get(
                    "assigned_to"
                )
            )

            acceptance_criteria = (
                work_item.get(
                    "acceptance_criteria"
                )
            )

            print(
                f"Found work item: "
                f"{work_item_title}"
            )

            if acceptance_criteria:
                print(
                    "Acceptance Criteria found."
                )
            else:
                print(
                    "No Acceptance Criteria found."
                )

        except Exception as ex:

            print(
                "Failed to retrieve "
                f"work item details: {ex}"
            )

    # -------------------------
    # Git Information
    # -------------------------

    commits = (
        git_service.get_commits()
    )

    changed_files = (
        git_service.get_changed_files()
    )

    print(
        f"Files changed: "
        f"{len(changed_files)}"
    )

    # -------------------------
    # File Analysis
    # -------------------------

    analysis = (
        file_analyzer.analyze(
            changed_files
        )
    )

    risk = (
        risk_analyzer.calculate_risk(
            changed_files,
            analysis
        )
    )

    print(
        f"Risk level: {risk}"
    )

    # -------------------------
    # Build Context
    # -------------------------

    context = commit_parser.parse(
        commits_text=commits,
        notes=notes,
        risk=risk,
        work_item_id=work_item_id,
        work_item_title=work_item_title,
        work_item_state=work_item_state,
        work_item_description=work_item_description,
        acceptance_criteria=acceptance_criteria,
        assigned_to=assigned_to,
        branch_name=branch_name,
        pr_template=pr_template
    )

    # -------------------------
    # Generate PR
    # -------------------------

    if use_ai:
        from services.ollama_service import (
            OllamaService
        )

        print(
            "Using AI generation..."
        )

        ollama_service = (
            OllamaService()
        )

        try:

            markdown = (
                ollama_service.generate_pr(
                    context
                )
            )

        except Exception as ex:

            print(
                f"AI generation failed: {ex}"
            )

            print(
                "Falling back to rule-based generation."
            )

            markdown = (
                pr_generator.generate(
                    context
                )
            )

    else:
        print(
            "Using standard PR generation..."
        )

        markdown = (
            pr_generator.generate(
                context
            )
        )

    OUTPUT_DIR.mkdir(
        exist_ok=True
    )

    output_file = (
        OUTPUT_DIR /
        "generated_pr.md"
    )

    output_file.write_text(
        markdown,
        encoding="utf-8"
    )

    print()
    print(
        "================================"
    )
    print(
        "PR generation complete."
    )
    print(
        "================================"
    )
    print(
        f"Output file: {output_file}"
    )
    print(
        f"Risk Level: {risk}"
    )
    print(
        f"Branch: {branch_name}"
    )

    if work_item_title:
        print(
            f"Work Item: "
            f"#{work_item_id} "
            f"{work_item_title}"
        )


if __name__ == "__main__":
    main()