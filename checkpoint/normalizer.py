from typing import TypedDict,Any
class TicketDict(TypedDict):
    id:str
    status:str
    title:str

validStatuses = {"open","closed"}

def normalize_ticket(ticket:dict[str,Any])->TicketDict:
    if not isinstance(ticket,dict):
        raise ValueError("input is not type of dict")
    
    if "id" not in ticket:
        raise ValueError("ticket missing id")
    
    ticket_id = ticket.get("id")
    if not isinstance(ticket_id, str) or not ticket_id.strip():
        raise ValueError("ticket_id cannot be blank")
    if "status" not in ticket:
        raise ValueError("status key missing in ticket")
    status = ticket.get("status")
    if not isinstance(status, str):
        raise ValueError("status is not of type str")
    newStatus = status.strip().lower()
    if newStatus not in validStatuses:
        raise ValueError("status value doesnt match api contract")
    if "title" not in ticket:
        raise ValueError("title not present in ticket")
    
    title = ticket.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title cannot be blank")
    newTitle = title.strip()
    newDict = {
        "id":ticket_id,
        "status":newStatus,
        "title":newTitle
    }
    return newDict

