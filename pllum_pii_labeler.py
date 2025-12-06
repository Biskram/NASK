from __future__ import annotations

import json
from typing import List, Dict, Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage


# >>> SYSTEM PROMPT – skrócony, ale zgodny z zadaniem
PII_SYSTEM_PROMPT = """
Jesteś modelem, który wykrywa dane osobowe w tekstach po polsku.

Twoim zadaniem jest zwrócić WYŁĄCZNIE JSON o formacie:

{
  "entities": [
    {
      "text": "...",
      "category": "name | surname | age | date-of-birth | date | sex | religion | political-view | ethnicity | sexual-orientation | health | relative | city | address | email | phone | pesel | document-number | company | school-name | job-title | bank-account | credit-card-number | username | secret",
      "start": <indeks_znakowy_start>,
      "end": <indeks_znakowy_end>
    },
    ...
  ]
}

Wartości:
- "text" to dokładny fragment tekstu wejściowego.
- "category" to jedna z kategorii z nawiasu powyżej.
- "start" i "end" to indeksy znaków w oryginalnym stringu (0-based, end exclusive).

Zasady kategoryzacji (skrócony opis):
- name – imiona (Jan, Anna, Tomasz).
- surname – nazwiska (Kowalski, Nowak).
- age – wiek w latach (np. "23" w "mam 23 lata").
- date-of-birth – data urodzenia (np. "23.09.1990", "1 stycznia 1990 r." gdy chodzi o urodziny).
- date – inne daty wydarzeń (np. przyjęcia do szpitala, wizyty).
- sex – płeć (jeżeli jawnie jako cecha osoby: "płeć męska", "kobieta" w sensie danych osobowych).
- religion – wyznanie (katolik, ateista, muzułmanin, świadek Jehowy).
- political-view – poglądy polityczne, przynależność partyjna.
- ethnicity – pochodzenie etniczne/narodowe (Polak, Rom, Żyd, Ukrainiec).
- sexual-orientation – orientacja seksualna (gej, lesbijka itp.).
- health – dane o stanie zdrowia (choroby, diagnozy, np. "mam depresję").
- relative – relacje rodzinne ujawniające tożsamość: brat, siostra, syn, córka itp.
- city – miasto użyte ogólnie (wycieczka, miejsce zdarzenia).
- address – pełny adres lub fragment adresu zamieszkania (ulica + numer, miasto w kontekście mieszkania).
- email – adres e-mail.
- phone – numer telefonu.
- pesel – numer PESEL.
- document-number – numer dokumentu (dowód, paszport, prawo jazdy).
- company – nazwa pracodawcy.
- school-name – nazwa szkoły lub uczelni powiązanej z osobą.
- job-title – stanowisko lub funkcja (np. programista, lekarz).
- bank-account – numer rachunku bankowego.
- credit-card-number – numer karty.
- username – login/nick/identyfikator użytkownika w systemie.
- secret – hasła, tokeny, klucze API, PIN-y.

BARDZO WAŻNE:
- Nie opisuj niczego słownie, zwróć TYLKO poprawny JSON.
- Jeśli brak encji – zwróć {"entities": []}.
"""


def build_llm(api_key: str) -> ChatOpenAI:
    base_url = "https://apim-pllum-tst-pcn.azure-api.net/vllm/v1"
    model_name = "CYFRAGOVPL/pllum-12b-nc-chat-250715"

    llm = ChatOpenAI(
        model=model_name,
        openai_api_key="EMPTY",
        openai_api_base=base_url,
        default_headers={
            "Ocp-Apim-Subscription-Key": api_key
        },
        temperature=0.0,
        max_tokens=512,
    )
    return llm


def label_pii(text: str, api_key: str) -> Dict[str, Any]:
    llm = build_llm(api_key)

    messages = [
        SystemMessage(content=PII_SYSTEM_PROMPT),
        HumanMessage(content=text)
    ]

    response = llm.invoke(messages)
    raw = response.content

    # Spróbuj sparsować JSON (PLLUM czasem może dodać śmieci – wtedy trzeba będzie doczyścić)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # awaryjnie – spróbuj wyciąć blok {} z tekstu
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            snippet = raw[start:end+1]
            data = json.loads(snippet)
        else:
            raise

    return data


def main():
    # <<< TUTAJ WKLEJ SWÓJ KLUCZ API >>>
    api_key = "WKLEJ_TUTAJ_SWÓJ_KLUCZ"

    example_text = (
        "Nazywam się Jan Kowalski, mój PESEL to 90010112345. "
        "Mieszkam w Warszawie przy ulicy Długiej 5. "
        "Mam 23 lata i choruję na depresję. Mój e-mail to jan.kowalski@example.com."
    )

    print("TEKST:")
    print(example_text)
    print("\nPLLUM -> PII JSON:\n")

    data = label_pii(example_text, api_key)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
