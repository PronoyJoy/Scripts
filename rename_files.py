"""
Rename Script — Remove prefix from all filenames in subfolders of a root folder.
Usage: python rename_files.py
"""

import os

# ─── Configuration ───────────────────────────────────────────────
PREFIX_TO_REMOVE = "_OceanofPDF.com_"
# ─────────────────────────────────────────────────────────────────

def main():
    root_folder = input("Enter the root folder path: ").strip().strip('"').strip("'")

    if not os.path.isdir(root_folder):
        print(f"Error: '{root_folder}' is not a valid directory.")
        return

    renamed_count = 0
    skipped_count = 0

    for dirpath, _, filenames in os.walk(root_folder):
        for filename in filenames:
            if filename.startswith(PREFIX_TO_REMOVE):
                new_name = filename[len(PREFIX_TO_REMOVE):]
                old_path = os.path.join(dirpath, filename)
                new_path = os.path.join(dirpath, new_name)

                if os.path.exists(new_path):
                    print(f"  SKIPPED (target exists): {old_path}")
                    skipped_count += 1
                    continue

                os.rename(old_path, new_path)
                print(f"  RENAMED: {filename}  →  {new_name}")
                renamed_count += 1

    print(f"\nDone! Renamed: {renamed_count} | Skipped: {skipped_count}")


if __name__ == "__main__":
    main()
