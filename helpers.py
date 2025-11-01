import re

def add_position(positions, hs_code, item_metadata):
    print(">>>> ", positions, hs_code, item_metadata)
    # Try to find an existing position with this hs_code
    position = next((pos for pos in positions if pos.get("hs_code") == hs_code), None)

    print("POSITION>>>> ", position)
    if position:
        # Append this item to the existing list of items
        position["items"].append({
            # "sku": item_metadata['SKU'],
            "weight_net": item_metadata['NET_WEIGHT'],
            "weight_gross": item_metadata['GROSS_WEIGHT'],
            "num_boxes": item_metadata['BOXES'],
            "value": item_metadata['VALUE']
        })

        # Increment the existing field safely
        position["total_weight_net_per_hs"] = position.get("total_weight_net_per_hs", 0) + item_metadata['NET_WEIGHT']
        position["total_weight_gross_per_hs"] = position.get("total_weight_gross_per_hs", 0) + item_metadata['GROSS_WEIGHT']
        position["boxes_per_hs"] = position.get("boxes_per_hs", 0) + item_metadata['BOXES']
        position["value_per_hs"] = position.get("value_per_hs", 0) + item_metadata['VALUE']
        print(f"🔁 Updated existing position for HS code {hs_code}")
    else:
        # If not found, create a new position with default structure
        new_position = {
            "hs_code": hs_code,
            "items": [
                {
                    # "sku": item_metadata['SKU'],
                    "weight_net": item_metadata['NET_WEIGHT'],
                    "weight_gross": item_metadata['GROSS_WEIGHT'],
                    "num_boxes": item_metadata['BOXES'], 
                    "value": item_metadata['VALUE']
                }
            ],
            "total_weight_net_per_hs": item_metadata['NET_WEIGHT'],
            "total_weight_gross_per_hs": item_metadata['GROSS_WEIGHT'],
            "boxes_per_hs": item_metadata['BOXES'],
            "value_per_hs": item_metadata['VALUE']
        }
        positions.append(new_position)
        print(f"✅ Created new position for HS code {hs_code}")

def sanity_check(positions, extracted_doc) -> bool:
    boxes_total = 0
    gross_weight_total = 0.0
    net_weight_total = 0.0
    value_total = 0.0
    for i in range(len(extracted_doc["invoice"]['items'])):
        boxes_total += extracted_doc["packing_list"]['items'][i]['BOXES']
        gross_weight_total += extracted_doc["packing_list"]['items'][i]['GROSS_WEIGHT']
        net_weight_total += extracted_doc["packing_list"]['items'][i]['NET_WEIGHT']
        value_total += extracted_doc["invoice"]['items'][i]['VALUE']
    
    print("SANITY CHECK CONTROL: ", boxes_total, gross_weight_total, net_weight_total, value_total)
    for position in positions:
        boxes_total -= position["boxes_per_hs"]
        gross_weight_total -= position["total_weight_gross_per_hs"]
        net_weight_total -= position["total_weight_net_per_hs"]
        value_total -= position["value_per_hs"]
    print("SANITY CHECK BOXES: ", positions)

    print("SANITY CHECK RESULT: ", boxes_total, gross_weight_total, net_weight_total, value_total)
    return (0==boxes_total==gross_weight_total==net_weight_total==value_total)
    # "BOXES": 100,
    # "GROSS_WEIGHT": 1380.0,
    # "NET_WEIGHT": 1320.0,
    # "VALUE":