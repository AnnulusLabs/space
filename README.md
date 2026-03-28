# space

Every real space data source. From LEO to the edge of our knowledge. One repo.

Catalogs and harvests from NASA, ESA, JAXA, ISRO, JPL, SDSS, LIGO, CDS, NOAA, and 22+ publicly accessible space databases. Exoplanets, near-Earth objects, gravitational waves, stellar catalogs, space weather, rover photos, and satellite data — all searchable from one interface.

## Install

```bash
pip install -e .
```

## Usage

```bash
# List all 22+ data sources
python -m space sources
python -m space sources --agency NASA
python -m space sources --access free

# Harvest near-Earth objects from NASA
python -m space harvest --api-key YOUR_KEY

# Search the database
python -m space search "exoplanet"

# Statistics
python -m space stats
```

## Data Sources (22+ built-in)

NASA (9): Open Data Portal, APOD, Exoplanet Archive, JPL Horizons, Small-Body DB, NEO tracker, DONKI space weather, Mars Rover Photos, TechTransfer patents. ESA (3): Gaia (1.8B stars), Hubble, JWST. Surveys: SDSS, SIMBAD (15M objects), VizieR (22K catalogs). Space Weather: NOAA SWPC, GOES satellite. Other: JAXA DARTS, ISRO MOSDAC, ESO ground telescopes, LIGO gravitational waves, Zooniverse citizen science.

## Why

Everything we know about space is scattered across dozens of agencies and archives. Nobody put it in one place. Now someone did.

## License

MIT
