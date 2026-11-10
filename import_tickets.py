import sys
import json
from normalizer import normalize_ticket
accepted_list = []
accepted_count = 0 # not needed since you just do accepted_list.length when you neeed it 
rejected_count = 0
if len(sys.argv)<2:
    print("Usage: python import_tickets.py <path_to_jsonl>")
    sys.exit(1)
try:
    with open(sys.argv[1],"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
                try:
                    normalizedRecord = normalize_ticket(record)
                    accepted_list.append(normalizedRecord["id"])
                    accepted_count = accepted_count+1
                except ValueError as err:
                    print(f"Json is not valid{err}, {line_num}")
                    rejected_count+=1
            except json.JSONDecodeError as err:
                print(f"Malformed JSON:{err}, {line_num}")
                rejected_count+=1
except FileNotFoundError as err:
    print(f"File not found,{err}")
print(f"{accepted_count} accepted , {rejected_count} broken JSON records")

