"""
Batch Rename Tool — Interactive file prefix remover.
Features: custom folder & prefix, file listing, search, preview, and rename.
Usage: python rename_tool.py
"""

import os
import sys


# ─── Colors ──────────────────────────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    CYAN   = "\033[96m"
    STRIKE = "\033[9m"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_header():
    print(f"\n{C.BLUE}{C.BOLD}  ✏️  Batch Rename Tool{C.RESET}")
    print(f"{C.DIM}  Strip prefixes from filenames across folders.{C.RESET}")
    print(f"{C.DIM}  {'─' * 50}{C.RESET}\n")


def collect_files(root_folder):
    """Walk through root_folder and collect all files with their relative subfolder."""
    files = []
    for dirpath, _, filenames in os.walk(root_folder):
        rel_folder = os.path.relpath(dirpath, root_folder)
        if rel_folder == ".":
            rel_folder = "(root)"
        for fname in sorted(filenames):
            files.append({
                "name": fname,
                "folder": rel_folder,
                "dirpath": dirpath,
            })
    return files


def print_file_table(files, prefix, search_query="", show_only_matching=False):
    """Display files as a formatted table with match/preview info."""
    filtered = []
    for f in files:
        if search_query:
            q = search_query.lower()
            if q not in f["name"].lower() and q not in f["folder"].lower():
                continue
        if show_only_matching and not f["name"].startswith(prefix):
            continue
        filtered.append(f)

    if not filtered:
        print(f"\n  {C.DIM}No files match your criteria.{C.RESET}\n")
        return filtered

    # Header
    print(f"\n  {C.BOLD}{'#':>4}  {'Filename':<55} {'Folder':<20} {'Status'}{C.RESET}")
    print(f"  {C.DIM}{'─' * 95}{C.RESET}")

    for i, f in enumerate(filtered, 1):
        name = f["name"]
        folder = f["folder"]
        if len(folder) > 18:
            folder = folder[:15] + "..."

        if name.startswith(prefix):
            # Show prefix in red strikethrough, rest in green
            prefix_part = f"{C.RED}{C.STRIKE}{prefix}{C.RESET}"
            clean_part = f"{C.GREEN}{C.BOLD}{name[len(prefix):]}{C.RESET}"
            display_name = prefix_part + clean_part
            status = f"{C.BLUE}● Match{C.RESET}"
            # Pad manually since ANSI codes mess up alignment
            visible_len = len(name)
            pad = max(0, 55 - visible_len)
        else:
            display_name = f"{C.DIM}{name}{C.RESET}"
            status = f"{C.DIM}—{C.RESET}"
            visible_len = len(name)
            pad = max(0, 55 - visible_len)

        print(f"  {C.CYAN}{i:>4}{C.RESET}  {display_name}{' ' * pad} {folder:<20} {status}")

    # Stats
    total = len(filtered)
    matching = sum(1 for f in filtered if f["name"].startswith(prefix))
    print(f"\n  {C.DIM}Showing {total} file(s) — {C.BLUE}{matching} matching prefix{C.RESET}\n")

    return filtered


def rename_files(files_to_rename, prefix):
    """Perform the actual rename operation."""
    renamed = 0
    skipped = 0

    for f in files_to_rename:
        old_name = f["name"]
        new_name = old_name[len(prefix):]
        old_path = os.path.join(f["dirpath"], old_name)
        new_path = os.path.join(f["dirpath"], new_name)

        if os.path.exists(new_path):
            print(f"  {C.YELLOW}⚠ SKIPPED{C.RESET} (target exists): {old_name}")
            skipped += 1
            continue

        os.rename(old_path, new_path)
        print(f"  {C.GREEN}✓ RENAMED{C.RESET}  {C.RED}{C.STRIKE}{old_name}{C.RESET}  →  {C.GREEN}{new_name}{C.RESET}")
        renamed += 1

    return renamed, skipped


