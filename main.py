
import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import xml.etree.ElementTree as ET
import json
from pathlib import Path
from datetime import datetime
import threading
import queue

# Fisierul in care salvam cursurile
CACHE_FILE = Path(__file__).with_name("rates.json")

# Adresa BNR
URL = "https://curs.bnr.ro/nbrfxrates.xml"

# Variabile globale
rates_dict = {}
rate_date = ""
fetched_at = "Necunoscut"

refresh_queue = queue.Queue()
refresh_job = None


# 1. Descarcam cursurile de la BNR

def download_rates():
    request = urllib.request.Request(
        URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    response = urllib.request.urlopen(request, timeout=10)
    data = response.read()

    root = ET.fromstring(data)

    namespace = {"bnr": "https://www.bnr.ro/xsd"}

    rates = root.findall(".//bnr:Rate", namespace)

    rates_dict_new = {}

    for rate in rates:
        currency = rate.attrib["currency"]
        value = float(rate.text)

        rates_dict_new[currency] = value

    rates_dict_new["RON"] = 1.0

    cube = root.find(".//bnr:Cube", namespace)
    rate_date_new = cube.attrib["date"]

    return rates_dict_new, rate_date_new


# 2. Salvam cursurile in JSON

def save_rates(rates_dict, rate_date):
    data = {
        "date": rate_date,
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
        "rates": rates_dict
    }

    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# 3. Citim cursurile salvate

def load_saved_rates():
    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    saved_rates = data["rates"]

    for currency in saved_rates:
        saved_rates[currency] = float(saved_rates[currency])

    return (
        saved_rates,
        data["date"],
        data.get("fetched_at", "Necunoscut")
    )


# 4. Functia de conversie

def convert_currency(amount, from_currency, to_currency):
    amount_in_ron = amount * rates_dict[from_currency]

    result = amount_in_ron / rates_dict[to_currency]

    return result


# 5. Descarcam cursurile intr-un thread separat

def refresh_worker():
    try:
        new_rates, new_date = download_rates()

        save_rates(new_rates, new_date)

        new_fetched_at = datetime.now().isoformat(
            timespec="seconds"
        )

        refresh_queue.put(
            ("success", new_rates, new_date, new_fetched_at)
        )

    except Exception as error:
        refresh_queue.put(("error", str(error)))


# 6. Pornim actualizarea cursurilor

def update_rates():
    refresh_button.config(state="disabled")

    status_label.config(
        text="Se actualizeaza cursurile..."
    )

    worker = threading.Thread(
        target=refresh_worker,
        daemon=True
    )

    worker.start()


# 7. Verificam rezultatul descarcarii

def check_refresh_result():
    global rates_dict, rate_date, fetched_at, refresh_job

    try:
        result = refresh_queue.get_nowait()

        if result[0] == "success":
            rates_dict = result[1]
            rate_date = result[2]
            fetched_at = result[3]

            from_currency["values"] = sorted(rates_dict.keys())
            to_currency["values"] = sorted(rates_dict.keys())

            status_label.config(
                text=f"Ultima actualizare: {fetched_at}"
            )

        else:
            if rates_dict:
                status_label.config(
                    text="Actualizare esuata. Folosim cursurile salvate."
                )
            else:
                status_label.config(
                    text="Nu exista cursuri disponibile."
                )

        refresh_button.config(state="normal")

        # Programam urmatoarea actualizare peste 24 de ore
        if refresh_job is not None:
            window.after_cancel(refresh_job)

        refresh_job = window.after(
            24 * 60 * 60 * 1000,
            update_rates
        )

    except queue.Empty:
        pass

    window.after(100, check_refresh_result)


# 8. Calculam conversia

def calculate():
    try:
        amount = float(amount_entry.get())

        from_value = from_currency.get()
        to_value = to_currency.get()

        if amount <= 0:
            result_label.config(
                text="Suma trebuie sa fie pozitiva."
            )

        elif from_value not in rates_dict:
            result_label.config(
                text="Selecteaza moneda initiala."
            )

        elif to_value not in rates_dict:
            result_label.config(
                text="Selecteaza moneda dorita."
            )

        else:
            result = convert_currency(
                amount,
                from_value,
                to_value
            )

            result_label.config(
                text=f"Rezultat: {result:.4f} {to_value}"
            )

    except ValueError:
        result_label.config(
            text="Introdu o suma numerica valida."
        )



# 9. Cream fereastra

window = tk.Tk()
window.title("Currency Converter")
window.geometry("520x650")
window.resizable(False, False)
window.configure(bg="#F3F6FC")

# Stiluri
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Currency.TCombobox",
    fieldbackground="white",
    background="white",
    foreground="#24344D",
    padding=10,
    font=("Arial", 11)
)

style.map(
    "Currency.TCombobox",
    fieldbackground=[("readonly", "white")],
    selectbackground=[("readonly", "white")],
    selectforeground=[("readonly", "#24344D")]
)

