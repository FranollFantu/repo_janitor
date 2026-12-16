class FileAnalyzer:

    def analyze(self, files):

        analysis = {
            "has_tests": False,
            "has_dependencies": False,
            "has_database_changes": False,
            "test_files": []
        }

        for file in files:

            lower = file.lower()

            if "test" in lower:
                analysis["has_tests"] = True
                analysis["test_files"].append(file)

            if (
                "requirements.txt" in lower
                or "package.json" in lower
            ):
                analysis["has_dependencies"] = True

            if (
                "migration" in lower
                or "schema" in lower
            ):
                analysis["has_database_changes"] = True

        return analysis