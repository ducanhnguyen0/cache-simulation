class CacheLine:
    def __init__(self):
        self.valid = False
        self.tag = 0
        self.block = [0x00] * 16  # 16 bytes cache block


# Initialize main memory (2048 bytes)
main_mem = [i & 0xFF for i in range(2048)]

# Initialize cache (16 slots)
cache = [CacheLine() for _ in range(16)]


# Decode address into tag, index, offset
def decode_address(address):
    offset = address & 0xF          # First 4 bits
    index = (address >> 4) & 0xF    # Next 4 bits
    tag = address >> 8              # The rest of bits
    return tag, index, offset


# Write back dirty cache line to main memory
def write_back(index):
    line = cache[index]
    old_tag = line.tag
    # tag shift left 8 positions (4 bits index + 4 bits block size)
    # index shift left 4 positions (4 bits block size)
    # Use OR operator to preserve original bits (0 | 0 = 0, 0 | 1 = 1)
    block_start = (old_tag << 8) | (index << 4)
    for i in range(16):
        main_mem[block_start + i] = line.block[i]


# Load block from main memory into cache
def load_block_from_memory(address, index, tag):
    block_start = address & 0x7F0  # zero offset bits
    for i in range(16):
        cache[index].block[i] = main_mem[block_start + i]
    cache[index].valid = True
    cache[index].tag = tag


# Read operation
def read_byte(address):
    tag, index, offset = decode_address(address)
    line = cache[index]
    hit = line.valid and line.tag == tag
    if not hit:
        if line.valid:
            write_back(index)
        load_block_from_memory(address, index, tag)
    value = cache[index].block[offset]
    print(f"At that byte there is the value {value:02X} ({'Cache Hit' if hit else 'Cache Miss'})")


# Write operation
def write_byte(address, value):
    tag, index, offset = decode_address(address)
    line = cache[index]
    hit = line.valid and line.tag == tag
    if not hit:
        if line.valid:
            write_back(index)
        load_block_from_memory(address, index, tag)
    line.block[offset] = value
    print(f"Value {value:02X} has been written to address {address:03X}. ({'Cache Hit' if hit else 'Cache Miss'})")


# Display cache
def display_cache():
    print("Slot  Valid  Tag   Data")
    for i in range(16):
        line = cache[i]
        print(f"{i:X}     {int(line.valid)}      {line.tag:X}    ", end="")
        for b in line.block:
            print(f"{b:02X} ", end="")
        print()

    


if __name__ == "__main__":
    inputs = ['R', '5', 'R', '6', 'R', '7', 'R', '14c', 'R', '14d', 'R', '14e', 'R', '14f', 'R', '150', 'R', '151', 'R', '3A6', 'R', '4C3', 'D', 'W', '14C', '99', 'W', '63B', '7', 'R', '582', 'D', 'R', '348', 'R', '3F', 'D', 'R', '14b', 'R', '14c', 'R', '63F', 'R', '83', 'D']
    #inputs = ['R', '7A2', 'R', '2E', 'R', '2F', 'R', '3D5', 'D'] 
    
    n = len(inputs)
    i = 0

    while i < n:
        print("(R)ead, (W)rite, or (D)isplay Cache?")

        if inputs[i] == 'R':
            print(inputs[i])
            i += 1
            print("What address would you like read?")
            print(inputs[i])
            address = int(inputs[i], 16)
            read_byte(address)

        elif inputs[i] == 'W':
            print(inputs[i])
            i += 1
            print("What address would you like to write to?")
            print(inputs[i])
            address = int(inputs[i], 16)
            i += 1
            print("What data would you like to write at that address?")
            print(inputs[i])
            value = int(inputs[i], 16)
            write_byte(address, value)

        elif inputs[i] == 'D':
            print(inputs[i])
            display_cache()

        i += 1
