from typing import TypedDict, Any
class TicketDict(TypedDict):
    id:str
    status:str
    title:str

VALID_STATUSES = {"open","closed"}

def normalize_ticket(raw:dict[str,Any]) -> TicketDict:
    if not isinstance(raw,dict):
        raise ValueError("Input is not a dictionary!")
    
    if "id" not in raw:
        raise ValueError("the dict doesnt have a id field")
    
    ticket_id = raw.get("id") # strip here would create a new id so no
    if not isinstance(ticket_id,str) or not ticket_id.strip():
        raise ValueError("ticket_id is not a type of str")
    
    if "status" not in raw:
        raise ValueError("dict doesnt have a status field")
    
    status = raw.get("status")
    if not isinstance(status,str):
        raise ValueError("status is not type of str")
    
    # if status not in raw:
    #     raise ValueError("dict doesnt have a status field:")
    
    newStatus = status.strip().lower()
    # newStatus = status.strip()
    if newStatus not in VALID_STATUSES:
        raise ValueError("status not a valid one ")
    if "title" not in raw:
        raise ValueError("dict doesnt have a title field")
    
    title = raw.get("title")
    if not isinstance(title,str) or not title.strip():
        raise ValueError("title is not type of str")
    
    # if title not in raw:
    #     raise ValueError("dict doesnt have a title field:")
    
    newTitle = title.strip()
    newDict = {
        "id":ticket_id,
        "status":newStatus,
        "title":newTitle
    }
    return newDict
