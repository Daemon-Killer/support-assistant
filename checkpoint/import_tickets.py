from normalizer import normalize_ticket
import json
import sys


def import_tickets(file_path):
    accepted_list = []
    accepted = 0
    rejected = 0
    seen_ids = set()
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                    try:
                        normalized_ticket = normalize_ticket(record)
                        ticket_id = normalized_ticket.get("id")
                        if ticket_id in seen_ids:
                            rejected += 1
                            print(f"duplicate id {ticket_id} found on {line_num}")
                            continue
                        seen_ids.add(ticket_id)
                        accepted_list.append(ticket_id)
                        accepted += 1
                    except ValueError as err:
                        print(f"error on {line_num}: {err}")
                        rejected += 1
                except json.JSONDecodeError as err:
                    print(f"BAD json on {line_num}: {err}")
                    rejected += 1
    except OSError as err:
        print(f"File error: {err}")
        return [], 0

    print(f"{accepted} accepted, {rejected} rejected")
    return accepted_list, rejected


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python import_tickets.py <path_to_jsonl>")
        sys.exit(1)
    import_tickets(sys.argv[1])

