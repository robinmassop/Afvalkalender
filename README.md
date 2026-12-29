# Afvalkalender

Een persoonlijk project: deze agenda is gemaakt voor één specifiek adres en dus niet bruikbaar als algemene afvalkalender.

Elke zondag haalt een script de ophaaldagen op bij ROVA, voor dit jaar en (zodra beschikbaar) het volgende jaar. Het resultaat staat in `afval.ics`, waarop je je met een agenda-app kunt abonneren. De avond voor elke ophaaldag om 19:00 volgt een melding.

## Zelf gebruiken

Woon je ook in het gebied van ROVA? Kopieer dan `afval.py` en `.github/workflows/afval.yml` naar je eigen openbare repository en voeg deze secrets toe onder *Settings > Secrets and variables > Actions*:

- `POSTCODE`
- `HUISNUMMER`
- `TOEVOEGING` (alleen als je die hebt)

Start daarna de workflow *Afvalkalender bijwerken* één keer handmatig.

Dit is geen officieel project van ROVA.
