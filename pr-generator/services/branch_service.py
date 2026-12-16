import re
import subprocess


class BranchService:

    def get_branch_name(self):

        return subprocess.check_output(
            [
                "git",
                "branch",
                "--show-current"
            ],
            text=True
        ).strip()

    def extract_work_item(self):

        branch = self.get_branch_name()

        match = re.search(
            r"#(\d+)",
            branch
        )

        if match:
            return match.group(1)

        return None