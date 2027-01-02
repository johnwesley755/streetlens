package com.streetlens.api.common.api;

import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.streetlens.api.common.config.AppProperties;
import com.streetlens.api.common.config.SecurityConfig;
import java.sql.Connection;
import javax.sql.DataSource;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(SystemController.class)
@Import(SecurityConfig.class)
@EnableConfigurationProperties(AppProperties.class)
@TestPropertySource(properties = {
        "streetlens.min-supported-version=1.0.0",
        "streetlens.jwt.issuer=streetlens-api",
        "streetlens.jwt.audience=streetlens-api",
        "streetlens.jwt.access-ttl-seconds=900",
        "streetlens.jwt.refresh-ttl-seconds=2592000"
})
class SystemControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private DataSource dataSource;

    @Test
    void healthReturnsOkWithoutAuth() throws Exception {
        mockMvc.perform(get("/api/v1/health"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("ok"));
    }

    @Test
    void configReturnsMinSupportedVersion() throws Exception {
        mockMvc.perform(get("/api/v1/config"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.minSupportedVersion").value("1.0.0"));
    }

    @Test
    void readyReturnsOkWhenDatabaseValid() throws Exception {
        Connection conn = mock(Connection.class);
        when(conn.isValid(2)).thenReturn(true);
        when(dataSource.getConnection()).thenReturn(conn);

        mockMvc.perform(get("/api/v1/ready"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("ready"));
    }

    @Test
    void readyReturns503WhenDatabaseThrows() throws Exception {
        when(dataSource.getConnection()).thenThrow(new RuntimeException("connection refused"));

        mockMvc.perform(get("/api/v1/ready"))
                .andExpect(status().isServiceUnavailable())
                .andExpect(jsonPath("$.status").value("unavailable"));
    }

    @Test
    void unknownRouteFailsClosedWithCanonical401Envelope() throws Exception {
        mockMvc.perform(get("/api/v1/reports/mine"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.error.code").value("UNAUTHORIZED"));
    }
}
