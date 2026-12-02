# nodewatcher

**Open-source network planning, deployment, monitoring, and maintenance platform for community wireless networks.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Django 4.2](https://img.shields.io/badge/django-4.2-green.svg)](https://www.djangoproject.com/)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

---

## What is nodewatcher?

nodewatcher is a comprehensive platform for managing community mesh networks. It helps network operators and communities to:

- **Plan** wireless network deployments with geographic visualization
- **Deploy** nodes with automatically generated custom firmware
- **Monitor** network health, performance, and connectivity in real-time
- **Maintain** large-scale mesh networks with minimal manual intervention

### Who is it for?

- **Community networks** - Open wireless mesh networks like Freifunk, Guifi, etc.
- **Network operators** - Managing fleets of OpenWrt-based routers
- **Researchers** - Studying mesh network behavior and performance
- **ISPs** - Running wireless last-mile infrastructure

> **Note:** This project was abandoned from 2018-2025 and has been revived. See [Project History](#project-history) for details.

---

## Features

- **Network Planning** - Design and coordinate mesh network deployments
- **Node Management** - Register, configure, and manage network nodes
- **Real-time Monitoring** - Collect and visualize network telemetry data
- **Firmware Generation** - Automatically build custom OpenWrt firmware images
- **Geospatial Support** - Map-based visualization with PostGIS
- **REST API** - Comprehensive API (v1 and v2) for integration
- **Multi-platform Support** - OpenWrt and LEDE firmware platforms
- **Routing Protocols** - OLSR and Babel mesh routing support

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Python 3.10+, Django 4.2 LTS |
| **Database** | PostgreSQL 13+ with PostGIS |
| **Time-series** | InfluxDB 1.8 |
| **Cache/Broker** | Redis 7 |
| **Task Queue** | Celery 5.2 |
| **Frontend** | Django Templates, JavaScript |
| **Container** | Docker, Docker Compose |

---

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/valentt/nodewatcher.git
cd nodewatcher

# Local settings (secret key, demo options)
cp .env.example .env

# Start all services (migrations and the demo network run automatically)
docker compose up -d

# Admin password (if NW_DEMO_ADMIN_PASSWORD was empty, it is printed here)
docker compose logs web | grep nw_demo

# Access the application
open http://localhost:8000
```

### Demo network (default) or empty start

On first start nodewatcher creates a working demo network, so a fresh install
is usable without any configuration:

- project **Otvorena mreža (demo)**, set as the default project
- IPv4 pool **10.73.0.0/16**, each node gets a **/27** (first node: 10.73.0.0/27)
- superuser **admin** (only if no superuser exists yet); password from
  `NW_DEMO_ADMIN_PASSWORD` in `.env`, or a random one printed in the `web` log

The demo is created only when the database has no projects, so restarts never
change or duplicate an existing setup.

| I want | How |
|--------|-----|
| Demo network (default) | nothing to do, `NW_DEMO=1` in `.env` |
| Empty start, configure everything myself | set `NW_DEMO=0` in `.env` **before** the first `docker compose up` |
| Wipe an existing install to empty | `docker compose exec web python manage.py nw_reset --yes` |
| Wipe and get the demo network back | `docker compose exec web python manage.py nw_reset --yes --demo` |
| Create the demo by hand (e.g. after `NW_DEMO=0`) | `docker compose exec web python manage.py nw_demo --force` |
| Country networks with IP pools (17 countries) | `docker compose exec web python manage.py nw_countries` (see [docs/ip-numbering.md](docs/ip-numbering.md)) |

`nw_reset` deletes all nodes, projects and IP pools; users are kept. Without
`--yes` it refuses and deletes nothing. With `NW_DEMO=0` and an empty database
you still need an admin: `docker compose exec web python manage.py createsuperuser`.

### Docker Services

| Service | Port | Description |
|---------|------|-------------|
| `web` | 8000 | Django application server |
| `db` | 5432 | PostgreSQL + PostGIS |
| `influxdb` | 8086 | InfluxDB time-series database |
| `redis` | 6379 | Redis message broker |
| `builderar71xx` | - | OpenWrt AR71xx firmware builder |
| `builderlantiq` | - | OpenWrt Lantiq firmware builder |
| `builderar71xx_lede` | - | LEDE AR71xx firmware builder |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         NODEWATCHER v3.1                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────────┐ │
│  │   Web UI    │    │  REST API   │    │   Firmware Generator    │ │
│  │  (Django)   │    │   v1/v2     │    │   (Celery Workers)      │ │
│  └──────┬──────┘    └──────┬──────┘    └───────────┬─────────────┘ │
│         │                  │                       │               │
│         └──────────────────┼───────────────────────┘               │
│                            │                                       │
│  ┌─────────────────────────▼─────────────────────────────────────┐ │
│  │                    DJANGO CORE                                 │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │ │
│  │  │ Registry │  │ Monitor  │  │Generator │  │   Events     │   │ │
│  │  │ System   │  │ System   │  │   CGM    │  │   System     │   │ │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │ │
│  └───────────────────────────────────────────────────────────────┘ │
│                            │                                       │
│  ┌─────────────────────────▼─────────────────────────────────────┐ │
│  │                     DATA LAYER                                 │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌───────────────────┐    │ │
│  │  │  PostgreSQL  │  │   InfluxDB   │  │      Redis        │    │ │
│  │  │   + PostGIS  │  │ (timeseries) │  │ (broker/cache)    │    │ │
│  │  └──────────────┘  └──────────────┘  └───────────────────┘    │ │
│  └───────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## API Reference

### API v3 Endpoints

Base URL: `/api/v3/`

| Endpoint | Description |
|----------|-------------|
| `/node/` | Node data (configuration and monitoring) |
| `/pool/ip/` | IP address pools |
| `/link/` | Network links between nodes |
| `/project/` | Network projects |
| `/event/` | System events |
| `/statistics/` | Network statistics |

### Example

```bash
# Get all nodes
curl "http://localhost:8000/api/v3/node/?format=json"

# Get node with specific fields
curl "http://localhost:8000/api/v3/node/?fields=config:core.general&fields=monitoring:system.status"
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [PYTHON3_MIGRATION.md](PYTHON3_MIGRATION.md) | Python 3 / Django 4.2 migration guide |
| [docs/ip-numbering.md](docs/ip-numbering.md) | IP numbering by country: the Balkans are the centre of the world |
| [docs/](docs/) | Technical documentation and feature specs |

---

## Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

GNU Affero General Public License v3.0 - see [LICENSE](LICENSE) file.

---

## Contact & Support

- **Maintainer:** [Valent Turković](https://github.com/valentt)
- **Repository:** https://github.com/valentt/nodewatcher
- **Issues:** https://github.com/valentt/nodewatcher/issues

---

## Project History

### Origins: wlan slovenija (2009-2018)

nodewatcher was originally created by **[wlan slovenija](https://en.wikipedia.org/wiki/Wlan_slovenija)** - a pioneering open wireless community network in Slovenia.

| Year | Milestone |
|------|-----------|
| **2009** | Project founded in Ljubljana with 10 initial nodes |
| **2009-2017** | Network grew to 400+ active nodes, 1.6M+ connections |
| **2012-2017** | Multiple Google Summer of Code participations |
| **2015** | International collaboration with FunkFeuer (Austria) and Otvorena mreža (Croatia) |
| **October 2018** | Last upstream commit - project became dormant |

The original wlan slovenija infrastructure is no longer operational. Today: website https://otvorenamreza.eu/, node database https://nodes.otvorenamreza.eu/, source https://github.com/valentt/nodewatcher.

### Revival: Otvorena mreža (2025)

wlan slovenija left the project in October 2018 and did not touch it for seven years. Since December 2025 nodewatcher is a project of **Otvorena mreža**: revived and maintained by **[Valent Turković](https://github.com/valentt)** from **Otvorena mreža** (Croatia), a partner network since 2015.

**v3.1.0 updates:**
- Migration from Python 2.7 to Python 3.10+
- Upgrade from Django 1.x to Django 4.2 LTS
- 70+ dependencies updated
- 200+ compatibility fixes

### Version History

| Version | Date | Maintainer | Notes |
|---------|------|------------|-------|
| **v3.1.0** | Dec 2025 | Otvorena mreža | Python 3 / Django 4.2 migration |
| v3.0.x | 2017-2018 | wlan slovenija | Last original releases |
| v2.0 | 2015-2017 | wlan slovenija | Stable production version |
| v1.0 | 2009-2014 | wlan slovenija | Initial releases |

### Historical References

- [nodewatcher paper](https://github.com/wlanslovenija/nodewatcher-paper) - Academic paper (2015)
- [Wikipedia: wlan slovenija](https://en.wikipedia.org/wiki/Wlan_slovenija) - Project history

### Acknowledgments

- **wlan slovenija team** - Original developers (Jernej Kos, Mitar Milutinović, and contributors)
- **Google Summer of Code** - Student contributor funding (2012-2017)
- **European Commission** - Project co-funding
