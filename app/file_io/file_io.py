"""Reads bytes from the ROM file."""
import binascii

def parse_rom(fp:str,start:str="0x00000",distance:int=None):
    try:
        with open(fp, "rb") as file:
            # Read the raw binary content
            raw_bytes = file.read()

            start_idx    = int(start, 16)
            distance = distance if distance != None and distance >= 1 else 1
            end_idx      = start_idx+distance
            raw_subbytes = raw_bytes[start_idx:end_idx]
            result = binascii.hexlify(raw_subbytes).decode('ANSI').upper()
            result_array = [result[i:i+2] for i in range(0, len(result), 2)]
            return result_array
    except FileNotFoundError:
        print(f"Error: The file '{fp}' was not found.")