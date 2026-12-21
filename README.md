# ShadowcraftAI 0.8

Wspólny eksperymentalny silnik odpowiedzi dla panelu WWW, bota Discord i przyszłych okularów AR.

## Co zawiera 0.8
- Lepsze dopasowanie pytań z ochroną przed częścią fałszywych dopasowań.
- Pamięć historii rozmowy rozdzieloną na sesje (SQLite).
- Dodawanie własnych par pytanie–odpowiedź w panelu WWW.
- API HTTP dla klientów zewnętrznych.
- Przykładowy adapter bota Discord.
- Transformer znakowy pozostaje osobnym eksperymentem, nie jest jeszcze silnikiem rozmowy.

## Panel WWW
Instalacja dotychczasowych zależności i uruchomienie:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Uruchomienie API

```bash
pip install -r requirements-api.txt
SHADOWCRAFTAI_API_KEY="wstaw-długi-losowy-klucz" uvicorn api:app --host 0.0.0.0 --port 8000
```

Ustaw ten sam `SHADOWCRAFTAI_API_KEY` w kliencie. Nie publikuj klucza w repozytorium ani w kodzie bota. W hostingu ustaw go w sekcji Secrets / Environment Variables.

### Endpointy
- `GET /health` — status usługi.
- `POST /chat` — odpowiedź i zapis historii sesji.
- `GET /history/{session_id}` — historia sesji.
- `DELETE /history/{session_id}` — usunięcie historii sesji.
- `POST /knowledge` — dodanie zatwierdzonego przykładu wiedzy.

Przykładowe żądanie:

```json
{
  "session_id": "discord-serwer-uzytkownik",
  "message": "Czym różni się SSD od HDD?"
}
```

Nagłówek autoryzacji: `Authorization: Bearer TWOJ_KLUCZ`.

## Bot Discord
Zainstaluj zależności:

```bash
pip install -r requirements-discord.txt
```

Ustaw zmienne środowiskowe `DISCORD_TOKEN`, `SHADOWCRAFTAI_URL` (adres API) i `SHADOWCRAFTAI_API_KEY`, a następnie uruchom:

```bash
python integrations/discord_bot.py
```

Bot odpowiada po oznaczeniu go lub po komendzie `!shadow pytanie`. W ustawieniach aplikacji bota na Discord Developer Portal włącz Message Content Intent.

## Okulary AR
Okulary mogą wysyłać do tego samego `POST /chat` JSON z unikalnym `session_id` i tekstem rozpoznanym z polecenia użytkownika. Odpowiedź przychodzi jako JSON z polem `answer`. Dzięki temu okulary i Discord korzystają z jednego silnika.

## Pamięć i hosting
Historia oraz dodana wiedza są przechowywane w SQLite. Na hostingu z nietrwałym systemem plików dane mogą zniknąć po restarcie lub ponownym wdrożeniu. Do stałego użycia należy podłączyć trwały wolumen lub zewnętrzną bazę danych. Nie wysyłaj do API haseł ani wrażliwych danych.

## Ważne ograniczenie
Wersja 0.8 nadal jest systemem retrieval QA: wybiera odpowiedź z zapisanych przykładów. Pamięć przechowuje kontekst, ale nie daje modelowi ogólnego rozumowania. Transformer trenowany od zera na małym korpusie nie jest jeszcze zdolny do swobodnej rozmowy. Nie należy przedstawiać go jako odpowiednika dużego modelu językowego.
