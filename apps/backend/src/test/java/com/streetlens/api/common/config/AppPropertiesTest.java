package com.streetlens.api.common.config;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.ZoneId;
import org.junit.jupiter.api.Test;

class AppPropertiesTest {

    @Test
    void resolveQuotaZoneRejectsMissingBlankOrPlaceholder() {
        assertThrows(IllegalStateException.class, () -> new AppProperties.BrevoProperties(300, 50, null).resolveQuotaZone());
        assertThrows(IllegalStateException.class, () -> new AppProperties.BrevoProperties(300, 50, "  ").resolveQuotaZone());
        assertThrows(IllegalStateException.class, () -> new AppProperties.BrevoProperties(300, 50, "replace-with-brevo-account-iana-timezone").resolveQuotaZone());
    }

    @Test
    void resolveQuotaZoneAcceptsValidIanaZone() {
        ZoneId zone = new AppProperties.BrevoProperties(300, 50, "Asia/Kolkata").resolveQuotaZone();
        assertEquals(ZoneId.of("Asia/Kolkata"), zone);
    }
}
