#!/usr/bin/env python3
"""
VEXRION CONTACT MANAGER
A neon-styled terminal contact manager built with Python and Rich.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import uuid
from datetime import datetime, date
from pathlib import Path
from typing import Any

from rich import box
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.rule import Rule

APP_NAME = "VEXRION CONTACT MANAGER"
VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
BACKUP_DIR = ROOT / "backups"
DATA_FILE = DATA_DIR / "contacts.json"
TRASH_FILE = DATA_DIR / "trash.json"
SETTINGS_FILE = DATA_DIR / "settings.json"

console = Console()


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def ensure_storage() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    BACKUP_DIR.mkdir(exist_ok=True)
    for path in (DATA_FILE, TRASH_FILE, SETTINGS_FILE):
        if not path.exists():
            path.write_text("[]" if path != SETTINGS_FILE else "{}", encoding="utf-8")


def load_json(path: Path, default: Any) -> Any:
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return default


def save_json(path: Path, data: Any) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    temporary.replace(path)


def load_contacts() -> list[dict[str, Any]]:
    data = load_json(DATA_FILE, [])
    return data if isinstance(data, list) else []


def save_contacts(contacts: list[dict[str, Any]]) -> None:
    save_json(DATA_FILE, contacts)


def load_trash() -> list[dict[str, Any]]:
    data = load_json(TRASH_FILE, [])
    return data if isinstance(data, list) else []


def save_trash(items: list[dict[str, Any]]) -> None:
    save_json(TRASH_FILE, items)


def pause() -> None:
    console.input("\n[dim]Press Enter to continue...[/dim]")


def header() -> None:
    console.clear()
    title = Text()
    title.append("VEXRION", style="bold bright_green")
    title.append(" CONTACT ", style="bold bright_cyan")
    title.append("MANAGER", style="bold magenta")
    subtitle = Text("ADVANCED PERSONAL CONTACT DATABASE", style="bright_white")
    body = Align.center(Text.assemble(title, "\n", subtitle, "\n", (f"VERSION {VERSION}", "dim")))
    console.print(Panel(body, border_style="bright_magenta", box=box.DOUBLE, padding=(1, 2)))
    console.print(Align.center("[bright_green]●[/] [bright_cyan]SECURE LOCAL STORAGE[/]  [dim]│[/]  [magenta]NEON TERMINAL EDITION[/]"))
    console.print()


def menu() -> None:
    table = Table(box=box.ROUNDED, border_style="bright_cyan", expand=True, show_header=False, padding=(0, 2))
    table.add_column("No.", style="bold bright_green", width=5)
    table.add_column("Feature", style="bright_white")
    table.add_column("No.", style="bold bright_magenta", width=5)
    table.add_column("Feature", style="bright_white")
    rows = [
        ("01", "Add contact", "09", "Recently added"),
        ("02", "List contacts", "10", "Birthday manager"),
        ("03", "Search contacts", "11", "Import / Export"),
        ("04", "Edit contact", "12", "Backup / Restore"),
        ("05", "Delete contact", "13", "Trash / Recovery"),
        ("06", "Favorites", "14", "Statistics"),
        ("07", "Categories", "15", "Clear all contacts"),
        ("08", "Sort contacts", "00", "Exit"),
    ]
    for i in range(0, len(rows), 2):
        a, b = rows[i], rows[i + 1]
        table.add_row(a[0], a[1], b[0], b[1])
    console.print(table)
    console.print()


def ask_required(label: str, current: str = "") -> str:
    while True:
        value = Prompt.ask(f"[bright_cyan]{label}[/]", default=current).strip()
        if value:
            return value
        console.print("[red]This field cannot be empty.[/]")


def valid_email(value: str) -> bool:
    return not value or bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value))


def valid_phone(value: str) -> bool:
    digits = re.sub(r"\D", "", value)
    return len(digits) >= 5


def find_contact(contacts: list[dict[str, Any]], contact_id: str) -> dict[str, Any] | None:
    return next((c for c in contacts if c.get("id") == contact_id), None)


def contact_table(contacts: list[dict[str, Any]], title: str = "CONTACT DIRECTORY") -> None:
    if not contacts:
        console.print(Panel("[yellow]No contacts found.[/]", border_style="yellow"))
        return
    table = Table(title=title, box=box.SIMPLE_HEAVY, border_style="bright_cyan", header_style="bold bright_magenta")
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Name", style="bold bright_white")
    table.add_column("Phone", style="bright_green")
    table.add_column("Email", style="bright_cyan")
    table.add_column("Category", style="magenta")
    table.add_column("★", justify="center", style="yellow")
    for c in contacts:
        table.add_row(
            c.get("id", "")[:8],
            c.get("name", ""),
            c.get("phone", ""),
            c.get("email", "") or "-",
            c.get("category", "General"),
            "★" if c.get("favorite") else "",
        )
    console.print(table)


def show_details(c: dict[str, Any]) -> None:
    details = Table.grid(padding=(0, 2))
    details.add_column(style="bold bright_cyan")
    details.add_column(style="bright_white")
    fields = [
        ("Contact ID", c.get("id", "")),
        ("Name", c.get("name", "")),
        ("Phone", c.get("phone", "")),
        ("Email", c.get("email", "") or "-"),
        ("Category", c.get("category", "General")),
        ("Birthday", c.get("birthday", "") or "-"),
        ("Favorite", "Yes" if c.get("favorite") else "No"),
        ("Tags", ", ".join(c.get("tags", [])) or "-"),
        ("Notes", c.get("notes", "") or "-"),
        ("Created", c.get("created_at", "") or "-"),
        ("Updated", c.get("updated_at", "") or "-"),
    ]
    for key, value in fields:
        details.add_row(key, str(value))
    console.print(Panel(details, title="[bold bright_magenta]CONTACT PROFILE[/]", border_style="bright_magenta"))


def choose_contact(contacts: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not contacts:
        console.print("[yellow]There are no contacts yet.[/]")
        return None
    contact_table(contacts)
    short_id = Prompt.ask("\n[bright_cyan]Enter contact ID (first 8 characters)[/]").strip()
    matches = [c for c in contacts if c.get("id", "").startswith(short_id)]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        console.print("[yellow]ID is not unique. Enter more characters.[/]")
    else:
        console.print("[red]Contact not found.[/]")
    return None


def add_contact() -> None:
    header()
    console.print(Rule("[bright_green]CREATE NEW CONTACT[/]"))
    name = ask_required("Full name")
    while True:
        phone = ask_required("Phone number")
        if valid_phone(phone):
            break
        console.print("[red]Enter a valid phone number (at least 5 digits).[/]")
    email = Prompt.ask("[bright_cyan]Email (optional)[/]").strip()
    while not valid_email(email):
        console.print("[red]That email address does not look valid.[/]")
        email = Prompt.ask("[bright_cyan]Email (optional)[/]").strip()
    category = Prompt.ask("[bright_cyan]Category[/]", default="General").strip() or "General"
    birthday = Prompt.ask("[bright_cyan]Birthday YYYY-MM-DD (optional)[/]").strip()
    if birthday:
        try:
            date.fromisoformat(birthday)
        except ValueError:
            console.print("[yellow]Invalid date; birthday left empty.[/]")
            birthday = ""
    tags = [x.strip() for x in Prompt.ask("[bright_cyan]Tags, separated by commas[/]", default="").split(",") if x.strip()]
    notes = Prompt.ask("[bright_cyan]Notes (optional)[/]", default="").strip()
    favorite = Confirm.ask("[yellow]Add to favorites?[/]", default=False)
    contacts = load_contacts()
    duplicate = next((c for c in contacts if c.get("phone") == phone), None)
    if duplicate and not Confirm.ask("[yellow]A contact with this phone already exists. Add anyway?[/]", default=False):
        console.print("[dim]Operation cancelled.[/]")
        return
    contact = {
        "id": uuid.uuid4().hex,
        "name": name,
        "phone": phone,
        "email": email,
        "category": category,
        "birthday": birthday,
        "tags": tags,
        "notes": notes,
        "favorite": favorite,
        "created_at": now(),
        "updated_at": now(),
    }
    contacts.append(contact)
    save_contacts(contacts)
    console.print(Panel("[bold bright_green]Contact added successfully![/]", border_style="bright_green"))


def list_contacts() -> None:
    header()
    contacts = load_contacts()
    contacts.sort(key=lambda c: c.get("name", "").casefold())
    contact_table(contacts)
    console.print(f"\n[dim]Total contacts: {len(contacts)}[/]")


def search_contacts() -> None:
    header()
    query = Prompt.ask("[bright_cyan]Search name, phone, email, category or tag[/]").strip().casefold()
    if not query:
        return
    matches = []
    for c in load_contacts():
        searchable = " ".join([
            c.get("name", ""), c.get("phone", ""), c.get("email", ""),
            c.get("category", ""), " ".join(c.get("tags", [])), c.get("notes", "")
        ]).casefold()
        if query in searchable:
            matches.append(c)
    contact_table(matches, "SEARCH RESULTS")
    console.print(f"\n[dim]{len(matches)} result(s)[/]")
    if matches and Confirm.ask("View a contact profile?", default=False):
        selected = choose_contact(matches)
        if selected:
            show_details(selected)


def edit_contact() -> None:
    header()
    contacts = load_contacts()
    c = choose_contact(contacts)
    if not c:
        return
    show_details(c)
    console.print("\n[dim]Leave a field blank to keep its current value.[/]")
    name = Prompt.ask("[bright_cyan]Name[/]", default=c.get("name", "")).strip()
    phone = Prompt.ask("[bright_cyan]Phone[/]", default=c.get("phone", "")).strip()
    email = Prompt.ask("[bright_cyan]Email[/]", default=c.get("email", "")).strip()
    category = Prompt.ask("[bright_cyan]Category[/]", default=c.get("category", "General")).strip()
    birthday = Prompt.ask("[bright_cyan]Birthday YYYY-MM-DD[/]", default=c.get("birthday", "")).strip()
    notes = Prompt.ask("[bright_cyan]Notes[/]", default=c.get("notes", "")).strip()
    tags_text = Prompt.ask("[bright_cyan]Tags (comma separated)[/]", default=", ".join(c.get("tags", []))).strip()
    if phone and not valid_phone(phone):
        console.print("[red]Invalid phone number. No changes saved.[/]")
        return
    if email and not valid_email(email):
        console.print("[red]Invalid email. No changes saved.[/]")
        return
    if birthday:
        try:
            date.fromisoformat(birthday)
        except ValueError:
            console.print("[red]Invalid birthday format. No changes saved.[/]")
            return
    c.update({
        "name": name or c.get("name", ""),
        "phone": phone or c.get("phone", ""),
        "email": email,
        "category": category or "General",
        "birthday": birthday,
        "notes": notes,
        "tags": [x.strip() for x in tags_text.split(",") if x.strip()],
        "updated_at": now(),
    })
    if Confirm.ask("[yellow]Toggle favorite status?[/]", default=False):
        c["favorite"] = not c.get("favorite", False)
    save_contacts(contacts)
    console.print("[bright_green]Contact updated.[/]")


def delete_contact() -> None:
    header()
    contacts = load_contacts()
    c = choose_contact(contacts)
    if not c:
        return
    show_details(c)
    if not Confirm.ask("[red]Move this contact to Trash?[/]", default=False):
        return
    contacts.remove(c)
    trash = load_trash()
    c["deleted_at"] = now()
    trash.append(c)
    save_contacts(contacts)
    save_trash(trash)
    console.print("[bright_green]Contact moved to Trash. You can restore it later.[/]")


def favorites() -> None:
    header()
    items = [c for c in load_contacts() if c.get("favorite")]
    contact_table(items, "FAVORITE CONTACTS")


def categories() -> None:
    header()
    contacts = load_contacts()
    grouped: dict[str, list[dict[str, Any]]] = {}
    for c in contacts:
        grouped.setdefault(c.get("category", "General"), []).append(c)
    if not grouped:
        console.print("[yellow]No categories yet.[/]")
        return
    for category, items in sorted(grouped.items()):
        console.print(Panel(f"[bold bright_cyan]{category}[/]  [dim]({len(items)} contact(s))[/]", border_style="bright_magenta"))
        for c in sorted(items, key=lambda x: x.get("name", "").casefold()):
            console.print(f"  [bright_green]•[/] {c.get('name')} [dim]— {c.get('phone')}[/]")


def sort_contacts() -> None:
    header()
    contacts = load_contacts()
    if not contacts:
        console.print("[yellow]No contacts to sort.[/]")
        return
    console.print("[1] Name  [2] Recently added  [3] Recently updated  [4] Category")
    choice = Prompt.ask("Sort by", choices=["1", "2", "3", "4"], default="1")
    if choice == "1":
        contacts.sort(key=lambda c: c.get("name", "").casefold())
    elif choice == "2":
        contacts.sort(key=lambda c: c.get("created_at", ""), reverse=True)
    elif choice == "3":
        contacts.sort(key=lambda c: c.get("updated_at", ""), reverse=True)
    else:
        contacts.sort(key=lambda c: c.get("category", "").casefold())
    contact_table(contacts, "SORTED CONTACTS")


def recently_added() -> None:
    header()
    contacts = sorted(load_contacts(), key=lambda c: c.get("created_at", ""), reverse=True)[:10]
    contact_table(contacts, "10 MOST RECENTLY ADDED")


def birthday_manager() -> None:
    header()
    today = date.today()
    upcoming = []
    for c in load_contacts():
        raw = c.get("birthday")
        if not raw:
            continue
        try:
            birthday = date.fromisoformat(raw)
            next_birthday = date(today.year, birthday.month, birthday.day)
            if next_birthday < today:
                next_birthday = date(today.year + 1, birthday.month, birthday.day)
            days = (next_birthday - today).days
            upcoming.append((days, c))
        except ValueError:
            continue
    upcoming.sort(key=lambda item: item[0])
    table = Table(title="UPCOMING BIRTHDAYS", box=box.ROUNDED, border_style="bright_magenta")
    table.add_column("In", style="bright_green")
    table.add_column("Name", style="bold bright_white")
    table.add_column("Birthday", style="bright_cyan")
    for days, c in upcoming:
        label = "Today!" if days == 0 else f"{days} day(s)"
        table.add_row(label, c.get("name", ""), c.get("birthday", ""))
    console.print(table if upcoming else "[yellow]No birthday information saved yet.[/]")


def export_data() -> None:
    header()
    contacts = load_contacts()
    if not contacts:
        console.print("[yellow]There are no contacts to export.[/]")
        return
    BACKUP_DIR.mkdir(exist_ok=True)
    choice = Prompt.ask("Export format", choices=["json", "csv"], default="json")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = ROOT / f"contacts_export_{stamp}.{choice}"
    if choice == "json":
        path.write_text(json.dumps(contacts, ensure_ascii=False, indent=4), encoding="utf-8")
    else:
        fields = ["id", "name", "phone", "email", "category", "birthday", "tags", "notes", "favorite", "created_at", "updated_at"]
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for c in contacts:
                row = c.copy()
                row["tags"] = ", ".join(row.get("tags", []))
                writer.writerow({key: row.get(key, "") for key in fields})
    console.print(Panel(f"[bright_green]Export complete:[/]\n[bright_cyan]{path.name}[/]", border_style="bright_green"))


def import_data() -> None:
    header()
    filename = Prompt.ask("Enter JSON or CSV file path").strip().strip('"')
    path = Path(filename).expanduser()
    if not path.is_file():
        console.print("[red]File not found.[/]")
        return
    imported: list[dict[str, Any]] = []
    try:
        if path.suffix.casefold() == ".json":
            raw = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError("JSON root must be a list.")
            imported = raw
        elif path.suffix.casefold() == ".csv":
            with path.open("r", newline="", encoding="utf-8-sig") as file:
                for row in csv.DictReader(file):
                    row["tags"] = [x.strip() for x in row.get("tags", "").split(",") if x.strip()]
                    row["favorite"] = str(row.get("favorite", "")).casefold() in ("true", "1", "yes")
                    imported.append(row)
        else:
            raise ValueError("Only .json and .csv files are supported.")
    except (OSError, json.JSONDecodeError, ValueError) as error:
        console.print(f"[red]Import failed: {error}[/]")
        return
    existing = load_contacts()
    existing_ids = {c.get("id") for c in existing}
    existing_phones = {c.get("phone") for c in existing}
    added = 0
    for c in imported:
        if not isinstance(c, dict) or not c.get("name") or not c.get("phone"):
            continue
        if c.get("phone") in existing_phones:
            continue
        c.setdefault("id", uuid.uuid4().hex)
        if c["id"] in existing_ids:
            c["id"] = uuid.uuid4().hex
        c.setdefault("email", "")
        c.setdefault("category", "General")
        c.setdefault("birthday", "")
        c.setdefault("tags", [])
        c.setdefault("notes", "")
        c.setdefault("favorite", False)
        c.setdefault("created_at", now())
        c.setdefault("updated_at", now())
        existing.append(c)
        existing_ids.add(c["id"])
        existing_phones.add(c["phone"])
        added += 1
    save_contacts(existing)
    console.print(f"[bright_green]Imported {added} contact(s). Duplicates or invalid rows were skipped.[/]")


def import_export_menu() -> None:
    header()
    console.print("[1] Export contacts  [2] Import contacts  [0] Back")
    choice = Prompt.ask("Choose action", choices=["1", "2", "0"], default="0")
    if choice == "1":
        export_data()
    elif choice == "2":
        import_data()


def backup_restore() -> None:
    header()
    console.print("[1] Create backup  [2] Restore backup")
    choice = Prompt.ask("Choose action", choices=["1", "2"])
    BACKUP_DIR.mkdir(exist_ok=True)
    if choice == "1":
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = BACKUP_DIR / f"contacts_backup_{stamp}.json"
        shutil.copy2(DATA_FILE, target)
        console.print(f"[bright_green]Backup created: {target.name}[/]")
        return
    files = sorted(BACKUP_DIR.glob("contacts_backup_*.json"), reverse=True)
    if not files:
        console.print("[yellow]No backups found.[/]")
        return
    for index, file in enumerate(files, 1):
        console.print(f"[bright_cyan]{index}.[/] {file.name}")
    raw = Prompt.ask("Enter backup number")
    if not raw.isdigit() or not 1 <= int(raw) <= len(files):
        console.print("[red]Invalid selection.[/]")
        return
    if Confirm.ask("[red]Restoring replaces your current contact list. Continue?[/]", default=False):
        try:
            restored = json.loads(files[int(raw) - 1].read_text(encoding="utf-8"))
            if not isinstance(restored, list):
                raise ValueError("Invalid backup format.")
            save_contacts(restored)
            console.print("[bright_green]Backup restored successfully.[/]")
        except (OSError, json.JSONDecodeError, ValueError) as error:
            console.print(f"[red]Restore failed: {error}[/]")


def trash_recovery() -> None:
    header()
    trash = load_trash()
    if not trash:
        console.print("[yellow]Trash is empty.[/]")
        return
    contact_table(trash, "TRASH BIN")
    console.print("[1] Restore contact  [2] Permanently delete one  [3] Empty trash  [0] Back")
    choice = Prompt.ask("Choose", choices=["1", "2", "3", "0"], default="0")
    if choice == "0":
        return
    if choice == "3":
        if Confirm.ask("[red]Permanently empty the trash?[/]", default=False):
            save_trash([])
            console.print("[bright_green]Trash emptied.[/]")
        return
    selected = choose_contact(trash)
    if not selected:
        return
    if choice == "1":
        contacts = load_contacts()
        if any(c.get("phone") == selected.get("phone") for c in contacts):
            console.print("[yellow]A contact with this phone number already exists.[/]")
            return
        selected.pop("deleted_at", None)
        selected["updated_at"] = now()
        contacts.append(selected)
        trash.remove(selected)
        save_contacts(contacts)
        save_trash(trash)
        console.print("[bright_green]Contact restored.[/]")
    elif choice == "2" and Confirm.ask("[red]Permanently delete this contact?[/]", default=False):
        trash.remove(selected)
        save_trash(trash)
        console.print("[bright_green]Contact permanently deleted.[/]")


def statistics() -> None:
    header()
    contacts = load_contacts()
    total = len(contacts)
    fav = sum(bool(c.get("favorite")) for c in contacts)
    with_email = sum(bool(c.get("email")) for c in contacts)
    with_birthday = sum(bool(c.get("birthday")) for c in contacts)
    counts: dict[str, int] = {}
    for c in contacts:
        category = c.get("category", "General")
        counts[category] = counts.get(category, 0) + 1
    grid = Table.grid(padding=(0, 3))
    grid.add_column(style="bright_cyan")
    grid.add_column(style="bold bright_green", justify="right")
    for label, value in [
        ("Total contacts", total),
        ("Favorites", fav),
        ("Contacts with email", with_email),
        ("Contacts with birthday", with_birthday),
        ("Deleted in Trash", len(load_trash())),
        ("Categories", len(counts)),
    ]:
        grid.add_row(label, str(value))
    console.print(Panel(grid, title="[bold bright_magenta]DATABASE OVERVIEW[/]", border_style="bright_cyan"))
    if counts:
        table = Table(title="CONTACTS BY CATEGORY", box=box.SIMPLE)
        table.add_column("Category", style="magenta")
        table.add_column("Count", style="bright_green", justify="right")
        for key, value in sorted(counts.items()):
            table.add_row(key, str(value))
        console.print(table)


def clear_all() -> None:
    header()
    contacts = load_contacts()
    if not contacts:
        console.print("[yellow]Your contact list is already empty.[/]")
        return
    console.print(f"[yellow]You are about to move {len(contacts)} contact(s) to Trash.[/]")
    if Prompt.ask("Type DELETE to confirm", default="").strip() != "DELETE":
        console.print("[dim]Cancelled. Nothing changed.[/]")
        return
    trash = load_trash()
    for c in contacts:
        c["deleted_at"] = now()
        trash.append(c)
    save_trash(trash)
    save_contacts([])
    console.print("[bright_green]All contacts moved to Trash. You can recover them.[/]")


def main() -> None:
    ensure_storage()
    actions = {
        "1": add_contact,
        "2": list_contacts,
        "3": search_contacts,
        "4": edit_contact,
        "5": delete_contact,
        "6": favorites,
        "7": categories,
        "8": sort_contacts,
        "9": recently_added,
        "10": birthday_manager,
        "11": import_export_menu,
        "12": backup_restore,
        "13": trash_recovery,
        "14": statistics,
        "15": clear_all,
    }
    while True:
        header()
        menu()
        choice = Prompt.ask("[bold bright_green]VEXRION[/] [bright_white]» Select option[/]", default="0").strip()
        if choice == "0":
            header()
            console.print(Panel("[bold bright_green]Session closed. Thanks for using VEXRION![/]", border_style="bright_magenta"))
            break
        action = actions.get(choice)
        if action:
            action()
            pause()
        else:
            console.print("[red]Unknown option. Choose a number from the menu.[/]")
            pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Program interrupted. Goodbye![/]")
