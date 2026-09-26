import os
import sys

def convert_tflite_to_header(tflite_path, header_path, array_name="hey_isro_int8_model"):
    if not os.path.exists(tflite_path):
        print(f"Error: {tflite_path} not found.")
        sys.exit(1)

    with open(tflite_path, "rb") as f:
        bytes_data = f.read()

    os.makedirs(os.path.dirname(header_path), exist_ok=True)

    with open(header_path, "w") as f:
        f.write("#pragma once\n\n")
        f.write(f"// Automatically generated from {os.path.basename(tflite_path)}\n")
        f.write(f"// Model size: {len(bytes_data)} bytes ({len(bytes_data)/1024:.2f} KB)\n\n")
        f.write(f"const unsigned int {array_name}_len = {len(bytes_data)};\n")
        f.write(f"const unsigned char {array_name}[] __attribute__((aligned(16))) = {{\n")

        for i, b in enumerate(bytes_data):
            f.write(f"0x{b:02x}")
            if i != len(bytes_data) - 1:
                f.write(", ")
            if (i + 1) % 12 == 0:
                f.write("\n  ")

        f.write("\n};\n")

    print(f"Exported {header_path} successfully ({len(bytes_data)} bytes).")

if __name__ == "__main__":
    tflite_file = sys.argv[1] if len(sys.argv) > 1 else "firmware/model/hey_isro_int8.tflite"
    header_file = sys.argv[2] if len(sys.argv) > 2 else "firmware/model/hey_isro_int8_model.h"
    convert_tflite_to_header(tflite_file, header_file)
