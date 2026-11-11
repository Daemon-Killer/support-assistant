import sys
import json
from normalizer import normalize_ticket
def import_tickets(file_path):
    accepted_list = []
    seen_ids = set()
    accepted_count = 0  # not needed since you just do accepted_list.length when you neeed it 
    rejected_count = 0
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                    try:
                        normalizedRecord = normalize_ticket(record)
                        ticket_id = normalizedRecord["id"]
                        if ticket_id in seen_ids:
                            print(f"Duplicate id {ticket_id} on {line_num}")
                            rejected_count += 1
                            continue
                        seen_ids.add(ticket_id)
                        accepted_list.append(normalizedRecord["id"])
                        accepted_count = accepted_count + 1
                    except ValueError as err:
                        print(f"Json is not valid{err}, {line_num}")
                        rejected_count += 1
                except json.JSONDecodeError as err:
                    print(f"Malformed JSON:{err}, {line_num}")
                    rejected_count += 1
    except OSError as err:
        print(f"File not found,{err}")
        return [], 0
    print(f"{accepted_count} accepted , {rejected_count} broken JSON records")
    return accepted_list, rejected_count


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python import_tickets.py <path_to_jsonl>")
        sys.exit(1)
    import_tickets(sys.argv[1])

