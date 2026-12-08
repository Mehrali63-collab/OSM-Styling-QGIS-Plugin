# OSM Styling – QGIS Plugin

One-click cartographic styling for OpenStreetMap (OSM) layers in QGIS.

The plugin scans all vector layers loaded in the current QGIS project, recognises OSM layers by their attribute fields, and applies rule-based symbology to each one.

## Features

| Category | Detected by field | Geometry |
|---|---|---|
| Roads (motorway, trunk, primary, secondary, ...) | `highway` | Line |
| Waterways | `waterway` | Line |
| Buildings | `building` | Polygon |
| Railways | `railway` | Any |
| Places | `place` | Point |
| POIs | `amenity` | Point |
| Other OSM layers | `landuse`, `natural`, `leisure`, `shop`, `osm_id`, ... | Any |

- Choose which categories to style with checkboxes
- Progress bar and a summary of how many layers were styled

## Requirements

- QGIS 3.22 or newer

## Installation

1. Install it from **Plugins → Manage and Install Plugins** (search for "OSM STYLING"), or download **`SOP_OSM_Automation.zip`** from the [Releases](../../releases) page.
2. For the zip: in QGIS go to **Plugins → Manage and Install Plugins → Install from ZIP**, select the file and click **Install Plugin**.
3. An **OSM Styling** button appears on the toolbar and under **Vector → OSM Styling**.

## Usage

1. Load your OSM layers into QGIS (e.g. downloaded with the QuickOSM plugin or from an `.osm` / `.pbf` file).
2. Click **OSM Styling**.
3. Tick the categories you want and click **APPLY OSM STYLING**.

## Note on data sources

Layers are recognised by OSM tag field names such as `highway`, `building` and `waterway`.
Geofabrik shapefiles store the type in an `fclass` field instead, so their roads, buildings, etc. are not recognised by the specific categories.

## Reporting problems

Please open an issue in the [issue tracker](../../issues).

## License

This plugin is free software released under the **GNU General Public License v2 or later** (GPL-2.0-or-later). See the [LICENSE](LICENSE) file.

## Author

**Mehr Ali** – [github.com/Mehrali63-collab](https://github.com/Mehrali63-collab)
