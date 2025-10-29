def add_position(positions, hs_code, item_metadata):
    print(">>>> ", positions, hs_code, item_metadata)
    # Try to find an existing position with this hs_code
    position = next((pos for pos in positions if pos.get("hs_code") == hs_code), None)

    print("POSITION>>>> ", position)
    if position:
        # Append this item to the existing list of items
        position["items"].append({
            "sku": item_metadata['SKU'],
            "weight_net": item_metadata['NET_WEIGHT'],
            "weight_gross": item_metadata['GROSS_WEIGHT'],
            "num_boxes": item_metadata['BOXES'],
            "value": item_metadata['VALUE']
        })

        # Increment the existing field safely
        position["total_weight_net_per_hs"] = position.get("total_weight_net_per_hs", 0) + item_metadata['NET_WEIGHT']
        position["total_weight_gross_per_hs"] = position.get("total_weight_gross_per_hs", 0) + item_metadata['GROSS_WEIGHT']
        position["BOXES_per_hs"] = position.get("BOXES_per_hs", 0) + item_metadata['BOXES']
        position["VALUE_per_hs"] = position.get("VALUE_per_hs", 0) + item_metadata['VALUE']
        print(f"🔁 Updated existing position for HS code {hs_code}")
    else:
        # If not found, create a new position with default structure
        new_position = {
            "hs_code": hs_code,
            "items": [
                {
                    "sku": item_metadata['SKU'],
                    "weight_net": item_metadata['NET_WEIGHT'],
                    "weight_gross": item_metadata['GROSS_WEIGHT'],
                    "num_boxes": item_metadata['BOXES'], 
                    "value": item_metadata['VALUE']
                }
            ],
            "total_weight_net_per_hs": item_metadata['NET_WEIGHT'],
            "total_weight_gross_per_hs": item_metadata['GROSS_WEIGHT'],
            "BOXES_per_hs": item_metadata['BOXES'],
            "VALUE_per_hs": item_metadata['VALUE']
        }
        positions.append(new_position)
        print(f"✅ Created new position for HS code {hs_code}")

# def sanity_check(positions, hs_code, item_metadata):