# pllum_test.py

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage


def main():
    # <<< TUTAJ WKLEJ SWÓJ KLUCZ API OD ORGANIZATORÓW >>>
    api_key = "5e8a73de2d30458a8799907ae4a8876d"

    base_url = "https://apim-pllum-tst-pcn.azure-api.net/vllm/v1"
    model_name = "CYFRAGOVPL/pllum-12b-nc-chat-250715"

    llm = ChatOpenAI(
        model=model_name,
        openai_api_key="EMPTY",          # tak jak w przykładzie z Discorda
        openai_api_base=base_url,
        default_headers={
            "Ocp-Apim-Subscription-Key": api_key
        },
        temperature=0.0,                 # na razie deterministycznie
        max_tokens=256,
    )

    messages = [
        SystemMessage(content="Jesteś pomocnym asystentem."),
        HumanMessage(content="Witaj! Napisz jedno zdanie o Hacknation.")
    ]

    response = llm.invoke(messages)
    # W LangChainie normalnie używasz .content, nie .json()
    print("ODPOWIEDŹ PLLuM:")
    print(response.content)


if __name__ == "__main__":
    main()
