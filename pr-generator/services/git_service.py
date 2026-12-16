import subprocess


class GitService:

    def __init__(self, repo_path):
        self.repo_path = repo_path

    def get_default_branch(self):

        ref = subprocess.check_output(
            [
                "git",
                "symbolic-ref",
                "refs/remotes/origin/HEAD"
            ],
            cwd=self.repo_path,
            text=True
        ).strip()

        return ref.replace(
            "refs/remotes/origin/",
            "origin/"
        )

    def get_commits(self):

        default_branch = self.get_default_branch()

        return subprocess.check_output(
            [
                "git",
                "log",
                "--pretty=%s",
                f"{default_branch}..HEAD"
            ],
            cwd=self.repo_path,
            text=True
        )

    def get_changed_files(self):

        default_branch = self.get_default_branch()

        output = subprocess.check_output(
            [
                "git",
                "diff",
                "--name-only",
                f"{default_branch}...HEAD"
            ],
            cwd=self.repo_path,
            text=True
        )

        return [
            file.strip()
            for file in output.splitlines()
            if file.strip()
        ]

    def get_current_branch(self):

        return subprocess.check_output(
            [
                "git",
                "branch",
                "--show-current"
            ],
            cwd=self.repo_path,
            text=True
        ).strip()
