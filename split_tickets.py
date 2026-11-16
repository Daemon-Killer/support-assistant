import sys
import json
from pathlib import Path
from collections import defaultdict
file_path = Path(__file__).resolve().parent/"data"/"tickets"/"tickets.jsonl"
def split_tickets(file_path):
    tickets_dict = defaultdict(list)
    try:
        with open(file_path,"r",encoding="utf-8") as f:
            for line_num,line in enumerate(f,start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                    ticket_family = record["family_id"]
                    tickets_dict[ticket_family].append(record)
                except ValueError as err:
                    print(f"Malformed json at line {line_num}: {err}")
    except OSError as err:
        print(f"Error reading file : {err}")
    return tickets_dict

def splitter(families,used_families,target):
    ordered = sorted(families.items(),key=lambda item:(len(item[1])!=3,len(item[1])))
    seen_cats = set()
    size  = 0
    ans = list()
    for family_id,ticket_list in ordered:
        cat = ticket_list[0]["label"] or "validation_reject"
        if cat not in seen_cats and family_id not in used_families and size +len(ticket_list)<=target:
            size+=len(ticket_list)
            for t in ticket_list:
                ans.append(t["case_id"])
            # ans.extend(case_id)
            used_families.add(family_id)
            seen_cats.add(cat)
    for family_id,ticket_list in ordered:
        if family_id not in used_families and size+len(ticket_list)<=target:
            size+=len(ticket_list)
            for t in ticket_list:
                ans.append(t["case_id"])
            used_families.add(family_id)
    return ans 
def get_split_families(split,case_dict):
    split_set = set()
    label_set = set()
    for cid in split:
        fam = case_dict[cid]["family_id"]
        label = case_dict[cid].get("label")
        if label:
            label_set.add(label)
        split_set.add(fam)
    return split_set,label_set

def get_classification_split(split,case_dict):
    classifications = 0
    rejects = 0
    for cid in split:
        case_type = case_dict[cid]["case_type"]
        if case_type=="classification":
            classifications+=1
        else:
            rejects+=1
    return classifications,rejects
def verify_manifest(families,manifest):
    train = manifest["train"]
    dev = manifest["dev"]
    held_out = manifest["held_out"]
    all_ids = list()
    manifest_ids = train+dev+held_out
    for family_id,ticket_list in families.items():
        for t in ticket_list:
            all_ids.append(t["case_id"])
    
    if len(train)!=60 or len(dev)!=20 or len(held_out)!=20 or len(all_ids)!=100 or len(manifest_ids)!=len(all_ids) or len(set(manifest_ids))!=100 or set(manifest_ids)!=set(all_ids):
        raise ValueError("wrong bucketing")
    case_dict = {}
    for ticket_list in families.values():
        for t in ticket_list:
            case_dict[t["case_id"]] = t
    train_fams,label_set = get_split_families(train,case_dict)
    dev_fams,_ = get_split_families(dev,case_dict)
    held_out_fams,_ = get_split_families(held_out,case_dict)
    shared = (train_fams & dev_fams) | (train_fams&held_out_fams) |(dev_fams&held_out_fams)
    if len(shared)>0:
        raise ValueError("some families were split in more than 2 splits ")
    if len(label_set)!=5:
        raise ValueError("train doesnt have 5 label categories")
    train_classifications,train_rejects = get_classification_split(train,case_dict)
    dev_classifications,dev_rejects = get_classification_split(dev,case_dict)
    held_out_classifications,held_out_rejects = get_classification_split(held_out,case_dict)
    return {
        "train":{"classification":{train_classifications},"validation_reject":{train_rejects}},
        "dev":{"classification":{dev_classifications},"validation_reject":{dev_rejects}},
        "held_out":{"classification":{held_out_classifications},"validation_reject":{held_out_rejects}}
        }
     
if __name__ =="__main__":
    #  if len(sys.arc
     d = split_tickets(file_path)
     total = 0
     used_families = set()
     dev_ids = splitter(d,used_families,20)
     held_out_ids = splitter(d,used_families,20)
     train_ids = list()
     for family_id,ticket_list in d.items():
        if family_id not in used_families:
            for t in ticket_list:
                train_ids.append(t["case_id"])
    
     print(f"dev:{len(dev_ids)}; held:{len(held_out_ids)},train:{len(train_ids)}")
     out_path = Path(__file__).resolve().parent/"data"/"tickets"/"split_manifest.json"
     manifest = {"train":train_ids,"dev":dev_ids,"held_out":held_out_ids}
     out_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
     print(verify_manifest(d,manifest))

