# Fredagsbarens event-system

Her kan du oprette events og se, hvor mange pladser der er tilbage.
Skriv dit navn i sidebaren, vælg et event og tryk på Tilmeld eller Afmeld.
Brug samme stavemåde, når du melder dig fra. Navne skelner mellem store og små bogstaver.

## Start med Docker

Start Docker Desktop og kør denne kommando i projektets rod.

```sh
docker compose up --build
```

- Åbn [fredagsbaren](http://localhost:8501) i browseren.
- Hent [alle events](http://localhost:5055/events) med GET i Postman. API'et bruger port 5055.

Stop med Ctrl+C og kør `docker compose down` for at fjerne containerne.

## Start lokalt med uv

Stop først Docker-versionen, så portene er ledige. Åbn to terminaler i projektets rod.
Kør `uv run api.py` i den første og `uv run streamlit run app.py` i den anden.
Adresserne i browseren og Postman er de samme som ovenfor.

## Prøv det

1. Vælg Quizaften. Anna og Bo er med, og der er én plads tilbage.
2. Skriv dit navn og tilmeld dig. Antallet stiger til tre, og tilmeldingsknappen bliver deaktiveret.
3. Meld dig fra. Nu er der én ledig plads igen.

## Sådan virker det

Flask gemmer events i en liste i api.py. Når API'et genstarter, forsvinder ændringerne.
API'et behandler ét kald ad gangen og tjekker både navnet og antallet af ledige pladser.

Streamlit i app.py bruger httpx til at kalde API'et. Lokalt bruger den 127.0.0.1 på port 5055.
I Docker sætter Compose miljøvariablen API_URL til http://api:5055, hvor api er navnet på Flask-servicen.

Importér swagger.json i Postman eller Swagger Editor for at se alle seks endpoints med statuskoder.
