# Metodyka v1.0

## Zakres
Katalog obejmuje publiczne repozytoria zawierające implementację gatewaya/proxy/routera dla modeli generatywnych. Samodzielne, istotnie rozwijane forki (np. OmniRoute i 9Router) traktujemy oddzielnie. Inne forki grupujemy pod upstreamem. Wyniki discovery automatycznego są kandydatami; dopiero dowód w kodzie kwalifikuje do rankingu.

## Oceny
Wspólna skala 0–10; niezweryfikowane pola = null. Średnia arytmetyczna tylko ze wspólnych kategorii z dostępnym wynikiem. Ranking wstępny wymaga co najmniej 6 kategorii; ocena semantyczna oraz statyczna mają osobne oznaczenia. Nie porównujemy ich jako równoważnych. 
1. Funkcjonalność i interoperacyjność: adekwatność API, dostawców, streamingu, routingu do typu projektu.
2. Architektura i kod: rozdzielenie odpowiedzialności, obsługa błędów, konfiguracja, struktura.
3. Testy i CI: dowody testów oraz automatyzacji; brak uruchomienia testów ujawniony.
4. Utrzymanie: aktualność ostatniego commita, tempo zmian, wydania, archiwizacja.
5. Governance: aktywne osoby z obserwowanymi merge/review; boty wykluczone. Liczba jest dolnym ograniczeniem z próbki, nie lista uprawnionych maintainerów.
6. Dokumentacja i wdrożenie: instrukcje, Docker, przykłady, licencja.
7. Bezpieczeństwo: dowody kontroli dostępu, walidacji, ochrony sekretów; nie jest to potwierdzenie braku podatności.
8. Adopcja: gwiazdki/forki w skali logarytmicznej; nie jest to jakość kodu.
9. Opinie niezależne: tylko zweryfikowane zewnętrzne źródła, null gdy brak lub za mało danych.

Oceny statyczne kategorii 1–3, 6–7 mają charakter heurystyczny; sygnały i ścieżki są jawne. Semantyczna ocena GitHub Models jest dodatkowa i wymaga cytowania rzeczywistych ścieżek z wycinków kodu; nie nadpisuje statystycznych danych. Kategoria opinii jest niepunktowana bez wystarczających dowodów. Kategorie dodatkowe są wyłącznie opisowe. 
Metryki PR: ostatnie 365 dni według daty utworzenia, merged/(merged+closed unmerged), otwarte osobno; liczenie przez GitHub Search. Czas obsługi i maintainerzy: próbka ostatnich 50 zamkniętych PR; bez botów; review i merge to obserwowane role. Data utworzenia repo != pierwszy commit; pierwszy commit oznacza najstarszy commit osiągalny z domyślnej gałęzi w pobranej historii. 
Kod pobierany bez submodułów, bez wykonywania buildów, testów lub skryptów upstream; analiza wszystkich dostępnych plików tekstowych źródłowych do 512 KiB z pominięciem zależności vendored, generowanych artefaktów i binariów. Semantyczny model otrzymuje ograniczoną próbkę, której pokrycie jest raportowane. 
