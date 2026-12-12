# G42 — Prompt & Circumstance

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- amma odeibea kwaasi-eide

## Innhold

- [Kjøre prosjektet lokalt](#kjøre-prosjektet-lokalt): krav, installasjon, oppstart, demo og stopp
- [Ekte modus](#ekte-modus-valgfritt-med-egen-api-nøkkel): egen API-nøkkel, kostnader, sperrer og personvern
- [Tester, lint og bygg](#tester-lint-og-bygg)
- [Feilsøking](#feilsøking)
- [Kjente begrensninger](#kjente-begrensninger)
- [Mer dokumentasjon](#mer-dokumentasjon)

## Kjøre prosjektet lokalt

AI Study Buddy består av en backend (FastAPI, i `backend/`) og en frontend (Next.js, i `frontend/`). I demomodus (standard) viser appen et ferdig eksempel basert på den medfølgende eksempelforelesningen, med Sammendrag, Nøkkelbegreper, Flashkort, Quiz og lenker til sidene i eksempel-PDF-en. I ekte modus kan du laste opp din egen PDF- eller TXT-fil og få resultater laget av KI (se «Ekte modus» under). Ingen API-nøkkel er nødvendig for å kjøre demomodusen eller testene.

**For sensor:** den enkleste veien er demomodus. Den krever ingen API-nøkkel, ingen konto hos Anthropic, ingen kjøp av kreditter og ingen `backend/.env`. Følg stegene under i rekkefølge: Krav → Hente koden → Backend → Frontend → Prøve demoen. Appen kjører bare lokalt på din egen maskin; den er ikke publisert på nettet.

### Demoresultater

Demoresultatene (`samples/demo-ai-output.json`) er ekte KI-utdata, tatt opp én gang 2026-12-08 (UTC) fra en godkjent kjøring gjennom AI Study Buddys egen pipeline med modellen `claude-haiku-5-5` (detaljnivå Standard, utdataspråk norsk bokmål), og deretter gjennomgått manuelt av prosjektutvikleren. Innholdet er ikke redigert for hånd.

Eksempeldokumentet er utviklet av studenten med KI-assistanse fra ChatGPT og Claude Code, og inneholder en KI-generert illustrasjon. Se [`samples/PROVENANCE.md`](samples/PROVENANCE.md) for nærmere dokumentasjon.

I demomodus viser appen disse lagrede resultatene; demomodusen er laget for å kjøre uten API-nøkkel og uten KI-kall.

Se `samples/PROVENANCE.md` for opprinnelse, gjennomgang og kildehenvisninger.

### Krav

- [uv](https://docs.astral.sh/uv/) 0.8.15
- Python 3.13 (prosjektet bruker 3.13.7, se `backend/.python-version`; `uv` kan installere den)
- Node.js 22 (prosjektet bruker 22.19.0) med npm
- Git, og to terminalvinduer (ett for backend og ett for frontend)

### Hente koden

```bash
git clone https://github.com/IBE160-2026/G42-eide.git
cd G42-eide
```

### Backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Backend kjører da på `http://127.0.0.1:8000`. Eksempel på miljøvariabler finnes i `backend/.env.example` (se «Ekte modus» under). Ikke legg inn ekte nøkler i filer som committes.

Uten `backend/.env` starter backend i demomodus. Åpne `http://127.0.0.1:8000/api/status` i nettleseren for å sjekke: svaret skal inneholde `"mode":"demo"`. Kommandoen binder backend bare til din egen maskin (`127.0.0.1`).

### Frontend

Åpne en ny terminal:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Frontend kjører da på `http://localhost:3000`. På Windows (PowerShell) kan du bruke `Copy-Item .env.example .env.local` i stedet for `cp`.

`npm run dev` kjører bare på `localhost`. Bruk ikke `npm start` for å kjøre appen: den kommandoen lytter på alle nettverksgrensesnitt.

### Prøve demoen

1. Start backend og frontend som beskrevet over.
2. Åpne `http://localhost:3000`.
3. Trykk **Vis eksempel**. Resultatene vises i fanene Sammendrag, Nøkkelbegreper, Flashkort og Quiz.
4. Lenkene «PDF-side N» åpner eksempel-PDF-en på riktig side i en ny fane.
5. **Tilbake til start** tar deg tilbake til startskjermen.

Når avhengighetene er installert (`uv sync` og `npm install`), trenger demoen ingen internettforbindelse: frontend kjører på `localhost:3000` og backend, med eksempel-PDF-en, på `127.0.0.1:8000`.

Eksempelforelesningen ligger i `samples/innkjop-og-lager.pdf` (norsk bokmål, om innkjøp og lagerstyring); den kan også åpnes direkte på `http://127.0.0.1:8000/api/demo/sample.pdf` mens backend kjører i demomodus.

### Stoppe appen

Trykk Ctrl+C i hvert av de to terminalvinduene. Appen lagrer ingenting, så det er ikke noe å rydde opp etterpå.

### Ekte modus (valgfritt, med egen API-nøkkel)

I ekte modus laster du opp din egen PDF- eller TXT-fil (høyst 10 MB, 80 sider og 200 000 tegn) og får studiemateriell laget av KI-tjenesten til Anthropic (modellen Claude Haiku 5.5). Det krever en egen API-nøkkel fra Anthropic Console, og hver generering koster penger.

1. Kopier eksempelfilen fra rotmappen: `cp backend/.env.example backend/.env` (PowerShell: `Copy-Item backend/.env.example backend/.env`). `backend/.env` ignoreres av Git og skal aldri committes.
2. Sett `AI_MODE=real` og `ANTHROPIC_API_KEY=<din nøkkel>` i `backend/.env`. Uten nøkkel starter ikke backend i ekte modus.
3. Start backend som over, uten `--reload`, og frontend med `npm run dev`. Siden viser at dokumentet sendes til en ekstern KI-tjeneste.
4. Sett `AI_MODE=demo` og start backend på nytt for å gå tilbake til demomodus.

**Om nøkkelen.** Lag nøkkelen i et eget arbeidsområde (workspace) i Anthropic Console, slik at den gjelder bare det arbeidsområdet. Appen sender ikke headeren `anthropic-workspace-id`, så en nøkkel som gjelder hele organisasjonen, blir avvist av API-et. Sett også en forbruksgrense for arbeidsområdet og slå av automatisk påfylling før du gjør det første kallet (se «Kostnadskontroll»).

**Terminalvariabler går foran `backend/.env`.** Er `AI_MODE`, `AI_CALL_CAP` eller `ANTHROPIC_API_KEY` satt i terminalen, brukes den verdien i stedet for verdien i `backend/.env`. Sjekk `http://127.0.0.1:8000/api/status` etter oppstart: `"mode"` viser hvilken modus backend faktisk kjører i.

**Kostnadskontroll.** Appen har sperrer som begrenser forbruket, men de er **ikke en budsjettgaranti**: høyst 20 betalte kall per backend-kjøring (`AI_CALL_CAP`; telleren nullstilles når backend startes på nytt), høyst 60 000 input-tokens per kall (dokument og instruksjoner, telles gratis før kallet), høyst 16 000 output-tokens per kall, ingen automatiske nye forsøk, og en tidsgrense på 90 sekunder per nettverksoperasjon (ikke for hele kallet). Et kall som feiler eller blir avbrutt, kan likevel bli fakturert. Bruk derfor også Anthropic Consoles egen forbruksgrense og forhåndsbetalte kreditter med automatisk påfylling slått av; det er bare de som begrenser forbruket på tvers av omstarter.

**Nye forsøk kan koste.** Hvert nytt trykk på **Generer** etter en feil kan gi et nytt betalt kall, og et gjentatt kall koster like mye som det første. Mistet svar betyr ikke at kallet var gratis. Appen hindrer heller ikke at nettleseren i sjeldne tilfeller sender en forespørsel på nytt av seg selv. Ikke start backend med `--reload` i ekte modus, og hvis backend krasjer eller kontakten blir brutt, sjekk forbruket i Anthropic Console før du prøver igjen.

**Personvern.** Dokumentet ditt og resultatene sendes til Anthropic. Appen lagrer ikke opplastede filer eller resultater: filen holdes i minnet bare mens forespørselen behandles, og backend-loggen inneholder bare tekniske opplysninger (som trinn, feilkode, statuskode, varighet og antall tokens), ikke innholdet. Etter Anthropics standardregler for API-et slettes inndata og utdata innen 30 dager og brukes ikke til å trene modeller, **med unntak**: blant annet lengre lagring når det trengs for å håndheve bruksreglene (Usage Policy; inntil 2 år), når loven krever det, eller når annet er avtalt, og trening hvis du gir tilbakemelding eller selv tillater det. Se [lagring](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) og [modelltrening](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training) (sjekket 12. desember 2026). Ikke last opp dokumenter du ikke har lov til å dele.

**Ventetid.** En generering tar vanligvis under to minutter. Henger den, last inn siden på nytt (resultatene lagres ikke). Et kall som allerede er sendt, kan likevel bli fullført og fakturert, og backend tar ikke imot en ny generering før det er ferdig.

### Tester, lint og bygg

```bash
cd backend
uv run pytest
```

```bash
cd frontend
npm test
npm run lint
npm run build
```

Testene, lint og bygget trenger ingen API-nøkkel og gjør ingen KI-kall. Backend har ingen egen lint-kommando. `npm run build` lager en produksjonsversjon av frontend i `frontend/.next`; for å prøve appen bruker du fortsatt `npm run dev`.

GitHub Actions kjører begge testsettene på hver Pull Request (`.github/workflows/ci.yml`), med samme versjoner av uv, Python og Node som over, og uten hemmeligheter eller API-nøkkel.

## Feilsøking

- **«Får ikke kontakt med appens server» eller «Mistet kontakten med serveren»:** backend kjører ikke, eller kjører på feil adresse. Start backend med kommandoen over (port 8000), og trykk «Prøv igjen» eller last inn siden på nytt.
- **Port 3000 eller 8000 er opptatt:** stopp programmet som bruker porten, og start på nytt. Bytt ikke port: backend godtar bare forespørsler fra `http://localhost:3000`, og frontend kaller `http://127.0.0.1:8000`. Sier `npm run dev` at den bruker en annen port enn 3000, er port 3000 opptatt.
- **«Får ikke kontakt med appens server» selv om backend kjører:** åpne appen på `http://localhost:3000`, ikke på `http://127.0.0.1:3000` eller en annen port.
- **`uv` eller Node finnes ikke, eller har feil versjon:** installer versjonene under «Krav». `uv sync` installerer Python 3.13.7 selv om den mangler.
- **Backend starter ikke og skriver «Backend starter ikke: …»:** meldingen sier hva som er galt. AI_MODE=real uten nøkkel, en `AI_MODE` som ikke er `demo` eller `real`, eller en ugyldig innstilling i miljøet eller `backend/.env`. Rett verdien, eller bruk `AI_MODE=demo`.
- **`/api/status` viser `demo` selv om `backend/.env` sier `real`:** sjekk at filen heter nøyaktig `backend/.env` og er lagret, at `AI_MODE` ikke er satt i terminalen (terminalvariabler går foran), og start backend på nytt.
- **«KI-tjenesten svarte ikke» i ekte modus:** nøkkelen kan være feil, slettet eller gjelde hele organisasjonen i stedet for ett arbeidsområde (se «Om nøkkelen»), eller KI-tjenesten kan være utilgjengelig. En nøkkel som blir avvist, stoppes vanligvis allerede ved den gratis tokentellingen, før et betalt kall. Kommer feilen under selve genereringen, etter tellingen, kan kallet likevel være fakturert: sjekk forbruket i Anthropic Console før du prøver igjen.
- **«KI-kreditten er brukt opp»:** kreditten eller forbruksgrensen i Anthropic Console er nådd. Demoen virker fortsatt.
- **«Grensen for KI-kall er nådd»:** sperren `AI_CALL_CAP` for denne backend-kjøringen er nådd. Sjekk forbruket i Anthropic Console før du starter backend på nytt: en omstart nullstiller telleren, så sperren begrenser ikke forbruket på tvers av omstarter. Start deretter backend på nytt, og last inn siden på nytt.

## Kjente begrensninger

- PDF-filer må begynne med «%PDF-». Filer med ekstra bytes foran denne signaturen avvises som ikke-støttet filtype.
- Ingen tekstgjenkjenning (OCR): sider uten tekstlag, for eksempel skannede sider, hoppes over, og et dokument helt uten tekst avvises.
- Tabeller og figurer kan bli lest dårlig eller ikke i det hele tatt.
- Resultatene lagres ikke. De forsvinner når du lukker eller laster inn siden på nytt.
- Sidehenvisningene kontrolleres bare mot sidene som finnes og har tekst i dokumentet. Appen sjekker ikke at innholdet på siden faktisk støtter teksten; kvaliteten er vurdert manuelt (se [`docs/testing/citation-quality.md`](docs/testing/citation-quality.md)).
- Én fil om gangen, og backend tar imot bare én generering om gangen.
- Quizen er bare til visning: spørsmål med **Vis svar**, uten utfylling, poeng eller lagret fremgang.

Flere kjente funn og begrensninger fra testingen er beskrevet i [`docs/IMPLEMENTATION-NOTES.md`](docs/IMPLEMENTATION-NOTES.md#known-limitations-and-unresolved-findings).

## Mer dokumentasjon

- [`docs/IMPLEMENTATION-NOTES.md`](docs/IMPLEMENTATION-NOTES.md): hvordan løsningen er bygget, og hvorfor (på engelsk)
- [`docs/EVIDENCE-INDEX.md`](docs/EVIDENCE-INDEX.md): oversikt over dokumentasjonen av utviklingsprosessen, KI-bruken og testingen (på engelsk)
- [Arkitektur (architecture spine)](_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md) og [arkitekturen forklart (REVIEWER-EXPLAINER)](_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/REVIEWER-EXPLAINER.md)
- [`docs/testing/`](docs/testing/): testnotater, sidehenvisningskvalitet og kostnadslogg
- [`samples/PROVENANCE.md`](samples/PROVENANCE.md): opprinnelsen til eksempeldokumentet og demoresultatene
