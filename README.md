# Currency Converter – Convertor valutar

**Nume:** Alexandra Crăciun  
**Grupa:** B2  
**Categoria:** B  
**Numărul proiectului:** 7

## Descrierea proiectului

Currency Converter este o aplicație desktop realizată în Python, care permite conversia sumelor între diferite monede folosind cursurile valutare oficiale publicate de Banca Națională a României (BNR).

Aplicația preia cursurile valutare dintr-un fișier XML, le salvează local în format JSON și realizează conversiile folosind leul românesc (RON) ca monedă de referință.

Interfața grafică este realizată cu Tkinter și permite utilizatorului să introducă suma, să selecteze monedele și să vizualizeze rezultatul conversiei.

**Pagina oficială a proiectului:** https://gdt050579.github.io/python-course-fii/projects_b/7.html

## Funcționalități

- Preluarea cursurilor valutare oficiale de la BNR.
- Citirea și prelucrarea datelor din format XML.
- Conversia între monede folosind RON ca monedă de referință.
- Selectarea monedei inițiale și a monedei dorite.
- Afișarea rezultatului cu patru zecimale.
- Verificarea datelor introduse și respingerea sumelor invalide.
- Salvarea cursurilor valutare într-un fișier JSON.
- Utilizarea cursurilor salvate atunci când nu există conexiune la internet.
- Actualizarea manuală a cursurilor prin butonul „Refresh rates”.
- Actualizarea automată a cursurilor la interval de 24 de ore, cât timp aplicația rămâne deschisă.
- Afișarea datei și orei ultimei actualizări.

## Tehnologii și biblioteci utilizate

- **Python** – limbajul de programare utilizat.
- **Tkinter** – realizarea interfeței grafice.
- **urllib** – descărcarea datelor de la BNR.
- **xml.etree.ElementTree** – citirea și prelucrarea datelor XML.
- **json** – salvarea și încărcarea cursurilor valutare.
- **threading** – actualizarea cursurilor fără blocarea interfeței grafice.
- **queue** – transmiterea rezultatelor actualizării către interfață.
- **datetime** – gestionarea datei și orei actualizării.
- **pathlib** – gestionarea căii către fișierul local.

## Structura proiectului

- `main.py` – fișierul principal care conține logica aplicației și interfața grafică.
- `test_gui.py` – copie de siguranță a codului aplicației.
- `rates.json` – fișierul local în care sunt salvate cursurile valutare.

## Rularea aplicației

Pentru pornirea aplicației, se execută comanda:

```bash
py main.py
```

## Actualizarea și salvarea cursurilor

La pornirea aplicației, aceasta încearcă să preia cele mai recente cursuri valutare de la BNR.

Cursurile sunt salvate local în fișierul `rates.json`. Aplicația permite și actualizarea manuală prin butonul „Refresh rates”.

Dacă nu există conexiune la internet, aplicația utilizează ultimele cursuri salvate local.

## Conversia valutară

Conversia se realizează prin intermediul leului românesc (RON).

Mai întâi, suma introdusă este convertită în RON, apoi din RON în moneda dorită.

Rezultatul final este afișat cu patru zecimale.