package com.streetlens.api.migration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.HashSet;
import java.util.Set;
import org.flywaydb.core.Flyway;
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
    void flywayV1ToV6MigratesAll26TablesAndPartialUniqueIndex() throws Exception {
        Flyway.configure()
                .dataSource(POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword())
                .locations("classpath:db/migration")
                .load()
                .migrate();

        try (Connection conn = DriverManager.getConnection(
                POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
             Statement stmt = conn.createStatement()) {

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

            try (ResultSet rs = stmt.executeQuery(
                    "SELECT indexdef FROM pg_indexes WHERE tablename = 'device_registrations' "
                            + "AND indexname = 'uq_device_reg_active_token_hash'")) {
                assertTrue(rs.next(), "Expected partial unique index uq_device_reg_active_token_hash");
                assertTrue(rs.getString(1).contains("is_active = true"), rs.getString(1));
            }
        }
    }
}
