# MKS – Maskinentreprenør Kurt Sandnes AS

Nettsiden til Kurt Sandnes AS: brøyting og vintervedlikehold i Tromsø siden 1997.

- `public/` er den ferdige siden som Vercel publiserer.
- `src/` er kilden: sidene i `src/pages/`, stil i `site.css`, skript i `site.js` og scroll-filmen i `film.js`. `build.py` bygger `public/` på nytt.
- Skjemaet på forsiden sendes med [Web3Forms](https://web3forms.com) rett til post@kurtsandnes.no. Ingen server, ingen DNS og ingen miljøvariabler.

## Skjemaet

1. Gå til web3forms.com, skriv inn post@kurtsandnes.no og trykk «Create Access Key». Nøkkelen kommer på e-post dit.
2. Lim nøkkelen inn i `WEB3FORMS_KEY` øverst i `src/build.py` og kjør `python3 src/build.py`.

Uten nøkkel, eller hvis sendingen feiler, får kunden en ferdig utfylt e-post og SMS til Kurt i stedet, så ingen forespørsler går tapt.
