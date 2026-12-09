from json import JSONDecodeError
from dataclasses import dataclass
import json
from pydantic import BaseModel, ConfigDict, ValidationError
from typing import Literal
class TicketOutput(BaseModel):
    model_config = ConfigDict(extra="forbid") #model_config is a reserved name 
    category:Literal["auth","bug","outage","storage","network"]
    urgency:Literal["high","medium","low"]
    ticket_id:str | None = None
@dataclass
class ValidationResult:
    ok:bool
    error_type:Literal["syntax","schema","source_evidence"] | None = None
    data:TicketOutput|None = None
    error:str|None = None

# try:
#     validated = TicketOutput.model_validate({"category":"bug","urgency":"low","ticket_id":None})
# except ValidationError as err:
#     print(f"Schema failed :{err}")


def validate_output(raw_text:str,ticket_text:str,known_ids:set[str]|None = None)-> ValidationResult:
    try:
        parsed = json.loads(raw_text)
    except JSONDecodeError as err:
        print(f"Error :{err}")
        return ValidationResult(ok = False,error_type="syntax",error=str(err))
    try:
        validated = TicketOutput.model_validate(parsed)
    except ValidationError as err:
        print(f"Validaation failed:{err}")
        return ValidationResult(ok = False,error_type="schema",error=str(err))
    if validated.ticket_id is not None:
        known_ticket = known_ids is not None and validated.ticket_id in known_ids
        if not validated.ticket_id.strip():
            return ValidationResult(ok=False,error_type="source_evidence",error="empty ticket id")
        if validated.ticket_id not in ticket_text and not  known_ticket:
            return ValidationResult(ok = False,error_type="source_evidence",error=f"Invented ID: {validated.ticket_id}")
        
    return ValidationResult(ok=True,data=validated)