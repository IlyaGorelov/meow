class DataGenerator:
    def __init__(self):
        self.DIRECTIVES = {".byte": 1, ".word": 4, ".long": 8}
        self.data = bytearray()
        self.labels = {}
        self.entries = []

    def add_label(self, name):
        self.labels[name] = len(self.data)

    def add_value(self, directive, value):
        size = self.DIRECTIVES[directive]
        number = int(value.strip(), 0)

        number &= (1 << (size * 8)) - 1

        address = len(self.data)
        encoded = number.to_bytes(size, byteorder="big")
        self.data.extend(encoded)

        self.entries.append(
            {
                "address": address,
                "directive": directive,
                "value": number,
                "hex": encoded.hex().upper(),
            }
        )

    def generate(self, data: str):
        self.data = bytearray()
        self.labels = {}
        self.entries = []

        for line in data.splitlines():
            line = line.strip()

            if not line or line == ".data":
                continue

            if ":" in line:
                label, line = line.split(":", 1)
                self.add_label(label.strip())
                line = line.strip()

            parts = line.split(maxsplit=1)
            directive = parts[0]

            values = parts[1].split(",")

            for value in values:
                self.add_value(directive, value)

        return bytes(self.data)

    def to_hex(self, binary_data=None):
        result = []
        labels_by_address = {}

        for name, address in self.labels.items():
            labels_by_address.setdefault(address, []).append(name)

        for entry in self.entries:
            address = entry["address"]

            for label in labels_by_address.get(address, []):
                result.append(f"{address:08X} <{label}>:")

            result.append(f"{address:08X} - {entry['directive']} {entry['value']}")

        for label in labels_by_address.get(len(self.data), []):
            result.append(f"{len(self.data):08X} <{label}>:")

        return "\n".join(result)
