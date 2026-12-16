class RiskAnalyzer:

    def calculate_risk(
        self,
        files,
        analysis
    ):

        score = 0

        # More files = more risk
        score += len(files)

        # Dependency modifications
        if analysis["has_dependencies"]:
            score += 10

        # Database changes
        if analysis["has_database_changes"]:
            score += 20

        if score < 15:
            return "Low"

        if score < 35:
            return "Medium"

        return "High"