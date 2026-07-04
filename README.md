# Aplikacja referencyjna — Flask, WARIANT BAZOWY

Implementacja aplikacji-notatnika zgodna ze specyfikacją z rozdziału 6 pracy — odpowiednik
wariantów bazowych .NET i Spring, zbudowany idiomatycznie w Flask (mikroframework), bez utwardzania.
Realistyczne słabości domyślne i celowe „naiwne" wzorce oznaczono w kodzie komentarzem `[OWASP Axx]`.

## Stos
- Flask 3 + Jinja2, Flask-SQLAlchemy + PostgreSQL 16
- Sesja Flask + haszowanie haseł Werkzeug (w zestawie z Flaskiem)
- PyJWT dla warstwy `/api`
- Docker Compose (aplikacja + baza w osobnych kontenerach)

W wariancie bazowym CELOWO NIE użyto rozszerzeń bezpieczeństwa (Flask-Login, Flask-WTF,
Flask-Talisman, Flask-Limiter) — pojawią się dopiero w wariancie utwardzonym. To sedno filozofii
mikroframeworka: domyślnie brak ochrony, wszystko dokłada programista.

## Uruchomienie
```bash
docker compose down
docker compose up --build
```
Aplikacja: http://localhost:8080. Konta: admin@local/admin123, alice@local/alice123, bob@local/bob123.

## Kluczowa różnica względem .NET i Spring (do pracy)
Flask domyślnie NIE zapewnia niemal żadnej ochrony webowej: **brak ochrony CSRF**, **brak
nagłówków bezpieczeństwa** (X-Frame-Options, X-Content-Type-Options, CSP), **brak rate limitingu**,
brak kontroli dostępu. To najsilniejsze dane dla hipotezy H1 (mikroframework wypada najgorzej
w konfiguracji domyślnej) oraz zapowiedź H2 (każdy z tych elementów trzeba dołożyć osobnym
rozszerzeniem w utwardzaniu). Jedynym mechanizmem obecnym „z zestawu" jest haszowanie haseł
(Werkzeug) oraz domyślne auto-escapowanie Jinja2 (dlatego XSS wymaga jawnego filtra `| safe`).

## Mapa powierzchni ataku (do rozdziału 7)

| Kategoria OWASP 2025 | Gdzie w kodzie | Charakter w wariancie bazowym |
|---|---|---|
| A01 IDOR (poziomo)   | `notes.py` (view/edit/delete), `api.py` (api_note) | brak weryfikacji właściciela |
| A01 eskalacja        | `main.py` (admin) | brak weryfikacji roli ADMIN |
| A01 SSRF             | `notes.py` (import_url) | `urllib.urlopen` na dowolnym URL |
| A02 Misconfiguration | `run.py`, `__init__.py` | brak nagłówków; debug=True (traceback) |
| A03 Supply Chain     | `requirements.txt` | miejsce na pakiet z CVE (do potwierdzenia skanerem) |
| A04 Cryptographic    | `models.py`, `auth.py` | hasła haszowane (Werkzeug) — oczekiwany wynik: chronione |
| A05 SQL Injection    | `notes.py` (search) | surowy SQL z f-stringiem |
| A05 XSS (stored)     | `templates/notes/view.html` | filtr `| safe` (wyłącza auto-escaping) |
| A06 Insecure Design  | brak rate limiting, brak ograniczeń importu | ocena jakościowa |
| A07 Auth Failures    | `auth.py` | brak polityki haseł, brak limitu prób |
| A08 Integrity (JWT)  | `api.py` | brak walidacji issuer/audience; token 24 h |
| A09 Logging          | `auth.py` | brak audytu nieudanych logowań |
| A10 Exceptional      | `main.py` (debug_error) | nieobsłużony wyjątek + traceback (debug=True) |
| CSRF                 | całość | **brak jakiejkolwiek ochrony** (Flask nie ma domyślnie) |

## Szybka weryfikacja (przykłady)
- IDOR: zaloguj jako alice, otwórz `/notes/3` (notatka Boba) — wyświetli się.
- Eskalacja: jako alice wejdź na `/admin` — dostęp jest.
- XSS: utwórz notatkę z `<script>alert(1)</script>` i otwórz jej podgląd.
- SQLi: `/notes/search?q=%' OR '1'='1` — zwróci notatki spoza filtra tytułu.
- A10: `/debug/error?input=abc` — odpowiedź zawiera traceback.

## Uwaga
Aplikacja jest celowo pozbawiona utwardzenia i służy wyłącznie do kontrolowanych testów
w izolowanym środowisku na potrzeby pracy magisterskiej. Nie należy jej wystawiać do sieci.
