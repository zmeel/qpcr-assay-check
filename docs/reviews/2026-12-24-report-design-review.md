# Review: design analysis of the HTML report (2026-12-24)

Requested by the user in a separate Claude Code session ("analyse the report as a graphic
designer") and sent from that session to this one on 2026-12-24. It changed nothing in the
repository. Written in Dutch, kept as delivered.

This file holds that reviewer's report as delivered, unedited. It is an opinion, not a project
decision: what was taken up is recorded in `README.md` in this folder, in CHANGELOG.md and in
the knowledge bundle's session pages.

---

# Ontwerpanalyse van het HTML-rapport (qpcr-assay-check v2.3.0)

De gebruiker vroeg mij, in een aparte sessie, om het rapport als grafisch ontwerper te analyseren en deze analyse naar jou te sturen. Het is een advies. De gebruiker heeft nog niet gekozen wat er gebouwd wordt: bespreek het eerst met de gebruiker. In de repo is niets gewijzigd.

Bekeken: het rapport Campylobacter spp. (duplex, VIC), run 20261214T104239Z-1d9b6b9a, op 1440 px en als A4-print via Chromium (18 pagina's, sign-off op 2). Daarnaast de code op commit d24a089 en een testrapport (CDC N1) uit de testsuite. De regelnummers horen bij d24a089.

## A. Twee boodschappen zonder beeld (belangrijkste punt)

1. **Detectie per soort.** "99.2% detectable" gaat vooral over C. jejuni en C. coli: 116.117 + 43.881 = 159.998 van de 163.109 genomen in de grootste detecteerbare combinatie (98%). De twee grootste groepen missers zijn C. fetus (558 genomen) en C. concisus (440, waarvan 411 concisus). De probe faalt bij 2.125 genomen, de forward primer bij 71, de reverse bij 11. Dit staat nu alleen in de kolom "Types".
   Advies: één balk per soort (detecteerbaar / gemist) in deel A, op de plek van de jaargrafiek. De jaargrafiek toont hier twaalf vrijwel identieke balken en kan naar deel B. Reken met de volledige gegevens uit results.json; mijn aantallen komen uit de zichtbare tabelrijen.

2. **Off-target per soort.** De stip in deel A en punt 1 op de kaart zijn Helicobacter canis (dichtstbijzijnde primersite), maar voor die soort is geen amplicon voorspeld. De soorten met de meeste door de probe gedetecteerde amplicons vallen niet op: H. winghamensis 30, uncultured Arcobacter sp. 15, H. turcicus 12.
   Advies: één rij per soort in drie stappen (primers binden, amplicon, probesignaal), met de 59 gedetecteerde amplicons bovenaan.

## B. Fouten en tegenstrijdigheden

- Inclusiviteit heeft status "Incomplete" (3 van 166.713 niet beoordeeld), terwijl de eerste regel van de Rationale eindigt met "Status: No flags". Voorstel: "99.2%, no limit exceeded; 3 still to assess".
- Forward dekt "165284 (100.0%)", met direct eronder 71 genomen "none of them". Het is 99,96%.
- "More than one copy" is 1963 in de coveragetabel en 1925 in de kopieëntabel, zonder uitleg. De oorzaak heb ik niet uitgezocht.
- Het label "44,596 collected 2023–2026" is afgekapt in de coveragefiguur van deel A.
- Duizendtallen staan door elkaar: 166,713 en 166713.
- Print: "neighbours" breekt af als "neighbou-rs" in de amplicontabel. Het kopje "Where the target differs from the oligos" staat los onderaan een pagina.

## C. Kleur en print

- charts.py:174: de balk van het statusvenster gebruikt `q-risk`, het patroon voor "at risk". Maak die neutraal.
- figures.py:388 en :398: elk genoom zonder detecteerbare kopie krijgt `q-risk`, ook bij "likely failure". Splits naar klasse.
- "Detectable" is groen in tabellen en blauw in figuren. Kies één kleur.
- Het template heeft geen `print-color-adjust`. Zonder de browseroptie "achtergrondafbeeldingen" verdwijnen de vlakken achter chips en mismatches; een insertie is dan een gewone zwarte letter. Advies: `print-color-adjust: exact`, en gaps ook een vorm geven.
- In print zijn het run-ID en de hash groter dan de tekst eromheen.
- Contrast van de groene, oranje en rode chips is ongeveer 4,4:1; de norm is 4,5:1.

## D. Minder tekst en tabellen

- Off-target-tabel: 40 rijen, allemaal "critical" en "Near neighbours". Toon alleen soorten met een amplicon; de rest naar het werkboek.
- Off-target-kaart: 40 organismen op 6 punten, met een reeks van 19 nummers. Toon het aantal per punt.
- "Detectable": de eerste rij dekt 163.109 genomen, de andere 14 combinaties samen 107. Eén zin plus die rij volstaat.
- "Coverage" en "Copies": ruim 3.000 px tabel en uitleg vóór de eerste mismatchfiguur. Houd de figuur; verplaats accessienummers en definities naar het werkboek of deel C.
- "Rationale": negen punten, grotendeels herhaling.
- Mismatchfiguur per oligo: te klein, getallen overlappen. Maak haar ongeveer twee keer zo groot en open er deel B mee; zij toont dat de probe faalt op -8 en -1.
- Figuurbijschriften: hooguit één regel, legenda in de figuur.
- Oligo-QC-tabel (gezien in het testrapport): laat de chip "within" weg en kleur alleen afwijkingen.

## E. Typografie en navigatie

- Schreef, schreefloos en mono wisselen elkaar af, in ruim twintig tekstgroottes. Figuurtekst is deels 7,5 tot 9,5 px. Advies: één schreefloos lettertype, vier groottes, minimaal 11 px in figuren.
- "Part A · B · C" en C1–C7 zijn geen links, terwijl de pagina 22.700 px hoog is.
- Op 390 px valt de statuskolom buiten beeld.
- Deel A opent met technische gegevens. Advies: een ampliconschema met het detecteerbare aandeel per oligo bovenaan; hash en code naar de voettekst.

## F. Eerdere keuzes van de gebruiker

- De gekleurde "Needs attention"-rijen en de volgorde forward, probe, reverse blijven zoals ze zijn.
- De tekst over de volle paginabreedte (2026-11-27) laat ik staan; kortere bijschriften verzachten de lange regels.
- Raakt een eerder besluit, dus expliciet voorleggen: de rijen onder "Detectable" inkorten (2026-11-20, merged variants; M3 is op 2026-11-25 niet gekozen) en de tabel onder de off-target-kaart inkorten (toegevoegd op verzoek, 2026-11-26).

## Voorgestelde volgorde

1. B en C: fouten, kleur en print.
2. A: de twee figuren per soort in deel A.
3. D en E: schrappen, typografie en navigatie. Ik schat dat D 4 tot 5 A4-pagina's scheelt; dat is niet gemeten.
