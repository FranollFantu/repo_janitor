from pprint import pprint

from services.azure_devops_service import (
    AzureDevOpsService
)

service = AzureDevOpsService()

details = service.get_work_item_details(
    "108444"
)

pprint(details)
