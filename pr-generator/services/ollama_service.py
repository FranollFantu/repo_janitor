from ollama import chat
from pathlib import Path


class OllamaService:

    def generate_pr(
        self,
        context
    ):

        prompt = self._build_prompt(
            context
        )

        # Save prompt for debugging
        outputs_dir = Path("outputs")
        outputs_dir.mkdir(
            exist_ok=True
        )

        prompt_file = (
            outputs_dir /
            "last_prompt.txt"
        )

        prompt_file.write_text(
            prompt,
            encoding="utf-8"
        )

        try:

            response = chat(
                model="llama3.1",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            markdown = (
                response["message"]
                ["content"]
            )

            response_file = (
                outputs_dir /
                "last_response.md"
            )

            response_file.write_text(
                markdown,
                encoding="utf-8"
            )

            return markdown

        except Exception as ex:

            error_file = (
                outputs_dir /
                "last_error.txt"
            )

            error_file.write_text(
                str(ex),
                encoding="utf-8"
            )

            raise RuntimeError(
                f"Ollama generation failed: {ex}"
            )

    def _build_prompt(
        self,
        context
    ):

        return f"""
You are a senior software engineer.

Your job is to generate a high-quality pull request.

IMPORTANT RULES:

1. Follow the PR template EXACTLY.
2. Preserve all headings exactly as written.
3. Do not invent additional sections.
4. If information is unavailable write:
   N/A
5. Do not wrap the response in code blocks.
6. Output markdown only.
7. Use commits, Azure DevOps details and notes as your source of truth.
8. Do not invent functionality that is not evidenced below.
9. Be concise and to the point. There is no need for unnecessary elaboration.
10. Leave the checklist sections intact as provided in the template. Do not remove or alter them.
11. For the screenshot section, leave it as is if no visually evident changes are present. Otherwise, describe what should be captured in the screenshot.

====================================
PR TEMPLATE
====================================

{context.pr_template}

====================================
WORK ITEM
====================================

ID:
{context.work_item_id}

Title:
{context.work_item_title}

State:
{context.work_item_state}

Assigned To:
{context.assigned_to}

Description:
{context.work_item_description}

Acceptance Criteria:
{context.acceptance_criteria}

====================================
BRANCH
====================================

{context.branch_name}

====================================
RISK
====================================

{context.risk}

====================================
FEATURES
====================================

{chr(10).join(context.features)}

====================================
FIXES
====================================

{chr(10).join(context.fixes)}

====================================
TESTS
====================================

{chr(10).join(context.tests)}

====================================
REFACTORS
====================================

{chr(10).join(context.refactors)}

====================================
DEVELOPER NOTES
====================================

{context.notes}

Generate the completed pull request now.
"""