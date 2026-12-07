
import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import xml.etree.ElementTree as ET
import json
from pathlib import Path

# Fisierul in care salvam cursurile
CACHE_FILE = Path(__file__).with_name("rates.json")

# Adresa BNR
URL = "https://curs.bnr.ro/nbrfxrates.xml"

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

    rates_dict = {}

    for rate in rates:
        currency = rate.attrib["currency"]
        value = float(rate.text)

        rates_dict[currency] = value

    rates_dict["RON"] = 1.0

    cube = root.find(".//bnr:Cube", namespace)
    rate_date = cube.attrib["date"]

    return rates_dict, rate_date


# 2. Salvam cursurile in JSON

def save_rates(rates_dict, rate_date):
    data = {
        "date": rate_date,
        "rates": rates_dict
    }

    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# 3. Citim cursurile salvate

def load_saved_rates():
    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    rates_dict = data["rates"]

    for currency in rates_dict:
        rates_dict[currency] = float(rates_dict[currency])

    return rates_dict, data["date"]


# 4. Alegem cursurile disponibile

def get_rates():
    try:
        rates_dict, rate_date = download_rates()

        save_rates(rates_dict, rate_date)

        return rates_dict, rate_date, "actual"

    except Exception:
        if CACHE_FILE.exists():
            rates_dict, rate_date = load_saved_rates()

            return rates_dict, rate_date, "salvat"

        raise RuntimeError(
            "Nu exista internet si nu avem cursuri salvate."
        )


# 5. Functia de conversie

def convert_currency(amount, from_currency, to_currency):
    amount_in_ron = amount * rates_dict[from_currency]

    result = amount_in_ron / rates_dict[to_currency]

    return result


# 6. Actualizam cursurile

def update_rates():
    global rates_dict

    try:
        new_rates, new_date = download_rates()

        save_rates(new_rates, new_date)

        rates_dict.clear()
        rates_dict.update(new_rates)

        from_currency["values"] = sorted(rates_dict.keys())
        to_currency["values"] = sorted(rates_dict.keys())

        status_label.config(
            text=f"Cursuri actualizate: {new_date}"
        )

    except Exception:
        status_label.config(
            text="Nu s-a putut actualiza. Folosim cursurile salvate."
        )

    # Verificam din nou dupa 24 de ore
    window.after(24 * 60 * 60 * 1000, update_rates)


# 7. Calculam conversia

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
                text=f"Rezultat: {round(result, 2)} {to_value}"
            )

    except ValueError:
        result_label.config(
            text="Introdu o suma numerica valida."
        )


# 8. Cream fereastra

window = tk.Tk()

window.title("Currency Converter")
window.geometry("400x400")


# Obtinem cursurile la pornirea aplicatiei

try:
    rates_dict, rate_date, source = get_rates()

except Exception as error:
    messagebox.showerror("Eroare", str(error))
    window.destroy()
    raise SystemExit


# Titlul

title = tk.Label(
    window,
    text="Currency Converter",
    font=("Arial", 18, "bold")
)
title.pack(pady=15)


# Introducerea sumei

amount_label = tk.Label(
    window,
    text="Introdu suma:"
)
amount_label.pack()

amount_entry = tk.Entry(window)
amount_entry.pack(pady=5)


# Moneda initiala

from_label = tk.Label(
    window,
    text="Din moneda:"
)
from_label.pack()

from_currency = ttk.Combobox(
    window,
    values=sorted(rates_dict.keys()),
    state="readonly"
)
from_currency.pack(pady=5)
from_currency.set("EUR")


# Moneda dorita

to_label = tk.Label(
    window,
    text="In moneda:"
)
to_label.pack()

to_currency = ttk.Combobox(
    window,
    values=sorted(rates_dict.keys()),
    state="readonly"
)
to_currency.pack(pady=5)
to_currency.set("RON")


# Butonul Convert

convert_button = tk.Button(
    window,
    text="Convert",
    command=calculate
)
convert_button.pack(pady=15)


# Afisam rezultatul

result_label = tk.Label(
    window,
    text="Rezultat:"
)
result_label.pack()


# Afisam data si sursa cursurilor

if source == "actual":
    status_text = f"Cursuri BNR actualizate: {rate_date}"
else:
    status_text = f"Folosim cursurile salvate: {rate_date}"

status_label = tk.Label(
    window,
    text=status_text,
    font=("Arial", 9)
)
status_label.pack(pady=10)


# Actualizare automata dupa 24 de ore

window.after(24 * 60 * 60 * 1000, update_rates)

window.mainloop()
