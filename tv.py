import shutil
import os

SOURCE_START = 1
SOURCE_END = 7
TARGET_START = 10
TARGET_END = 100

source_files = [f"televisions/{i}.webp" for i in range(SOURCE_START, SOURCE_END + 1)]

# Verify source files exist
for f in source_files:
    if not os.path.exists(f):
        raise FileNotFoundError(f"Missing source file: {f}")

current_source_index = 0

for target_number in range(TARGET_START, TARGET_END + 1):
    source_file = source_files[current_source_index]
    target_file = f"televisions/{target_number}.webp"

    shutil.copy(source_file, target_file)

    current_source_index = (current_source_index + 1) % len(source_files)

print("Done duplicating files.")
