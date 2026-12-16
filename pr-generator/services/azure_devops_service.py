import os
import base64
from urllib.parse import quote

import requests
from dotenv import load_dotenv
from bs4 import BeautifulSoup

load_dotenv()


class AzureDevOpsService:

    def __init__(self):

        self.organization = os.getenv(
            "AZDO_ORG"
        )

        self.project = os.getenv(
            "AZDO_PROJECT"
        )

        self.pat = os.getenv(
            "AZDO_PAT"
        )

    def _headers(self):

        token = base64.b64encode(
            f":{self.pat}".encode()
        ).decode()

        return {
            "Authorization": f"Basic {token}"
        }

    def get_work_item(
        self,
        work_item_id
    ):

        project = quote(
            self.project,
            safe=""
        )

        url = (
            f"https://dev.azure.com/"
            f"{self.organization}/"
            f"{project}/"
            f"_apis/wit/workitems/"
            f"{work_item_id}"
            f"?api-version=7.1"
        )

        response = requests.get(
            url,
            headers=self._headers()
        )

        response.raise_for_status()

        return response.json()

    def get_work_item_details(
        self,
        work_item_id
    ):

        item = self.get_work_item(
            work_item_id
        )

        fields = item.get(
            "fields",
            {}
        )

        assigned_to = fields.get(
            "System.AssignedTo"
        )

        if isinstance(
            assigned_to,
            dict
        ):
            assigned_to = assigned_to.get(
                "displayName"
            )

        acceptance_criteria = fields.get(
            "Microsoft.VSTS.Common.AcceptanceCriteria"
        )

        if acceptance_criteria:
            acceptance_criteria = BeautifulSoup(
                acceptance_criteria,
                "html.parser"
            ).get_text(
                separator=" ",
                strip=True
            )

        return {
            "id": item.get("id"),
            "title": fields.get(
                "System.Title"
            ),
            "state": fields.get(
                "System.State"
            ),
            "description": fields.get(
                "System.Description"
            ),
            "acceptance_criteria": acceptance_criteria,
            "assigned_to": assigned_to
        }