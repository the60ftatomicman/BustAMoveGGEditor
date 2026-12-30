"""Builds IPS patch files.

An IPS file is "PATCH", then one record per block of changed bytes, then "EOF".
Each record is a 3 byte offset, a 2 byte length and the new bytes, with numbers
stored high byte first.
"""
IPS_HEADER      = b"PATCH"
IPS_FOOTER      = b"EOF"
IPS_MAX_LENGTH  = 0xFFFF
IPS_MAX_OFFSET  = 0xFFFFFF

def build_ips(changes:dict) -> bytes:
    """Turn {rom offset: new byte value} into the contents of an IPS file."""
    blocks = [] # Each is (start offset, bytes)
    for offset in sorted(changes):
        if not 0 <= offset <= IPS_MAX_OFFSET:
            raise ValueError(f"Offset {offset:#X} doesn't fit in an IPS file")
        if blocks:
            start, data = blocks[-1]
            if offset == start + len(data) and len(data) < IPS_MAX_LENGTH:
                data.append(changes[offset])
                continue
        blocks.append((offset, bytearray([changes[offset]])))

    result = bytearray(IPS_HEADER)
    for start, data in blocks:
        result += start.to_bytes(3, "big") + len(data).to_bytes(2, "big") + data
    return bytes(result + IPS_FOOTER)
