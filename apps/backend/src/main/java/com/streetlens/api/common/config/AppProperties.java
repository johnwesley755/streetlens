package com.streetlens.api.common.config;

import java.time.ZoneId;
import java.util.List;
import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "streetlens")
public record AppProperties(
        String minSupportedVersion,
        JwtProperties jwt,
        NotificationsProperties notifications,
        BrevoProperties brevo,
        CorsProperties cors
) {
    public record JwtProperties(String issuer, String audience, long accessTtlSeconds, long refreshTtlSeconds) {}

    public record NotificationsProperties(boolean outboxEnabled) {}

    public record BrevoProperties(int dailyLimit, int otpReservedDaily, String quotaTimezone) {
        /**
         * Resolves the explicitly configured Brevo account quota timezone (IANA ZoneId).
         * Fails fast on missing, blank, placeholder, or invalid values (no implicit UTC default).
         * Intentionally not wired into a startup bean during P3-1 while the Brevo mail module is unimplemented (scheduled for P3-2).
         */
        public ZoneId resolveQuotaZone() {
            if (quotaTimezone == null || quotaTimezone.isBlank()
                    || quotaTimezone.toLowerCase().startsWith("replace-with-")) {
                throw new IllegalStateException(
                        "BREVO_QUOTA_TIMEZONE must be explicitly set to the Brevo account IANA timezone (Settings > General)");
            }
            return ZoneId.of(quotaTimezone.trim());
        }
    }

    public record CorsProperties(List<String> allowedOrigins) {}
}
