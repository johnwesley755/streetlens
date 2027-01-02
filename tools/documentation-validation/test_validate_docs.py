import shutil
import tempfile
import unittest
from pathlib import Path
from validate_docs import ROOT, run_validation

class TestDocumentationValidator(unittest.TestCase):
    def _copy_repo(self, tmp: str) -> Path:
        tmp_root = Path(tmp)
        shutil.copytree(ROOT / "docs", tmp_root / "docs")
        shutil.copytree(ROOT / ".agent", tmp_root / ".agent")
        shutil.copy2(ROOT / "AGENTS.md", tmp_root / "AGENTS.md")
        shutil.copy2(ROOT / ".env.example", tmp_root / ".env.example")
        shutil.copy2(ROOT / ".gitignore", tmp_root / ".gitignore")
        (tmp_root / "apps" / "backend").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "apps" / "backend" / "pom.xml", tmp_root / "apps" / "backend" / "pom.xml")
        return tmp_root

    def _mutate(self, root: Path, rel: str, old: str, new: str):
        p = root / rel
        txt = p.read_text(encoding="utf-8")
        self.assertIn(old, txt, f"Mutation target not found in {rel}: {old}")
        p.write_text(txt.replace(old, new, 1), encoding="utf-8")

    def test_current_repository_passes(self):
        checks, failures = run_validation(ROOT, verbose=False)
        self.assertGreaterEqual(checks, 35)
        self.assertEqual(failures, [])

    def test_detects_es256_in_tech_stack_decisions(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md", "**RS256** JWT", "**RS256/ES256** JWT")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("ES256" in f for f in failures))

    def test_detects_rpt09_removed_from_prd(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/product/PRD.md", "**RPT-09:**", "**RPT-99:**")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("RPT-09" in f and "PRD" in f for f in failures))

    def test_detects_rpt09_removed_from_traceability(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/product/REQUIREMENT_TRACEABILITY_MATRIX.md", "`RPT-09`", "`RPT-99`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("traceability" in f.lower() for f in failures))

    def test_detects_pending_edit_allowed_in_user_journeys(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/product/USER_JOURNEYS.md", "Editing and draft deletion are **disabled/prohibited**", "User may edit description/category or withdraw")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("USER_JOURNEYS" in f for f in failures))

    def test_detects_draft_delete_says_withdrawn(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "'204': { description: Draft deleted }", "'204': { description: Withdrawn }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Withdrawn" in f for f in failures))

    def test_detects_withdraw_endpoint_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "/reports/{id}/withdraw:", "/reports/{id}/removed:")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("withdraw" in f.lower() for f in failures))

    def test_detects_withdrawn_missing_from_db_constraint(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", ",'withdrawn'", "")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("8 states" in f for f in failures))

    def test_detects_broken_db_foreign_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "fk: pilot_areas.id", "fk: nonexistent_table.id")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("foreign-key" in f.lower() for f in failures))

    def test_detects_missing_skill_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".agent/skills/streetlens-core/SKILL.md", "## Prohibited Actions", "## Removed Section")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("required sections" in f.lower() for f in failures))

    def test_detects_legacy_supabase_reintroduced(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DEPLOYMENT_AND_OPERATIONS.md", "Neon PostgreSQL", "Supabase PostgreSQL")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Supabase/Fastify" in f for f in failures))

    def test_detects_broken_openapi_ref(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "$ref: '#/components/schemas/FlagReportRequest'", "$ref: '#/components/schemas/MissingSchema'")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("$ref" in f for f in failures))

    def test_detects_missing_db_column_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "display_name: { type: varchar(80), nullable: false }", "display_name: { nullable: false }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("structured type" in f for f in failures))

    def test_detects_missing_db_column_nullable(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "display_name: { type: varchar(80), nullable: false }", "display_name: { type: varchar(80) }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("structured type" in f for f in failures))

    def test_detects_invalid_db_primary_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "primary_key: [id]", "primary_key: [missing_pk]")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("primary keys" in f for f in failures))

    def test_detects_missing_fk_on_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "fk: pilot_areas.id, on_delete: SET NULL", "fk: pilot_areas.id")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("on_delete" in f for f in failures))

    def test_detects_index_referencing_unknown_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "columns: [account_status], type: btree", "columns: [ghost_col], type: btree")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("index definitions" in f for f in failures))

    def test_detects_geometry_without_gist_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "{ name: idx_pilot_areas_boundary_gist, columns: [boundary], type: gist }", "{ name: idx_pilot_areas_boundary_gist, columns: [boundary], type: btree }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("GiST" in f for f in failures))

    def test_detects_non_nullable_observed_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "observedAt: { type: string, format: date-time, nullable: true", "observedAt: { type: string, format: date-time")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("observedAt" in f for f in failures))

    def test_detects_missing_owner_report_detail_media(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "media: { type: array, items: { $ref: '#/components/schemas/ReportMediaItem' } }", "removed: { type: string }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("ReportDetailResponse" in f for f in failures))

    def test_detects_wheelchair_limited_mapped_to_conflicting(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md", "Never guarantee accessibility", "`limited` -> `conflicting`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("wheelchair=limited" in f for f in failures))

    def test_detects_missing_firebase_exchange_409(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "ACCOUNT_EMAIL_CONFLICT", "REMOVED_CONFLICT")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("ACCOUNT_EMAIL_CONFLICT" in f for f in failures))

    def test_detects_missing_is_active_on_roads(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "highway_type: { type: varchar(64), nullable: false }\n      geometry: { type: \"geometry(MultiLineString, 4326)\", nullable: false, srid: 4326 }\n      is_active: { type: boolean, nullable: false, default: true }",
                         "highway_type: { type: varchar(64), nullable: false }\n      geometry: { type: \"geometry(MultiLineString, 4326)\", nullable: false, srid: 4326 }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("All 4 OSM tables" in f for f in failures))

    def test_detects_missing_is_active_on_crossings(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "kerb: { type: varchar(32), nullable: false, default: \"'unknown'\" }\n      geometry: { type: \"geometry(Point, 4326)\", nullable: false, srid: 4326 }\n      is_active: { type: boolean, nullable: false, default: true }",
                         "kerb: { type: varchar(32), nullable: false, default: \"'unknown'\" }\n      geometry: { type: \"geometry(Point, 4326)\", nullable: false, srid: 4326 }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("All 4 OSM tables" in f for f in failures))

    def test_detects_missing_complete_snapshot_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md", "complete, successfully validated snapshot", "partial snapshot")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("complete snapshot" in f for f in failures))

    def test_detects_missing_owner_only_report_detail(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml", "x-owner-only: true", "x-owner-only: false")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("x-owner-only" in f for f in failures))

    def test_detects_wrong_wheelchair_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml", "wheelchair_access: { type: varchar(24), nullable: false, default: \"'not_mapped'\"", "wheelchair_access: { type: varchar(24), nullable: false, default: \"'unknown'\"")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("wheelchair_access" in f for f in failures))

    def test_detects_global_unique_on_roads_osm_way_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "osm_way_id: { type: bigint, nullable: false }",
                         "osm_way_id: { type: bigint, nullable: false, unique: true }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("roads uses composite UNIQUE" in f for f in failures))

    def test_detects_nullable_crossings_pilot_area_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "  crossings:\n    purpose: Pedestrian crossing nodes extracted from OSM with direct pilot_area_id ownership (even when road_segment_id is NULL).\n    primary_key: [id]\n    unique_constraints:\n      - { name: uq_crossings_pilot_area_osm_node, columns: [pilot_area_id, osm_node_id] }\n    columns:\n      id: { type: uuid, nullable: false, default: gen_random_uuid(), pk: true }\n      pilot_area_id: { type: uuid, nullable: false, fk: pilot_areas.id, on_delete: RESTRICT }",
                         "  crossings:\n    purpose: Pedestrian crossing nodes extracted from OSM with direct pilot_area_id ownership (even when road_segment_id is NULL).\n    primary_key: [id]\n    unique_constraints:\n      - { name: uq_crossings_pilot_area_osm_node, columns: [pilot_area_id, osm_node_id] }\n    columns:\n      id: { type: uuid, nullable: false, default: gen_random_uuid(), pk: true }\n      pilot_area_id: { type: uuid, nullable: true, fk: pilot_areas.id, on_delete: RESTRICT }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("crossings has non-null pilot_area_id" in f for f in failures))

    def test_detects_missing_crossings_composite_unique(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "- { name: uq_crossings_pilot_area_osm_node, columns: [pilot_area_id, osm_node_id] }",
                         "- { name: uq_crossings_osm_node, columns: [osm_node_id] }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("crossings uses composite UNIQUE" in f for f in failures))

    def test_detects_missing_pilot_area_slug_in_segment_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md",
                         "osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}",
                         "osm:{osm_way_id}:seg:{geom_hash12}")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("pilot_area_slug" in f for f in failures))

    def test_detects_roads_geometry_reverted_to_linestring(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "geometry: { type: \"geometry(MultiLineString, 4326)\", nullable: false, srid: 4326 }",
                         "geometry: { type: \"geometry(LineString, 4326)\", nullable: false, srid: 4326 }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("MultiLineString" in f for f in failures))

    def test_detects_nullable_roads_osm_way_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "osm_way_id: { type: bigint, nullable: false }",
                         "osm_way_id: { type: bigint, nullable: true }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("roads.osm_way_id is NOT NULL" in f for f in failures))

    def test_detects_nullable_crossings_osm_node_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "osm_node_id: { type: bigint, nullable: false }",
                         "osm_node_id: { type: bigint, nullable: true }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("crossings.osm_node_id is NOT NULL" in f for f in failures))

    def test_detects_mandatory_crossing_er_relationship(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DATABASE_DESIGN.md",
                         "road_segments |o--o{ crossings : snaps_to",
                         "road_segments ||--o{ crossings : has")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("optional crossings relationship" in f for f in failures))

    def test_detects_missing_overpass_remark_error_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md",
                         'error/timeout/memory/runtime `"remark"`',
                         "errors")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("remark" in f for f in failures))

    def test_detects_missing_geometry_collection_handling(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md",
                         "`GeometryCollection`: extract only linear components",
                         "`Other`: drop")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("GeometryCollection" in f for f in failures))

    def test_detects_missing_shared_boundary_road_ownership_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md",
                         "assign **one deterministic canonical owner**: the pilot area with the **lexicographically smallest `slug`**",
                         "assign the road to whichever area runs last")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("shared-boundary road ownership" in f for f in failures))

    def test_detects_clipping_against_shapely_boundary_perimeter(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_COLLECTION_SPECIFICATION.md",
                         "shapely.intersection(road_geom, pilot_area_polygon)",
                         "shapely.intersection(road_geom, pilot_area_polygon.boundary)")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("pilot_area_polygon" in f for f in failures))

    def test_detects_skill_clipping_against_db_boundary_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".agent/skills/streetlens-geospatial-data/SKILL.md",
                         "shapely.intersection(road_geom, pilot_area_polygon)",
                         "shapely.intersection(road_geom, pilot_areas.boundary)")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("pilot_area_polygon" in f for f in failures))

    def test_deterministic_polygon_vs_perimeter_clipping_example(self):
        # Use geometry instance .intersection() methods rather than top-level shapely.intersection().
        # Tested with shapely 2.0.6 (clean venv) and shapely 2.1.2 on Python 3.13.5.
        from shapely.geometry import LineString, MultiLineString, MultiPoint, Point, Polygon

        pilot_area_polygon = Polygon([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
        road_geom = LineString([(0.0, 0.5), (2.0, 0.5)])

        # 1. Full polygon preserves interior LineString segment
        clipped = road_geom.intersection(pilot_area_polygon)
        self.assertIsInstance(clipped, LineString)
        self.assertEqual(list(clipped.coords), [(0.0, 0.5), (1.0, 0.5)])

        # 2. Polygon.boundary yields only 0D boundary intersection points
        perimeter_hit = road_geom.intersection(pilot_area_polygon.boundary)
        self.assertIsInstance(perimeter_hit, MultiPoint)
        self.assertEqual(sorted((p.x, p.y) for p in perimeter_hit.geoms), [(0.0, 0.5), (1.0, 0.5)])

        # 3. Re-entering road yields MultiLineString with all disconnected components preserved
        reentering_road = LineString([(0.2, 0.8), (0.2, 0.2), (1.5, 0.2), (1.5, 0.8), (0.8, 0.8), (0.8, 0.5)])
        u_notch = Polygon([(0.0, 0.0), (1.0, 0.0), (1.0, 0.6), (0.6, 0.6), (0.6, 1.0), (0.0, 1.0)])
        multi_clipped = reentering_road.intersection(u_notch)
        self.assertIsInstance(multi_clipped, MultiLineString)
        self.assertEqual(len(multi_clipped.geoms), 2)

        # 4. Empty intersection and 0D corner touch
        outside_road = LineString([(5.0, 5.0), (6.0, 6.0)])
        self.assertTrue(outside_road.intersection(pilot_area_polygon).is_empty)
        corner_touch = LineString([(1.0, 1.0), (2.0, 2.0)])
        self.assertIsInstance(corner_touch.intersection(pilot_area_polygon), Point)

    def test_detects_missing_pilot_area_mapped_footpath_percentage(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "required: [id, slug, name, city, isActive, mappedFootpathPercentage]",
                         "required: [id, slug, name, city, isActive]")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("PilotAreaResponse" in f for f in failures))

    def test_detects_missing_moderation_query_params(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "- { name: status, in: query, schema: { type: string, default: pending, enum: [pending, approved, rejected, flagged, resolved, expired, withdrawn] } }",
                         "- { name: removed, in: query, schema: { type: string } }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("query parameters" in f for f in failures))

    def test_detects_missing_admin_query_params(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "- { name: areaSlug, in: query, required: false, schema: { type: string } }",
                         "- { name: removed, in: query, required: false, schema: { type: string } }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("query parameters" in f for f in failures))

    def test_detects_ambiguous_security_architecture_owner_bypass(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/SECURITY_ARCHITECTURE.md",
                         "moderators and administrators must not bypass this owner-only endpoint. Moderator/admin read-only review occurs exclusively through `GET /api/v1/moderation/reports/{id}` (`MOD-02`)",
                         "unless the caller holds `moderator` or `admin`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("SECURITY_ARCHITECTURE" in f for f in failures))

    def test_detects_wrong_mapped_crossing_count_definition(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_QUALITY_RULES.md",
                         "Total active `crossings` rows (`is_active = true`) scoped directly by `pilot_area_id`, including crossings where `road_segment_id IS NULL`. Area ownership is never derived by joining through `roads` or `road_segments`.",
                         "Total `crossings` rows associated with roads inside the pilot area.")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("mapped_crossing_count" in f for f in failures))

    def test_detects_stale_sec08_in_implementation_roadmap(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/implementation/IMPLEMENTATION_ROADMAP.md", "`SEC-01`..`SEC-22`", "`SEC-01`..`SEC-08`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("IMPLEMENTATION_ROADMAP" in f for f in failures))

    def test_detects_missing_superseded_notice_in_prd_completion_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/implementation/PRD_COMPLETION_REPORT.md",
                         "> **HISTORICAL / SUPERSEDED (NON-AUTHORITATIVE)**",
                         "> Note")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("PRD_COMPLETION_REPORT" in f for f in failures))

    def test_detects_coverage_formula_missing_is_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_QUALITY_RULES.md",
                         "total_active_segments = count(road_segments WHERE road_segments.is_active = true AND roads.is_active = true AND roads.pilot_area_id = :pilot_area_id)",
                         "total_active_segments = count(road_segments WHERE roads.pilot_area_id = :pilot_area_id)")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("mapping coverage formula" in f for f in failures))

    def test_detects_coverage_formula_wrong_numerator(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_QUALITY_RULES.md",
                         "footpath_status IN ('present', 'absent')",
                         "footpath_status IN ('present', 'unknown')")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("mapping coverage formula" in f for f in failures))

    def test_detects_coverage_formula_wrong_denominator(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_QUALITY_RULES.md",
                         "total_active_segments = count(road_segments WHERE road_segments.is_active = true AND roads.is_active = true AND roads.pilot_area_id = :pilot_area_id)",
                         "total_active_segments = count(road_segments WHERE road_segments.is_active = true)")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("mapping coverage formula" in f for f in failures))

    def test_detects_coverage_formula_wrong_zero_segment_behaviour(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/data/DATA_QUALITY_RULES.md",
                         "If `total_active_segments == 0`, return `0.00` with UI label `\"Data pending\"`.",
                         "If `total_active_segments == 0`, divide directly.")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("mapping coverage formula" in f for f in failures))

    def test_detects_api_md_missing_search_pagination(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/API_SPECIFICATION.md",
                         "`?q=<min 2 chars>&areaSlug=<optional>&page=0&size=20&sort=name,asc|name,desc`; `page>=0`, `size 1..50`",
                         "`?q=&areaSlug=`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Markdown API specs match OpenAPI" in f for f in failures))

    def test_detects_admin_md_size_default_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/ADMIN_API_SPECIFICATION.md",
                         "`?status=pending&page=0&size=20`",
                         "`?status=pending&page=0&size=10`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Markdown API specs match OpenAPI" in f for f in failures))

    def test_detects_openapi_undocumented_extra_param_and_wrong_max(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "- { name: areaSlug, in: query, required: false, schema: { type: string } }",
                         "- { name: areaSlug, in: query, required: false, schema: { type: string } }\n        - { name: rogueFilter, in: query, schema: { type: string } }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("query parameters" in f for f in failures))

    def test_detects_draft_readded_to_moderation_queue_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "enum: [pending, approved, rejected, flagged, resolved, expired, withdrawn]",
                         "enum: [draft, pending, approved, rejected, flagged, resolved, expired, withdrawn]")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("excludes draft" in f for f in failures))

    def test_detects_draft_removed_from_report_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "enum: [draft, pending, approved, rejected, flagged, resolved, expired, withdrawn]",
                         "enum: [pending, approved, rejected, flagged, resolved, expired, withdrawn]")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("all 8 report states" in f for f in failures))

    def test_detects_missing_notification_deliveries_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "  notification_deliveries:\n",
                         "  removed_deliveries:\n")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("26 required tables" in f for f in failures))

    def test_detects_push_enabled_default_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "push_enabled: { type: boolean, nullable: false, default: false }",
                         "push_enabled: { type: boolean, nullable: false, default: true }")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("notification_preferences defaults" in f for f in failures))

    def test_detects_missing_ntf01_device_token_conflict_409(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "Token bound to another active account (DEVICE_TOKEN_CONFLICT)",
                         "Token conflict")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("DEVICE_TOKEN_CONFLICT" in f for f in failures))

    def test_detects_smtp_host_reintroduced_in_env_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".env.example",
                         "BREVO_API_KEY=replace-with-brevo-api-key",
                         "BREVO_API_KEY=replace-with-brevo-api-key\nSMTP_HOST=smtp.example.com")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("SMTP_*" in f for f in failures))

    def test_detects_push_notifications_moved_back_to_post_mvp(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/product/MVP_SCOPE.md",
                         "offline map tile caching",
                         "push notifications, offline map tile caching")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Post-MVP" in f for f in failures))

    def test_detects_missing_unregistered_invalid_argument_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".agent/skills/streetlens-firebase-auth/SKILL.md",
                         "inspect `INVALID_ARGUMENT` payload errors before touching device rows",
                         "deactivate token immediately on any error")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("UNREGISTERED" in f for f in failures))

    def test_detects_missing_email_outbox_idempotency_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         'idempotency_key: { type: uuid, nullable: false, unique: true',
                         'idempotency_key: { type: uuid, nullable: false, unique: false')
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("idempotency_key" in f for f in failures))

    def test_detects_missing_v6_in_database_design(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DATABASE_DESIGN.md",
                         "V6__notifications_and_devices.sql",
                         "V99__removed.sql")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("DATABASE_DESIGN.md covers 26 tables" in f for f in failures))

    def test_detects_forbidden_sql_migration_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            (r / "V6__notifications_and_devices.sql").write_text("-- forbidden", encoding="utf-8")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Only explicitly approved Phase 3 scope" in f for f in failures))

    def test_detects_blocking_global_unique_fcm_token_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "fcm_token_hash: { type: char(64), nullable: true,",
                         "fcm_token_hash: { type: char(64), nullable: false, unique: true,")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("partial unique index" in f for f in failures))

    def test_detects_missing_hmac_key_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "hmac_key_version: { type: smallint,",
                         "removed_hmac_ver: { type: smallint,")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("hmac_key_version" in f for f in failures))

    def test_detects_missing_permission_granted_fanout_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DATA_FLOW_AND_INTEGRATION.md",
                         "device_registrations.permission_status == 'granted'",
                         "device_registrations.is_active == true")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("permission_status=='granted'" in f for f in failures))

    def test_detects_missing_logout_device_registration_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/api/openapi.yaml",
                         "deviceRegistrationId: { type: string, format: uuid, nullable: true,",
                         "removedField: { type: string, format: uuid, nullable: true,")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("LogoutRequest" in f for f in failures))

    def test_detects_missing_quota_reserved_date_in_email_outbox(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/database-schema-reference.yaml",
                         "quota_reserved_date: { type: date,",
                         "removed_date: { type: date,")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("quota_reserved_date" in f for f in failures))

    def test_detects_missing_official_brevo_source_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DEPLOYMENT_AND_OPERATIONS.md",
                         "https://developers.brevo.com/docs/api-limits",
                         "https://example.com/removed")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("official provider" in f.lower() for f in failures))

    def test_detects_missing_hmac_key_version_in_env_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".env.example",
                         "DEVICE_TOKEN_HMAC_KEY_VERSION=1",
                         "# removed")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("SMTP_*" in f for f in failures))

    def test_detects_missing_hmac_rotation_concurrency_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/SECURITY_ARCHITECTURE.md",
                         "pg_advisory_xact_lock(DEVICE_REG_ROTATION_LOCK_ID)",
                         "rely on partial unique index only")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("rotation concurrency lock" in f for f in failures))

    def test_detects_missing_offline_logout_pending_cleanup_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/AUTHENTICATION_AND_AUTHORIZATION.md",
                         "pending_device_cleanup",
                         "ignore_offline_failure")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Offline logout recovery" in f for f in failures))

    def test_detects_missing_sec22_confirmed_logout_no_old_push_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/testing/SECURITY_TEST_MATRIX.md",
                         "`SEC-22`",
                         "`SEC-99`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("Offline logout recovery" in f for f in failures))

    def test_detects_hardcoded_brevo_quota_timezone_utc_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".env.example",
                         "BREVO_QUOTA_TIMEZONE=replace-with-brevo-account-iana-timezone",
                         "BREVO_QUOTA_TIMEZONE=UTC")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("BREVO_QUOTA_TIMEZONE=UTC" in f for f in failures))

    def test_detects_missing_brevo_quota_timezone_in_env_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".env.example",
                         "BREVO_QUOTA_TIMEZONE=replace-with-brevo-account-iana-timezone",
                         "# removed timezone")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("BREVO_QUOTA_TIMEZONE" in f for f in failures))

    def test_detects_wrong_brevo_api_key_url_cited_for_quota_or_retention(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DEPLOYMENT_AND_OPERATIONS.md",
                         "| **Brevo** | API key management | https://help.brevo.com/hc/en-us/articles/209467485-Create-and-manage-your-API-keys |",
                         "| **Brevo** | API key management, Free 300/day quota, DKIM/DMARC & retention | https://help.brevo.com/hc/en-us/articles/209467485-Create-and-manage-your-API-keys |")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("accurate direct official" in f for f in failures))

    def test_detects_missing_brevo_idempotency_source_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DEPLOYMENT_AND_OPERATIONS.md",
                         "https://developers.brevo.com/docs/heterogenous-versions-batch-emails",
                         "https://example.com/wrong")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("accurate direct official" in f for f in failures))

    def test_detects_absolute_zero_push_guarantee_after_logout(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/testing/SECURITY_TEST_MATRIX.md",
                         "Already-in-flight external FCM requests and messages already accepted by FCM are explicitly excluded from an absolute zero-delivery claim",
                         "Confirmed logout guarantees zero old-account pushes afterward")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("absolute zero-push guarantee" in f for f in failures))

    def test_detects_claim_that_accepted_fcm_messages_can_be_recalled(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/SECURITY_ARCHITECTURE.md",
                         "Cannot be recalled by StreetLens",
                         "Accepted FCM messages can be recalled by StreetLens")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("FCM-accepted recall" in f for f in failures))

    def test_detects_missing_logout_delivery_race_state_distinction(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/SECURITY_ARCHITECTURE.md",
                         "**Claimed but not yet sent:**",
                         "**Removed state:**")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("5 logout delivery-race states" in f for f in failures))

    def test_detects_missing_logout_delivery_race_in_sec_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/testing/SECURITY_TEST_MATRIX.md",
                         "**claimed but not yet sent**",
                         "**generic worker**")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("5 logout delivery-race states" in f for f in failures))

    def test_detects_inconsistent_brevo_1_12_month_retention_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "docs/architecture/DEPLOYMENT_AND_OPERATIONS.md",
                         "configurable `1–24 months`",
                         "configurable `1–12 months`")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("1-24 months" in f for f in failures))

    def test_detects_missing_failsafe_plugin_in_pom(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, "apps/backend/pom.xml",
                         "maven-failsafe-plugin",
                         "removed-plugin")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any("maven-failsafe-plugin" in f for f in failures))

    def test_detects_missing_target_ignore_in_gitignore(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._copy_repo(tmp)
            self._mutate(r, ".gitignore",
                         "target/\napps/backend/target/",
                         "# removed target ignore")
            _, failures = run_validation(r, verbose=False)
            self.assertTrue(any(".gitignore excludes Maven target/" in f for f in failures))

if __name__ == "__main__":
    unittest.main()
