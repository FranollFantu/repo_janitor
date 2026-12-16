from models.pr_context import PRContext


class CommitParser:

    def parse(
        self,
        commits_text: str,
        notes: str,
        risk: str,
        work_item_id=None,
        branch_name="",
        work_item_title=None,
        work_item_state=None,
        work_item_description=None,
        assigned_to=None,
        acceptance_criteria=None,
        pr_template="",
    ):

        features = []
        fixes = []
        tests = []
        refactors = []

        for line in commits_text.splitlines():

            line = line.strip()

            if not line:
                continue

            lower = line.lower()

            if lower.startswith("feat:"):
                features.append(
                    line[5:].strip()
                )

            elif lower.startswith("fix:"):
                fixes.append(
                    line[4:].strip()
                )

            elif lower.startswith("test:"):
                tests.append(
                    line[5:].strip()
                )

            elif lower.startswith(
                "refactor:"
            ):
                refactors.append(
                    line[9:].strip()
                )

        return PRContext(
            features=features,
            fixes=fixes,
            tests=tests,
            refactors=refactors,
            notes=notes,
            risk=risk,
            work_item_id=work_item_id,
            work_item_title=work_item_title,
            work_item_state=work_item_state,
            work_item_description=work_item_description,
            assigned_to=assigned_to,
            branch_name=branch_name,
            acceptance_criteria=acceptance_criteria,
            pr_template=pr_template
        )