# koersgids-data

Koerskalender en uitzendingen voor de Koersgids-app: wegkoersen 2027 en veldritten 2026-27.
Dit bestand is openbaar en bevat alleen de kalender. Niets persoonlijks.

De app haalt `koersgids.json` op via
`https://raw.githubusercontent.com/Wastelcompany/koersgids-data/main/koersgids.json`
en valt terug op de kopie die in de app zit.

## Opbouw van een koers

| veld | betekenis |
|---|---|
| `id` | vaste sleutel, naam plus startdatum (a-z, 0-9, -). Verander hem niet, de app vergelijkt er op. |
| `name`, `loc` | naam en plaats |
| `start`, `end` | JJJJ-MM-DD, `end` is de laatste dag |
| `disc` | `weg` of `veld` |
| `cat` | soort: `monument`, `klassieker`, `ronde`, `etappe`, `wk` (weg); `wb`, `sp`, `x2o`, `kamp`, `ov` (veld) |
| `label` | eigen soortnaam voor de kaart, bijvoorbeeld "HG Cross" |
| `gender` | `m`, `v` of `mv` |
| `starts` | optioneel: `[{"at": "2026-12-26T15:10", "label": "mannen"}]`, lokale tijd in Nederland. Hiermee plant de app de melding vlak voor de start. |
| `rest` | optioneel: rustdagen van een etappekoers, `["2027-07-05"]`. Op die dagen komt geen melding. |
| `timeText` | tekst bij de koers als er geen vaste tijd is |
| `where` | de uitzendingen, zie hieronder |
| `note` | toelichting |
| `unsure` | `true` als de datum niet bevestigd is |

## Uitzending (`where`)

| veld | betekenis |
|---|---|
| `svc` | `sporza`, `vtm`, `joyn`, `nos`, `hbo`, `ard`, `rtl`, `rtbf`, `ftv` |
| `st` | `vast` (in het programma van de zender of de kalender), `verwacht` (alleen zenderlijsten of zoals vorig jaar), `check` (nog niet bekend) |
| `src` | waar het vandaan komt |
| `chk` | datum waarop het is nagekeken |

De app meldt een wijziging als `st` verandert voor een zender die jij aan hebt staan, als een koers
erbij komt of verdwijnt, of als een datum of starttijd verandert.

## Bijwerken

1. Pas `koersgids.json` aan en houd de koersen op volgorde van `start`.
2. `python3 tools/format.py` zet de opmaak recht, `python3 tools/check.py` controleert het bestand.
3. Push naar `main`. De controle draait dan ook in GitHub Actions.

## Wielernieuws

`wielernieuws.xml` is de berichtenlijst voor het blok Wielernieuws in Katern: elke avond een bericht met
uitslagen en kort wielernieuws, door Claude samengevat met links naar de artikelen. De app haalt het op via
`https://raw.githubusercontent.com/Wastelcompany/koersgids-data/main/wielernieuws.xml`.

Wat al eens gedeeld is, komt niet opnieuw; het script weigert een herhaalde nieuwslink of uitslagkop.

Niet met de hand aanpassen: maak `bericht.json` (opbouw bovenin `tools/wielernieuws.py`) en draai
`python3 tools/wielernieuws.py add bericht.json`. Ook dit bestand is openbaar: niets persoonlijks.

