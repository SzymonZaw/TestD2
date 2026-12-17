# Architektura techniczna programowego zespołu agentów LLM — v0.1

**Status:** pierwsza implementacja infrastruktury i kontraktów; adaptery nie były jeszcze sprawdzane na żywych kontach API, a metoda diagnozy naukowej nie jest zaimplementowana.

## 1. Moduły

- `multiagent_ai/contracts.py`: neutralne kontrakty wiadomości, odpowiedzi, diagnozy i decyzji.
- `multiagent_ai/providers.py`: adaptery HTTP dla OpenAI/GPT, Google Gemini, Anthropic/Claude, xAI/Grok i DeepSeek. Bez dodatkowych SDK; klucze wyłącznie ze zmiennych środowiskowych.
- `multiagent_ai/provenance.py`: skierowany graf pochodzenia; każdy węzeł może wskazywać tylko wcześniej zarejestrowanych rodziców.
- `multiagent_ai/trace.py`: JSONL z łańcuchem SHA-256, umożliwiający wykrycie modyfikacji rekordów. To nie jest podpis cyfrowy ani zabezpieczenie przed administratorem mogącym przepisać cały plik.
- `multiagent_ai/orchestrator.py`: sekwencyjny przebieg pięciu ról i zapis odpowiedzi/relacji rodziców.
- `multiagent_ai/safety.py`: niezależny, regułowy fail-closed gate.

## 2. Dostawcy i konfiguracja

Adaptery:
- GPT: OpenAI Chat Completions;
- Gemini: Google `generateContent`;
- Claude: Anthropic Messages;
- Grok: xAI endpoint zgodny z Chat Completions;
- DeepSeek: DeepSeek Chat Completions.

Identyfikatory modeli są celowo konfigurowane przez użytkownika, a nie wpisane na stałe. Wymagane zmienne:
- `OPENAI_API_KEY`, `OPENAI_MODEL`;
- `GEMINI_API_KEY`, `GEMINI_MODEL`;
- `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`;
- `XAI_API_KEY`, `XAI_MODEL`;
- `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL`.

Dostępność modeli, nazwy identyfikatorów, limity i obsługa parametrów są zależne od konta i zmieniają się. W przypadku dostawcy niezgodnego z domyślną trasą należy rozszerzyć adapter po sprawdzeniu jego bieżącej dokumentacji. Nie ma fallbacku, który po cichu przełącza dostawcę lub model.

## 3. Uruchomienie

Pakiet nie wykonuje żadnego wywołania sieciowego przy imporcie ani przy budowie adaptera. Wywołania następują dopiero po jawnej metodzie `generate()` lub `MultiAgentWorkflow.run()`.

Przykład inicjalizacji:

```python
from multiagent_ai.providers import build_provider
from multiagent_ai.orchestrator import AgentSpec, MultiAgentWorkflow
from multiagent_ai.trace import HashChainedJSONLTrace

roles = [
    ("researcher", "gpt"),
    ("analyst", "gemini"),
    ("verifier", "claude"),
    ("critic", "grok"),
    ("coordinator", "deepseek"),
]
agents = [
    AgentSpec(role, role, build_provider(provider))
    for role, provider in roles
]
workflow = MultiAgentWorkflow(
    agents, HashChainedJSONLTrace("results/agent-trace.jsonl")
)
result = workflow.run(
    "Odpowiedz na pytanie na podstawie źródeł.",
    {"doc-001": "Treść dokumentu źródłowego."},
)
print(result["policy_decision"])
```

Ten przykład może wygenerować pięć płatnych wywołań API. Uruchamiaj go dopiero po skonfigurowaniu kluczy, limitów i budżetu.

## 4. Zachowanie bezpieczeństwa w v0.1

Ważne ograniczenie: `_conservative_diagnosis` zwraca zawsze `UNKNOWN`, ponieważ nie ma jeszcze zwalidowanego algorytmu diagnozy przyczyn. W efekcie supervisor wymusza `HOLD`, nawet jeśli Coordinator proponuje kontynuację. To zamierzony fail-closed scaffold, nie ukończona metoda badawcza.

Wynik LLM nie jest traktowany jako ground truth. Propozycja działania koordynatora jest tylko tekstem; polityka niezależnie rozstrzyga, czy jest dopuszczalna.

## 5. Ślady i prywatność

Trace zapisuje tekst odpowiedzi modeli, identyfikatory źródeł, metadane żądań i użycie tokenów. Dokumenty źródłowe są identyfikowane przez SHA-256 i długość, a nie kopiowane do grafu. Trzeba jednak pamiętać, że odpowiedzi mogą zawierać dane poufne. Nie zapisuj sekretów, danych osobowych ani pełnych kluczy API. Pliki wynikowe nie powinny być automatycznie commitowane do publicznego repozytorium.

Łańcuch hashy wykrywa zmianę rekordów względem kolejnych hashy, ale nie zapewnia niezaprzeczalności. Dla mocniejszego audytu potrzebny będzie zewnętrzny podpis, kontrola dostępu i magazyn append-only.

## 6. Testy i granice

Testy jednostkowe używają atrap providerów i nie łączą się z API. Pokrywają fabrykę adapterów, walidację grafu, łańcuch hashy, reguły fail-closed i orkiestrację.

Nie wykonano jeszcze:
- live API smoke tests;
- walidacji dokładnych identyfikatorów modeli;
- pomiarów kosztów, opóźnień i limitów;
- diagnozy provenance-aware;
- role rotation / Latin-square runner;
- benchmarku correlated failures;
- walidacji naukowej ani formalnego dowodu bezpieczeństwa.

## 7. Dokumentacja API

Implementację należy utrzymywać w zgodzie z dokumentacją dostawców:
- OpenAI: https://developers.openai.com/api/reference/
- Gemini: https://ai.google.dev/api/generate-content
- Anthropic: https://docs.anthropic.com/en/api/messages
- xAI: https://docs.x.ai/developers/rest-api-reference
- DeepSeek: https://api-docs.deepseek.com/api/create-chat-completion/
