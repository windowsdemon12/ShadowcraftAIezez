# ShadowcraftAI 0.7

Eksperymentalny projekt AI rozwijany od podstaw.

## Co się zmieniło w 0.7

- Rozmowa korzysta z mechanizmu wyszukiwania odpowiedzi w bazie wiedzy.
- Dopasowanie uwzględnia słowa, uproszczone odmiany polskie i podobieństwo tekstu.
- Przy braku wiarygodnego dopasowania asystent mówi, że nie zna odpowiedzi, zamiast generować losowy tekst.
- Dotychczasowy mały Transformer znakowy pozostaje w projekcie jako osobny eksperyment treningowy.
- Panel Streamlit zachowuje prosty sposób obsługi: wpisz pytanie i kliknij „Wyślij”.

## Uruchomienie lokalne

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Ważne ograniczenie

Obecny Transformer jest małym modelem znakowym trenowanym od zera na niewielkim korpusie. Nie jest jeszcze zdolny do swobodnej rozmowy ani ogólnego rozumowania. Wersja 0.7 nie ukrywa tego ograniczenia: odpowiedzi w panelu pochodzą z bazy wiedzy, a nie z losowego generowania znaków.
