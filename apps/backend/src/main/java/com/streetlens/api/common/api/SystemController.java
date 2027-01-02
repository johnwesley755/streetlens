package com.streetlens.api.common.api;

import com.streetlens.api.common.config.AppProperties;
import java.sql.Connection;
import java.util.Map;
import javax.sql.DataSource;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Public system endpoints (SYS-01, SYS-02, SYS-03) matching docs/api/openapi.yaml.
 */
@RestController
@RequestMapping("/api/v1")
public class SystemController {

    private final AppProperties appProperties;
    private final ObjectProvider<DataSource> dataSourceProvider;

    public SystemController(AppProperties appProperties, ObjectProvider<DataSource> dataSourceProvider) {
        this.appProperties = appProperties;
        this.dataSourceProvider = dataSourceProvider;
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok");
    }

    @GetMapping("/ready")
    public ResponseEntity<Map<String, String>> ready() {
        DataSource dataSource = dataSourceProvider.getIfAvailable();
        if (dataSource == null) {
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                    .body(Map.of("status", "unavailable"));
        }
        try (Connection connection = dataSource.getConnection()) {
            if (connection.isValid(2)) {
                return ResponseEntity.ok(Map.of("status", "ready"));
            }
        } catch (Exception ignored) {
            // Do not leak database details or credentials on readiness check
        }
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                .body(Map.of("status", "unavailable"));
    }

    @GetMapping("/config")
    public Map<String, String> config() {
        return Map.of("minSupportedVersion", appProperties.minSupportedVersion());
    }
}
