# -*- coding: utf-8 -*-
"""
OSM Styling - QGIS plugin
One-click cartographic styling for OpenStreetMap (OSM) layers.

Copyright (C) 2026 Mehr Ali

This program is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 2 of the License, or
(at your option) any later version. See the LICENSE file for details.
"""

import os

from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (
    QAction, QDialog, QVBoxLayout, QLabel, QPushButton,
    QCheckBox, QGroupBox, QProgressBar, QMessageBox
)
from qgis.PyQt.QtCore import Qt

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsRuleBasedRenderer,
    QgsLineSymbol,
    QgsFillSymbol,
    QgsMarkerSymbol,
    QgsWkbTypes
)


# ============================================================
# OSM STYLING DIALOG
# Competition Cartography Edition
# ============================================================

class OSMStylingDialog(QDialog):

    def __init__(self, iface, parent=None):
        super().__init__(parent)

        self.iface = iface

        self.setWindowTitle("OSM Styling")
        self.setMinimumWidth(470)
        self.setMinimumHeight(570)

        layout = QVBoxLayout(self)

        # ----------------------------------------------------
        # TITLE
        # ----------------------------------------------------
        title = QLabel("OSM Styling")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #173A5E;
                padding-top: 12px;
            }
        """)
        layout.addWidget(title)

        subtitle = QLabel("Universal OSM Cartographic Styling")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #607D8B;
                padding-bottom: 12px;
            }
        """)
        layout.addWidget(subtitle)

        # ----------------------------------------------------
        # LAYER OPTIONS
        # ----------------------------------------------------
        group = QGroupBox("Select OSM Layers")
        group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #CFD8DC;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 12px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }

            QCheckBox {
                padding: 4px;
                font-weight: normal;
            }
        """)

        group_layout = QVBoxLayout()

        self.roads = QCheckBox("Roads")
        self.waterways = QCheckBox("Waterways")
        self.buildings = QCheckBox("Buildings")
        self.railways = QCheckBox("Railways")
        self.places = QCheckBox("Places")
        self.pois = QCheckBox("POIs")
        self.other = QCheckBox("Other OSM Layers")

        for checkbox in [
            self.roads,
            self.waterways,
            self.buildings,
            self.railways,
            self.places,
            self.pois,
            self.other
        ]:
            checkbox.setChecked(True)
            group_layout.addWidget(checkbox)

        group.setLayout(group_layout)
        layout.addWidget(group)

        # ----------------------------------------------------
        # APPLY BUTTON
        # ----------------------------------------------------
        self.apply_button = QPushButton("APPLY OSM STYLING")
        self.apply_button.setMinimumHeight(52)
        self.apply_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.apply_button.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
                padding: 12px;
            }

            QPushButton:hover {
                background-color: #2196F3;
            }

            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)

        layout.addWidget(self.apply_button)

        # ----------------------------------------------------
        # PROGRESS
        # ----------------------------------------------------
        progress_title = QLabel("Styling Progress")
        progress_title.setStyleSheet(
            "font-weight: bold; color: #37474F;"
        )
        layout.addWidget(progress_title)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)

        self.progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #CFD8DC;
                border-radius: 6px;
                background-color: #ECEFF1;
                text-align: center;
                height: 19px;
                font-weight: bold;
            }

            QProgressBar::chunk {
                background-color: #43A047;
                border-radius: 5px;
            }
        """)

        layout.addWidget(self.progress)

        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------
        self.status = QLabel("Ready")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setStyleSheet("""
            QLabel {
                color: #607D8B;
                font-size: 11px;
                padding: 5px;
            }
        """)
        layout.addWidget(self.status)

        # ----------------------------------------------------
        # FOOTER - AUTHOR CREDIT
        # ----------------------------------------------------
        footer = QLabel(
            'Developed by <b>Mehr Ali</b> &nbsp;|&nbsp; '
            '<a href="https://github.com/Mehrali63-collab/OSM-Styling-QGIS-Plugin" '
            'style="color:#1976D2; text-decoration:none;">GitHub</a>'
        )
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setOpenExternalLinks(True)
        footer.setStyleSheet("""
            QLabel {
                color: #78909C;
                font-size: 11px;
                padding-top: 8px;
                border-top: 1px solid #ECEFF1;
            }
        """)
        layout.addWidget(footer)

        self.apply_button.clicked.connect(self.apply_all_styles)


    # ========================================================
    # BASIC HELPERS
    # ========================================================

    def fields_lower(self, layer):
        return [f.name().lower() for f in layer.fields()]


    def has_field(self, layer, field_name):
        return field_name.lower() in self.fields_lower(layer)


    def geometry_type(self, layer):
        return QgsWkbTypes.geometryType(layer.wkbType())


    def vector_layers(self):
        return [
            layer
            for layer in QgsProject.instance().mapLayers().values()
            if isinstance(layer, QgsVectorLayer)
        ]


    def refresh_layer(self, layer):

        layer.triggerRepaint()

        try:
            self.iface.layerTreeView().refreshLayerSymbology(layer.id())
        except Exception:
            pass


    # ========================================================
    # SYMBOL HELPERS
    # ========================================================

    def line_symbol(
        self,
        color,
        width,
        casing=None,
        casing_width=None
    ):

        # Main inner road/line
        symbol = QgsLineSymbol.createSimple({
            "color": color,
            "width": str(width),
            "line_style": "solid"
        })

        # Optional outer casing
        if casing is not None and casing_width is not None:

            casing_symbol = QgsLineSymbol.createSimple({
                "color": casing,
                "width": str(casing_width),
                "line_style": "solid"
            })

            casing_layer = casing_symbol.symbolLayer(0).clone()

            symbol.insertSymbolLayer(
                0,
                casing_layer
            )

        return symbol


    def fill_symbol(
        self,
        color,
        outline="#B8B8B8",
        outline_width=0.12
    ):

        return QgsFillSymbol.createSimple({
            "color": color,
            "outline_color": outline,
            "outline_width": str(outline_width)
        })


    def marker_symbol(
        self,
        color,
        size=2.0,
        outline="#FFFFFF",
        outline_width=0.30
    ):

        return QgsMarkerSymbol.createSimple({
            "name": "circle",
            "color": color,
            "size": str(size),
            "outline_color": outline,
            "outline_width": str(outline_width)
        })


    def add_rule(
        self,
        root,
        symbol,
        label,
        expression
    ):

        rule = QgsRuleBasedRenderer.Rule(symbol)
        rule.setLabel(label)
        rule.setFilterExpression(expression)
        root.appendChild(rule)

        return rule


    # ========================================================
    # ROADS
    # Universal: detects ANY line layer with highway field
    # ========================================================

    def style_roads(self):

        count = 0

        for layer in self.vector_layers():

            if not self.has_field(layer, "highway"):
                continue

            if self.geometry_type(layer) != QgsWkbTypes.LineGeometry:
                continue

            root = QgsRuleBasedRenderer.Rule(None)

            # MOTORWAY
            self.add_rule(
                root,
                self.line_symbol(
                    "#F28EA8",
                    1.35,
                    "#A94E65",
                    1.80
                ),
                "Motorway",
                "\"highway\" IN ('motorway','motorway_link')"
            )

            # TRUNK
            self.add_rule(
                root,
                self.line_symbol(
                    "#F4A261",
                    1.18,
                    "#B96D31",
                    1.55
                ),
                "Trunk",
                "\"highway\" IN ('trunk','trunk_link')"
            )

            # PRIMARY
            self.add_rule(
                root,
                self.line_symbol(
                    "#F7C86B",
                    1.00,
                    "#C28D35",
                    1.32
                ),
                "Primary",
                "\"highway\" IN ('primary','primary_link')"
            )

            # SECONDARY
            self.add_rule(
                root,
                self.line_symbol(
                    "#FFF0A6",
                    0.78,
                    "#C8B36C",
                    1.04
                ),
                "Secondary",
                "\"highway\" IN ('secondary','secondary_link')"
            )

            # TERTIARY
            self.add_rule(
                root,
                self.line_symbol(
                    "#FFFFFF",
                    0.60,
                    "#B8B8B8",
                    0.82
                ),
                "Tertiary",
                "\"highway\" IN ('tertiary','tertiary_link')"
            )

            # RESIDENTIAL
            self.add_rule(
                root,
                self.line_symbol(
                    "#FFFFFF",
                    0.38,
                    "#D0D0D0",
                    0.56
                ),
                "Residential",
                "\"highway\" IN ('residential','living_street')"
            )

            # SERVICE
            self.add_rule(
                root,
                self.line_symbol(
                    "#DADADA",
                    0.28
                ),
                "Service",
                "\"highway\" = 'service'"
            )

            # TRACK/PATH
            self.add_rule(
                root,
                self.line_symbol(
                    "#B9A98F",
                    0.22
                ),
                "Track / Path",
                """
                "highway" IN (
                    'track',
                    'path',
                    'footway',
                    'cycleway',
                    'bridleway',
                    'pedestrian',
                    'steps'
                )
                """
            )

            # UNKNOWN ROAD
            self.add_rule(
                root,
                self.line_symbol(
                    "#CFCFCF",
                    0.22
                ),
                "Other Road",
                """
                "highway" IS NULL
                OR
                "highway" NOT IN (
                    'motorway','motorway_link',
                    'trunk','trunk_link',
                    'primary','primary_link',
                    'secondary','secondary_link',
                    'tertiary','tertiary_link',
                    'residential','living_street',
                    'service',
                    'track','path','footway',
                    'cycleway','bridleway',
                    'pedestrian','steps'
                )
                """
            )

            layer.setRenderer(QgsRuleBasedRenderer(root))
            self.refresh_layer(layer)

            count += 1

        return count


    # ========================================================
    # WATERWAYS
    # ========================================================

    def style_waterways(self):

        count = 0

        for layer in self.vector_layers():

            if not self.has_field(layer, "waterway"):
                continue

            if self.geometry_type(layer) != QgsWkbTypes.LineGeometry:
                continue

            root = QgsRuleBasedRenderer.Rule(None)

            self.add_rule(
                root,
                self.line_symbol("#2B83D5", 1.05),
                "River",
                "\"waterway\" = 'river'"
            )

            self.add_rule(
                root,
                self.line_symbol("#52A7E8", 0.62),
                "Stream",
                "\"waterway\" = 'stream'"
            )

            self.add_rule(
                root,
                self.line_symbol("#328BCB", 0.75),
                "Canal",
                "\"waterway\" = 'canal'"
            )

            self.add_rule(
                root,
                self.line_symbol("#8AC7EA", 0.38),
                "Drain",
                "\"waterway\" = 'drain'"
            )

            self.add_rule(
                root,
                self.line_symbol("#9ACDE8", 0.30),
                "Other Waterway",
                """
                "waterway" IS NULL
                OR
                "waterway" NOT IN (
                    'river',
                    'stream',
                    'canal',
                    'drain'
                )
                """
            )

            layer.setRenderer(QgsRuleBasedRenderer(root))
            self.refresh_layer(layer)

            count += 1

        return count


    # ========================================================
    # BUILDINGS
    # ========================================================

    def style_buildings(self):

        count = 0

        for layer in self.vector_layers():

            if not self.has_field(layer, "building"):
                continue

            if self.geometry_type(layer) != QgsWkbTypes.PolygonGeometry:
                continue

            fields = self.fields_lower(layer)

            root = QgsRuleBasedRenderer.Rule(None)

            commercial = """
                "building" IN (
                    'commercial',
                    'retail',
                    'office'
                )
            """

            if "office" in fields:

                commercial = """
                    "building" IN (
                        'commercial',
                        'retail',
                        'office'
                    )
                    OR
                    (
                        "office" IS NOT NULL
                        AND trim(to_string("office")) <> ''
                    )
                """

            self.add_rule(
                root,
                self.fill_symbol(
                    "#E9C6B4",
                    "#C49B87",
                    0.10
                ),
                "Commercial",
                commercial
            )

            self.add_rule(
                root,
                self.fill_symbol(
                    "#D4C5D8",
                    "#AA98B0",
                    0.10
                ),
                "Industrial",
                """
                "building" IN (
                    'industrial',
                    'warehouse',
                    'factory'
                )
                """
            )

            if "office" in fields:

                general = """
                    (
                        "building" IS NULL
                        OR
                        "building" NOT IN (
                            'commercial',
                            'retail',
                            'office',
                            'industrial',
                            'warehouse',
                            'factory'
                        )
                    )
                    AND
                    (
                        "office" IS NULL
                        OR trim(to_string("office")) = ''
                    )
                """

            else:

                general = """
                    "building" IS NULL
                    OR
                    "building" NOT IN (
                        'commercial',
                        'retail',
                        'office',
                        'industrial',
                        'warehouse',
                        'factory'
                    )
                """

            self.add_rule(
                root,
                self.fill_symbol(
                    "#E8E2D9",
                    "#C8C1B8",
                    0.08
                ),
                "General Building",
                general
            )

            layer.setRenderer(QgsRuleBasedRenderer(root))
            self.refresh_layer(layer)

            count += 1

        return count


    # ========================================================
    # RAILWAYS
    # Point + Line support
    # ========================================================

    def style_railways(self):

        count = 0

        for layer in self.vector_layers():

            if not self.has_field(layer, "railway"):
                continue

            geometry = self.geometry_type(layer)

            # ------------------------------------------------
            # RAILWAY POINTS
            # ------------------------------------------------
            if geometry == QgsWkbTypes.PointGeometry:

                root = QgsRuleBasedRenderer.Rule(None)

                self.add_rule(
                    root,
                    self.marker_symbol(
                        "#5D4777",
                        2.6,
                        "#FFFFFF",
                        0.35
                    ),
                    "Railway Station",
                    "\"railway\" IN ('station','halt')"
                )

                self.add_rule(
                    root,
                    self.marker_symbol(
                        "#9A8BAA",
                        1.3,
                        "#FFFFFF",
                        0.20
                    ),
                    "Other Railway Point",
                    """
                    "railway" IS NULL
                    OR
                    "railway" NOT IN ('station','halt')
                    """
                )

                layer.setRenderer(QgsRuleBasedRenderer(root))
                self.refresh_layer(layer)

                count += 1

            # ------------------------------------------------
            # RAILWAY LINES
            # ------------------------------------------------
            elif geometry == QgsWkbTypes.LineGeometry:

                root = QgsRuleBasedRenderer.Rule(None)

                self.add_rule(
                    root,
                    self.line_symbol(
                        "#4B4B4B",
                        0.65,
                        "#FFFFFF",
                        0.95
                    ),
                    "Main Railway",
                    "\"railway\" IN ('rail','light_rail')"
                )

                self.add_rule(
                    root,
                    self.line_symbol(
                        "#888888",
                        0.38
                    ),
                    "Other Railway",
                    """
                    "railway" IS NULL
                    OR
                    "railway" NOT IN (
                        'rail',
                        'light_rail'
                    )
                    """
                )

                layer.setRenderer(QgsRuleBasedRenderer(root))
                self.refresh_layer(layer)

                count += 1

        return count


    # ========================================================
    # POPULATED PLACES
    # Much smaller than previous version
    # ========================================================

    def style_places(self):

        count = 0

        for layer in self.vector_layers():

            if not self.has_field(layer, "place"):
                continue

            if self.geometry_type(layer) != QgsWkbTypes.PointGeometry:
                continue

            root = QgsRuleBasedRenderer.Rule(None)

            self.add_rule(
                root,
                self.marker_symbol(
                    "#C83C3C",
                    3.0,
                    "#FFFFFF",
                    0.45
                ),
                "City",
                "\"place\" = 'city'"
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#E9783A",
                    2.1,
                    "#FFFFFF",
                    0.35
                ),
                "Town",
                "\"place\" = 'town'"
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#E6A62B",
                    1.15,
                    "#FFFFFF",
                    0.25
                ),
                "Village",
                "\"place\" = 'village'"
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#C6A35A",
                    0.65,
                    "#FFFFFF",
                    0.15
                ),
                "Locality / Hamlet",
                """
                "place" IS NULL
                OR
                "place" NOT IN (
                    'city',
                    'town',
                    'village'
                )
                """
            )

            layer.setRenderer(QgsRuleBasedRenderer(root))
            self.refresh_layer(layer)

            count += 1

        return count


    # ========================================================
    # POIs
    # Small/subtle so they do not cover the entire map
    # ========================================================

    def style_pois(self):

        count = 0

        for layer in self.vector_layers():

            if not self.has_field(layer, "amenity"):
                continue

            if self.geometry_type(layer) != QgsWkbTypes.PointGeometry:
                continue

            root = QgsRuleBasedRenderer.Rule(None)

            self.add_rule(
                root,
                self.marker_symbol(
                    "#D84A4A",
                    1.65,
                    "#FFFFFF",
                    0.30
                ),
                "Hospital / Clinic",
                """
                "amenity" IN (
                    'hospital',
                    'clinic',
                    'doctors'
                )
                """
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#4385C6",
                    1.35,
                    "#FFFFFF",
                    0.25
                ),
                "School",
                """
                "amenity" IN (
                    'school',
                    'kindergarten'
                )
                """
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#285E9F",
                    1.55,
                    "#FFFFFF",
                    0.30
                ),
                "College / University",
                """
                "amenity" IN (
                    'college',
                    'university'
                )
                """
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#424242",
                    1.45,
                    "#FFFFFF",
                    0.25
                ),
                "Police",
                "\"amenity\" = 'police'"
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#3A9661",
                    1.45,
                    "#FFFFFF",
                    0.25
                ),
                "Place of Worship",
                """
                "amenity" IN (
                    'mosque',
                    'place_of_worship'
                )
                """
            )

            self.add_rule(
                root,
                self.marker_symbol(
                    "#73559A",
                    1.45,
                    "#FFFFFF",
                    0.25
                ),
                "Government",
                """
                "amenity" IN (
                    'townhall',
                    'courthouse'
                )
                """
            )

            # Other POIs deliberately tiny
            self.add_rule(
                root,
                self.marker_symbol(
                    "#8B9298",
                    0.55,
                    "#FFFFFF",
                    0.10
                ),
                "Other POI",
                """
                "amenity" IS NULL
                OR
                "amenity" NOT IN (
                    'hospital',
                    'clinic',
                    'doctors',
                    'school',
                    'kindergarten',
                    'college',
                    'university',
                    'police',
                    'mosque',
                    'place_of_worship',
                    'townhall',
                    'courthouse'
                )
                """
            )

            layer.setRenderer(QgsRuleBasedRenderer(root))
            self.refresh_layer(layer)

            count += 1

        return count


    # ========================================================
    # KNOWN OSM LAYER CHECK
    # ========================================================

    def is_known_osm_layer(self, layer):

        fields = self.fields_lower(layer)
        geometry = self.geometry_type(layer)

        if (
            "highway" in fields
            and geometry == QgsWkbTypes.LineGeometry
        ):
            return True

        if (
            "waterway" in fields
            and geometry == QgsWkbTypes.LineGeometry
        ):
            return True

        if (
            "building" in fields
            and geometry == QgsWkbTypes.PolygonGeometry
        ):
            return True

        if "railway" in fields:
            return True

        if (
            "place" in fields
            and geometry == QgsWkbTypes.PointGeometry
        ):
            return True

        if (
            "amenity" in fields
            and geometry == QgsWkbTypes.PointGeometry
        ):
            return True

        return False


    # ========================================================
    # OTHER / UNKNOWN OSM LAYERS
    # ========================================================

    def style_other_layers(self):

        count = 0

        osm_fields = {
            "osm_id",
            "osm_type",
            "landuse",
            "natural",
            "boundary",
            "power",
            "barrier",
            "leisure",
            "tourism",
            "shop",
            "man_made",
            "route",
            "historic",
            "aeroway"
        }

        for layer in self.vector_layers():

            if self.is_known_osm_layer(layer):
                continue

            fields = set(self.fields_lower(layer))

            if not fields.intersection(osm_fields):
                continue

            geometry = self.geometry_type(layer)

            root = QgsRuleBasedRenderer.Rule(None)

            if geometry == QgsWkbTypes.PointGeometry:

                self.add_rule(
                    root,
                    self.marker_symbol(
                        "#7A858C",
                        0.85,
                        "#FFFFFF",
                        0.15
                    ),
                    "Other OSM Point",
                    "ELSE"
                )

            elif geometry == QgsWkbTypes.LineGeometry:

                self.add_rule(
                    root,
                    self.line_symbol(
                        "#9AA2A7",
                        0.30
                    ),
                    "Other OSM Line",
                    "ELSE"
                )

            elif geometry == QgsWkbTypes.PolygonGeometry:

                self.add_rule(
                    root,
                    self.fill_symbol(
                        "#E5E7E8",
                        "#C5C9CC",
                        0.08
                    ),
                    "Other OSM Polygon",
                    "ELSE"
                )

            else:
                continue

            layer.setRenderer(
                QgsRuleBasedRenderer(root)
            )

            self.refresh_layer(layer)

            count += 1

        return count


    # ========================================================
    # MAIN ONE-CLICK AUTOMATION
    # ========================================================

    def apply_all_styles(self):

        self.progress.setValue(0)
        self.status.setText("Scanning loaded OSM layers...")
        self.apply_button.setEnabled(False)

        results = []

        try:

            if self.roads.isChecked():

                self.status.setText("Styling Roads...")
                n = self.style_roads()
                results.append("Road layers: " + str(n))

            self.progress.setValue(15)


            if self.waterways.isChecked():

                self.status.setText("Styling Waterways...")
                n = self.style_waterways()
                results.append("Waterway layers: " + str(n))

            self.progress.setValue(30)


            if self.buildings.isChecked():

                self.status.setText("Styling Buildings...")
                n = self.style_buildings()
                results.append("Building layers: " + str(n))

            self.progress.setValue(45)


            if self.railways.isChecked():

                self.status.setText("Styling Railways...")
                n = self.style_railways()
                results.append("Railway layers: " + str(n))

            self.progress.setValue(60)


            if self.places.isChecked():

                self.status.setText("Styling Places...")
                n = self.style_places()
                results.append("Place layers: " + str(n))

            self.progress.setValue(72)


            if self.pois.isChecked():

                self.status.setText("Styling POIs...")
                n = self.style_pois()
                results.append("POI layers: " + str(n))

            self.progress.setValue(85)


            if self.other.isChecked():

                self.status.setText("Styling other OSM layers...")
                n = self.style_other_layers()
                results.append("Other OSM layers: " + str(n))

            self.progress.setValue(100)

            self.status.setText(
                "OSM styling completed successfully."
            )

            QMessageBox.information(
                self,
                "OSM Styling",
                "Competition styling completed successfully.\n\n"
                + "\n".join(results)
            )

        except Exception as error:

            self.progress.setValue(0)

            self.status.setText(
                "Error: " + str(error)
            )

            QMessageBox.critical(
                self,
                "OSM Styling",
                "An error occurred:\n\n"
                + str(error)
            )

        finally:

            self.apply_button.setEnabled(True)


# ============================================================
# QGIS PLUGIN CLASS
# ============================================================

class SOPOSMAutomation:

    def __init__(self, iface):

        self.iface = iface
        self.action = None
        self.dialog = None


    def initGui(self):

        icon_path = os.path.join(
            os.path.dirname(__file__),
            "icon.png"
        )

        self.action = QAction(
            QIcon(icon_path),
            "OSM Styling",
            self.iface.mainWindow()
        )

        self.action.setToolTip(
            "Automatically detect and style OSM layers"
        )

        self.action.triggered.connect(self.run)

        self.iface.addToolBarIcon(
            self.action
        )

        # Category is "Vector", so the plugin goes in the Vector menu
        self.iface.addPluginToVectorMenu(
            "&OSM Styling",
            self.action
        )


    def unload(self):

        if self.action:

            self.iface.removeToolBarIcon(
                self.action
            )

            self.iface.removePluginVectorMenu(
                "&OSM Styling",
                self.action
            )


    def run(self):

        if self.dialog is None:

            self.dialog = OSMStylingDialog(
                self.iface,
                self.iface.mainWindow()
            )

        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()
