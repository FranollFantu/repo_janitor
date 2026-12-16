from bs4 import BeautifulSoup


class HtmlCleaner:

    def clean(self, html_text):

        if not html_text:
            return ""

        soup = BeautifulSoup(
            html_text,
            "html.parser"
        )

        return soup.get_text(
            separator=" ",
            strip=True
        )