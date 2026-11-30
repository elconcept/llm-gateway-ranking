# LLM Gateway Ranking
Publiczny katalog i audyt kodu gatewayów LLM, CLI proxy, Web-to-API oraz routerów modeli.
Strona: https://elconcept.github.io/llm-gateway-ranking/

## Pipeline
- catalog/seeds.json: ręcznie wskazane projekty i kandydaci z Exa/Tavily.
- scripts/discover.py: discovery w GitHub API, identyfikacja upstreamów, deduplikacja, plan macierzy.
- scripts/audit.py: osobny runner dla repozytorium, analiza statyczna kodu przypiętego do SHA, metryki GitHub, opcjonalna analiza semantyczna przez GitHub Models (free tier).
- scripts/publish.py: agregacja i walidacja wyników, statyczna strona, osobne raporty.
- .github/workflows/catalog.yml: harmonogram, macierz, publikacja Pages.
- data/catalog.json: snapshot wyników zapisany przez Actions.

Nie uruchamiamy kodu badanych repozytoriów ani nie publikujemy ich kopii. Nie wykorzystujemy cudzych kont, cookies ani mechanizmów obchodzenia limitów. Oceny statyczne to heurystyki, nie testy funkcjonalne ani audyt bezpieczeństwa. Analiza semantyczna ma osobny status; brak wyniku nie jest równoważny ocenie zero. Funkcjonalność specyficzna dla typu projektu jest opisywana oddzielnie. Szczegóły: [metodyka](METHODOLOGY.md).

Opcjonalne sekrety: TAVILY_API_KEY (opinie); opcjonalna zmienna repozytorium AUDIT_MODEL (domyślnie openai/gpt-4.1-mini w GitHub Models). GitHub Models używa tokenu workflow z models: read, zgodnie z dostępnymi limitami bezpłatnymi. Brak uprawnień, limit lub brak źródeł zostają jawnie odnotowane. Nie ma płatnego fallbacku. 
