import re

def split_address(full_address):
    parts = {
        "street": "",
        "ward": "",
        "district": "",
        "city": ""
    }
    
    if not full_address or not isinstance(full_address, str):
        return parts

    raw_segments = [s.strip() for s in full_address.split(',')]
    
    if len(raw_segments) >= 4:
        parts["city"] = raw_segments[-1]
        parts["district"] = raw_segments[-2]
        parts["ward"] = raw_segments[-3]
        parts["street"] = ", ".join(raw_segments[:-3])
    elif len(raw_segments) == 3:
        parts["city"] = raw_segments[-1]
        parts["district"] = raw_segments[-2]
        parts["ward"] = ""
        parts["street"] = raw_segments[0]
        
    return parts