# 10. Incarcam cursurile salvate

try:
    if CACHE_FILE.exists():
        rates_dict, rate_date, fetched_at = load_saved_rates()

except Exception:
    rates_dict = {}
    rate_date = ""
    fetched_at = "Necunoscut"


# 11. Titlul aplicatiei

header = tk.Frame(window, bg="#F3F6FC")
header.pack(fill="x", pady=(30, 20))

title = tk.Label(
    header,
    text="Currency Converter",
    font=("Arial", 25, "bold"),
    fg="#173B75",
    bg="#F3F6FC"
)
title.pack()

subtitle = tk.Label(
    header,
    text="Convert currencies using official BNR rates",
    font=("Arial", 10),
    fg="#718096",
    bg="#F3F6FC"
)
subtitle.pack(pady=5)


# 12. Cardul principal

card = tk.Frame(
    window,
    bg="white",
    highlightbackground="#DCE5F2",
    highlightthickness=1
)
card.pack(padx=35, fill="both", expand=True)


# 13. Introducerea sumei

amount_label = tk.Label(
    card,
    text="Amount",
    font=("Arial", 12, "bold"),
    fg="#24344D",
    bg="white"
)
amount_label.pack(anchor="w", padx=25, pady=(25, 8))

amount_entry = tk.Entry(
    card,
    font=("Arial", 20),
    bg="#F8FAFD",
    fg="#24344D",
    relief="flat",
    highlightthickness=1,
    highlightbackground="#DCE5F2",
    highlightcolor="#2878E8"
)
amount_entry.pack(fill="x", padx=25, ipady=12)


# 14. Selectarea monedelor

currency_frame = tk.Frame(card, bg="white")
currency_frame.pack(fill="x", padx=25, pady=25)

from_label = tk.Label(
    currency_frame,
    text="From Currency",
    font=("Arial", 10, "bold"),
    fg="#718096",
    bg="white"
)
from_label.grid(row=0, column=0, sticky="w", pady=5)

to_label = tk.Label(
    currency_frame,
    text="To Currency",
    font=("Arial", 10, "bold"),
    fg="#718096",
    bg="white"
)
to_label.grid(row=0, column=1, sticky="w", padx=(15, 0), pady=5)

from_currency = ttk.Combobox(
    currency_frame,
    values=sorted(rates_dict.keys()),
    state="readonly",
    style="Currency.TCombobox",
    width=13
)
from_currency.grid(row=1, column=0, sticky="ew")

to_currency = ttk.Combobox(
    currency_frame,
    values=sorted(rates_dict.keys()),
    state="readonly",
    style="Currency.TCombobox",
    width=13
)
to_currency.grid(row=1, column=1, sticky="ew", padx=(15, 0))

currency_frame.columnconfigure(0, weight=1)
currency_frame.columnconfigure(1, weight=1)

if "EUR" in rates_dict:
    from_currency.set("EUR")

if "RON" in rates_dict:
    to_currency.set("RON")


# 15. Butonul Convert

convert_button = tk.Button(
    card,
    text="Convert",
    command=calculate,
    font=("Arial", 12, "bold"),
    bg="#2878E8",
    fg="white",
    activebackground="#1D62C4",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    bd=0
)
convert_button.pack(fill="x", padx=25, pady=(5, 15), ipady=12)


# 16. Zona rezultatului

result_frame = tk.Frame(
    card,
    bg="#EAF2FF"
)
result_frame.pack(fill="x", padx=25, pady=5)

result_title = tk.Label(
    result_frame,
    text="CONVERTED AMOUNT",
    font=("Arial", 9, "bold"),
    fg="#718096",
    bg="#EAF2FF"
)
result_title.pack(pady=(15, 5))

result_label = tk.Label(
    result_frame,
    text="Rezultat:",
    font=("Arial", 22, "bold"),
    fg="#1756A9",
    bg="#EAF2FF"
)
result_label.pack(pady=(0, 15))


# 17. Butonul Refresh rates

refresh_button = tk.Button(
    card,
    text="↻  Refresh rates",
    command=update_rates,
    font=("Arial", 10, "bold"),
    bg="white",
    fg="#2878E8",
    activebackground="#EDF4FF",
    activeforeground="#1756A9",
    relief="flat",
    cursor="hand2",
    bd=0
)
refresh_button.pack(pady=15)


# 18. Ultima actualizare

if fetched_at != "Necunoscut":
    status_text = f"Last update: {fetched_at}"
elif rate_date:
    status_text = f"BNR rate date: {rate_date}"
else:
    status_text = "Waiting for exchange rates..."

status_label = tk.Label(
    window,
    text=status_text,
    font=("Arial", 9),
    fg="#718096",
    bg="#F3F6FC"
)
status_label.pack(pady=15)


# 19. Verificam rezultatul descarcarii

window.after(100, check_refresh_result)


# 20. Actualizam cursurile la pornire

update_rates()


# 21. Pornim aplicatia

window.mainloop()