def main():
    clear_screen()
    print_header()

    # ─── Step 1: Get folder path ─────────────────────────
    root_folder = input(f"  {C.BOLD}Folder path:{C.RESET} ").strip().strip('"').strip("'")
    if not os.path.isdir(root_folder):
        print(f"\n  {C.RED}✗ Error: '{root_folder}' is not a valid directory.{C.RESET}")
        return

    # ─── Step 2: Get prefix ──────────────────────────────
    prefix = input(f"  {C.BOLD}Prefix to remove:{C.RESET} ").strip()
    if not prefix:
        print(f"\n  {C.RED}✗ Error: Prefix cannot be empty.{C.RESET}")
        return

    # ─── Step 3: Load & display files ────────────────────
    files = collect_files(root_folder)
    if not files:
        print(f"\n  {C.YELLOW}No files found in '{root_folder}'.{C.RESET}")
        return

    print(f"\n  {C.GREEN}✓ Loaded {len(files)} file(s){C.RESET}")
    matching = sum(1 for f in files if f["name"].startswith(prefix))
    print(f"  {C.BLUE}{matching} file(s) match the prefix{C.RESET}")

    # ─── Step 4: Interactive menu ────────────────────────
    show_matching_only = False
    search_query = ""

    while True:
        print(f"\n  {C.DIM}{'─' * 50}{C.RESET}")
        print(f"  {C.BOLD}Commands:{C.RESET}")
        print(f"    {C.CYAN}[L]{C.RESET} List all files         {C.CYAN}[M]{C.RESET} Show matching only")
        print(f"    {C.CYAN}[S]{C.RESET} Search files           {C.CYAN}[C]{C.RESET} Clear search")
        print(f"    {C.CYAN}[P]{C.RESET} Preview renames        {C.CYAN}[R]{C.RESET} Rename all matching")
        print(f"    {C.CYAN}[N]{C.RESET} Rename by numbers      {C.CYAN}[Q]{C.RESET} Quit")

        choice = input(f"\n  {C.BOLD}>{C.RESET} ").strip().lower()

        if choice == "l":
            show_matching_only = False
            search_query = ""
            print_file_table(files, prefix)

        elif choice == "m":
            show_matching_only = True
            print_file_table(files, prefix, search_query, show_only_matching=True)

        elif choice == "s":
            search_query = input(f"  {C.BOLD}Search:{C.RESET} ").strip()
            print_file_table(files, prefix, search_query, show_matching_only)

        elif choice == "c":
            search_query = ""
            show_matching_only = False
            print(f"  {C.GREEN}✓ Search cleared.{C.RESET}")

        elif choice == "p":
            # Preview: show what would be renamed
            to_rename = [f for f in files if f["name"].startswith(prefix)]
            if not to_rename:
                print(f"\n  {C.YELLOW}No files match the prefix.{C.RESET}")
                continue
            print(f"\n  {C.BOLD}Preview — {len(to_rename)} file(s) will be renamed:{C.RESET}")
            print(f"  {C.DIM}{'─' * 80}{C.RESET}")
            for f in to_rename:
                old = f["name"]
                new = old[len(prefix):]
                print(f"  {C.RED}{C.STRIKE}{old}{C.RESET}  →  {C.GREEN}{new}{C.RESET}  {C.DIM}({f['folder']}){C.RESET}")

        elif choice == "r":
            to_rename = [f for f in files if f["name"].startswith(prefix)]
            if not to_rename:
                print(f"\n  {C.YELLOW}No files match the prefix.{C.RESET}")
                continue
            confirm = input(f"\n  {C.YELLOW}Rename {len(to_rename)} file(s)? (y/n):{C.RESET} ").strip().lower()
            if confirm == "y":
                print()
                renamed, skipped = rename_files(to_rename, prefix)
                print(f"\n  {C.GREEN}{C.BOLD}Done!{C.RESET} Renamed: {C.GREEN}{renamed}{C.RESET} | Skipped: {C.YELLOW}{skipped}{C.RESET}")
                # Reload files
                files = collect_files(root_folder)
            else:
                print(f"  {C.DIM}Cancelled.{C.RESET}")

        elif choice == "n":
            # Rename specific files by number
            filtered = print_file_table(files, prefix, search_query, show_matching_only)
            if not filtered:
                continue
            nums_input = input(f"  {C.BOLD}Enter file numbers to rename (e.g. 1,3,5 or 1-5):{C.RESET} ").strip()
            indices = set()
            for part in nums_input.split(","):
                part = part.strip()
                if "-" in part:
                    try:
                        start, end = part.split("-")
                        indices.update(range(int(start), int(end) + 1))
                    except ValueError:
                        pass
                else:
                    try:
                        indices.add(int(part))
                    except ValueError:
                        pass

            selected = []
            for idx in sorted(indices):
                if 1 <= idx <= len(filtered):
                    f = filtered[idx - 1]
                    if f["name"].startswith(prefix):
                        selected.append(f)

            if not selected:
                print(f"  {C.YELLOW}No valid matching files selected.{C.RESET}")
                continue

            print(f"\n  {C.BOLD}Will rename {len(selected)} file(s):{C.RESET}")
            for f in selected:
                print(f"    {C.RED}{C.STRIKE}{f['name']}{C.RESET}  →  {C.GREEN}{f['name'][len(prefix):]}{C.RESET}")

            confirm = input(f"\n  {C.YELLOW}Proceed? (y/n):{C.RESET} ").strip().lower()
            if confirm == "y":
                print()
                renamed, skipped = rename_files(selected, prefix)
                print(f"\n  {C.GREEN}{C.BOLD}Done!{C.RESET} Renamed: {C.GREEN}{renamed}{C.RESET} | Skipped: {C.YELLOW}{skipped}{C.RESET}")
                files = collect_files(root_folder)
            else:
                print(f"  {C.DIM}Cancelled.{C.RESET}")

        elif choice == "q":
            print(f"\n  {C.DIM}Bye! 👋{C.RESET}\n")
            break

        else:
            print(f"  {C.RED}Unknown command. Try again.{C.RESET}")


if __name__ == "__main__":
    main()
