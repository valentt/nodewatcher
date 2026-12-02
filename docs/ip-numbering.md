# IP numbering: the Balkans are the centre of the world

Every country network ("project") gets its own IPv4 block from the private range
10.0.0.0/8. These addresses are never routed on the public internet, so they can
not clash with anyone's public addresses.

## The rule

We decided that the Balkans are the centre of the world. It is a joke, but it
also gave us a rule we could remember.

The numbering is arbitrary. We had to start somewhere, we have no other
preference, so this is it. The second number of the address is taken from the
international phone code of the country:

1. **Former Yugoslavia (+38x) gets the single digits.** In Yugoslavia the phone
   code was +38. After it broke up, every country kept it and added one digit:
   Serbia +381, Montenegro +382, Kosovo +383, Croatia +385, Slovenia +386,
   Bosnia and Herzegovina +387, North Macedonia +389. That last digit is the
   address: Croatia is 10.5, Slovenia 10.6, Serbia 10.1.
2. **Countries with a two-digit phone code use that code.** Germany +49 is
   10.49, Austria +43 is 10.43.
3. **The rest gets a number that is still free.** The USA and Canada share +1,
   but 10.1 already belongs to Serbia (see rule 1: the Balkans come first), so
   they got 10.100 and 10.101. Uganda (+256) does not fit in one number (the
   maximum is 255), so it got 10.25.

## Current countries

| Country | Phone code | IPv4 pool |
|---------|-----------|-----------|
| Serbia | +381 | 10.1.0.0/16 |
| Montenegro | +382 | 10.2.0.0/16 |
| Kosovo | +383 | 10.3.0.0/16 |
| Croatia | +385 | 10.5.0.0/16 |
| Slovenia | +386 | 10.6.0.0/16 |
| Bosnia and Herzegovina | +387 | 10.7.0.0/16 |
| North Macedonia | +389 | 10.9.0.0/16 |
| Uganda | +256 | 10.25.0.0/16 |
| Netherlands | +31 | 10.31.0.0/16 |
| Belgium | +32 | 10.32.0.0/16 |
| Hungary | +36 | 10.36.0.0/16 |
| Austria | +43 | 10.43.0.0/16 |
| United Kingdom | +44 | 10.44.0.0/16 |
| Germany | +49 | 10.49.0.0/16 |
| Mexico | +52 | 10.52.0.0/16 |
| United States | +1 | 10.100.0.0/16 |
| Canada | +1 | 10.101.0.0/16 |

Reserved: 10.0.0.0/16 is not used (Comcast/Xfinity home routers in the USA use
10.0.0.x), 10.255.0.0/16 is kept for infrastructure (VPN servers, backbone).
10.73.0.0/16 is the old demo pool, still attached to Croatia for existing nodes.

## Size

Each country has a /16, that is 65,536 addresses. A node gets a /27 by default
(32 addresses: 30 devices, the router and 29 clients), which gives about
2,000 nodes per country. With /26 per node (64 addresses, 62 devices) it is
about 1,000 nodes.

## Adding a country

Add a line to `COUNTRIES` in
`nodewatcher/modules/administration/projects/management/commands/nw_countries.py`
following the rule above, then run:

    docker compose exec web python manage.py nw_countries

The command can be run again at any time: it only adds what is missing.
