
# Currency Converter – Convertor valutar

## 1. Descriere
Currency Converter este o aplicație realizată în Python care permite conversia sumelor între diferite monede folosind cursurile valutare publicate de Banca Națională a României (BNR).

Aplicația are o interfață grafică realizată cu Tkinter.

## 2. Funcționalități
- Preluarea cursurilor valutare de la BNR.
- Conversia între diferite monede folosind RON ca monedă de referință.
- Introducerea sumei și selectarea monedei inițiale și a celei dorite.
- Verificarea datelor introduse de utilizator.
- Salvarea cursurilor valutare într-un fișier JSON.
- Utilizarea cursurilor salvate atunci când nu există conexiune la internet.
- Actualizarea automată a cursurilor la interval de 24 de ore, cât timp aplicația rămâne deschisă.

## 3. Tehnologii utilizate
- Python
- Tkinter – pentru interfața grafică.
- urllib – pentru descărcarea datelor de la BNR.
- XML ElementTree – pentru citirea și prelucrarea fișierului XML.
- JSON – pentru salvarea cursurilor valutare.

## 4. Structura proiectului
- main.py – fișierul principal al aplicației.
- test_gui.py – copie de siguranță a codului aplicației.
- rates.json – fișierul în care sunt salvate cursurile valutare.

## 5. Rularea aplicației
Pentru pornirea aplicației se execută comanda:

python main.py

## 6. Actualizarea și salvarea cursurilor
La pornirea aplicației, aceasta încearcă să preia cele mai recente cursuri valutare de la BNR.

Cursurile sunt salvate local în fișierul rates.json. Dacă nu există conexiune la internet, aplicația utilizează ultimele cursuri salvate.

## 7. Conversia valutară
Conversia se realizează prin intermediul leului românesc (RON).

Mai întâi, suma este convertită în RON, apoi din RON în moneda dorită.
