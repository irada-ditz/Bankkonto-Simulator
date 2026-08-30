from datetime import datetime
from db import init_db, get_conn

def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")

def create_account() -> None:
    owner = input("Name des Kontoinhabers: ").strip()
    if not owner:
        print("Name darf nicht leer sein.")
        return
    
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO accounts (owner, created_at) VALUES (?, ?)",
            (owner, now_iso())
        )
        account_id = cur.lastrowid
    print(f"Konto ertellt. Konto-ID: {account_id}")

def list_accounts() -> None:
    with get_conn() as conn:
        rows = conn.execute("SELECT id, owner, created_at FROM accounts ORDER BY id").fetchall()

    if not rows:
        print ("Keine Konten vorhanden.")
        return
    
    for r in rows:
        print(f'{r["id"]}: {r["owner"]} (erstellt: {r["created_at"]})')

def add_transaction(amount_cents: int, note: str) -> None:
    account_id_str = input("Konto-ID: ").strip()
    if not account_id_str.isdigit():
        print("Konto-ID muss eine Zahl sein.")
        return
    account_id = int(account_id_str)

    with get_conn() as conn:
        acc = conn.execute("SELECT id FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if not acc:
            print("Konto nicht gefunden.")
            return
        
        if amount_cents < 0:
            balance = conn.execute(
                "SELECT COALESCE(SUM(amount_cents), 0) AS bal FROM transactions WHERE acoount_id = ?",
                (account_id,)
            ).fetchone()["bal"]
            if balance + amount_cents < 0:
                print("Nicht genug Guthaben.")
                return
            
        conn.execute(
            "INSERT INTO transactions (account_id, amount_cents, created_at, note) VALUES (?, ?, ?, ?)",
            (account_id, amount_cents, now_iso(), note)
        )
    print("Transaktion gespeichert.")

def deposit() -> None:
    amount_str = input("Betrag einzahlen (z.B. 10.50): ").strip().replace(",", ".")
    try:
        amount = float(amount_str)
    except ValueError:
        print("Ungültiger Betrag.")
        return
    if amount <= 0:
        print("Betrag muss > 0 sein.")
        return
    
    add_transaction(int(round(amount * 100)), "Einzahlung")

def withdraw() -> None:
    amount_str = input("Betrag abheben (z.B. 5.00): ").strip().replace(",", ".")
    try:
        amount = float(amount_str)
    except ValueError:
        print("Ungültiger Betrag.")
        return
    if amount <= 0:
        print("Betrag muss > 0 sein.")
        return
    
    add_transaction(-int(round(amount * 100)), "Abhebung")

def show_balance() -> None:
    account_id_str = input("Konto-ID: ").strip()
    if not account_id_str.isdigit():
        print("Konto-ID muss eine Zahl sein.")
        return
    account_id = int(account_id_str)

    with get_conn() as conn:
        acc = conn.execute("SELECT id, owner FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if not acc:
            print("Konto nicht gefunden.")
            return
        
        balance = conn.execute(
            "SELECT COALESCE(SUM(amount_cents), 0) AS bal FROM transactions WHERE account_id = ?",
            (account_id,)
        ).fetchone()["bal"]
    print(f'Kontostand für {acc["owner"]}: {balance/100:2f} EUR')

def show_transactions() -> None:
    account_id_str = input("Konto-ID: ").strip()
    if not account_id_str.isdigit():
        print("Konto-ID muss eine Zahl sein.")
        return
    account_id = int(account_id_str)

    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, amount_cents, created_at, note
            FROM transactions
            WHERE account_id = ?
            order by ID
            """,
            (account_id,)
        ).fetchall()

    if not rows:
        print("Keine Transactionen vorhanden.")
        return
    
    for r in rows:
        sign = "+" if r["amount_cents"] >= 0 else "-"
        print(f'{r["id"]}: {sign}{abs(r["amount_cents"])/100:.2f} EUR | {r["created_at"]} | {r["note"]}')

def main() -> None:
    init_db()
    print("Bankkonto Simulator (SQLite)")

    while True:
        print("\n1) Konto ertellen")
        print("2) Konten anzeigen")
        print("3) Einzahlen")
        print("4) Abheben")
        print("5) Kontostand anzeigen")
        print("6) Transaktionen anzeigen")
        print("0) Beenden")

        choice = input("Auswahl: ").strip()

        if choice == "1":
            create_account()
        elif choice == "2":
            list_accounts()
        elif choice == "3":
            deposit()
        elif choice == "4":
            withdraw()
        elif choice == "5":
            show_balance()
        elif choice == "6":
            show_transactions()
        elif choice == "0":
            print("Programm beendet.")
            break
        else:
            print("Ungültige Auswahl")

if __name__ == "__main__":
    main()
