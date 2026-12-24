# Review: second design analysis of the HTML report (2026-12-24)

Requested by the user in a separate Claude Code session and sent from that session to this one
on 2026-12-24, after steps A, B and C of the first design review were built (commit 7bc71d4). It
changed nothing in the repository. Written in Dutch, kept as delivered.

This file holds that reviewer's report as delivered, unedited. It is an opinion, not a project
decision: what was taken up is recorded in `README.md` in this folder, in CHANGELOG.md and in
the knowledge bundle's session pages.

---

# Tweede ontwerpbeoordeling van het HTML-rapport (na stap A, B en C)

De gebruiker heeft mij gevraagd deze beoordeling naar jou te sturen. Het is een advies: de gebruiker heeft nog niet gekozen wat er gebouwd wordt, dus bespreek het eerst met de gebruiker. Ik heb niets in de repo gewijzigd.

Bekeken: Campylobacter spp. (duplex, VIC), run 20261224T120029Z-1d9b6b9a, commit 7bc71d4, op 1440 px en als A4-print via Chromium. Vergeleken met run 20261214T104239Z. De telefoonweergave is niet meegenomen.

## Goed opgelost
- Detectie per soort: in één oogopslag is te zien dat C. fetus (566 van 566 likely failure) en C. concisus (432 van 436) worden gemist.
- Off-target per soort: H. winghamensis (30), uncultured Arcobacter sp. (15) en H. turcicus (12) staan bovenaan. De aantallen tellen op tot 59 en 77.
- Afgekapt label, "100.0%", duizendtallen en de uitleg bij 1,963 en 1,925 kopieën zijn hersteld.
- Print: kleurvlakken blijven staan, "neighbours" breekt niet meer af.
- Niet te beoordelen: de tegenstrijdigheid rond "Incomplete" komt in deze run niet voor.

## Nog verbeteren, op volgorde
1. **De status spreekt de figuur tegen.** Target detection krijgt "No flags" (99.2%), terwijl C. fetus volledig wordt gemist. Het staat ook niet onder "Findings that need a decision". Advies: zet het daar als aandachtspunt bij, zonder de limiet te wijzigen. Of een gemiste soort ook de status moet beïnvloeden, is een inhoudelijke keuze van de gebruiker.
2. **De sign-off is van 2 naar 3 A4-pagina's gegroeid** (op de testfixture bleef het 2). "Findings" en "Reviewer's decision" staan op een grotendeels lege derde pagina. Oorzaken: de smalle kolommen Scope en Result in print, waardoor de rijen Target detection en Coverage erg hoog worden, plus de extra figuren. Advies: maak die kolommen breder en kort de tekst in.
3. **Dubbele informatie in deel A.** De twee "Needs attention"-rijen tonen vooral C. fetus en C. concisus, die nu ook in de soortfiguur staan. Ze kunnen naar deel B. Dit raakt een eerdere keuze van de gebruiker (rijen houden zoals ze zijn), dus expliciet voorleggen.
4. **Verkeerd voorbeeld bij Near neighbours.** De statuskolom noemt AF497811.1 (Helicobacter sp. J2103), een soort met 1 amplicon. Noem H. winghamensis, zoals de bevinding eronder al doet.
5. **De twee figuren in deel A missen een titel.** Zet er een korte kop boven, bijvoorbeeld "Target detection per species", en houd het onderschrift op één regel. "C. sp." is onduidelijk; schrijf bijvoorbeeld "species not named".
6. **Lettertypen lopen door elkaar.** De inleidende zin onder "What was checked" en de lijst met bevindingen staan in een schreefletter, de rest van deel A niet.

## Nog niet opgepakt: schrappen (D uit de eerste beoordeling)
Het rapport telt ongeveer 10.900 woorden (was 11.050) en 19 A4-pagina's (was 18). De meeste winst zit in:
- de tabel "Off-target sites per species" (40 rijen);
- de lijst "Detectable" (15 combinaties);
- de uitleg bij "Coverage" en "Copies".

De eerste twee raken eerdere besluiten (zie F in de eerste beoordeling).

Mijn voorgestelde volgorde: eerst 1 en 2, daarna schrappen.
