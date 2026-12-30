"""Builds and applies IPS patch files.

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

def apply_ips(rom:bytes,patch:bytes) -> bytes:
    """Return a copy of rom with the patch applied. Raises ValueError if the patch can't be used."""
    if not patch.startswith(IPS_HEADER):
        raise ValueError("This is not an IPS patch.")
    result   = bytearray(rom)
    position = len(IPS_HEADER)

    def read(length:int) -> bytes:
        nonlocal position
        data = patch[position:position+length]
        if len(data) != length:
            raise ValueError("The patch is incomplete or damaged.")
        position += length
        return data

    while True:
        marker = read(3)
        if marker == IPS_FOOTER:
            break
        offset = int.from_bytes(marker, "big")
        length = int.from_bytes(read(2), "big")
        if length > 0:
            data = read(length)
        else: # Other tools can store one repeated byte as a 2 byte count and the byte
            count = int.from_bytes(read(2), "big")
            data  = read(1) * count
        if offset + len(data) > len(result):
            raise ValueError("The patch changes data past the end of this ROM, so it was probably made for a different one.")
        result[offset:offset+len(data)] = data
    if position != len(patch):
        raise ValueError("The patch has extra data at the end, which isn't supported.")
    return bytes(result)
