from models.pr_context import PRContext


class PRGenerator:

    def generate(
        self,
        context: PRContext
    ) -> str:

        changes = []

        for feature in context.features:
            changes.append(
                f"- Added {feature}"
            )

        for fix in context.fixes:
            changes.append(
                f"- Fixed {fix}"
            )

        for refactor in context.refactors:
            changes.append(
                f"- Refactored {refactor}"
            )

        if not changes:
            changes.append(
                "- Various implementation updates"
            )

        testing = []

        for test in context.tests:
            testing.append(
                f"- Verify {test}"
            )

        if not testing:
            testing.append(
                "- Run automated test suite"
            )

        if (
            context.work_item_id
            and context.work_item_title
        ):
            related_work_items = (
                f"- #{context.work_item_id} "
                f"{context.work_item_title}"
            )
        elif context.work_item_id:
            related_work_items = (
                f"- #{context.work_item_id}"
            )
        else:
            related_work_items = (
                "- None detected"
            )

        additional_notes = []

        additional_notes.append(
            f"Risk Level: {context.risk}"
        )

        if context.branch_name:
            additional_notes.append(
                f"Branch: {context.branch_name}"
            )

        if context.work_item_state:
            additional_notes.append(
                f"Work Item State: "
                f"{context.work_item_state}"
            )

        if context.assigned_to:
            additional_notes.append(
                f"Assigned To: "
                f"{context.assigned_to}"
            )

        if context.notes:
            additional_notes.append(
                "\nDeveloper Notes:\n"
                f"{context.notes}"
            )

        summary_section = []

        if (
            context.work_item_title
        ):
            summary_section.append(
                f"This PR implements work item "
                f"#{context.work_item_id}: "
                f"{context.work_item_title}."
            )

        if (
            context.work_item_description
        ):
            # cleaned_description = (
            #     context.work_item_description
            #     .replace("<div>", "")
            #     .replace("</div>", "")
            #     .replace("<br>", "")
            #     .strip()
            # )

            summary_section.append(
                f"Summary: {context.work_item_description}"
            )


        summary_section.extend(
            changes
        )

        acceptance_section = ""

        if context.acceptance_criteria:

            acceptance_section = f"""
                Acceptance Criteria:
                {context.acceptance_criteria}

                """

        testing_steps = list(testing)

        if context.acceptance_criteria:

            testing_steps.append(
                "- Validate all acceptance criteria are met"
            )

        return f"""### What does this PR do?

{"\n".join(summary_section)}

### Related Work Items

{related_work_items}

### Screenshots/ Demos

- N/A

### How to Test (Required)

Steps to Validate:
{"\n".join(testing_steps)}

Expected Results:
- Changes perform as intended
- Existing functionality remains operational

Edge Cases:
- Validate invalid inputs
- Verify backward compatibility
- Confirm error handling scenarios

{acceptance_section}
Validation Checklist:
- Verify implementation satisfies all work item requirements
- Confirm tests pass successfully
### Additional Notes

{"\n".join(additional_notes)}

### Checklist

- [ ] The correct target branch is selected (a "develop" branch, not "main")
- [ ] The PR is named using the format: "[task#] Description"
- [ ] There are no merge conflicts
- [ ] There are two required reviewers: One FTE, One Student
- [ ] There are proper uses of documentation and comments
- [ ] The requirements.txt and package.json have been updated with any new dependencies
- [ ] Any added files/directories follow the Repository Hygiene Standard
- [ ] ADO task(s) corresponding to this PR are attached
- [ ] Unrelated task(s) are not attached to this PR
- [ ] After the PR review, this branch will be merged using "squash-commit"
"""