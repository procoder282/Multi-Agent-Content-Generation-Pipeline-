##What is PipelineState?
##Think of it as a common notebook shared by all the nodes.

##Each node can:
##- Read previously stored information.- Add its own output.- Update the information when required.

import operator
#Adds extra information to a type - annotated
from typing import Annotated , List, TypedDict

#total=False means a node can update only the fields it needs. It doesn't have to fill every field.
class PipelineState(TypedDict, total = False):
    topic: str
    research_notes: str
    sources: List[dict]
    draft: str
    edited_draft: str
    final_post: str
    approved: bool
    issues: List[str]
    revision_count: int
    human_approved: bool
    human_rounds: int
    # # operator.add makes each node APPEND its metrics instead of overwriting
    metrics : Annotated[List[dict], operator.add]