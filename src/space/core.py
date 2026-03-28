"""
space core — every real space data source globally in one repo.

From LEO to the edge of our knowledge. Aggregates NASA, ESA, JAXA,
ISRO, JPL, SDSS, and every publicly accessible space dataset into
a single searchable catalog with harvesting tools.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class DataSource:
    name: str
    url: str
    agency: str
    data_type: str  # api, dataset, archive, catalog
    coverage: str
    format: str
    access: str  # free, api-key, restricted
    notes: str = ""


SOURCES: list[DataSource] = [
    # NASA
    DataSource("NASA Open Data Portal", "https://data.nasa.gov/",
               "NASA", "catalog", "All NASA open datasets", "json/csv", "free",
               "400+ datasets. REST API available."),
    DataSource("NASA APOD API", "https://api.nasa.gov/planetary/apod",
               "NASA", "api", "Astronomy Picture of the Day + metadata", "json", "api-key",
               "Free key from api.nasa.gov. Daily image + explanation."),
    DataSource("NASA Exoplanet Archive", "https://exoplanetarchive.ipac.caltech.edu/",
               "NASA/IPAC", "api", "All confirmed exoplanets + candidate list", "csv/json", "free",
               "TAP service. 5,600+ confirmed planets."),
    DataSource("JPL Horizons", "https://ssd.jpl.nasa.gov/horizons/",
               "NASA/JPL", "api", "Ephemerides for solar system bodies", "text/json", "free",
               "Position, velocity, orbital elements for any body at any time."),
    DataSource("JPL Small-Body Database", "https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html",
               "NASA/JPL", "api", "Asteroids and comets orbital data", "json", "free"),
    DataSource("NASA NEO API", "https://api.nasa.gov/neo/rest/v1/",
               "NASA", "api", "Near-Earth Objects tracking", "json", "api-key"),
    DataSource("NASA DONKI", "https://api.nasa.gov/DONKI/",
               "NASA", "api", "Space weather events (CME, flares, storms)", "json", "api-key"),
    DataSource("NASA Mars Rover Photos", "https://api.nasa.gov/mars-photos/api/v1/rovers/",
               "NASA", "api", "All photos from Curiosity, Opportunity, Spirit, Perseverance", "json", "api-key"),
    DataSource("NASA TechTransfer", "https://api.nasa.gov/techtransfer/",
               "NASA", "api", "NASA patents and technology spinoffs", "json", "api-key"),
    # ESA
    DataSource("ESA Gaia Archive", "https://gea.esac.esa.int/archive/",
               "ESA", "archive", "1.8 billion star positions and motions (Gaia DR3)", "fits/csv", "free",
               "ADQL query interface. Largest stellar catalog ever made."),
    DataSource("ESA Hubble Archive", "https://hla.stsci.edu/",
               "ESA/STScI", "archive", "All Hubble Space Telescope observations", "fits", "free"),
    DataSource("ESA JWST Archive", "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html",
               "ESA/STScI", "archive", "James Webb Space Telescope data", "fits", "free",
               "MAST portal. All JWST observations after proprietary period."),
    # Surveys
    DataSource("SDSS SkyServer", "https://skyserver.sdss.org/",
               "SDSS", "api", "Sloan Digital Sky Survey — spectra + images for millions of objects", "fits/csv", "free",
               "SQL query interface. DR18 is latest."),
    DataSource("SIMBAD", "https://simbad.cds.unistra.fr/simbad/",
               "CDS", "api", "Astronomical object database — 15M+ objects", "json/votable", "free",
               "TAP service. Cross-match any object."),
    DataSource("VizieR Catalog Service", "https://vizier.cds.unistra.fr/",
               "CDS", "api", "22,000+ astronomical catalogs", "votable/csv", "free"),
    # Space Weather
    DataSource("NOAA Space Weather", "https://www.swpc.noaa.gov/",
               "NOAA", "api", "Solar wind, geomagnetic storms, aurora forecast", "json/txt", "free"),
    DataSource("NOAA GOES Satellite Data", "https://www.ngdc.noaa.gov/stp/satellite/goes/",
               "NOAA", "dataset", "Real-time solar X-ray flux, particle data", "netcdf/csv", "free"),
    # Other agencies
    DataSource("JAXA DARTS", "https://darts.isas.jaxa.jp/",
               "JAXA", "archive", "Japanese space mission data archive", "fits/csv", "free"),
    DataSource("ISRO MOSDAC", "https://mosdac.gov.in/",
               "ISRO", "archive", "Indian satellite meteorological data", "hdf/netcdf", "free"),
    DataSource("ESO Science Archive", "https://archive.eso.org/",
               "ESO", "archive", "European Southern Observatory ground telescope data", "fits", "free"),
    # Gravitational Waves
    DataSource("LIGO Open Science", "https://www.gw-openscience.org/",
               "LIGO/Virgo", "dataset", "Gravitational wave strain data + event catalogs", "hdf5/json", "free",
               "All detected gravitational wave events."),
    # Citizen Science
    DataSource("Zooniverse Space", "https://www.zooniverse.org/projects?discipline=astronomy",
               "Zooniverse", "catalog", "Citizen science astronomy projects + classified data", "mixed", "free"),
]


class Space:
    """Space data catalog and harvester."""

    def __init__(self, db_path: str = "space.db"):
        self.db_path = db_path
        self.sources = list(SOURCES)
        self._init_db()

    def _init_db(self):
        conn = self._conn()
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS objects (
                id TEXT PRIMARY KEY,
                name TEXT, object_type TEXT, ra REAL, dec REAL,
                distance TEXT, magnitude REAL, description TEXT,
                source TEXT, raw_data TEXT, indexed_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                name TEXT PRIMARY KEY,
                url TEXT, agency TEXT, data_type TEXT, coverage TEXT,
                format TEXT, access TEXT, notes TEXT,
                last_harvested TEXT, record_count INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        for s in self.sources:
            conn.execute("""
                INSERT OR IGNORE INTO sources
                (name, url, agency, data_type, coverage, format, access, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (s.name, s.url, s.agency, s.data_type, s.coverage,
                 s.format, s.access, s.notes))
        conn.commit()
        conn.close()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def list_sources(self, agency: str = "", access: str = "") -> list[dict]:
        conn = self._conn()
        q = "SELECT * FROM sources WHERE 1=1"
        params: list = []
        if agency:
            q += " AND agency LIKE ?"
            params.append(f"%{agency}%")
        if access:
            q += " AND access = ?"
            params.append(access)
        q += " ORDER BY agency, name"
        rows = conn.execute(q, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def search(self, query: str, limit: int = 50) -> list[dict]:
        conn = self._conn()
        rows = conn.execute(
            """SELECT * FROM objects
               WHERE name LIKE ? OR object_type LIKE ? OR description LIKE ?
               ORDER BY name LIMIT ?""",
            (f"%{query}%", f"%{query}%", f"%{query}%", limit)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def stats(self) -> dict:
        conn = self._conn()
        total = conn.execute("SELECT COUNT(*) FROM objects").fetchone()[0]
        sources = conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
        agencies = conn.execute(
            "SELECT agency, COUNT(*) as cnt FROM sources GROUP BY agency ORDER BY cnt DESC"
        ).fetchall()
        conn.close()
        return {
            "total_objects": total,
            "total_sources": sources,
            "sources_by_agency": {r[0]: r[1] for r in agencies},
        }

    def harvest_neo(self, api_key: str = "DEMO_KEY") -> int:
        """Pull Near-Earth Objects from NASA."""
        try:
            import requests
        except ImportError:
            return 0
        url = f"https://api.nasa.gov/neo/rest/v1/neo/browse?api_key={api_key}"
        try:
            resp = requests.get(url, timeout=30)
            if resp.status_code != 200:
                return 0
            data = resp.json()
            neos = data.get("near_earth_objects", [])
            conn = self._conn()
            count = 0
            for neo in neos:
                oid = f"neo-{neo.get('id', count)}"
                conn.execute("""
                    INSERT OR IGNORE INTO objects
                    (id, name, object_type, description, source, raw_data, indexed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (oid, neo.get("name", ""), "NEO",
                     f"Hazardous: {neo.get('is_potentially_hazardous_asteroid', False)}",
                     "NASA NEO", json.dumps(neo),
                     datetime.now(timezone.utc).isoformat()))
                count += 1
            conn.commit()
            conn.close()
            return count
        except Exception as e:
            print(f"NEO harvest error: {e}")
            return 0
