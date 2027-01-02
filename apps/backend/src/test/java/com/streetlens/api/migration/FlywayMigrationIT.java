package com.streetlens.api.migration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.HashSet;
import java.util.Set;
import org.flywaydb.core.Flyway;
import org.flywaydb.core.api.output.MigrateResult;
import org.junit.jupiter.api.Test;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.utility.DockerImageName;

@Testcontainers(disabledWithoutDocker = true)
class FlywayMigrationIT {

    @Container
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>(
            DockerImageName.parse("postgis/postgis:16-3.4").asCompatibleSubstituteFor("postgres"))
            .withDatabaseName("streetlens_test")
            .withUsername("test")
            .withPassword("test");

    @Test
    void flywayV1ToV6MigratesAll26TablesSpatialIndexesSeedsAndPartialUniqueBehavior() throws Exception {
        Flyway flyway = Flyway.configure()
                .dataSource(POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword())
                .locations("classpath:db/migration")
                .load();

        MigrateResult firstRun = flyway.migrate();
        assertEquals(6, firstRun.migrationsExecuted, "Expected V1..V6 to run on clean database");

        // Verify repeatability / idempotency
        MigrateResult secondRun = flyway.migrate();
        assertEquals(0, secondRun.migrationsExecuted, "Expected second migrate() to execute 0 migrations");

        try (Connection conn = DriverManager.getConnection(
                POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
             Statement stmt = conn.createStatement()) {

            // 1. All 26 tables created
            Set<String> tables = new HashSet<>();
            try (ResultSet rs = stmt.executeQuery(
                    "SELECT table_name FROM information_schema.tables "
                            + "WHERE table_schema = 'public' AND table_type = 'BASE TABLE' "
                            + "AND table_name NOT IN ('flyway_schema_history', 'spatial_ref_sys')")) {
                while (rs.next()) {
                    tables.add(rs.getString(1));
                }
            }
            assertEquals(26, tables.size(), "Expected all 26 StreetLens tables, found: " + tables);

            // 2. All 6 PostGIS geometry columns use SRID 4326
            try (ResultSet rs = stmt.executeQuery(
                    "SELECT COUNT(*) FROM geometry_columns WHERE f_table_schema = 'public' AND srid = 4326")) {
                assertTrue(rs.next());
                assertEquals(6, rs.getInt(1), "Expected 6 PostGIS geometry columns with SRID 4326");
            }

            // 3. All 6 spatial GiST indexes exist
            try (ResultSet rs = stmt.executeQuery(
                    "SELECT COUNT(*) FROM pg_indexes WHERE schemaname = 'public' AND indexdef ILIKE '%USING gist%'")) {
                assertTrue(rs.next());
                assertEquals(6, rs.getInt(1), "Expected 6 GiST spatial indexes");
            }

            // 4. V5 seed counts
            assertEquals(3, countRows(stmt, "roles"));
            assertEquals(1, countRows(stmt, "data_sources"));
            assertEquals(5, countRows(stmt, "pilot_areas"));

            // 5. Partial unique index definition & behavior on device_registrations
            try (ResultSet rs = stmt.executeQuery(
                    "SELECT indexdef FROM pg_indexes WHERE tablename = 'device_registrations' "
                            + "AND indexname = 'uq_device_reg_active_token_hash'")) {
                assertTrue(rs.next(), "Expected partial unique index uq_device_reg_active_token_hash");
                assertTrue(rs.getString(1).contains("is_active = true"), rs.getString(1));
            }

            String userId;
            try (ResultSet rs = stmt.executeQuery(
                    "INSERT INTO user_profiles (email, display_name) VALUES ('it-test@example.com', 'IT User') RETURNING id")) {
                assertTrue(rs.next());
                userId = rs.getString(1);
            }

            // Two revoked rows with NULL hash must succeed
            try (PreparedStatement ps = conn.prepareStatement(
                    "INSERT INTO device_registrations (user_id, fcm_token_hash, platform, is_active, revoked_at) "
                            + "VALUES (?::uuid, NULL, 'android', false, now())")) {
                ps.setString(1, userId);
                ps.executeUpdate();
                ps.executeUpdate();
            }

            // Two active rows with identical non-null hash must fail with 23505
            String hash = "a".repeat(64);
            try (PreparedStatement ps = conn.prepareStatement(
                    "INSERT INTO device_registrations (user_id, fcm_token_hash, platform, is_active) "
                            + "VALUES (?::uuid, ?, 'android', true)")) {
                ps.setString(1, userId);
                ps.setString(2, hash);
                ps.executeUpdate();
                SQLException dup = assertThrows(SQLException.class, ps::executeUpdate);
                assertEquals("23505", dup.getSQLState());
            }
        }
    }

    private int countRows(Statement stmt, String table) throws SQLException {
        try (ResultSet rs = stmt.executeQuery("SELECT COUNT(*) FROM " + table)) {
            assertTrue(rs.next());
            return rs.getInt(1);
        }
    }
}
