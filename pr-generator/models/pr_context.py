from dataclasses import dataclass
from typing import List, Optional


@dataclass
class PRContext:
    features: List[str]
    fixes: List[str]
    tests: List[str]
    refactors: List[str]

    notes: str
    risk: str

    work_item_id: Optional[str]
    work_item_title: Optional[str]
    work_item_state: Optional[str]
    work_item_description: Optional[str]
    acceptance_criteria: Optional[str]
    assigned_to: Optional[str]

    branch_name: str

    pr_template: str